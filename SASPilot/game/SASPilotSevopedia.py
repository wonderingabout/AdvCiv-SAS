# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotSevopedia: any Sevopedia page as data, through 'pediapage', without opening the Sevopedia (the user's wish, 2026-12-04: everything without the UI).
# The page's own drawing code runs on a copy of it, against a recording screen that notes what would be drawn, so no page's figures or layout are written a second time here.
# 'pedia' gives one entry's effects and texts; this gives everything its page shows, such as a leader's AI personality or the units a tech unlocks. (Claude code Opus 5.5) -->

from CvPythonExtensions import *
# <!-- custom: copy makes the page's copy, so the Sevopedia a player may have open keeps its own state; CvScreensInterface holds that Sevopedia and CvScreenEnums its categories. (Claude code Opus 5.5) -->
import copy
import CvScreenEnums
import CvScreensInterface
# <!-- custom: SASVisualUtils holds the trait icons, which the Sevopedia loads as it opens. (Claude code Opus 5.5) -->
import SASVisualUtils

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}

# <!-- custom: Movies and music play as their pages are drawn, the index lists what 'types' does, and 'graph' gives the two trees with their links, which are drawn as lines here (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
_LEFT_OUT = ("PEDIA_MOVIES", "PEDIA_MUSIC", "PEDIA_INDEX", "PEDIA_UNIT_UPGRADES", "PEDIA_PROMOTION_TREE")


class _Call(object):
	def __init__(self, page, szMethod):
		self.page = page
		self.szMethod = szMethod

	def __call__(self, *args):
		return self.page.note(self.szMethod, args)


class _Page(object):
	# <!-- custom: Stands in for the CyGInterfaceScreen a page draws on: any method can be called and is noted. (Claude code Opus 5.5) -->
	def __init__(self, real):
		self.real = real
		self.calls = []
		self.rows = {}

	def __getattr__(self, szMethod):
		return _Call(self, szMethod)

	def __call__(self):
		# <!-- custom: The copy's getScreen. (Claude code Opus 5.5) -->
		return self

	def note(self, szMethod, args):
		if szMethod.startswith("get"):
			# <!-- custom: Such as getXResolution, which the layout reads. (Claude code Opus 5.5) -->
			return getattr(self.real, szMethod)(*args)
		self.calls.append((szMethod, args))
		if szMethod == "appendTableRow":
			iRow = self.rows.get(args[0], 0)
			self.rows[args[0]] = iRow + 1
			return iRow
		return 0


def _copied(target):
	# <!-- custom: With its lists and dicts, as a page fills some in place. (Claude code Opus 5.5) -->
	result = copy.copy(target)
	for (szName, value) in target.__dict__.items():
		if type(value) in (list, dict, set):
			result.__dict__[szName] = copy.copy(value)
	return result


def _ownPages(sevopedia, main, iCategory):
	# <!-- custom: Every page object of the Sevopedia draws on the Sevopedia it was made for, so each gets a copy that belongs to main's.
	# At first only the category's page did, and reading the index and the Era chart drew both over the game (the user's screenshot, 2026-12-04). (Claude code Opus 5.5) -->
	copies = {}
	for (szName, value) in sevopedia.__dict__.items():
		if getattr(value, "top", None) is sevopedia:
			if not copies.has_key(id(value)):
				copies[id(value)] = _copied(value)
				copies[id(value)].top = main
			setattr(main, szName, copies[id(value)])
	page = sevopedia.mapScreenFunctions.get(iCategory)
	if page is None or copies.has_key(id(page)):
		return copies.get(id(page))
	page = _copied(page)
	page.top = main
	return page


def _numbers(args):
	# <!-- custom: The first run of four plain numbers, a panel's or control's place; an enum's value is an int subclass, so types are compared exactly. (Claude code Opus 5.5) -->
	run = []
	for value in args:
		if type(value) in (int, float):
			run.append(value)
			if len(run) == 4:
				return run
		else:
			run = []
	return None


def _position(args):
	run = []
	for value in args:
		if type(value) in (int, float):
			run.append(value)
			if len(run) == 2:
				return run
		else:
			run = []
	return None


