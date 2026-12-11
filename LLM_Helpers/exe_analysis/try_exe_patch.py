#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Writes 32-bit numbers into a running Civ4's code or data, to try an EXE patch before writing its C++: no DLL build, no restart, and the file on disk stays as it is.
# Written on 2026-12-03 for the diplomacy screen's sizes (README_EXE_Patches.md), whose layout was settled this way in three tries; the numbers last until Civ4 closes.
# Each change names the value expected there, and nothing is written unless all of them match, so a wrong address or another EXE build is refused. (Claude code Opus 5.5) -->

# <!-- custom: argparse reads the options, ctypes calls Windows' process memory functions, struct packs the numbers. (Claude code Opus 5.5) -->
import argparse
import ctypes
from ctypes import wintypes
import struct
import sys

PROCESS_VM = 0x0008 | 0x0010 | 0x0020
PAGE_EXECUTE_READWRITE = 0x40

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.OpenProcess.restype = wintypes.HANDLE
for (function, types) in ((kernel32.ReadProcessMemory, [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p]), (kernel32.WriteProcessMemory, [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p]), (kernel32.VirtualProtectEx, [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)])):
    function.argtypes = types


def change(text):
    (address, values) = text.split("=")
    (old, new) = values.split(":")
    result = (int(address, 0), int(old, 0), int(new, 0))
    # <!-- custom: Packed once here, so a number too large for 32 bits is refused before anything is written, not halfway (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
    try:
        struct.pack("<ii", *result[1:])
    except struct.error as error:
        raise ValueError(error)
    return result


def read(handle, address):
    buffer = ctypes.create_string_buffer(4)
    if not kernel32.ReadProcessMemory(handle, address, buffer, 4, None):
        raise ctypes.WinError(ctypes.get_last_error())
    return struct.unpack("<i", buffer.raw)[0]


def write(handle, address, value):
    protection = wintypes.DWORD()
    if not kernel32.VirtualProtectEx(handle, address, 4, PAGE_EXECUTE_READWRITE, ctypes.byref(protection)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        written = kernel32.WriteProcessMemory(handle, address, struct.pack("<i", value), 4, None)
    finally:
        kernel32.VirtualProtectEx(handle, address, 4, protection.value, ctypes.byref(protection))
    if not written:
        raise ctypes.WinError(ctypes.get_last_error())


def main():
    parser = argparse.ArgumentParser(description="Try an EXE patch in a running Civ4 by writing numbers into its memory. Example, the diplomacy portrait's frame on GOG, 481 px wide: python LLM_Helpers/exe_analysis/try_exe_patch.py --pid 1234 0x5521E6=481:600")
    parser.add_argument("--pid", type=int, required=True, help="the Civ4 process")
    parser.add_argument("changes", nargs="+", type=change, metavar="ADDRESS=OLD:NEW", help="the address of a 32-bit number, the value it must hold and the one to write; OLD:OLD only checks it")
    args = parser.parse_args()
    handle = kernel32.OpenProcess(PROCESS_VM, False, args.pid)
    if not handle:
        parser.exit(1, "cannot open process %d\n" % args.pid)
    wrong = [(address, old, read(handle, address)) for (address, old, new) in args.changes if read(handle, address) != old]
    if wrong:
        parser.exit(1, "nothing written:\n" + "".join("0x%08X holds %d, not %d\n" % (address, found, old) for (address, old, found) in wrong))
    for (address, old, new) in args.changes:
        if new != old:
            write(handle, address, new)
        print("0x%08X %d -> %d" % (address, old, new))
    return 0


if __name__ == "__main__":
    sys.exit(main())
