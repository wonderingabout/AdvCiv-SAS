#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Open every advisor tab by its key in CvScreenEnums.ADVISOR_TABS and list what it shows (tables, list boxes and text widgets) beside the command that gives the same facts without the screen.
# Written for the 2026-11-22 audit of advisor coverage, which first ran as a scratchpad script; kept so a later UI or command change can be audited again (the user's request).
# It answers two questions at once: where reading the UI falls short (a table read back with 0 rows while the screen shows content), and which tabs have no command yet. See KI#1110. (Claude code Opus 5.5) -->

# <!-- custom: argparse and sys for the command line, json for --out; the tag stripping is SASPilotClient's plain since 2026-11-29, which took re's place. (Claude code Opus 5.5) -->
import argparse
import json
import sys

# <!-- custom: _saspilot_path puts SASPilot/ on the import path for SASPilotClient, as this helper moved to LLM_Helpers/saspilot on 2026-11-28. (Claude code Opus 5.5) -->
import _saspilot_path
# <!-- custom: SASPilotClient, as saspilot, for the requests, logged as any SASPilotClient.py command is. (Claude code Opus 5.5) -->
import SASPilotClient as saspilot
# <!-- custom: plain, the shared tag stripping, moved to SASPilotClient on 2026-11-29 from a copy here (the user's wish to share repeated patterns). (Claude code Opus 5.5) -->
from SASPilotClient import PilotError, pick_pid, plain


# <!-- custom: What a player can do with each kind of widget and the SASPilot way to do it by name, for --controls, keyed by the screen method that made it, as the recorder keeps it (2026-12-03, the user's wish for an in-game audit like SASPilotMenuAudit.py's).
# None marks a kind SASPilot has no way to act on, which --controls lists as a gap: a slider's stop, which a press cannot set, as the Replay screen's needed 'replayspeed' (2026-12-02).
# The At forms place a widget inside a panel and act as the plain ones; the first run (2026-12-03, a turn-403 game) listed them as unclassified on the Religions, Corporations, Glance and Espionage tabs.
# Display-only kinds, panels, pictures, graphs and plain labels, count apart; a method in none of these is listed as unclassified, so a screen's new kind of control shows up rather than passing unseen. (Claude code Opus 5.5) -->
CONTROL_KINDS = {
	"addDropDownBoxGFC": ("dropdown", "uiitems, then uipress choice="),
	"attachDropDownBoxGFC": ("dropdown", "uiitems, then uipress choice="),
	"addCheckBoxGFC": ("checkbox", "uipress (shift=, ctrl=, alt= hold a key)"),
	"addCheckBoxGFCAt": ("checkbox", "uipress (shift=, ctrl=, alt= hold a key)"),
	"addTableControlGFCWithHelp": ("table", "uiread cells=1, then uipress row= column= (selects the row, adding to the selection)"),
	"setImageButtonAt": ("button", "uipress"),
	"setTextAt": ("text", "uipress, when the screen's Python handles it, as a tab's text"),
	"attachCheckBoxGFC": ("checkbox", "uipress (shift=, ctrl=, alt= hold a key)"),
	"addTableControlGFC": ("table", "uiread cells=1, then uipress row= column= (selects the row, adding to the selection)"),
	"addListBoxGFC": ("list box", "uiitems, then uipress item="),
	"attachListBoxGFC": ("list box", "uiitems, then uipress item="),
	"addMultiListControlGFC": ("multi-list", "uiitems, then uipress item="),
	"attachMultiListControlGFC": ("multi-list", "uiitems, then uipress item="),
	"setButtonGFC": ("button", "uipress"),
	"attachButtonGFC": ("button", "uipress"),
	"setImageButton": ("button", "uipress"),
	"attachImageButton": ("button", "uipress"),
	"setText": ("text", "uipress, when the screen's Python handles it, as a tab's text"),
	"addEditBoxGFC": ("text box", "uitype"),
	"addSlider": ("slider", None),
	"attachHSlider": ("slider", None),
	"attachVSlider": ("slider", None)}
