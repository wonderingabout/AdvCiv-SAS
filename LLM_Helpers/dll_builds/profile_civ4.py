#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Where a running Civ4 spends its time: in Python, in the bindings between Python and C++, in the mod's DLL or in the EXE, with the Python and C++ functions by name.
# Why: whether code is worth moving from Python to the DLL depends on that split.
# On 2026-12-04 Claude Code Opus 5.5 had claimed that what was left of SASPilot's 'turn' was mostly the game's own C++; sampling it showed about 70% Python and bindings.
# Civ4's Python 2.4 has no cProfile, and its profiling hook reports no Boost.Python calls, so the main thread is paused briefly about 1,000 times a second and its position read from outside, as py-spy does for newer Pythons. (Claude code Opus 5.5) -->
# <!-- custom: argparse for the command line, bisect finds an address's module, collections counts, ctypes calls the Windows API and struct reads the game's memory. (Claude code Opus 5.5) -->
import argparse
import bisect
import collections
import ctypes
import struct
# <!-- custom: sys for errors, threading runs the sampling beside the sampled work, time paces it, wintypes gives the Windows API's types and pathlib finds the PDB. (Claude code Opus 5.5) -->
import sys
import threading
import time
from ctypes import wintypes
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SYMBOLS = REPO / "CvGameCoreDLL" / "Project" / "temp_files" / "Debug-opt"

PROCESS_VM_READ_QUERY = 0x0410
THREAD_SUSPEND_CONTEXT_QUERY = 0x004A
LIST_MODULES_32BIT = 1
# <!-- custom: Civ4 is a 32-bit process, so a 64-bit Python reads its thread through the Wow64 calls; the offsets are those of WOW64_CONTEXT's Eip and Esp. (Claude code Opus 5.5) -->
WOW64_CONTEXT_SIZE = 716
WOW64_CONTEXT_CONTROL = 0x00010001
EIP_OFFSET = 184
ESP_OFFSET = 196
STACK_BYTES = 6144
MAX_PYTHON_FRAMES = 40

GAME_DLL = "cvgamecoredll.dll"
PYTHON_DLL = "python24.dll"
BOOST_DLL = "boost_python-vc71-mt-1_32.dll"
EXE = "civ4beyondsword.exe"
PLACES = ("python", "bindings", "dll", "exe", "other")


class ModuleInfo(ctypes.Structure):
	_fields_ = [("base", ctypes.c_void_p), ("size", wintypes.DWORD), ("entry", ctypes.c_void_p)]


class SymbolInfo(ctypes.Structure):
	_fields_ = [("SizeOfStruct", wintypes.ULONG), ("TypeIndex", wintypes.ULONG), ("Reserved", ctypes.c_ulonglong * 2), ("Index", wintypes.ULONG), ("Size", wintypes.ULONG), ("ModBase", ctypes.c_ulonglong), ("Flags", wintypes.ULONG), ("Value", ctypes.c_ulonglong), ("Address", ctypes.c_ulonglong), ("Register", wintypes.ULONG), ("Scope", wintypes.ULONG), ("Tag", wintypes.ULONG), ("NameLen", wintypes.ULONG), ("MaxNameLen", wintypes.ULONG), ("Name", ctypes.c_char * 1024)]


