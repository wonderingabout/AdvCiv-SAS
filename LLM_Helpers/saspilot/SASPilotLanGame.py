#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Starts a LAN game between two Civ4 clients on this computer through SASPilot, with no click by hand: starts two clients at the main menu (laid out gathered), walks the older one to the Staging Room as host and the other through the LAN lobby as guest, writes each client's own slot with Ready, launches, and prints both process IDs as JSON.
# Why: the same twenty commands were typed by hand three times on 2026-12-02, for the slot sync, the autosave clash (KI#996.2) and the network actions; the steps and their pitfalls are in the SASPilot Guide's "A LAN game".
# Each step runs SASPilotClient.py's command line, as an agent would, so the script tests the same path; a step that fails stops the script with its output. (Claude code Opus 5.5) -->

# <!-- custom: argparse for the options, json for the replies and the result, os for the operator's environment, subprocess to run SASPilotClient.py, sys for the interpreter, time for the lobby's pauses. (Claude code Opus 5.5) -->
import argparse
import json
import os
import subprocess
import sys
import time

# <!-- custom: _saspilot_path finds SASPilot/, whose SASPilotClient.py each step runs. (Claude code Opus 5.5) -->
import _saspilot_path
CLIENT = str(_saspilot_path.SASPILOT / "SASPilotClient.py")


def run(arguments, timeout=600):
	completed = subprocess.run([sys.executable, CLIENT] + arguments, capture_output=True, text=True, encoding="utf-8", timeout=timeout)
	if completed.returncode != 0:
		raise SystemExit("SASPilotClient.py %s failed:\n%s%s" % (" ".join(arguments), completed.stdout, completed.stderr))
	try:
		return json.loads(completed.stdout)
	except ValueError:
		return completed.stdout