def _about(args):
	# <!-- custom: The type a widget jumps to, such as UNIT_ARCHER. (Claude code Opus 5.5) -->
	for i in range(len(args) - 1):
		if isinstance(args[i], WidgetTypes):
			# <!-- custom: A concept's link holds its page kind, then its number; without its name, a unit's city modifier had no label. (Claude code Opus 5.5) -->
			if args[i] == WidgetTypes.WIDGET_PEDIA_DESCRIPTION and args[i + 2] >= 0:
				if args[i + 1] == CivilopediaPageTypes.CIVILOPEDIA_PAGE_CONCEPT:
					return gc.getConceptInfo(args[i + 2]).getType()
				if args[i + 1] == CivilopediaPageTypes.CIVILOPEDIA_PAGE_CONCEPT_NEW:
					return gc.getNewConceptInfo(args[i + 2]).getType()
			szAbout = saspilot._catalog().linkedType(int(args[i]), args[i + 1])
			# <!-- custom: What a tech's page shows by icon alone, such as WIDGET_HELP_OPEN_BORDERS. (Claude code Opus 5.5) -->
			if szAbout is None and str(args[i]).find("WIDGET_HELP_") >= 0:
				szAbout = str(args[i]).split(".")[-1]
			return szAbout
	return None


def _isControl(args):
	# <!-- custom: The Sevopedia's own buttons, such as EXPAND and LOG. (Claude code Opus 5.5) -->
	for value in args:
		if isinstance(value, WidgetTypes):
			return value == WidgetTypes.WIDGET_PYTHON
	return False


def _emoji(szArt):
	# <!-- custom: A yes or no shown as a picture, such as the No_Entry of a tech that cannot be traded. (Claude code Opus 5.5) -->
	if szArt.find("/Emojis/") < 0 or szArt.find("Play_Button") >= 0:
		return u""
	return unicode(szArt.split("/Emojis/")[1].split("/")[0])


def _pictured(szArt):
	# <!-- custom: An icon without a link is named by its picture: a kind of religious building, such as SPECIALBUILDING_TEMPLE, else the picture's file. (Claude code Opus 5.5) -->
	for iSpecial in range(gc.getNumSpecialBuildingInfos()):
		if gc.getSpecialBuildingInfo(iSpecial).getButton() == szArt:
			return gc.getSpecialBuildingInfo(iSpecial).getType()
	return unicode(szArt)


def _clean(text):
	# <!-- custom: Without the invisible characters that sort a chart's icon columns. (Claude code Opus 5.5) -->
	text = saspilot._plainText(unicode(text))
	for iChar in range(0x200B, 0x2010):
		text = text.replace(unichr(iChar), u"")
	return text.strip()