DISPLAY_METHODS = ("setLabelAt", "attachSeparator", "addLeaderheadGFC", "addDDSGFC", "addPanel", "attachPanel", "setLabel", "attachLabel", "addMultilineText", "attachMultilineText", "addDrawControl", "addPlotGraphicGFC", "addStackedBarGFC", "addLineGFC", "setTableColumnHeader", "attachControlToTableCell", "addScrollPanel", "attachTextGFC", "setHelpTextArea", "addSpaceShip", "setStyle")


class Audit:
	# <!-- custom: bCells added on 2026-11-28, default off as before: it keeps every table cell in the report for --compare. (Claude code Opus 5.5) -->
	def __init__(self, pid, bCells=False, bControls=False):
		self.pid = pid
		self.bCells = bCells
		self.bControls = bControls

	def call(self, command, **arguments):
		reply = saspilot.request(self.pid, command, arguments)
		if not reply.get("ok"):
			raise PilotError("%s %s: %s" % (command, arguments, str(reply.get("error")).splitlines()[0]))
		return reply.get("result")

	def tab(self, advisor, row):
		self.call("uiopen", name=advisor, tab=row["key"])
		tables = []
		lists = []
		texts = []
		for widget in self.call("uiwidgets").get("widgets", []):
			if widget.get("hidden"):
				continue
			method = widget.get("method", "")
			if "Table" in method:
				read = self.call("uiread", widget=widget["name"])
				rows = read.get("rows") or []
				tables.append({"widget": widget["name"], "rows": len(rows), "columns": read.get("columns"), "sample": [plain(cell) for cell in (rows[0] if rows else [])]})
				# <!-- custom: Every cell as read, with --cells, so a report taken before a change to a tab can be compared cell by cell with one taken after (--compare), as for the Score and Demographics tabs' collectors on 2026-11-28. (Claude code Opus 5.5) -->
				if self.bCells:
					tables[-1]["cells"] = rows
			elif "ListBox" in method:
				# <!-- custom: List boxes report their entries through uiitems.
				# The first restored audit treated them as tables and reported every trade list as empty. (GPT-6.2-Sol) -->
				items = self.call("uiitems", widget=widget["name"]).get("items") or []
				sample = plain(items[0].get("text") or items[0].get("about") or "") if items else ""
				lists.append({"widget": widget["name"], "items": len(items), "sample": sample})
			elif widget.get("text"):
				texts.append(plain(widget["text"]))
		result = {"tables": tables, "lists": lists, "texts": [text for text in texts if text]}
		if self.bControls:
			result["controls"] = self.controls()
		return result

	def controls(self):
		# <!-- custom: The open tab's widgets by kind, each kind with its count and the SASPilot way to act on it; a general setText counts as text, which a screen's Python may or may not handle, as the Victory screen draws both its vote controls and plain facts so (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		kinds = {}
		unclassified = {}
		for widget in self.call("uiwidgets").get("widgets", []):
			if widget.get("hidden"):
				continue
			method = widget.get("method", "")
			# <!-- custom: A typed widget acts on a press whatever made it: the first version skipped the display methods first, so the Foreign Advisor's Details tab's trait and religion links, made with attachTextGFC, never counted (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			bTyped = widget.get("widgetType") not in (None, "WIDGET_GENERAL", "WIDGET_CLOSE_SCREEN")
			if bTyped and (method in DISPLAY_METHODS or method == "setText"):
				(kind, way) = ("typed widget", "uipress, which runs its DLL action")
			elif method in DISPLAY_METHODS:
				continue
			elif method not in CONTROL_KINDS:
				unclassified[method] = unclassified.get(method, 0) + 1
				continue
			else:
				(kind, way) = CONTROL_KINDS[method]
			entry = kinds.setdefault(kind, {"kind": kind, "way": way, "count": 0})
			entry["count"] += 1
			# <!-- custom: Typed cells, which carry a DLL action or its hover; any row can still be pressed for the screen's Python, as a click selects it, so the count says what the cells carry, not what pressing them does (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if kind == "table":
				cells = self.call("uiread", widget=widget["name"], cells=1).get("cells") or []
				entry["typedCells"] = entry.get("typedCells", 0) + len([cell for cell in cells if cell.get("widgetType") not in (None, "WIDGET_GENERAL")])
		return {"kinds": sorted(kinds.values(), key=lambda entry: entry["kind"]), "gaps": sorted(entry["kind"] for entry in kinds.values() if entry["way"] is None), "unclassified": unclassified}

	def run(self, advisors):
		# <!-- custom: Cleanup closes the advisor the audit opened.
		# Require a clear map so that it cannot also close a screen the player left open. (GPT-6.2-Sol) -->
		state = self.call("uistate")
		if state["openScreens"] or state["cityScreen"] or state["bugOptions"] or state.get("diplomacy"):
			raise PilotError("start the tab audit from the map with no screen open")
		listing = self.call("uitabs", all=1)["advisors"]
		# <!-- custom: A name no advisor has is refused, as a mistyped --advisors had audited nothing and passed (Codex's review, 2026-12-03). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		unknown = [name for name in advisors if name not in [advisor["advisor"] for advisor in listing]]
		if unknown:
			raise PilotError("no advisor named %s; advisors: %s" % (", ".join(unknown), ", ".join(advisor["advisor"] for advisor in listing)))
		report = []
		for advisor in listing:
			if advisors and advisor["advisor"] not in advisors:
				continue
			for row in advisor["tabs"]:
				entry = {"advisor": advisor["advisor"], "tab": row["key"], "label": row["label"], "command": row["command"], "note": row.get("note")}
				if row.get("option"):
					entry["option"] = row["option"]
				# <!-- custom: List hidden tabs without opening them, including SAS tabs replaced by a BUG advisor. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				if not row.get("shown", True):
					entry["skipped"] = "hidden without %s" % row["option"] if row.get("option") else "hidden by BUG advisor option"
					report.append(entry)
					continue
				try:
					entry.update(self.tab(advisor["advisor"], row))
				except PilotError as error:
					entry["error"] = str(error)
				finally:
					self.call("closescreens")
				report.append(entry)
		return report