def windows_api():
	kernel = ctypes.WinDLL("kernel32", use_last_error=True)
	psapi = ctypes.WinDLL("psapi", use_last_error=True)
	symbols = ctypes.WinDLL("dbghelp", use_last_error=True)
	kernel.OpenProcess.restype = kernel.OpenThread.restype = wintypes.HANDLE
	kernel.Wow64SuspendThread.argtypes = kernel.ResumeThread.argtypes = kernel.CloseHandle.argtypes = [wintypes.HANDLE]
	# <!-- custom: Without it a failure, 0xFFFFFFFF, arrives as -1 and no comparison sees it (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	kernel.Wow64SuspendThread.restype = kernel.ResumeThread.restype = wintypes.DWORD
	kernel.Wow64GetThreadContext.argtypes = [wintypes.HANDLE, ctypes.c_void_p]
	kernel.ReadProcessMemory.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
	psapi.EnumProcessModulesEx.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), wintypes.DWORD]
	psapi.GetModuleFileNameExW.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.LPWSTR, wintypes.DWORD]
	psapi.GetModuleInformation.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD]
	symbols.SymInitialize.argtypes = [wintypes.HANDLE, ctypes.c_char_p, wintypes.BOOL]
	symbols.SymLoadModuleEx.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_ulonglong, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
	symbols.SymLoadModuleEx.restype = ctypes.c_ulonglong
	symbols.SymFromAddr.argtypes = [wintypes.HANDLE, ctypes.c_ulonglong, ctypes.POINTER(ctypes.c_ulonglong), ctypes.c_void_p]
	symbols.SymFromName.argtypes = [wintypes.HANDLE, ctypes.c_char_p, ctypes.c_void_p]
	return kernel, psapi, symbols


def main_thread(pid):
	user = ctypes.WinDLL("user32", use_last_error=True)
	found = []

	def each(window, _):
		owner = wintypes.DWORD()
		thread = user.GetWindowThreadProcessId(window, ctypes.byref(owner))
		if owner.value == pid and user.IsWindowVisible(window):
			found.append(thread)
		return True

	user.EnumWindows(ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)(each), 0)
	if not found:
		sys.exit("no visible window of process %d" % pid)
	return found[0]