class _Reader(object):
	# <!-- custom: Turns the noted calls into the page's panels, in the order drawn. (Claude code Opus 5.5) -->
	def __init__(self):
		self.panels = []
		self.byWidget = {}
		self.loose = None
		self.history = u""
		self.iLeftOut = 0
		self.tables = {}

	def panelAt(self, position):
		# <!-- custom: What is placed by coordinates belongs to the smallest panel drawn around them. (Claude code Opus 5.5) -->
		best = None
		for panel in self.panels:
			area = panel["area"]
			if area is not None and position is not None and area[0] <= position[0] < area[0] + area[2] and area[1] <= position[1] < area[1] + area[3]:
				if best is None or area[2] * area[3] <= best["area"][2] * best["area"][3]:
					best = panel
		if best is None and position is not None:
			# <!-- custom: At 1920 x 1080 the leaders' AI columns run past their panels' bottom, so what lies below a panel belongs to the nearest one above. (Claude code Opus 5.5) -->
			for panel in self.panels:
				area = panel["area"]
				if area is not None and area[0] <= position[0] < area[0] + area[2] and area[1] <= position[1] and (best is None or area[1] >= best["area"][1]):
					best = panel
		return best

	def panelFor(self, szParent, position):
		panel = self.byWidget.get(szParent)
		if panel is None:
			panel = self.panelAt(position)
		if panel is None:
			# <!-- custom: What no panel holds, in one of its own. (Claude code Opus 5.5) -->
			if self.loose is None:
				self.loose = {"title": u"", "area": None, "content": []}
				self.panels.append(self.loose)
			panel = self.loose
		return panel

	def addAt(self, panel, position, text, szAbout):
		# <!-- custom: Texts drawn beside each other at one height are one row, such as an AI value's name, scale and bar. (Claude code Opus 5.5) -->
		iBefore = len(panel["content"])
		rowY = panel.get("rowY")
		self.add(panel, text, szAbout)
		if len(panel["content"]) == iBefore:
			return
		item = panel["content"][-1]
		if iBefore > 0 and rowY == position[1]:
			del panel["content"][-1]
			if not isinstance(panel["content"][-1], list):
				panel["content"][-1] = [panel["content"][-1]]
			panel["content"][-1].append(item)
		panel["rowY"] = position[1]

	def add(self, panel, text, szAbout):
		text = _clean(text)
		if self.history and text.find(self.history) >= 0:
			self.iLeftOut = len(text)
			return
		panel["rowY"] = None
		if szAbout is not None and text:
			panel["content"].append({"type": szAbout, "text": text})
		elif szAbout is not None:
			panel["content"].append({"type": szAbout})
		elif text:
			panel["content"].append(text)

	def read(self, szMethod, args):
		if szMethod == "addPanel":
			panel = {"title": _clean(args[1]), "area": _numbers(args), "content": []}
			if _clean(args[2]):
				panel["content"].append(_clean(args[2]))
			self.panels.append(panel)
			self.byWidget[args[0]] = panel
		elif szMethod == "attachPanel":
			panel = self.panelFor(args[0], None)
			self.byWidget[args[1]] = panel
			self.add(panel, args[2], None)
		elif szMethod == "addTableControlGFC":
			table = {"columns": {}, "rows": {}}
			self.tables[args[0]] = table
			self.panelFor(None, _position(args[2:]))["content"].append(table)
		elif szMethod == "setTableColumnHeader":
			if self.tables.has_key(args[0]):
				self.tables[args[0]]["columns"][args[1]] = _clean(args[2])
		elif szMethod in ("setTableText", "setTableInt"):
			if self.tables.has_key(args[0]):
				cell = _clean(args[3])
				szAbout = _about(args)
				if szAbout is not None and not cell:
					cell = szAbout
				self.tables[args[0]]["rows"].setdefault(args[2], {})[args[1]] = cell
		elif szMethod in ("addMultiListControlGFC", "addListBoxGFC"):
			self.byWidget[args[0]] = self.panelFor(None, _numbers(args))
		elif szMethod == "attachListBoxGFC":
			self.byWidget[args[1]] = self.panelFor(args[0], None)
		elif szMethod == "appendMultiListButton":
			self.add(self.panelFor(args[0], None), u"", _about(args) or _pictured(args[1]))
		elif szMethod in ("appendListBoxString", "appendListBoxStringNoUpdate"):
			self.add(self.panelFor(args[0], None), args[1], _about(args))
		elif szMethod in ("attachLabel", "attachMultilineText"):
			self.add(self.panelFor(args[0], None), args[2], None)
		elif szMethod == "attachImageButton":
			self.add(self.panelFor(args[0], None), u"", _about(args) or _pictured(args[2]))
		elif szMethod in ("setText", "setLabel"):
			# <!-- custom: Name, background, text, justification, then the place. (Claude code Opus 5.5) -->
			if not _isControl(args):
				self.addAt(self.panelFor(None, args[4:6]), args[4:6], args[2], _about(args))
		elif szMethod in ("addMultilineText", "setButtonGFC"):
			if not _isControl(args):
				# <!-- custom: Placed by its box's middle: the value under a list's first icon is centered in a box that starts left of the panel.
				# By the box's left edge it went to the panel beside: the War Elephant's +10 attack on plains stood under "Against Classes", as if for Mounted (Melee), whose +50% was elsewhere too (the user's doubt, 2026-12-04). (Claude code Opus 5.5) -->
				area = _numbers(args)
				self.add(self.panelFor(None, (area[0] + area[2] / 2, area[1])), args[1], _about(args))
		elif szMethod in ("setImageButton", "addDDSGFC"):
			self.add(self.panelFor(None, _position(args)), _emoji(args[1]), _about(args))
		elif szMethod in ("setImageButtonAt", "addDDSGFCAt"):
			panel = self.panelFor(args[1], None)
			szAbout = _about(args)
			# <!-- custom: Not the red X drawn over an icon already noted, which listed a tech's obsolete buildings twice. (Claude code Opus 5.5) -->
			if szAbout is None or {"type": szAbout} not in panel["content"]:
				self.add(panel, _emoji(args[2]), szAbout)

	def result(self):
		rows = []
		for panel in self.panels:
			content = []
			for item in panel["content"]:
				if isinstance(item, dict) and item.has_key("rows"):
					columns = item["columns"].keys()
					for row in item["rows"].values():
						columns.extend([iColumn for iColumn in row.keys() if iColumn not in columns])
					columns.sort()
					iRows = item["rows"].keys()
					iRows.sort()
					item = {"columns": [item["columns"].get(iColumn, u"") for iColumn in columns], "rows": [[item["rows"][iRow].get(iColumn, u"") for iColumn in columns] for iRow in iRows]}
					if not item["rows"]:
						continue
				content.append(item)
			if content:
				rows.append({"title": panel["title"], "content": content})
		return rows


