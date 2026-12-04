#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Reads every Sevopedia entry and category through SASPilot's 'pediapage' in a running game and names those that fail or come back empty.
# Written for 'pediapage' on 2026-12-04, where it found 28 concepts reading the wrong table; rerun it after a change to a Sevopedia page. (Claude code Opus 5.5) -->

# <!-- custom: argparse for the command line, collections to group the failures by error, pathlib and ElementTree for the XML entries, and re to find the values. (Claude code Opus 5.5) -->
import argparse
import collections
from pathlib import Path
import re
import xml.etree.ElementTree as ElementTree

# <!-- custom: _saspilot_path puts SASPilot/ on the import path, for SASPilotClient's requests. (Claude code Opus 5.5) -->
import _saspilot_path
import SASPilotClient


# <!-- custom: A value under an icon, such as +10/_ or +50%, must follow what it is about: the first value of a list once went to the panel beside, so the War Elephant's plains bonus read as one against Mounted (Melee). (Claude code Opus 5.5) -->
VALUE = re.compile(r"[+-]?\d+%?|([+-]\d+|_)/([+-]\d+|_)")


def stray_values(reply):
	found = []
	for panel in reply.get("panels", []):
		before = None
		for item in panel["content"]:
			if isinstance(item, str) and VALUE.fullmatch(item) and not isinstance(before, dict):
				found.append("%s in '%s'" % (item, panel["title"]))
			before = item
	return found


def texts(value):
	if isinstance(value, str):
		yield value
	else:
		for part in value.values() if isinstance(value, dict) else value if isinstance(value, list) else ():
			yield from texts(part)


# <!-- custom: Links that are usually returned, such as a building's obsolete tech, and the few that are not: Liberalism's page lacked the Aztec, Egyptian and Sumerian buildings it makes obsolete. (Claude code Opus 5.5) -->
def print_one_way_links(pages):
	links = collections.defaultdict(set)
	linked = collections.defaultdict(set)
	for name, panels in pages.items():
		for panel in panels:
			for item in panel["content"]:
				if isinstance(item, dict) and item.get("type") in pages and item["type"] != name:
					links[(name.split("_")[0], panel["title"], item["type"].split("_")[0])].add((name, item["type"]))
					linked[name].add(item["type"])
	print("\nlinks not returned, where most of their kind are:")
	for (kind, title, target), pairs in sorted(links.items()):
		missing = sorted(pair for pair in pairs if pair[0] not in linked[pair[1]])
		if 0 < len(missing) < len(pairs) / 2:
			print("%d of %d, %s '%s' to %s: %s" % (len(missing), len(pairs), kind, title, target, ", ".join("%s > %s" % pair for pair in missing[:4])))


# <!-- custom: A lead, not a verdict: a value can be worded, such as "No Colonial Expenses" for -100, or be of no use to a player.
# It found that no page told what launching a spaceship without a part costs. (Claude code Opus 5.5) -->
def print_fields_not_shown(pages):
	shown = {name: " | ".join(texts(panels)) for name, panels in pages.items()}
	fields = collections.defaultdict(lambda: [0, 0, ""])
	for path in sorted((Path(__file__).resolve().parents[2] / "Assets" / "XML").rglob("*.xml")):
		if not {"Text", "Art"} & set(path.parts):
			source = re.sub(r'\sxmlns(:\w+)?="[^"]*"|<\?xml.*?\?>', "", path.read_text(encoding="latin-1"))
			try:
				root = ElementTree.fromstring(source)
			except ElementTree.ParseError:
				# <!-- custom: A schema, whose prefixes the line above left without their names. (Claude code Opus 5.5) -->
				continue
			for info in root.iter():
				name = info.findtext("Type")
				if name not in pages:
					continue
				for field in info:
					if re.search("Type$|Tag$|Soundscape|Sounds$", field.tag):
						continue
					values = [(leaf.text or "").strip() for leaf in field.iter() if not len(leaf)]
					values = [value for value in values if re.fullmatch(r"-?\d+|[A-Z]+_\w+", value) and value not in ("0", "-1", "1")]
					if values and not values[0].startswith("TXT_KEY"):
						row = fields[(name.split("_")[0], field.tag)]
						row[0] += 1
						if any(re.search(r"(?<!\w)%s(?!\w)" % value.lstrip("-"), shown[name]) or value.split("_", 1)[-1].replace("_", " ").lower() in shown[name].lower() for value in values):
							row[1] += 1
						else:
							row[2] = "%s %s" % (name, values[:2])
	print("\nXML fields whose value most pages do not show:")
	for (kind, field), (count, found, example) in sorted(fields.items()):
		if found < count / 2:
			print("%s %s: %d of %d shown; not %s" % (kind, field, found, count, example))


def main():
	parser = argparse.ArgumentParser(description="Read every Sevopedia page through SASPilot's 'pediapage' and name those that fail or are empty.")
	parser.add_argument("--pid", type=int, help="the Civ4 client, when several run")
	parser.add_argument("--leads", action="store_true", help="also list links that are not returned and XML fields no page shows, to look into by hand")
	args = parser.parse_args()
	pid = SASPilotClient.pick_pid(args.pid)
	pages = []
	for kind in SASPilotClient.call(pid, "types"):
		# <!-- custom: Handicaps have a chart, read with the categories, and no page of their own. (Claude code Opus 5.5) -->
		if kind != "HANDICAP_":
			pages += [{"type": name} for name in SASPilotClient.call(pid, "types", {"kind": kind})]
	pages += [{"category": name} for name in SASPilotClient.call(pid, "pediapage")["categories"]]
	failures = collections.defaultdict(list)
	entries = {}
	for page in pages:
		name = next(iter(page.values()))
		try:
			reply = SASPilotClient.call(pid, "pediapage", page)
		except SASPilotClient.SASPilotError as error:
			failures[str(error).strip().splitlines()[0]].append(name)
			continue
		if not reply.get("panels") and not reply.get("items"):
			failures["empty"].append(name)
		if "type" in page:
			entries[name] = reply.get("panels", [])
		for value in stray_values(reply):
			failures["value without what it is about"].append("%s (%s)" % (name, value))
	print("%d pages, %d failed" % (len(pages), sum(map(len, failures.values()))))
	for error, names in failures.items():
		print("%d %s: %s" % (len(names), error, ", ".join(names[:10])))
	if args.leads:
		print_one_way_links(entries)
		print_fields_not_shown(entries)
	return 1 if failures else 0


if __name__ == "__main__":
	raise SystemExit(main())
