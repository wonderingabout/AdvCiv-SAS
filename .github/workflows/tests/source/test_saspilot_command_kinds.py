# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Every SASPilot command is classified as a read or an action in SASPilotClient.py, which the command log and SASPilotConsole show beside each request.
# READ_COMMANDS was kept by hand, and 26 commands added later, such as 'rivaltechs' and 'victory', were missing from it, so they were logged as actions (2026-11-28); this fails when a command defined in SASPilot/game is in neither READ_COMMANDS nor ACTION_COMMANDS, or in both. (Claude code Opus 5.5) -->
# <!-- custom: ast reads the client's two sets without importing it, as its imports need Windows; re finds the game files' cmd_ definitions. (Claude code Opus 5.5) -->
import ast
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[4]


# <!-- custom: The tables moved from SASPilotClient.py to SASPilot/game/SASPilotCore.py on 2026-12-02, as the in-game side needs them for network games. (Claude code Opus 5.5) -->
def client_set(name):
    tree = ast.parse((ROOT / "SASPilot/game/SASPilotCore.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and [target.id for target in node.targets if isinstance(target, ast.Name)] == [name]:
            return set(ast.literal_eval(node.value.args[0]))
    raise AssertionError("SASPilotCore.py has no %s" % name)


class CommandKindTests(unittest.TestCase):
    # <!-- custom: Was test_every_command_is_a_read_or_an_order until 2026-12-03, when SASPilot's "order" kind became "action". (Claude code Opus 5.5) -->
    def test_every_command_is_a_read_or_an_action(self):
        commands = set()
        for path in (ROOT / "SASPilot/game").glob("*.py"):
            commands.update(re.findall(r"^def cmd_(\w+)\(", path.read_text(encoding="utf-8"), re.M))
        reads = client_set("READ_COMMANDS")
        actions = client_set("ACTION_COMMANDS")
        self.assertGreater(len(commands), 100)
        self.assertEqual([], sorted(commands - reads - actions), "commands in neither READ_COMMANDS nor ACTION_COMMANDS of SASPilotCore.py")
        self.assertEqual([], sorted(reads & actions), "commands in both sets")
        self.assertEqual([], sorted((reads | actions) - commands), "classified commands that no file in SASPilot/game defines")


if __name__ == "__main__":
    unittest.main()