def _categories():
	lists = CvScreensInterface.pediaMainScreen.mapListGenerators
	return dict([(szName, getattr(CvScreenEnums.SevoScreenEnums, szName)) for szName in dir(CvScreenEnums.SevoScreenEnums) if szName.startswith("PEDIA_") and szName not in _LEFT_OUT and lists.has_key(getattr(CvScreenEnums.SevoScreenEnums, szName))])


_HELP["pediapage"] = (
	"Everything a Sevopedia page shows, panel by panel, without opening it: texts, the types it links to and its tables.",
	"type= takes an entry, such as LEADER_GANDHI or TECH_WRITING.",
	"category= takes a chart or list, such as PEDIA_HANDICAP_CHART, PEDIA_HINTS or PEDIA_SHORTCUTS, and item= one entry of that list by its number.",
	"Without either, lists the categories.",
	"The history text is left out unless long=1, and historyLeftOut gives its length.",
	"The unit upgrades and the promotion tree are 'graph kind=upgrades' and 'graph kind=promotions'.",
	"args: type, category, item, long.",
)


def cmd_pediapage(args):
	CvScreensInterface.createCivilopedia()
	if not CvScreensInterface.bUsingSevopedia:
		raise ValueError("pediapage needs BUG's Sevopedia; the old Civilopedia is in use")
	categories = _categories()
	if args.get("type") is None and args.get("category") is None:
		names = categories.keys()
		names.sort()
		return {"categories": names}
	iItem = None
	if args.get("type") is not None:
		kind = saspilot._catalog()._pediaKind(str(args["type"]))
		if kind[3] is None:
			raise ValueError("%s has no Sevopedia page of its own" % args["type"])
		iCategory = kind[3]
		iItem = saspilot._infoIndex(str(args["type"]))
	else:
		szCategory = str(args["category"]).upper()
		if not categories.has_key(szCategory):
			raise ValueError("no such category; 'pediapage' alone lists them")
		iCategory = categories[szCategory]
		if args.get("item") is not None:
			iItem = int(args["item"])
	sevopedia = CvScreensInterface.pediaMainScreen
	SASVisualUtils.Trait.init()
	screen = _Page(sevopedia.getScreen())
	main = _copied(sevopedia)
	main.getScreen = screen
	# <!-- custom: The concepts' page reads which of its tables it shows from here. (Claude code Opus 5.5) -->
	main.iCategory = iCategory
	main.iItem = iItem
	# <!-- custom: Costs depend on the player, whom pediaShow sets: read before the Sevopedia was opened once, they were the base ones (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	main.iActivePlayer = gc.getGame().getActivePlayer()
	result = {}
	page = _ownPages(sevopedia, main, iCategory)
	if page is not None:
		# <!-- custom: The expanded views too, the leader page's AI Personality Panel and the religion and civic pages' favorites, else a page read while one was open returned that view instead of the page, as Codex found. See KI#1126.3. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		for szName in ("bHistoryExpanded", "bContentExpanded", "bAIExpanded", "bFavoritesExpanded"):
			if hasattr(page, szName):
				setattr(page, szName, False)
	# <!-- custom: The real Sevopedia's screen is the recording one too meanwhile, so whatever still reaches it, such as a helper object of a page, draws nothing. (Claude code Opus 5.5) -->
	sevopedia.getScreen = screen
	try:
		if iItem is None:
			main.list = []
			sevopedia.mapListGenerators[iCategory].im_func(main)
			result["items"] = [{"item": row[1], "name": _clean(row[0])} for row in main.list if row[1] != -1]
		else:
			# <!-- custom: The list first, as in the Sevopedia, as the leaders' fills the cache their pages read; what it draws is not the page's. (Claude code Opus 5.5) -->
			main.list = []
			sevopedia.mapListGenerators[iCategory].im_func(main)
			# <!-- custom: The cache is shared, so whether it is filled is too. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			sevopedia.IS_SEVOPEDIALEADER_CACHE_PREBUILT = main.IS_SEVOPEDIALEADER_CACHE_PREBUILT
			if args.get("type") is None and iItem not in [row[1] for row in main.list if row[1] != -1]:
				raise ValueError("%s has no item %d; category= alone lists them" % (args["category"], iItem))
			del screen.calls[:]
			page.interfaceScreen(iItem)
	finally:
		del sevopedia.getScreen
	if result.get("items"):
		return result
	reader = _Reader()
	if args.get("type") is not None and not args.get("long") and kind[0] != "CONCEPT_":
		# <!-- custom: Pages of history beside the facts (the user's remark, 2026-12-04); a concept's text is its content. (Claude code Opus 5.5) -->
		reader.history = _clean(getattr(gc, kind[2])(iItem).getCivilopedia())[:60]
	for (szMethod, callArgs) in screen.calls:
		reader.read(szMethod, callArgs)
	result["panels"] = reader.result()
	if reader.iLeftOut > 0:
		result["historyLeftOut"] = reader.iLeftOut
	return result