def summary(report):
	lines = []
	for entry in report:
		if entry.get("error"):
			state = "ERROR " + entry["error"]
		elif entry.get("skipped"):
			state = "skipped: " + entry["skipped"]
		else:
			empty = [table["widget"] for table in entry["tables"] if table["rows"] == 0]
			empty.extend(item["widget"] for item in entry["lists"] if item["items"] == 0)
			state = "tables %d, lists %d, texts %d%s" % (len(entry["tables"]), len(entry["lists"]), len(entry["texts"]), " (empty: %s)" % ", ".join(empty) if empty else "")
		command = entry["command"] or "NO COMMAND%s" % (entry.get("note") and " (%s)" % entry["note"] or "")
		lines.append("%-17s %-15s %-14s %s" % (entry["advisor"], entry["tab"], command, state))
		if entry.get("controls"):
			controls = entry["controls"]
			parts = ["%s %d%s" % (kind["kind"], kind["count"], kind.get("typedCells") is not None and " (%d typed cells)" % kind["typedCells"] or "") for kind in controls["kinds"]]
			lines.append("%-17s %-15s controls: %s" % ("", "", ", ".join(parts) or "none"))
			if controls["gaps"] or controls["unclassified"]:
				lines.append("%-17s %-15s GAPS: %s%s" % ("", "", ", ".join(controls["gaps"]), controls["unclassified"] and " unclassified %s" % controls["unclassified"] or ""))
	return "\n".join(lines)


