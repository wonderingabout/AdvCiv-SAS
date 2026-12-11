## AttitudeUtil
##
## Utility functions for dealing with AI Attitudes.
##
## Notes
##   - Must be initialized externally by calling init()
##
## Copyright (c) 2008 The BUG Mod.
##
## Author: Ruff_hi, EmperorFool

#
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: AdvCiv-SAS does not actively maintain this third-party file; changes here are minor (e.g. collapsing multiline statements to single-line for grep/readability, and similar low-risk consistency tweaks). See KI#21.7. (Claude code Opus 4.7) -->

from CvPythonExtensions import *
# <!-- custom: Consolidate this dependency at the shared SASVisualUtils/SASTextScale boundary instead of retaining the retired overlapping visual-resource helper imports. (ChatGPT-5.6-Sol) -->
import SASVisualUtils as SASVisuals
# <!-- custom: SASTextScale.stripMarkup strips the hover's colour tags before getAttitudeCount reads each modifier (2026-11-29). (Claude code Opus 5.5) -->
import SASTextScale
import BugUtil
import PlayerUtil
import re

NUM_ATTITUDES = 5

DEFAULT_COLORS = ("COLOR_RED", "COLOR_CYAN", "COLOR_CLEAR", "COLOR_GREEN", "COLOR_YELLOW")


# These are also defaults; XML will override
# "Show Hidden Attitudes in BULL" section starts at TXT_KEY_MISC_ATTITUDE_FIRST_IMPRESSION; TXT_KEY_MISC_ATTITUDE_LOW_RANK omitted (advc.sha: not used)
ATTITUDE_MODIFIERS = ("TXT_KEY_MISC_ATTITUDE_LAND_TARGET", "TXT_KEY_MISC_ATTITUDE_WAR", "TXT_KEY_MISC_ATTITUDE_PEACE", "TXT_KEY_MISC_ATTITUDE_SAME_RELIGION", "TXT_KEY_MISC_ATTITUDE_DIFFERENT_RELIGION", "TXT_KEY_MISC_ATTITUDE_BONUS_TRADE", "TXT_KEY_MISC_ATTITUDE_OPEN_BORDERS", "TXT_KEY_MISC_ATTITUDE_DEFENSIVE_PACT", "TXT_KEY_MISC_ATTITUDE_RIVAL_DEFENSIVE_PACT", "TXT_KEY_MISC_ATTITUDE_RIVAL_VASSAL", "TXT_KEY_MISC_ATTITUDE_SHARE_WAR", "TXT_KEY_MISC_ATTITUDE_FAVORITE_CIVIC", "TXT_KEY_MISC_ATTITUDE_TRADE", "TXT_KEY_MISC_ATTITUDE_RIVAL_TRADE", "TXT_KEY_MISC_ATTITUDE_FREEDOM", "TXT_KEY_MISC_ATTITUDE_EXTRA_GOOD", "TXT_KEY_MISC_ATTITUDE_FIRST_IMPRESSION", "TXT_KEY_MISC_ATTITUDE_TEAM_SIZE", "TXT_KEY_MISC_ATTITUDE_BETTER_RANK", "TXT_KEY_MISC_ATTITUDE_WORSE_RANK", "TXT_KEY_MISC_ATTITUDE_LOST_WAR")
MODIFIER_STRING_TO_KEY = None

gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()
localText = CyTranslator()

## Initialization

def init (colors=DEFAULT_COLORS, modifiers=None):
	# <!-- custom: Preserve the inherited init contract: this module still raises ConfigError when initialization cannot establish valid shared attitude resources. (ChatGPT-5.6-Sol) -->
	# <!-- custom: Store the five attitude glyph/color resources in SASVisualUtils rather than rebuilding parallel module globals here.
	# XML still owns the configurable color tuple. (ChatGPT-5.6-Sol) -->
	SASVisuals.Attitude.configure(colors)

	# init modifiers, overriding default list as necessary
	if modifiers is not None and (isinstance(modifiers, list) or isinstance(modifiers, tuple)):
		global ATTITUDE_MODIFIERS
		ATTITUDE_MODIFIERS = tuple(modifiers)
	initModifiers()

## Attitude

def hasAttitude (nPlayer, nTarget):
	# Returns True if nTarget can see nPlayer's attitude toward them.
	return (nPlayer != -1 and nTarget != -1 and nPlayer != nTarget and gc.getTeam(gc.getPlayer(nPlayer).getTeam()).isHasMet(gc.getPlayer(nTarget).getTeam()))