_HELP["pediasearch"] = (
	"The Sevopedia search's matches, as its list or Index shows them for text=, read through the screen's own filter, so a search needs no screenshot.",
	"category= takes a list category, such as PEDIA_UNITS, whose matches come with the headers they stand under.",
	"Without it, the entries in the Index match, each with its kind.",
	"args: text, category.",
)


# <!-- custom: The search's results had been read only from a screenshot or an unnamed PediaMainWidget212 in the SASPilot feature tour; the user preferred a collector, consistent with the advisors' (2026-12-10).
# The filters are the screen's own, split out of its drawing as SAS_collectSearchListIdx and SAS_collectIndexMatches, so the two cannot drift. (Claude code Opus 5.5) -->
def cmd_pediasearch(args):
	if not args.get("text"):
		raise ValueError("text= is the search, as typed in the Sevopedia's search bar")
	CvScreensInterface.createCivilopedia()
	if not CvScreensInterface.bUsingSevopedia:
		raise ValueError("pediasearch needs BUG's Sevopedia; the old Civilopedia is in use")
	szCategory = str(args.get("category", "PEDIA_INDEX")).upper()
	categories = _categories()
	if szCategory != "PEDIA_INDEX" and not categories.has_key(szCategory):
		raise ValueError("no such list category; 'pediapage' alone lists them")
	iCategory = getattr(CvScreenEnums.SevoScreenEnums, szCategory)
	# <!-- custom: The mailbox already gives Unicode, so only bytes are decoded: str() on "Éléphant" failed in Python 2.4 (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	szFilter = args["text"]
	if not isinstance(szFilter, unicode):
		szFilter = unicode(szFilter, "utf-8")
	szFilter = szFilter.strip().lower()
	sevopedia = CvScreensInterface.pediaMainScreen
	screen = _Page(sevopedia.getScreen())
	main = _copied(sevopedia)
	main.getScreen = screen
	main.iCategory = iCategory
	main.iActivePlayer = gc.getGame().getActivePlayer()
	_ownPages(sevopedia, main, iCategory)
	sevopedia.getScreen = screen
	matches = []
	try:
		if szCategory == "PEDIA_INDEX":
			index = main.pediaIndex
			if not getattr(index, "index", None):
				index.buildIndex()
			# <!-- custom: The kind is the label buildIndex stored in the Index's row, which INDEX_KINDS checks and draws from, passed on here as text and never compared, which is why the table stays in SevoPediaIndex.py rather than a shared module (the user's question, settled with Codex, 2026-12-10). See KI#1086.2. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			matches = [{"name": _clean(szName), "kind": szKind, "item": item[1]} for (szName, szKind, item) in index.SAS_collectIndexMatches(szFilter)]
		else:
			main.list = []
			sevopedia.mapListGenerators[iCategory].im_func(main)
			# <!-- custom: Charts and Hints draw no item list, so a search there found nothing rather than failing (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if not main.list:
				raise ValueError("%s has no item list to search" % szCategory)
			shown = main.SAS_collectSearchListIdx(szFilter)
			for (iRow, row) in enumerate(main.list):
				if iRow not in shown:
					continue
				if row[1] != -1:
					matches.append({"name": _clean(row[0]), "item": row[1]})
				elif row[0] and row[0].strip():
					matches.append({"header": _clean(row[0])})
	finally:
		del sevopedia.getScreen
	return {"category": szCategory, "text": args["text"], "matches": matches, "count": len([m for m in matches if m.has_key("name")])}


