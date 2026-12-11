#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: BtS gave the AI an upgrade price field, iAIUnitUpgradePercent, but no field for the price of human and AI players, so the human's price had no setting and SAS had to add a define to lower it.
# Fail when a handicap field read for the AI alone has no counterpart read for human and AI players alike and is not listed below with the reason it needs none, so a new AI-only field is a decision rather than an oversight. See KI#962.2. (Claude code Opus 5.5) -->

# <!-- custom: argparse exposes the repository option, pathlib/sys locate the shared XML helpers, and ElementTree reads the schema. (Claude code Opus 5.5) -->
from pathlib import Path
import argparse
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))

# <!-- custom: Reuse the shared repository-root and namespace-agnostic tag readers from lib/xml_defines.py. (Claude code Opus 5.5) -->
from xml_defines import get_default_repo_root, local_name


SCHEMA_REL_PATH = Path("Assets/XML/GameInfo/CIV4GameInfoSchema.xml")
AI_PREFIX = "iAI"
# <!-- custom: AI fields whose counterpart for human and AI players has another name. (Claude code Opus 5.5) -->
COUNTERPARTS = {
	"iAIGrowthPercent": "iBaseGrowthThresholdPercent",
	"iAIWorkRateModifier": "iBuildTimePercent",
}
# <!-- custom: AI fields that need no counterpart, each with the reason; Codex's review corrected the world-item, increment and attitude ones from the code that reads them. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
AI_ONLY = {
	"iAIDeclareWarProb": "an AI decision: how readily it declares war; a human decides for itself",
	"iAIStartingUnitMultiplier": "extra starting units for the AI; the iStarting*Units fields set those of human and AI players",
	"iAIWorldTrainPercent": "the AI's rate for world units, used in place of iAITrainPercent for them",
	"iAIWorldConstructPercent": "the AI's rate for world wonders, used in place of iAIConstructPercent for them",
	"iAIWorldCreatePercent": "the AI's rate for world projects, used in place of iAICreatePercent for them",
	"iAIUnitSupplyPercent": "SAS sets it to 100 on every handicap, the rate human and AI players pay alike, so no setting is missing",
	"iAIWarWearinessPercent": "a difficulty lever: the AI tires of war faster on easy handicaps and slower on hard ones, while the human keeps the base rate",
	"iAIHandicapIncrementTurns": "how fast the AI's cost rates fall as the game goes on, an AI difficulty rule",
	"iAIAdvancedStartPercent": "the AI's share of Advanced Start points, beside iAdvancedStartPointsMod for human and AI players",
	"iAIAttitudeChangePercent": "an extra first-impression input to an AI's attitude, from the other player's handicap, beside iAttitudeChange for human and AI players",
}


def read_handicap_fields(repo_root: Path) -> list[str]:
	path = repo_root / SCHEMA_REL_PATH
	if not path.exists():
		raise RuntimeError(f"missing file: {path}")
	for node in ET.parse(path).getroot().iter():
		if local_name(node.tag) == "ElementType" and node.get("name") == "HandicapInfo":
			return [child.get("type") for child in node if local_name(child.tag) == "element"]
	raise RuntimeError(f"{SCHEMA_REL_PATH}: no HandicapInfo element type")


def check_pairs(fields: list[str]) -> list[str]:
	present = set(fields)
	failures = []
	for field in fields:
		if not field.startswith(AI_PREFIX):
			continue
		counterpart = COUNTERPARTS.get(field, "i" + field[len(AI_PREFIX):])
		if field in AI_ONLY:
			if counterpart in present:
				failures.append(f"{field} is listed as AI-only, but {counterpart} exists for human and AI players; remove it from AI_ONLY")
			continue
		if counterpart not in present:
			failures.append(f"{field} has no counterpart {counterpart} for human and AI players; add one to the handicaps, as iUnitUpgradePercent was for iAIUnitUpgradePercent, or list it in AI_ONLY with the reason it needs none")
	for field in sorted(set(AI_ONLY) | set(COUNTERPARTS)):
		if field not in present:
			failures.append(f"{field} is listed here but is no longer a handicap field; remove it")
	return failures


def main() -> int:
	parser = argparse.ArgumentParser(description="Fail when a handicap field read for the AI alone has no counterpart for human and AI players and no listed reason.")
	parser.add_argument("--repo-root", type=Path, default=get_default_repo_root(), help="repository root; defaults to the root containing .github/")
	args = parser.parse_args()

	fields = read_handicap_fields(args.repo_root)
	failures = check_pairs(fields)
	if failures:
		print(f"FAIL handicap field pairs: {len(failures)} issue(s)")
		for failure in failures:
			print(f"  - {failure}")
		return 1
	print(f"PASS handicap field pairs: {sum(1 for field in fields if field.startswith(AI_PREFIX))} AI fields each have a counterpart or a listed reason.")
	return 0


if __name__ == "__main__":
	sys.exit(main())