def getAttitudeString (nPlayer, nTarget):
	# Returns the full hover text with attitude modifiers nPlayer has toward nTarget.
	if hasAttitude(nPlayer, nTarget):
		return CyGameTextMgr().getAttitudeString(nPlayer, nTarget)
	return None

def getAttitudeCategory (nPlayer, nTarget):
	# Returns the attitude level nPlayer has toward nTarget [0,4].
	if hasAttitude(nPlayer, nTarget):
		return gc.getPlayer(nPlayer).AI_getAttitude(nTarget)
	return None

def getAttitudeColor (nPlayer, nTarget):
	# Returns the color of the attitude nPlayer has toward nTarget.
	iCategory = getAttitudeCategory(nPlayer, nTarget)
	if iCategory is not None:
		return SASVisuals.Attitude.getColor(iCategory)
	return -1

def getAttitudeIcon (nPlayer, nTarget):
	# Returns the font icon of the attitude nPlayer has toward nTarget.
	iCategory = getAttitudeCategory(nPlayer, nTarget)
	if iCategory is not None:
		return SASVisuals.Attitude.getIcon(iCategory)
	return ""

def getAttitudeCount (nPlayer, nTarget):
	# Returns the total attitude modifiers nPlayer has toward nTarget.
	sAttStr = getAttitudeString(nPlayer, nTarget)
	# <!-- custom: use "is" not "==" when checking None (ruff). Credit: ChatGPT. See KI#21.7. (GPT-5.2-Codex (summarized)) -->
	if sAttStr is None:
		#return
		return 0 # advc.001 (from Inthegrave's mod, fixed by Toffer)
	nAtt = 0
	# <!-- custom: Replaced BUG's TODO here, "Replace with simple line-by-line handling so it doesn't get tricked by leader names (": " fixes issue)", with that handling: BUG searched the whole hover for "+N: ", while the hover ends with "Pleased (+4) towards <leader>", so a leader named "Bob +3: the Great" would have added 3 to the Glance number.
	# Each modifier is now read at its line's start, once its colour tags are stripped, so text inside a name cannot count; SASPilot's 'relations' had done this in its own copy, which now calls this (the collector audit, 2026-11-29). See KI#140.2. (Claude code Opus 5.5) -->
	for szLine in sAttStr.split(u"\n"):
		match = re.match(u"^\\s*([-+][0-9]+)\\s?:", SASTextScale.stripMarkup(szLine))
		if match:
			nAtt += int(match.group(1))
	return nAtt

def getAttitudeText (nPlayer, nTarget, bNumber, bSmily, bWorstEnemy, bWarPeace, bWarTrades): # advc.152: bWarTrades added
	# Returns a string describing the attitude nPlayer has toward nTarget.
	#
	nAttitude = getAttitudeCount (nPlayer, nTarget)
	if nAttitude is None:
		return None

	szText = []
	if bSmily:
		szText.append(getAttitudeIcon(nPlayer, nTarget))
	if bNumber:
		szText.append(BugUtil.colorText(u"%+d" % nAttitude, getAttitudeColor(nPlayer, nTarget)))

	# <!-- custom: The icons' rules now come from getAttitudeFacts below, which SASPilot's 'relations' reads too, so its Glance cells cannot drift from these; its copy had already missed the peace with a vassal's master (the collector audit, 2026-11-29).
	# The text is drawn as before; the count read above is passed on, and the AI's war-trade answer is asked only when that icon is on, as before (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	facts = getAttitudeFacts(nPlayer, nTarget, gc.getGame().getActiveTeam(), bWarTrades, nAttitude)
	szIcons = u""
	if bWorstEnemy and facts["worstEnemy"]:
		szIcons += SASVisuals.Font.ANGRY_POP_CHAR
	# <advc.152>
	bPeace = False
	# </advc.152>
	if bWarPeace:
		if facts["atWar"]:
			szIcons += SASVisuals.DynamicFont.WAR_CHAR
		elif facts["peace"]:
			bPeace = True
			szIcons += SASVisuals.DynamicFont.PEACE_CHAR
	# <advc.152>
	if bWarTrades and not bPeace and facts["warTrade"]:
		szIcons += SASVisuals.Font.OCCUPATION_CHAR
	# </advc.152>
	if szIcons:
		szText.append(szIcons)

	return u" ".join(szText)