def _facts(szType):
	# <!-- custom: A page's facts by panel, each value joined to the icon before it, such as "TERRAIN_PLAINS +20/+10", and a text by its lines. (Claude code Opus 5.5) -->
	facts = {}
	for panel in cmd_pediapage({"type": szType})["panels"]:
		rows = facts.setdefault(panel["title"], [])
		# <!-- custom: Requirements joined by "and" or "or" are one fact, or copper and (iron or horse) would equal iron and (copper or horse) (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if [item for item in panel["content"] if isinstance(item, unicode) and item.strip(u"() ") in (u"and", u"or")]:
			rows.append(u" ".join([unicode((isinstance(item, dict) and [item.get("type")] or [item])[0]) for item in panel["content"]]))
			continue
		bValue = False
		for item in panel["content"]:
			if isinstance(item, dict):
				rows.append(item.get("text") or item.get("type"))
				bValue = True
			elif isinstance(item, list):
				rows.append(u" ".join([unicode(part) for part in item]))
			elif bValue and item and item[0] in u"+-_":
				rows[-1] = u"%s %s" % (rows[-1], item)
				bValue = False
			else:
				rows.extend([szLine.strip() for szLine in unicode(item).split(u"\n") if szLine.strip()])
	return facts


# <!-- custom: Panels that tell who builds the one or the other, rather than what it does; their titles come from these text keys. (Claude code Opus 5.5) -->
_NOT_COMPARED = ("TXT_KEY_PEDIA_REPLACE_REPLACES_CUSTOM", "TXT_KEY_PEDIA_REPLACE_REPLACED_BY_CUSTOM", "TXT_KEY_PEDIA_CIVILIZATIONS")


_HELP["uniques"] = (
	"What a civilization has that others do not: its unique units and buildings, each with what it replaces and how its Sevopedia page differs, panel by panel ('adds' and 'lacks').",
	"args: civ (such as CIVILIZATION_ROME; ours by default).",
)


def cmd_uniques(args):
	# <!-- custom: Compares the two pages' facts, so every effect counts, also those a modmod adds, with no list of fields here (the user's wish: no XML trips and nothing hardcoded, 2026-12-04). (Claude code Opus 5.5) -->
	if args.get("civ") is not None:
		iCiv = saspilot._typedIndex(str(args["civ"]), "CIVILIZATION_", gc.getNumCivilizationInfos(), gc.getCivilizationInfo)
	else:
		iCiv = gc.getGame().getActiveCivilizationType()
		if iCiv < 0:
			raise ValueError("no game is open, so name a civilization with civ=")
	civ = gc.getCivilizationInfo(iCiv)
	skipped = [_clean(CyTranslator().getText(szKey, ())) for szKey in _NOT_COMPARED]
	rows = []
	for (iClasses, getAsset, getClass, getInfo, szDefault) in ((gc.getNumUnitClassInfos(), civ.getCivilizationUnits, gc.getUnitClassInfo, gc.getUnitInfo, "getDefaultUnitIndex"), (gc.getNumBuildingClassInfos(), civ.getCivilizationBuildings, gc.getBuildingClassInfo, gc.getBuildingInfo, "getDefaultBuildingIndex")):
		for iClass in range(iClasses):
			iOwn = getAsset(iClass)
			iDefault = getattr(getClass(iClass), szDefault)()
			if iOwn < 0 or iOwn == iDefault:
				continue
			row = {"type": getInfo(iOwn).getType(), "replaces": None, "differs": {}}
			own = _facts(row["type"])
			other = {}
			if iDefault >= 0:
				row["replaces"] = getInfo(iDefault).getType()
				other = _facts(row["replaces"])
			titles = [szTitle for szTitle in own.keys() + [szTitle for szTitle in other.keys() if not own.has_key(szTitle)] if szTitle not in skipped]
			for szTitle in titles:
				adds = [fact for fact in own.get(szTitle, []) if fact not in other.get(szTitle, [])]
				lacks = [fact for fact in other.get(szTitle, []) if fact not in own.get(szTitle, [])]
				if adds or lacks:
					row["differs"][szTitle] = {"adds": adds, "lacks": lacks}
			rows.append(row)
	return {"civilization": civ.getType(), "uniques": rows}