class Sampler:
	def __init__(self, pid, symbols=SYMBOLS):
		self.kernel, self.psapi, self.symbols = windows_api()
		self.process = self.kernel.OpenProcess(PROCESS_VM_READ_QUERY, False, pid)
		self.thread = self.kernel.OpenThread(THREAD_SUSPEND_CONTEXT_QUERY, False, main_thread(pid))
		if not self.process or not self.thread:
			sys.exit("cannot open process %d: Windows error %d" % (pid, ctypes.get_last_error()))
		self.modules = self._modules()
		self.names = {}
		self.returns = {}
		self.code = {}
		# <!-- custom: Any number serves as dbghelp's key, as the symbols are loaded by hand: the real handle would make it look for 64-bit modules. (Claude code Opus 5.5) -->
		self.key = wintypes.HANDLE(id(self))
		self.symbols.SymSetOptions(0x2 | 0x10)
		self.symbols.SymInitialize(self.key, str(symbols).encode("mbcs"), False)
		for base, end, name, path in self.modules:
			if name in (GAME_DLL, PYTHON_DLL, BOOST_DLL):
				self.symbols.SymLoadModuleEx(self.key, None, path.encode("mbcs"), None, base, end - base, None, 0)
		symbol = self._symbol_info()
		# <!-- custom: Boost.Python's generated code sits in the DLL and is told apart by name only, so without the matching PDB its time would count as the game's own (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		self.named = bool(self.symbols.SymFromName(self.key, b"CvGameCoreDLL!CvGame::update", ctypes.byref(symbol)))
		symbol = self._symbol_info()
		self.pythonState = symbol.Address if self.symbols.SymFromName(self.key, b"python24!PyThreadState_Current", ctypes.byref(symbol)) else 0

	def _symbol_info(self):
		symbol = SymbolInfo()
		symbol.SizeOfStruct = 88
		symbol.MaxNameLen = 1000
		return symbol

	def _modules(self):
		handles = (ctypes.c_void_p * 1024)()
		needed = wintypes.DWORD()
		self.psapi.EnumProcessModulesEx(self.process, handles, ctypes.sizeof(handles), ctypes.byref(needed), LIST_MODULES_32BIT)
		rows = []
		for handle in handles[:needed.value // ctypes.sizeof(ctypes.c_void_p)]:
			path = ctypes.create_unicode_buffer(520)
			info = ModuleInfo()
			self.psapi.GetModuleFileNameExW(self.process, handle, path, 520)
			self.psapi.GetModuleInformation(self.process, handle, ctypes.byref(info), ctypes.sizeof(info))
			rows.append((info.base, info.base + info.size, Path(path.value).name.lower(), path.value))
		return sorted(rows)

	def read(self, address, size):
		data = ctypes.create_string_buffer(size)
		count = ctypes.c_size_t()
		self.kernel.ReadProcessMemory(self.process, address, data, size, ctypes.byref(count))
		return data.raw[:count.value]

	def words(self, address, count):
		data = self.read(address, count * 4)
		return struct.unpack("<%dI" % count, data) if len(data) == count * 4 else (0,) * count

	# <!-- custom: Between the pause and the resume only memory is read, so the game stops for well under a millisecond.
	# Only 'during' calls this, from a thread of its own: Ctrl+C reaches the main thread alone, so it cannot come between the pause and the resume and leave the game hanging (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	def sample(self):
		context = ctypes.create_string_buffer(WOW64_CONTEXT_SIZE)
		struct.pack_into("<I", context, 0, WOW64_CONTEXT_CONTROL)
		if self.kernel.Wow64SuspendThread(self.thread) == 0xFFFFFFFF:
			raise OSError("cannot pause the game's main thread: Windows error %d" % ctypes.get_last_error())
		try:
			if not self.kernel.Wow64GetThreadContext(self.thread, context):
				return None
			eip = struct.unpack_from("<I", context, EIP_OFFSET)[0]
			stack = self.read(struct.unpack_from("<I", context, ESP_OFFSET)[0], STACK_BYTES)
			return eip, stack, self._python_functions()
		finally:
			if self.kernel.ResumeThread(self.thread) == 0xFFFFFFFF:
				raise OSError("cannot resume the game's main thread, so the game may hang: Windows error %d" % ctypes.get_last_error())

	# <!-- custom: The Python functions running, innermost first: Python 2.4's thread state holds its frame at 8, a frame its caller at 12 and its code at 16.
	# Named while the game is paused, as a function made by a SASPilot 'py' request can be freed right after it (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	def _python_functions(self):
		state = self.words(self.pythonState, 1)[0] if self.pythonState else 0
		frame = self.words(state + 8, 1)[0] if state else 0
		names = []
		while frame and len(names) < MAX_PYTHON_FRAMES:
			frame, code = self.words(frame + 12, 2)
			names.append(self._python_name(code))
		return names

	# <!-- custom: A code object's file name, name and first line are at 48, 52 and 56, and a string's text at 20.
	# The three tell a new function at a freed one's address apart. (Claude code Opus 5.5) -->
	def _python_name(self, code):
		key = self.words(code + 48, 3)
		if key not in self.code:
			texts = [self.read(string + 20, 300).split(b"\0")[0].decode("latin-1") for string in key[:2]]
			self.code[key] = "%s (%s:%d)" % (texts[1], texts[0].replace("\\", "/").split("/")[-1], key[2])
		return self.code[key]

	def module(self, address):
		index = bisect.bisect_right(self.modules, (address, 1 << 62)) - 1
		if index >= 0 and self.modules[index][0] <= address < self.modules[index][1]:
			return self.modules[index][2]
		return None

	def native_name(self, address):
		if address not in self.names:
			symbol = self._symbol_info()
			offset = ctypes.c_ulonglong()
			found = self.symbols.SymFromAddr(self.key, address, ctypes.byref(offset), ctypes.byref(symbol))
			self.names[address] = symbol.Name.decode("latin-1") if found else (self.module(address) or "?")
		return self.names[address]

	# <!-- custom: A value on the stack is a return address when a call instruction comes right before it. (Claude code Opus 5.5) -->
	def _is_return(self, address):
		if address not in self.returns:
			code = self.read(address - 7, 7)
			self.returns[address] = len(code) == 7 and (code[2] == 0xE8 or any(code[7 - size] == 0xFF and code[8 - size] >> 3 & 7 == 2 for size in (2, 3, 6, 7)))
		return self.returns[address]

	# <!-- custom: Windows and C runtime functions, such as memory allocation, count for whichever of the game's modules called them, as each of them would need its own otherwise.
	# The binding code that Boost.Python generates is compiled into the DLL, so it is told apart by name. (Claude code Opus 5.5) -->
	def place(self, eip, stack):
		address, module = eip, self.module(eip)
		if module not in (GAME_DLL, PYTHON_DLL, BOOST_DLL, EXE):
			for offset in range(0, len(stack) - 3, 4):
				candidate = struct.unpack_from("<I", stack, offset)[0]
				if self.module(candidate) in (GAME_DLL, PYTHON_DLL, BOOST_DLL, EXE) and self._is_return(candidate):
					address, module = candidate, self.module(candidate)
					break
			else:
				return "other", module or "?"
		name = self.native_name(address)
		if module == PYTHON_DLL:
			return "python", name
		if module == BOOST_DLL or "boost::python" in name:
			return "bindings", name
		return ("dll" if module == GAME_DLL else "exe"), name

	# <!-- custom: Samples while 'work' runs, such as a SASPilot request.
	# 'within' keeps only the samples taken inside that Python function, so the wait for the game to take the request and to answer is not counted (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	def during(self, work, within=None):
		finished = threading.Event()
		samples = []
		errors = []

		def run():
			try:
				while not finished.is_set():
					row = self.sample()
					if row and (within is None or any(name.startswith(within + " ") for name in row[2])):
						samples.append(row + (time.perf_counter(),))
					time.sleep(0.0005)
			except OSError as error:
				errors.append(error)

		thread = threading.Thread(target=run)
		# <!-- custom: The start is inside too, as Ctrl+C right after it would otherwise leave the thread sampling for good (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		try:
			thread.start()
			work()
		finally:
			finished.set()
			if thread.ident is not None:
				thread.join()
		if errors:
			raise errors[0]
		return Report(self, samples)


class Report:
	def __init__(self, sampler, samples):
		self.count = len(samples)
		self.named = sampler.named
		self.places = collections.Counter()
		self.native = collections.Counter()
		self.python = collections.Counter()
		self.pythonSelf = collections.Counter()
		# <!-- custom: From the first sample to the last, so a short piece of work found with 'within' is timed too. (Claude code Opus 5.5) -->
		self.seconds = samples[-1][3] - samples[0][3] if samples else 0.0
		for eip, stack, names, clock in samples:
			place, name = sampler.place(eip, stack)
			self.places[place] += 1
			if place != "python":
				self.native[(place, name)] += 1
			self.python.update(set(names))
			self.pythonSelf.update(names[:1])

	def share(self, *places):
		return 100.0 * sum(self.places[place] for place in places) / max(1, self.count)

	def text(self, rows):
		if not self.count:
			return "no samples"
		lines = ["%d samples: %s" % (self.count, ", ".join("%s %.0f%%" % (place, self.share(place)) for place in PLACES))]
		if not self.named:
			lines.append("No matching PDB for the DLL: its functions have no names, and the bindings' time counts as the DLL's.")
		lines.append("Python functions, with everything they call / in their own code and the C++ it calls directly:")
		lines += ["  %5.1f%% %5.1f%%  %s" % (100.0 * count / self.count, 100.0 * self.pythonSelf[name] / self.count, name) for name, count in self.python.most_common(rows)]
		lines.append("C++ functions, in their own code:")
		lines += ["  %5.1f%%  %-8s %s" % (100.0 * count / self.count, place, name[:150]) for (place, name), count in self.native.most_common(rows)]
		return "\n".join(lines)


def main():
	parser = argparse.ArgumentParser(description="Where a running Civ4 spends its time, by Python and C++ function.")
	parser.add_argument("--pid", type=int, required=True, help="the Civ4 process to look at")
	parser.add_argument("--seconds", type=float, default=10.0, help="how long to look, such as during an AI turn or while a screen opens (default 10)")
	parser.add_argument("--rows", type=int, default=20, help="how many functions to list (default 20)")
	parser.add_argument("--symbols", default=str(SYMBOLS), help="the folder of the loaded DLL's PDB (default the Debug-opt build's); without a matching PDB, the DLL's functions have no names")
	args = parser.parse_args()
	print(Sampler(args.pid, args.symbols).during(lambda: time.sleep(args.seconds)).text(args.rows))


if __name__ == "__main__":
	main()