# <!-- custom: What getAttitudeText shows for nPlayer's attitude toward nTarget, as data, for a viewer team: the modifier count, worst enemy, war, peace (a peace treaty, or one with nTarget's master, shown only when the viewer is one side; advc.152), and warTrade, whether nPlayer would join a war on nTarget if the viewer asked (only when the viewer is neither side and nPlayer's team is not human; advc.152).
# Split out on 2026-11-29 so SASPilot's 'relations' reads these rules rather than its own copy, which had missed the peace with a vassal's master.
# The two icons cannot meet, as peace needs the viewer on one side and a war trade a third-party viewer, and the DLL's AI_declareWarTrade already refuses during a forced peace (Codex's review corrected a claimed change there).
# nCount and bWarTrades let getAttitudeText pass the count it read and skip the AI's war-trade query while that icon is off. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def getAttitudeFacts(nPlayer, nTarget, nViewerTeam, bWarTrades=True, nCount=None):
	pPlayer = gc.getPlayer(nPlayer)
	pTarget = gc.getPlayer(nTarget)
	nTeam = pPlayer.getTeam()
	pTeam = gc.getTeam(nTeam)
	nTargetTeam = pTarget.getTeam()
	pTargetTeam = gc.getTeam(nTargetTeam)
	bAtWar = bool(pTeam.isAtWar(nTargetTeam))
	bPeace = False
	if not bAtWar and nViewerTeam in (nTeam, nTargetTeam):
		if pTeam.isForcePeace(nTargetTeam):
			bPeace = True
		elif pTargetTeam.isAVassal():
			for nOwnerTeam in range(gc.getMAX_TEAMS()):
				if pTargetTeam.isVassal(nOwnerTeam) and pTeam.isForcePeace(nOwnerTeam):
					bPeace = True
					break
	bWarTrade = bool(bWarTrades and not bPeace and nTargetTeam != nViewerTeam and nTeam != nViewerTeam and nTeam != nTargetTeam and not bAtWar and not pTeam.isHuman() and pTeam.AI_declareWarTrade(nTargetTeam, nViewerTeam) == -1)
	if nCount is None:
		nCount = getAttitudeCount(nPlayer, nTarget)
	return {"count": nCount, "worstEnemy": bool(isWorstEnemy(pPlayer, pTarget)), "atWar": bAtWar, "peace": bPeace, "warTrade": bWarTrade}


def initModifiers (argsList=None):
	# Creates the dictionary that maps strings to modifier keys.
	#
	global MODIFIER_STRING_TO_KEY
	MODIFIER_STRING_TO_KEY = {}
	for sKey in ATTITUDE_MODIFIERS:
		sStr = BugUtil.getPlainText(sKey, "NONE")
		if (sStr != "NONE"):
			# These modifier strings should contain the '%d: ' prefix
			# so we need to extract just the portion in quotes.
			pMatch = re.match(u"^.*(\".+\")", sStr, re.UNICODE)
			if (pMatch):
				MODIFIER_STRING_TO_KEY[unicode(pMatch.group(1))] = sKey
	for iMemType in range(MemoryTypes.NUM_MEMORY_TYPES):
		sKey = str(gc.getMemoryInfo(iMemType).getTextKey())
		sStr = BugUtil.getPlainText(sKey, "NONE")
		if (sStr != "NONE"):
			# These modifier strings have no extra text and so
			# we can use them directly
			MODIFIER_STRING_TO_KEY[unicode(sStr)] = sKey
	#BugUtil.debug(u"initModifiers() MODIFIER_STRING_TO_KEY = %s" % str(MODIFIER_STRING_TO_KEY))