def main():
	parser = argparse.ArgumentParser(description="Start a two-client LAN game through SASPilot. Example: SASPilotLanGame.py --host-civ CIVILIZATION_CHINA --host-leader LEADER_QIN_SHI_HUANG --guest-civ CIVILIZATION_ROME --guest-leader LEADER_AUGUSTUS")
	parser.add_argument("--host-civ", default="CIVILIZATION_CHINA")
	parser.add_argument("--host-leader", default="LEADER_QIN_SHI_HUANG")
	parser.add_argument("--guest-civ", default="CIVILIZATION_ROME")
	parser.add_argument("--guest-leader", default="LEADER_AUGUSTUS")
	parser.add_argument("--guest-name", default="Guest Agent", help="the guest's leader name")
	parser.add_argument("--layout", choices=("gathered", "split"), default="gathered")
	parser.add_argument("--setting", action="append", default=[], metavar="KEY=VALUE", help="a game setting 'setup' takes, written on the host before the guest joins, such as worldsize=WORLDSIZE_SMALL, speed=GAMESPEED_QUICK or option=GAMEOPTION_NO_BARBARIANS; repeat it for several, each sent as one setup request, so option= and victory= take on=1 after a comma: option=GAMEOPTION_NO_BARBARIANS,on=1")
	args = parser.parse_args()
	if not os.environ.get("SAS_PILOT_OPERATOR"):
		raise SystemExit("set SAS_PILOT_OPERATOR first, as SASPilotClient.py refuses commands without it")
	before = set(run(["list"]))
	run(["start", "--menu", "--multiple", "--watch-slots", "2", "--watch-slot", "1", "--layout", args.layout, "--brief"])
	run(["start", "--menu", "--multiple", "--watch-slots", "2", "--watch-slot", "2", "--layout", args.layout, "--brief"])
	new = [pid for pid in run(["list"]) if pid not in before]
	if len(new) != 2:
		raise SystemExit("expected two new clients, found %s" % new)
	# <!-- custom: The older client hosts, so the host also writes the network game's autosaves (see KI#996.2's oldest-client rule), which keeps the roles predictable. (Claude code Opus 5.5) -->
	import SASPilotConsole
	new.sort(key=SASPilotConsole.process_instance)
	(host, guest) = new
	run(["--pid", str(host), "menugo", "to=staging_room"])
	# <!-- custom: The host's game settings go before the guest joins, as the host's setup reaches each client when it joins, while a write after the join stays on the host (2026-12-02); 'setup' refuses them once another slot is taken. (Claude code Opus 5.5) -->
	for setting in args.setting:
		run(["--pid", str(host), "setup"] + setting.split(","))
	run(["--pid", str(guest), "menugo", "to=lan_lobby"])
	time.sleep(3)
	for control in ("lan_lobby.refresh_list", "lan_lobby.first_game", "lan_lobby.join_game"):
		run(["--pid", str(guest), "menugo", control])
		time.sleep(2)
	run(["--pid", str(host), "setup", "player=0", "civ=" + args.host_civ, "leader=" + args.host_leader, "ready=1"])
	run(["--pid", str(guest), "setup", "player=1", "civ=" + args.guest_civ, "leader=" + args.guest_leader, "leadername=" + args.guest_name, "ready=1"])
	time.sleep(2)
	# <!-- custom: With development logging on, the first Launch only shows the host a logging warning, which menugo cannot tell from a game starting, so it gets a short timeout; OK, then Launch again (the SASPilot Guide's "A LAN game"). (Claude code Opus 5.5) -->
	# <!-- custom: The three launch steps' output is kept and printed if the game did not start, as discarding it lost the reason of an unexpected failure (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	launch_output = []
	for (timeout, control) in (("30", "staging_room.launch"), (None, "staging_room.logging_warning_ok"), ("120", "staging_room.launch")):
		arguments = ["--pid", str(host)] + (["--timeout", timeout] if timeout else []) + ["menugo", control]
		completed = subprocess.run([sys.executable, CLIENT] + arguments, capture_output=True, text=True, encoding="utf-8")
		launch_output.append("%s (exit %d):\n%s%s" % (control, completed.returncode, completed.stdout, completed.stderr))
		time.sleep(1)
	state = {}
	for (role, pid) in (("host", host), ("guest", guest)):
		ping = run(["--pid", str(pid), "ping"])
		if not isinstance(ping, dict) or not ping.get("inGame"):
			raise SystemExit("the %s, client %d, is not in the game: %s\nlaunch steps:\n%s" % (role, pid, ping, "\n".join(launch_output)))
		state[role] = {"pid": pid, "activePlayer": ping.get("activePlayer")}
	# <!-- custom: Both in a game did not show that they joined each other: the guest takes the lobby's first game, which could be another one on the LAN (Codex's review).
	# So each client must see both slots as set: player 0 the host's civilization and leader, player 1 the guest's, with the guest's name. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	expected = {0: (args.host_civ, args.host_leader, None), 1: (args.guest_civ, args.guest_leader, args.guest_name)}
	for (role, pid) in (("host", host), ("guest", guest)):
		players = dict((entry["id"], entry) for entry in run(["--pid", str(pid), "players", "fog=0"]))
		for (player_id, (civ, leader, name)) in expected.items():
			entry = players.get(player_id) or {}
			if entry.get("civ") != civ or entry.get("leader") != leader or (name is not None and entry.get("name") != name):
				raise SystemExit("the %s, client %d, does not see the slots set here, so the two clients may be in different games: player %d is %s" % (role, pid, player_id, entry or "missing"))
	# <!-- custom: Both games must have the host's settings: before 2026-12-02 the host's speed, written after the guest joined, stayed on the host, and the two launched games ran at different speeds. (Claude code Opus 5.5) -->
	keys = ("mapScript", "worldSize", "grid", "climate", "seaLevel", "startEra", "gameSpeed", "options", "mapOptionsAll", "victoriesDisabled")
	(host_settings, guest_settings) = [run(["--pid", str(pid), "settings"]) for pid in (host, guest)]
	differ = [key for key in keys if host_settings.get(key) != guest_settings.get(key)]
	if differ:
		raise SystemExit("the two games' settings differ in %s: host %s, guest %s" % (", ".join(differ), dict((key, host_settings.get(key)) for key in differ), dict((key, guest_settings.get(key)) for key in differ)))
	# <!-- custom: Agreement alone would pass if Launch reset a setting on both clients, so the host's game is checked against what --setting asked as well (Codex's review); map options are left to the agreement check, as 'settings' names them by text. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	world_keys = {"worldsize": "worldSize", "climate": "climate", "sealevel": "seaLevel", "era": "startEra", "speed": "gameSpeed"}
	# <!-- custom: The last request for each setting wins, as setup applied them in order, so a repeated --setting no longer fails on its earlier value (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	final = {}
	for setting in args.setting:
		fields = dict(part.split("=", 1) for part in setting.split(","))
		for (key, value) in fields.items():
			if key in world_keys:
				final[(key, None)] = value
		for kind in ("option", "victory"):
			if kind in fields:
				final[(kind, fields[kind])] = fields.get("on", "1") == "1"
	missed = []
	for ((key, name), value) in sorted(final.items()):
		if key in world_keys and host_settings.get(world_keys[key]) != value:
			missed.append("%s=%s (game: %s)" % (key, value, host_settings.get(world_keys[key])))
		if key == "option" and (name in host_settings.get("options", [])) != value:
			missed.append("option %s %s" % (name, "on" if value else "off"))
		if key == "victory" and (name not in host_settings.get("victoriesDisabled", [])) != value:
			missed.append("victory %s %s" % (name, "on" if value else "off"))
	# <!-- custom: A computer slot the host wrote before the join, as player=2,status=computer, must be an AI in both games, as it reaches the guest only with the host's setup (2026-12-10). (Claude code Opus 5.5) -->
	computers = []
	for setting in args.setting:
		fields = dict(part.split("=", 1) for part in setting.split(","))
		if fields.get("status") == "computer" and "player" in fields:
			computers.append(int(fields["player"]))
	if computers:
		for pid in (host, guest):
			players = dict((player["id"], player) for player in run(["--pid", str(pid), "players"]))
			for iPlayer in computers:
				if iPlayer not in players or players[iPlayer]["human"]:
					missed.append("player %d as a computer player in Civ4 %d" % (iPlayer, pid))
	if missed:
		raise SystemExit("the launched games did not take these settings: %s" % "; ".join(missed))
	state["settings"] = dict((key, host_settings.get(key)) for key in keys)
	print(json.dumps(state, indent=1))
	return 0


if __name__ == "__main__":
	sys.exit(main())
