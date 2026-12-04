#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Reads every Sevopedia entry and category through SASPilot's 'pediapage' in a running game and names those that fail or come back empty.
# Written for 'pediapage' on 2026-12-04, where it found 28 concepts reading the wrong table; rerun it after a change to a Sevopedia page. (Claude code Opus 5.5) -->

# <!-- custom: argparse for the command line and collections to group the failures by error. (Claude code Opus 5.5) -->
import argparse
import collections

# <!-- custom: _saspilot_path puts SASPilot/ on the import path, for SASPilotClient's requests. (Claude code Opus 5.5) -->
import _saspilot_path
import SASPilotClient


def main():
	parser = argparse.ArgumentParser(description="Read every Sevopedia page through SASPilot's 'pediapage' and name those that fail or are empty.")
	parser.add_argument("--pid", type=int, help="the Civ4 client, when several run")
	args = parser.parse_args()
	pid = SASPilotClient.pick_pid(args.pid)
	pages = []
	for kind in SASPilotClient.call(pid, "types"):
		# <!-- custom: Handicaps have a chart, read with the categories, and no page of their own. (Claude code Opus 5.5) -->
		if kind != "HANDICAP_":
			pages += [{"type": name} for name in SASPilotClient.call(pid, "types", {"kind": kind})]
	pages += [{"category": name} for name in SASPilotClient.call(pid, "pediapage")["categories"]]
	failures = collections.defaultdict(list)
	for page in pages:
		name = next(iter(page.values()))
		try:
			reply = SASPilotClient.call(pid, "pediapage", page)
		except SASPilotClient.SASPilotError as error:
			failures[str(error).strip().splitlines()[0]].append(name)
			continue
		if not reply.get("panels") and not reply.get("items"):
			failures["empty"].append(name)
	print("%d pages, %d failed" % (len(pages), sum(map(len, failures.values()))))
	for error, names in failures.items():
		print("%d %s: %s" % (len(names), error, ", ".join(names[:10])))
	return 1 if failures else 0


if __name__ == "__main__":
	raise SystemExit(main())