class Attitude:
	# Holds summary of attitude that this player has toward target player.
	#
	# If the two IDs are the same or the two players have not met, the
	# class will be filled with generic default values. We also check to see
	# that the active player has met both players, and the accessor functions
	# will react differently depending on if this is the case.
	#

	def __init__ (self, iThisPlayer, iTargetPlayer):
		pActiveTeam = gc.getTeam(gc.getActivePlayer().getTeam())
		iThisTeam = gc.getPlayer(iThisPlayer).getTeam()
		pThisTeam = gc.getTeam(iThisTeam)
		iTargetTeam = gc.getPlayer(iTargetPlayer).getTeam()
		self.iThisPlayer = iThisPlayer
		self.iTargetPlayer = iTargetPlayer
		self.iAttitudeSum = 0
		self.iAttitudeModifiers = {}
		self.bHasActiveMetBoth = CyGame().isDebugMode() or (pActiveTeam.isHasMet(iThisTeam) and pActiveTeam.isHasMet(iTargetTeam))
		self.eAttitudeType = AttitudeTypes.NO_ATTITUDE
		# This might be better off being something descriptive such as
		# "players have not met" or "players are the same"
		self.sAttitudeString = ""
		if (iThisPlayer != iTargetPlayer and pThisTeam.isHasMet(iTargetTeam)):
			self.eAttitudeType = gc.getPlayer(iThisPlayer).AI_getAttitude(iTargetPlayer)
			self.sAttitudeString = CyGameTextMgr().getAttitudeString(iThisPlayer, iTargetPlayer)
			for sLine in self.sAttitudeString.split("\n"):
				#BugUtil.debug(u"LINE: %s" % (sLine))
				pMatch = re.match("^.*>([-\+]\d+)\s?:\s+(\".+\")<.*$", sLine, re.UNICODE)
				if (pMatch):
					#BugUtil.debug(u"MATCH: (%s) (%s)" %(pMatch.group(1), pMatch.group(2)))
					iValue = int(pMatch.group(1))
					sString = unicode(pMatch.group(2))
					self.iAttitudeSum += iValue
					if sString in MODIFIER_STRING_TO_KEY:
						self.iAttitudeModifiers[MODIFIER_STRING_TO_KEY[sString]] = iValue
						#BugUtil.debug(u"Attitude::init() - Added to dict: %s" % (sString))
					else:
						BugUtil.debug(u"Attitude::init() - Attitude string contains unknown modifier text: %s" % (sString))
		#BugUtil.debug(u"Attitude::init() complete.")
		BugUtil.debug(u"%s" % (self))

	def __str__ (self):
		# String representation of class instance.
		#
		return (u"Attitude { 'iThisPlayer': %d, 'iTargetPlayer': %d, 'iAttitudeSum': %d, 'eAttitudeType': %d, 'bHasActiveMetBoth': %s,\n 'iAttitudeModifiers': %s,\n 'sAttitudeString': %s }" % (self.iThisPlayer, self.iTargetPlayer, self.iAttitudeSum, self.eAttitudeType, self.bHasActiveMetBoth, str(self.iAttitudeModifiers), self.sAttitudeString))

	def hasModifier (self, sKey):
		# Does the attitude contain given modifier?
		#
		if self.bHasActiveMetBoth:
			return (sKey in self.iAttitudeModifiers)
		return False

	def getModifier (self, sKey):
		# Returns integer value of given attitude modifer.
		#
		if self.bHasActiveMetBoth:
			if sKey in self.iAttitudeModifiers:
				return self.iAttitudeModifiers[sKey]
		return 0

	def hasAttitude (self):
		# Does this player have any attitude toward the target?
		if self.bHasActiveMetBoth:
			return (not self.eAttitudeType == AttitudeTypes.NO_ATTITUDE)
		return False

	def getCount (self):
		# Returns total (visible) count of attitude modifiers.
		if self.bHasActiveMetBoth:
			return self.iAttitudeSum
		return 0

	def getCategory (self):
		# Returns attitude category as an AttitudeTypes enum.
		if self.bHasActiveMetBoth:
			return self.eAttitudeType
		return AttitudeTypes.NO_ATTITUDE

	def getString (self):
		# Returns full diplomacy text string.
		if self.bHasActiveMetBoth:
			return self.sAttitudeString
		return ""

	def getIcon (self):
		# Returns smilie icon string based on attitude type.
		if self.bHasActiveMetBoth:
			eCategory = self.getCategory()
			if eCategory != AttitudeTypes.NO_ATTITUDE:
				return SASVisuals.Attitude.getIcon(int(eCategory))
		return ""

	def getColor (self):
		# Returns the color of the attitude this player has toward target.
		if self.bHasActiveMetBoth:
			eCategory = self.getCategory()
			if eCategory != AttitudeTypes.NO_ATTITUDE:
				return SASVisuals.Attitude.getColor(int(eCategory))
		return -1

	def getText (self, bNumber, bSmily, bWorstEnemy, bWarPeace):
		# Returns a string describing the attitude this player has toward target.
		if self.bHasActiveMetBoth:
			nAttitude = self.getCount()

			if bNumber:
				szText = str (nAttitude)
				if nAttitude > 0:
					szText = "+" + szText
				if bSmily:
					szText = "[" + szText + "] "
				else:
					szText = "<font=3>   " + szText + "</font> "
			else:
				szText = ""

			iColor = self.getColor()
			szText = BugUtil.colorText(szText, iColor)
			if bSmily:
				szText = self.getIcon() + " " + szText

			pThisPlayer = gc.getPlayer(self.iThisPlayer)
			pTargetPlayer = gc.getPlayer(self.iTargetPlayer)
			if bWorstEnemy and isWorstEnemy(pThisPlayer, pTargetPlayer):
				szText += u"%s" %(SASVisuals.Font.ANGRY_POP_CHAR)

			if bWarPeace:
				iThisTeam = pThisPlayer.getTeam()
				pThisTeam = gc.getTeam(iThisTeam)
				iTargetTeam = pTargetPlayer.getTeam()
				pTargetTeam = gc.getTeam(iTargetTeam)
				if pThisTeam.isAtWar(iTargetTeam):
					szText += SASVisuals.DynamicFont.WAR_CHAR
				elif gc.getGame().getActiveTeam() in (iThisTeam, iTargetTeam):
					bPeace = False
					if pThisTeam.isForcePeace(iTargetTeam):
						bPeace = True
					elif pTargetTeam.isAVassal():
						for iOwnerTeam in range(gc.getMAX_TEAMS()):
							if pTargetTeam.isVassal(iOwnerTeam) and pThisTeam.isForcePeace(iOwnerTeam):
								bPeace = True
								break
					if bPeace:
						szText += SASVisuals.DynamicFont.PEACE_CHAR

			return szText
		return ""

