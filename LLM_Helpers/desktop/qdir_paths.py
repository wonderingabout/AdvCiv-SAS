#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: List or repoint the folders of the tabs a Q-Dir file explorer state (.qdr) holds, such as after moving the mod from Steam's Civ4 to GOG's on 2026-12-02, when 17 tabs still pointed into Steam's Mods folder.
# A .qdr is UTF-16 text whose tabs read FolderN_M=%14%00..., each folder a hex-encoded shell item ID list (PIDL) rather than a path, so a text replace cannot repoint them: Windows decodes each one to a path and encodes the new path back.
# Windows can encode only a folder that exists, so move the folders before repointing; close Q-Dir first, as it rewrites its state when it exits. (Claude code Opus 5.5) -->
# <!-- custom: argparse reads the commands; os swaps the rewritten file in; re finds the tabs; sys sets the exit code and the console encoding. (Claude code Opus 5.5) -->
import argparse
import os
import re
import sys
# <!-- custom: ctypes and wintypes call shell32 to decode and encode the folders; pathlib holds the .qdr paths. (Claude code Opus 5.5) -->
import ctypes
from ctypes import wintypes
from pathlib import Path

shell32 = ctypes.WinDLL("shell32")
ole32 = ctypes.WinDLL("ole32")
shell32.SHGetPathFromIDListW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
shell32.SHParseDisplayName.argtypes = [ctypes.c_wchar_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p), wintypes.ULONG, ctypes.POINTER(wintypes.ULONG)]
shell32.ILGetSize.argtypes = [ctypes.c_void_p]
shell32.ILGetSize.restype = wintypes.UINT
ole32.CoInitialize(None)

TAB = re.compile(r"^(Folder\d+_\d+)=((?:%[0-9A-F]{2})+)", re.M)


def decode(hex_text):
	raw = bytes(int(pair, 16) for pair in re.findall(r"%([0-9A-F]{2})", hex_text))
	buffer = ctypes.create_string_buffer(raw + b"\0\0", len(raw) + 2)
	out = ctypes.create_unicode_buffer(1024)
	return out.value if shell32.SHGetPathFromIDListW(ctypes.addressof(buffer), out) else None


def encode(path):
	pidl = ctypes.c_void_p()
	attributes = wintypes.ULONG(0)
	if shell32.SHParseDisplayName(path, None, ctypes.byref(pidl), 0, ctypes.byref(attributes)) != 0:
		return None
	data = ctypes.string_at(pidl, shell32.ILGetSize(pidl))
	ole32.CoTaskMemFree(pidl)
	# <!-- custom: The list ends with a two-byte zero terminator, which the .qdr leaves out. (Claude code Opus 5.5) -->
	if data.endswith(b"\0\0"):
		data = data[:-2]
	return "".join("%%%02X" % byte for byte in data)


def command_list(args):
	text = args.qdr.read_text(encoding="utf-16")
	for match in TAB.finditer(text):
		print("%s\t%s" % (match.group(1), decode(match.group(2))))
	return 0


def command_rewrite(args):
	old = args.old.rstrip("\\")
	new = args.new.rstrip("\\")
	# <!-- custom: Read without newline translation: read_text turned the CRLF endings of four saves rewritten on 2026-12-02 into LF, which Codex's review caught; their backups were rewritten again. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	with open(args.qdr, encoding="utf-16", newline="") as handle:
		text = handle.read()
	changed = []
	failures = []

	def swap(match):
		path = decode(match.group(2))
		if not path or not (path.lower() == old.lower() or path.lower().startswith(old.lower() + "\\")):
			return match.group(0)
		target = new + path[len(old):]
		encoded = encode(target)
		if encoded is None:
			failures.append(target)
			return match.group(0)
		changed.append((match.group(1), path, target))
		return match.group(1) + "=" + encoded

	result = TAB.sub(swap, text)
	for row in changed:
		print("%s: %s -> %s" % row)
	# <!-- custom: A folder that does not exist yet stops the whole rewrite, so the file is never left half repointed. (Claude code Opus 5.5) -->
	if failures:
		print("not written: these folders do not exist, move them first:\n  " + "\n  ".join(failures))
		return 1
	print("%d tab(s) repointed" % len(changed))
	if changed and not args.dry_run:
		# <!-- custom: Written beside the target, then swapped in with os.replace, so a failed write cannot leave Q-Dir's state file half written (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		target = args.out or args.qdr
		temporary = target.with_name(target.name + ".tmp")
		with open(temporary, "w", encoding="utf-16", newline="") as handle:
			handle.write(result)
		os.replace(temporary, target)
	return 0


def main():
	parser = argparse.ArgumentParser(description="List or repoint the folders of a Q-Dir state file's tabs.")
	sub = parser.add_subparsers(dest="command", required=True)
	listing = sub.add_parser("list", help="print each tab and its folder")
	listing.add_argument("qdr", type=Path)
	rewrite = sub.add_parser("rewrite", help="repoint the tabs under OLD to the same place under NEW")
	rewrite.add_argument("qdr", type=Path)
	rewrite.add_argument("old")
	rewrite.add_argument("new")
	rewrite.add_argument("--out", type=Path, help="write here instead of over the file")
	rewrite.add_argument("--dry-run", action="store_true")
	args = parser.parse_args()
	sys.stdout.reconfigure(encoding="utf-8", errors="replace")
	return command_list(args) if args.command == "list" else command_rewrite(args)


if __name__ == "__main__":
	sys.exit(main())