def compare(before, after, advisors):
	# <!-- custom: Each table of the earlier report against the same tab's now, cell for cell: written after a collector was split out of the Score and Demographics tabs' drawing (2026-11-28), whose check, every cell the same before and after a Civ4 restart, began as a scratchpad script.
	# Both reports are walked, within the advisors asked for: the first version walked only the new one, so a table or tab gone since counted as no change (Codex reproduced it).
	# A table or tab on one side only, or a side without cells, counts as a change. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	def keyed(report):
		result = {}
		for entry in report:
			if advisors and entry["advisor"] not in advisors:
				continue
			if entry.get("skipped") or entry.get("error"):
				continue
			for (index, table) in enumerate(entry.get("tables", [])):
				result[(entry["advisor"], entry["tab"], index)] = table
		return result
	old = keyed(before)
	new = keyed(after)
	iChanged = 0
	for key in sorted(set(old.keys()) | set(new.keys())):
		label = "%-17s %-15s table %d:" % key
		if key not in new:
			iChanged += 1
			print("%s GONE (in the earlier report only)" % label)
			continue
		if key not in old:
			iChanged += 1
			print("%s NEW (not in the earlier report)" % label)
			continue
		if "cells" not in old[key] or "cells" not in new[key]:
			iChanged += 1
			print("%s no cells on one side; take both reports with --cells" % label)
			continue
		if old[key]["cells"] == new[key]["cells"]:
			print("%s %d rows, same" % (label, len(new[key]["cells"])))
			continue
		iChanged += 1
		print("%s CHANGED (%d rows before, %d now)" % (label, len(old[key]["cells"]), len(new[key]["cells"])))
		for (rowBefore, rowNow) in zip(old[key]["cells"], new[key]["cells"]):
			if rowBefore != rowNow:
				print("    before " + plain(rowBefore)[:200])
				print("    now    " + plain(rowNow)[:200])
	return iChanged


def main():
	parser = argparse.ArgumentParser(description="Open every advisor tab of CvScreenEnums.ADVISOR_TABS by key, list its tables, list boxes and texts beside the command that gives its facts, and show where the UI or the commands fall short. Start from the map with no screen open.")
	parser.add_argument("--pid", type=int, help="the Civ4 client; default the only one")
	parser.add_argument("--advisors", default="", help="comma-separated advisor short names; default all")
	parser.add_argument("--out", help="also write the full report as JSON to this file")
	parser.add_argument("--cells", action="store_true", help="keep every table cell in the report, for --compare")
	parser.add_argument("--compare", help="a report written earlier with --cells --out: list the tables whose cells differ now; implies --cells")
	parser.add_argument("--controls", action="store_true", help="also list each tab's controls by kind (dropdowns, checkboxes, tables and their typed cells, list boxes, buttons, text boxes, sliders) with the SASPilot way to act on each, and as GAPS the kinds with none and the methods not classified; presses nothing")
	args = parser.parse_args()
	pid = pick_pid(args.pid)
	advisors = [name for name in args.advisors.split(",") if name]
	try:
		report = Audit(pid, args.cells or bool(args.compare), args.controls).run(advisors)
	except PilotError as error:
		parser.exit(1, "%s\n" % error)
	print(summary(report))
	iChanged = 0
	if args.compare:
		iChanged = compare(json.load(open(args.compare, encoding="utf-8")), report, advisors)
	if args.out:
		with open(args.out, "w", encoding="utf-8") as handle:
			json.dump(report, handle, ensure_ascii=False, indent=1)
	# <!-- custom: With --controls, a gap or an unclassified method fails the run too, as the menu audit's gaps do. (Claude code Opus 5.5) -->
	bGaps = args.controls and any(entry.get("controls") and (entry["controls"]["gaps"] or entry["controls"]["unclassified"]) for entry in report)
	return 1 if iChanged or bGaps or any(entry.get("error") for entry in report) else 0


if __name__ == "__main__":
	sys.exit(main())