## Worst Enemy
##
## Each non-human team has a worst enemy team.
## CyPlayer.getWorstEnemyName() returns the names of everyone on their hated team separated by slashes (/).

def isWorstEnemy(playerOrID, enemyOrID):
	# Returns True if <enemy> is one of the worst enemies of <player>'s team.
	#
	player, team = PlayerUtil.getPlayerAndTeam(playerOrID)
	enemy, enemyTeam = PlayerUtil.getPlayerAndTeam(enemyOrID)
	return not team.isHuman() and team.getID() != enemyTeam.getID() and getWorstEnemyTeam(player) == enemyTeam.getID()

def getWorstEnemies(playerOrID):
	# Returns a list containing the player IDs that are worst enemies of <player>'s team.
	#
	eTeam = getWorstEnemyTeam(playerOrID)
	enemies = []
	if eTeam != -1:
		for player in PlayerUtil.teamPlayers(eTeam, alive=True, barbarian=False):
			enemies.append(player.getID())
	return enemies

def getWorstEnemyTeam(playerOrID):
	# Returns the team ID that is the worst enemy of <player>'s team.
	#
	# If <player>'s team has no worst enemy, returns -1.
	#
	player, team = PlayerUtil.getPlayerAndTeam(playerOrID)
	if not team.isHuman():
		worstEnemyName = player.getWorstEnemyName()
		if worstEnemyName:
			for team in PlayerUtil.teams(alive=True, barbarian=False):
				if team.getName() == worstEnemyName:
					return team.getID()
	return -1

def getWorstEnemyTeams():
	# Returns a dictionary of the team IDs that are each team's worst enemy.
	#
	# The key is team ID; the value is the worst enemy team ID.
	# If a team has no worst enemy, -1 is stored as its value.
	# Ignores dead, human, barbarian, and minor teams.
	#
	# Loops over players because CyTeam does not have getWorstEnemyName().
	#
	namesToID = {}
	for team in PlayerUtil.teams(alive=True, barbarian=False, minor=False):
		namesToID[team.getName()] = team.getID()
	enemies = {}
	for team in PlayerUtil.teams(alive=True, human=False, barbarian=False, minor=False):
		eTeam = team.getID()
		eLeader = team.getLeaderID()
		if eLeader != -1:
			player = PlayerUtil.getPlayer(eLeader)
			worstEnemyName = player.getWorstEnemyName()
			if worstEnemyName:
				try:
					enemies[eTeam] = namesToID[worstEnemyName]
				except KeyError:
					BugUtil.debug("Cannot find team \"%s\"", worstEnemyName)
					enemies[eTeam] = -1
			else:
				enemies[eTeam] = -1
	return enemies
