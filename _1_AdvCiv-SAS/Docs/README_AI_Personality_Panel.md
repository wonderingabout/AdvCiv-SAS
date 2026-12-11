# README_AI_Personality_Panel.md

Not a (strictly) new feature per se, but displaying it as such (and all the computation, display logic, and pre-processing and such that allows that) is indeed new (as well as the new aggregated attributes such as contact probs, positive memory affections, etc).

As always, ChatGPT (see [Authors](/README.md#authors) for details) is a kew co-author and main code contributor.

Please visit the specific Mods Info's entry for details

AI attributes (at least i call them this way not sure it is their exact name but i wanted a name different from "traits" if it is their name as it is used for "aggressive", "cautious".) list (some of) the AI leader's preferences and behavorial characteristics. They are divided into:

- Raw AI attributes such as MaxWarRand, BasePeaceWeight, etc.
- and aggregated AI attributes such as iAggregatedContactPeaceTreatyProb, iAggregatedPositiveMemoryTradedTechToUsAffection, etc. (new addition to AdvCiv-SAS)

## Menu

[Sources about XML AI Attributes and their meaning](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#sources-about-xml-ai-attributes-and-their-meaning)\
[General Aim of the AI Attributes](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#general-aim-of-the-ai-attributes)\
&emsp;[how to enable/disable emoji buttons in Sevopedia leader](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#how-to-enabledisable-emoji-buttons-in-sevopedia-leader)\
[Where and how to find the abbreviations (in label) (in the AI Personality Panel)'s meaning](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#where-and-how-to-find-the-abbreviations-in-label-in-the-ai-personality-panels-meaning)\
&emsp;[how to show keys or suffixes instead of abbreviated custom labels](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#how-to-show-keys-or-suffixes-instead-of-abbreviated-custom-labels)\
[Normalization (to 100 in AdvCiv-SAS anyways) and leader(s) score/ranking](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#normalization-to-100-in-advciv-sas-anyways-and-leaders-scoreranking)\
[Ranking directions](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#ranking-directions)\
&emsp;[Direct fields](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#direct-fields)\
&emsp;[Attitude thresholds](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#attitude-thresholds)\
&emsp;[Contacts and memories](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#contacts-and-memories)\
[As a player (i.e. only if you want to play), what you need to know and do](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#as-a-player-ie-only-if-you-want-to-play-what-you-need-to-know-and-do)\
[Displaying the AI attributes in the AI Personality Panel and how to read the tables/panels](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#displaying-the-ai-attributes-in-the-ai-personality-panel-and-how-to-read-the-tablespanels)\
[Notes about performance optimization of the AI Personality panel caching](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#notes-about-performance-optimization-of-the-ai-personality-panel-caching)\
[If you want to mod](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#if-you-want-to-mod)\
[Note about some ai attributes being ignored](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#note-about-some-ai-attributes-being-ignored)\
[Currently unfinished (todo)](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#currently-unfinished-todo)\
[Note about the value of 0 not always being 0, and a value > 0 sometimes being 0](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#note-about-the-value-of-0-not-always-being-0-and-a-value--0-sometimes-being-0)

## Sources about XML AI Attributes and their meaning

See [Modding_Resources/README.md's Sources about XML AI Attributes and their meaning](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md#sources-about-xml-ai-attributes-and-their-meaning)

## General Aim of the AI Attributes

The ai attributes (simply) aim to and display:

- for raw ai attributes, the raw value (such as warrand 50 for moctezuma, 400 for gandhi),
- while for aggregated ai attributes, they/we combine several attributes with a specific weight to each, and give a final score for several ai attributes.
  - For example Positive Memory affections combine a main weight (between 0 and 1) on memory decay (value) with some conditions (see the related python docs for details) and secondary weight (1 - main weight equal to 1 at least we check it is as close to 1 as possible if not 1 exactly) weight on memory rand, which gives a final score with a 1.0 weight of these scores combined.

Here is an example below of how it looks ingame in the Sevopedia leader category:

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.620_sevopedia_leaders%20(1).JPG" alt="1.620_sevopedia_leaders (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.620_sevopedia_leaders%20(2).JPG" alt="1.620_sevopedia_leaders (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.620_sevopedia_leaders%20(3).JPG" alt="1.620_sevopedia_leaders (3).JPG" width="250"></img>

The same leaders, chosen by the user as representatives well known since base Civ4, peaceful Gandhi, middling Hammurabi and hyper-aggressive Moctezuma, with the panel expanded over the whole page, every category and row in five columns at 1920 x 1080, the leader's civilization, traits and favorites below them ([KI#1126](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1126)):

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.623_sevopedia_leaders_ai_expanded%20(1).JPG" alt="1.623_sevopedia_leaders_ai_expanded (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.623_sevopedia_leaders_ai_expanded%20(2).JPG" alt="1.623_sevopedia_leaders_ai_expanded (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.623_sevopedia_leaders_ai_expanded%20(3).JPG" alt="1.623_sevopedia_leaders_ai_expanded (3).JPG" width="250"></img>

More screenshot samples in the [sevopedia reworks Google Drive folder](https://drive.google.com/drive/folders/1gHyRYmQ1mkoQDyIB9H4FqxyZ8P0FYbJT?usp=sharing)

### how to enable/disable emoji buttons in Sevopedia leader

You can enable/disable emojis with `SAS_SEVO_LEADER_AI_EMOJI_ON` in [SASSessionTunables.py](/Assets/Python/SASSessionTunables.py).

Here is how it would look like without emojis for example:

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.621_sevopedia_leaders_no_emoji.JPG" alt="1.621_sevopedia_leaders_no_emoji.JPG" width="250"></img>

## Where and how to find the abbreviations (in label) (in the AI Personality Panel)'s meaning

See the corresponding [legend](/README.md#legends) in Sevopedia Mods Info.

### how to show keys or suffixes instead of abbreviated custom labels

Similarly to how was done for emoji images, there is also a tunable/knob, `SAS_SEVO_LEADER_AI_RAW_XML_NAMES_ON` in [SASSessionTunables.py](/Assets/Python/SASSessionTunables.py), that you can configure to show only key names or suffix names (shrunk if too long to fit table length, for example `MaxWarRand` (shrunk if too long)) instead of abbreviated custom labels such as `T.W. Likely` for example; useful for calibrating or if you'd prefer to display it as such.

Here is an example below of it would look like with this set to `True`:

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.622_sevopedia_leaders_labels_as_keys.JPG" alt="1.622_sevopedia_leaders_labels_as_keys.JPG" width="250"></img>

## Normalization (to 100 in AdvCiv-SAS anyways) and leader(s) score/ranking

To go back to how ai attributes (raw and aggregated) are computed and displayed, then ranking (or before computing them depending on the calculation formula) is done among leaders, and leaders are sorted from best to worse performing for this attribute, sometimes inversing ranking depending on correlation between distribution and performance for this ai attribute (if lower score is better we invert, if higher score is better we don't invert), for example:

- for raw ai attributes, 50 warrand (moctezuma) is more warlike then 400 warrand (gandhi) even though 50 is lower than 400 so we invert ranking here anyways, but we don't invert it (at least should not unless we made a mistake) for example for basepeaceweight where basepeaceweight 10 (gandhi) is better than basepeaceweight 0 (moctezuma); here higher is better so we don't invert the ranking.
  - This means that among these 2 leaders, gandhi will have a maxwarrand score of 0, and moctezuma 100, but for basepeaceweight, gandhi will have a score of 100 and moctezuma 0.
  - Taking a bigger leader sample batch, (52+ leaders, the graduation becomes finer if there are several values between and max (say scores could be 0, 13,18,57,88,100, etc these are examples, or all leaders could have a score of 50 if the value is same among all civ4 leaders for this attribute (happens quite often actually (sadly or not)))).
  - This compression (if range between min and max value is higher than 100 (say values go from 5 to 405 for example) or decompression (if range is smaller, say from -2 to 3 for example), as well as other things such as shifting to 0 the distribution and such or not anyways (see normalize_to_100 in [/Assets/Python/Contrib/Sevopedia/ai_utils_shared_with_civ4.py](/Assets/Python/Contrib/Sevopedia/ai_utils_shared_with_civ4.py) for details)) is called normalization to 100 (at least we call it as such in AdvCiv-SAS)
- A similar ranking logic by normalizing raw scores to 100 is done/performed for aggregated ai attributes, with each attribute in an aggregated attribute being possibly (to be) inverted or not depending on correlation between distribution and performance (and then in theory the final (aggregated) score itself could be inverted since it's now behaving like a raw ai attribute (combined) even though it is aggregated.).
  - Also, sometimes each "weight" attribute of the aggregate is first normalized before the final score is also normalized itself, or sometimes not (different ai aggregated attributes use different normalizing formulas and "schemas"/processes, see the related python docs for details).

## Ranking directions

Each score rises with what its label names; a field marked Inverted gets a lower score for a higher raw value, such as T.W Likely (`getMaxWarRand`), where a larger rand makes total war less likely.

- The direction of every field was set by hand, partly by the user and partly by older LLMs, and was never checked as a whole until 2026-12-05, when the user asked for it while adding the expanded panel ([KI#1126.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1126.2)).
  - Codex (GPT-6.2-Sol) traced each field to its use in the DLL, and Claude Code Opus 5.5 checked the two it found wrong, WAllianceMaker and Diff Relig ACL, which were flipped.
  - The tables below record that audit: what a higher raw value does in the DLL, and the function it was traced to. `P::`, `T::` and `C::` stand for `CvPlayerAI::`, `CvTeamAI::` and `CvCityAI::`.
- [`aip_invert_directions.py`](/.github/workflows/README.md#buildruntimeaip_invert_directionspy) fails when a field's flag in [ai_utils_shared_with_civ4.py](/Assets/Python/Contrib/Sevopedia/ai_utils_shared_with_civ4.py), its row here or its (Inverted) mark in the Leader Legend disagree, or when one of the 85 audited fields below has no row here or an empty evidence cell, so a new field or a flipped flag needs its DLL evidence written down.
  - CI cannot tell whether the evidence is right: that stays a review of the DLL, as in this audit.
- AC is a signed attitude change, AD the divisor of a buildup over time and ACL the limit of that buildup, each ranked as the signed value the DLL uses: a less negative Diff Relig AC or ACL is a smaller penalty and scores higher.
  - CloseBordSpark is the exception: its label names the friction, so it ranks the penalty's size, inverted.
  - An AD ranks as the signed divisor too: a larger positive one slows a buildup, while a negative one nearer 0, such as Diff Relig AD or At W AD, speeds up a resentment; 0 turns the buildup off, which the score does not show.

### Direct fields

| Field | Label | Inverted | A higher raw value in the DLL | Traced to |
| --- | --- | --- | --- | --- |
| `getWonderConstructRand` | Wonder C.R | No | Widens the wonder-building window and raises wonder techs' value | `C::AI_chooseProduction`, `P::AI_techValue` |
| `getBaseAttitude` | Base Attitude | No | Adds to the first-impression attitude | `P::AI_getFirstImpressionAttitude` |
| `getBasePeaceWeight` | Base Peace Weig | No | Raises the peace weight; first impressions reward similar peace weights, so its effect on one rival goes either way | `P::AI_updatePersonality` |
| `getPeaceWeightRand` | Peace Weig Rand | No | Widens the random addition to the peace weight | `P::AI_updatePersonality` |
| `getWarmongerRespect` | Warmonger Resp | No | Raises respect between warmongers and lowers sensitivity to expansion | `P::AI_getFirstImpressionAttitude`, `P::AI_updateExpansionistHate` |
| `getEspionageWeight` | EspionageWeig | No | Raises the weight of espionage | `P::AI_calculateEspionageWeight` |
| `getRefuseToTalkWarThreshold` | Ref2TalkWSpan | No | Lengthens the refusal to talk during war | `P::AI_refuseToTalkTurns` |
| `getNoTechTradeThreshold` | NoTech2AdvT | Yes | Lets a rival get more techs by trade before the "we fear you're about to win" (WFYABTA) refusal, so a lower value is stricter | `T::AI_techTrade` |
| `getTechTradeKnownPercent` | NoTechYetRdy% | No | Requires more civs to know a tech before the AI trades it | `T::AI_techTrade` |
| `getMaxGoldTradePercent` | Max Gold Tr% | No | Raises the cap on lump-sum gold offered | `P::AI_maxGoldTrade` |
| `getMaxGoldPerTurnTradePercent` | Max GPT Tr% | No | Raises the cap on gold per turn offered | `P::AI_maxGoldPerTurnTrade` |
| `getCultureVictoryWeight` | Culture | No | Raises the culture victory weight | `P::AI_updateVictoryWeights` |
| `getSpaceVictoryWeight` | Space | No | Raises the space victory weight | `P::AI_calculateSpaceVictoryStage` |
| `getConquestVictoryWeight` | Conquest | No | Raises the conquest victory weight | `P::AI_calculateConquestVictoryStage` |
| `getDominationVictoryWeight` | Domination | No | Raises the domination victory weight | `P::AI_calculateDominationVictoryStage` |
| `getDiplomacyVictoryWeight` | Diplomacy | No | Raises the diplomatic victory weight | `P::AI_isVictoryValid`, `P::AI_diploVote` |
| `getMaxWarRand` | T.W Likely | Yes | Lowers the chance of a total war roll, and UWAI's drive to prepare one | `T::AI_doWar`, UWAIAgent.cpp |
| `getMaxWarNearbyPowerRatio` | T.W NearPR | No | Lets stronger nearby targets through, and raises UWAI's confidence | `T::AI_doWar`, `UWAI::Player::warConfidencePersonal` |
| `getMaxWarDistantPowerRatio` | T.W DistPR | No | Lets stronger distant targets through | `T::AI_doWar`, `UWAI::Player::warConfidencePersonal` |
| `getMaxWarMinAdjacentLandPercent` | T.W MinNearPR | Yes | Requires a longer shared border for total war, so a lower value tolerates more distant targets | `T::AI_doWar`, `InvasionGraph::Node::step` |
| `getLimitedWarRand` | Lim.W Likely | Yes | Lowers the chance of a limited war roll | `T::AI_doWar`, UWAIAgent.cpp |
| `getLimitedWarPowerRatio` | Lim.W PR | No | Lets stronger limited-war targets through | `T::AI_doWar`, `UWAI::Player::warConfidencePersonal` |
| `getDogpileWarRand` | Dogpile Likely | Yes | Lowers the chance of joining a war on a target already at war | `T::AI_doWar`, `UWAI::Player::warConfidenceAllies` |
| `getMakePeaceRand` | MakePeaceLikely | Yes | Lowers the chance of a peace roll, and raises UWAI's pride | `T::AI_doWar`, `UWAI::Team::peaceThreshold` |
| `getDeclareWarTradeRand` | WAllianceMaker | Yes | Lowers the chance of offering a war bribe, which rolls 1 in rand / 10 + min(10, war turns); was not inverted before the audit | `P::AI_proposeWarTrade` |
| `getDemandRebukedSneakProb` | TribRSneakW% | No | Raises the chance of preparing a sneak attack after a refused demand | `P::AI_demandRebukedSneak` |
| `getDemandRebukedWarProb` | TribRef W% | No | Raises the chance of war after a refused demand | `P::AI_demandRebukedWar` |
| `getRazeCityProb` | Raz C % | No | Raises the value of razing a conquered city | `P::AI_conquerCity` |
| `getBuildUnitProb` | Build Unit % | No | Raises the share of production given to units | `C::AI_buildUnitProb` |
| `getBaseAttackOddsChange` | Risky Aggr | No | Raises the odds the AI assigns its own attacks, so riskier attacks pass | `P::AI_doMilitary` |
| `getAttackOddsChangeRand` | Risky AggrRand+ | No | Widens the random bonus to those odds | `P::AI_doMilitary` |
| `getWorseRankDifferenceAttitudeChange` | Worse Rank AC | No | Raises the signed attitude when the AI ranks below the other civ | `P::AI_getRankDifferenceAttitude` |
| `getBetterRankDifferenceAttitudeChange` | Better Rank AC | No | Raises the signed attitude when the AI ranks above the other civ | `P::AI_getRankDifferenceAttitude` |
| `getCloseBordersAttitudeChange` | CloseBordSpark | Yes | Makes the negative border penalty smaller, so a lower value is more friction, which the label names | `P::AI_updateCloseBorderAttitude` |
| `getLostWarAttitudeChange` | Lost W AC | No | Nothing: its only reader, `P::AI_getLostWarAttitude`, is inside `#if 0` | none |
| `getAtWarAttitudeDivisor` | At W AD | No | Divisor of the wartime penalty's growth; 0 turns that growth off | `P::AI_getWarAttitude` |
| `getAtWarAttitudeChangeLimit` | At W ACL | No | Allows a larger wartime penalty, as the DLL uses its absolute value | `P::AI_getWarAttitude` |
| `getAtPeaceAttitudeDivisor` | At Peace AD | No | Slows the peacetime bonus' growth; 0 turns it off | `P::AI_getPeaceAttitude` |
| `getAtPeaceAttitudeChangeLimit` | At Peace ACL | No | Raises the peacetime bonus' cap | `P::AI_getPeaceAttitude` |
| `getSameReligionAttitudeChange` | Same Relig AC | No | Raises the immediate shared-religion bonus | `P::AI_getSameReligionAttitude` |
| `getSameReligionAttitudeDivisor` | Same Relig AD | No | Slows the shared-religion buildup; 0 turns it off | `P::AI_ideologyAttitudeChange` |
| `getSameReligionAttitudeChangeLimit` | Same Relig ACL | No | Raises the shared-religion buildup's cap | `P::AI_ideologyAttitudeChange` |
| `getDifferentReligionAttitudeChange` | Diff Relig AC | No | Makes the immediate different-religion penalty smaller, as it is negative | `P::AI_getDifferentReligionAttitude` |
| `getDifferentReligionAttitudeDivisor` | Diff Relig AD | No | A negative divisor nearer 0 speeds the resentment buildup; 0 turns it off | `P::AI_ideologyAttitudeChange` |
| `getDifferentReligionAttitudeChangeLimit` | Diff Relig ACL | No | Makes the resentment buildup's cap smaller, -1 against -2, as the DLL uses it signed; was inverted before the audit, unlike its AC | `P::AI_ideologyAttitudeChange` |
| `getBonusTradeAttitudeDivisor` | Bonus Tr AD | No | Slows the resource-trade goodwill; 0 turns it off | `P::AI_getBonusTradeAttitude` |
| `getBonusTradeAttitudeChangeLimit` | Bonus Tr ACL | No | Raises the resource-trade goodwill's cap | `P::AI_getBonusTradeAttitude` |
| `getOpenBordersAttitudeDivisor` | Open Bord AD | No | Slows the open-borders goodwill; 0 turns it off | `P::AI_getOpenBordersAttitude` |
| `getOpenBordersAttitudeChangeLimit` | Open Bord ACL | No | Raises the open-borders goodwill's cap | `P::AI_getOpenBordersAttitude` |
| `getDefensivePactAttitudeDivisor` | Defens Pact AD | No | Slows the defensive-pact goodwill; 0 turns it off | `P::AI_getDefensivePactAttitude` |
| `getDefensivePactAttitudeChangeLimit` | Defens Pact ACL | No | Raises the defensive-pact goodwill's cap | `P::AI_getDefensivePactAttitude` |
| `getShareWarAttitudeChange` | Share W AC | No | Raises the immediate shared-war bonus | `P::AI_getShareWarAttitude` |
| `getShareWarAttitudeDivisor` | Share W AD | No | Slows the shared-war bonus; 0 turns the whole term off | `P::AI_getShareWarAttitude` |
| `getShareWarAttitudeChangeLimit` | Share W ACL | No | Raises the shared-war bonus' cap | `P::AI_getShareWarAttitude` |
| `getFavoriteCivicAttitudeChange` | Fav Civic AC | No | Raises the immediate favorite-civic bonus | `P::AI_getFavoriteCivicAttitude` |
| `getFavoriteCivicAttitudeDivisor` | Fav Civic AD | No | Slows the favorite-civic buildup; 0 turns it off | `P::AI_ideologyAttitudeChange` |
| `getFavoriteCivicAttitudeChangeLimit` | Fav Civic ACL | No | Raises the favorite-civic buildup's cap | `P::AI_ideologyAttitudeChange` |
| `getVassalPowerModifier` | ResistCapitulPM | No | Raises the AI's own power when it weighs capitulating, so it resists longer | `T::AI_surrenderTrade` |
| `getFreedomAppreciation` | FreedomApprec | No | Gives a colony this leader frees more Independence memory, which the colony's own memory percent then prices | CvPlayer.cpp `splitEmpire` |

### Attitude thresholds

A threshold is an attitude: the AI refuses at that attitude and below (`attitude <= threshold`), except where it says otherwise.

| Field | Label | Inverted | A higher raw value in the DLL | Traced to |
| --- | --- | --- | --- | --- |
| `getDemandTributeAttitudeThreshold` | ScaryNoTrib | Yes | Lets the AI demand tribute from friendlier civs, as only attitudes above it are spared, so a lower value spares more civs | `P::AI_demandTribute` |
| `getNoGiveHelpAttitudeThreshold` | PrideNoHelp | No | Refuses to give help at more attitudes | `P::AI_doDiplo`, `P::AI_considerOffer` |
| `getTechRefuseAttitudeThreshold` | Tech | No | Refuses tech trades at more attitudes | `T::AI_techTrade` |
| `getCityRefuseAttitudeThreshold` | C | No | Refuses city trades at more attitudes | `P::AI_cityTradeAttitudeThresh` |
| `getNativeCityRefuseAttitudeThreshold` | Native C | No | Refuses trades of its culturally native cities at more attitudes | `P::AI_cityTradeAttitudeThresh` |
| `getStrategicBonusRefuseAttitudeThreshold` | Strategic Bonus | No | Refuses strategic resource trades at more attitudes | `P::AI_bonusTrade` |
| `getHappinessBonusRefuseAttitudeThreshold` | Happiness Bonus | No | Refuses happiness resource trades at more attitudes | `P::AI_bonusTrade` |
| `getHealthBonusRefuseAttitudeThreshold` | Health Bonus | No | Refuses health resource trades at more attitudes | `P::AI_bonusTrade` |
| `getMapRefuseAttitudeThreshold` | Map | No | Refuses map trades at more attitudes | `T::AI_mapTrade` |
| `getDeclareWarRefuseAttitudeThreshold` | D.W | No | Refuses a war bribe from civs at more attitudes | `T::AI_declareWarTrade` |
| `getDeclareWarThemRefuseAttitudeThreshold` | LoyaltyNoD.W | Yes | Accepts a war bribe against better-liked targets, as only targets above it are protected, so a lower value is more loyal | `T::AI_declareWarTrade` |
| `getStopTradingRefuseAttitudeThreshold` | StopTr | No | Refuses an embargo request from civs at more attitudes | `P::AI_stopTradingTrade` |
| `getStopTradingThemRefuseAttitudeThreshold` | LoyaltyNoStopTr | Yes | Accepts an embargo against better-liked targets, so a lower value is more loyal | `P::AI_stopTradingTrade` |
| `getAdoptCivicRefuseAttitudeThreshold` | Adopt Civic | No | Refuses to change civics on request at more attitudes | `P::AI_civicTrade` |
| `getConvertReligionRefuseAttitudeThreshold` | Convert Religion | No | Refuses to convert on request at more attitudes | `P::AI_religionTrade` |
| `getOpenBordersRefuseAttitudeThreshold` | Open Bord | No | Refuses open borders at more attitudes | `T::AI_openBordersTrade` |
| `getDefensivePactRefuseAttitudeThreshold` | DefensPact | No | Refuses defensive pacts at more attitudes | `T::AI_defensivePactTrade` |
| `getPermanentAllianceRefuseAttitudeThreshold` | PermAlliance | No | Refuses permanent alliances at more attitudes | `T::AI_permanentAllianceTrade` |
| `getVassalRefuseAttitudeThreshold` | Vassal | No | Refuses voluntary vassalage at more attitudes | `T::AI_surrenderTrade` |

The Flavors and No War At rows are not inverted: a higher flavor raises that flavor's weight in tech choices (`P::AI_techValue`), and a higher No War At probability makes the AI more likely to veto war on a civ it holds that attitude toward in the legacy war selection (`T::AI_noWarAttitudeProb`), while UWAI only checks whether it reaches 100, through `AI_isAvoidWar`, as an input to its war evaluation.

### Contacts and memories

| Field | Label | Inverted | A higher raw value in the DLL | Traced to |
| --- | --- | --- | --- | --- |
| `getContactRand` | each contact | Yes | A larger positive rand lowers the chance of each contact roll, 1 in rand; 0 or less turns the roll off | `P::AI_contactRoll` |
| `getContactDelay` | each contact | Yes | Lengthens the wait before the same contact again | `P::AI_doDiplo` |
| `getMemoryAttitudePercent` positive affection | Positive Memory Affections | No | Raises the attitude a remembered good deed gives | `P::AI_getMemoryAttitude` |
| `getMemoryAttitudePercent` positive resentment | hidden | Yes | Makes the resentment of a good deed smaller, as it is negative | `P::AI_getMemoryAttitude` |
| `getMemoryAttitudePercent` negative affection | hidden | No | Raises the attitude a harmful deed gives, for a modmod's positive values | `P::AI_getMemoryAttitude` |
| `getMemoryAttitudePercent` negative resentment | Negative Memory Resentments | Yes | Makes the resentment of a harmful deed smaller, as it is negative | `P::AI_getMemoryAttitude` |
| `getMemoryDecayRand` | each memory | No | Slows the memory's decay, which rolls the memory's count in rand, or 1 in rand for the two tech-trade memories, adjusted for game speed; 0 or less means no random decay | `P::AI_doCounter` |

The audit also found weaknesses that a flag cannot fix, which are left as they are and listed here as a reference ([KI#1126.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1126.2)):

- Contacts blend the rand's score at 80% with the delay's at 20%, which can rank a leader who contacts much more often below one who contacts less: with two leaders, rand 1 with delay 100 scores 80 against 20 for rand 2 with delay 1.
- A disabled contact still enters the minimum and maximum that other leaders are ranked between, and when all leaders have it disabled it shows 50.
- A negative contact delay counts as "never contacts" in the panel, but the DLL has no such rule: it scales the delay and asserts that the timer is not negative.
- A memory whose attitude percent is 0 still gets a score from its decay alone, which makes up 20% of the combined score before the final normalization, so a memory with no effect can even display 100.
- Lost W AC (`iLostWarAttitudeChange`) has no effect: its only reader, `CvPlayerAI::AI_getLostWarAttitude`, is inside `#if 0`.
- An AD of 0 turns its buildup off, and a contact rand of 0 or less its roll, which a min-max score cannot show apart from a merely low value.

Audited on 2026-12-05 at the user's request, with the help of Codex (GPT-6.2-Sol), which traced every field in the DLL, and Claude Code Opus 5.5, which checked the two flips in the DLL, wrote these tables and the CI check, thanks.

## As a player (i.e. only if you want to play), what you need to know and do

Note: as a player, you don't have/need to know or do anything, everything works as is.

What these columns and symbols mean is explained here in [README_AI_Personality_Panel.md#displaying-the-ai-attributes-in-the-ai-personality-panel-and-how-to-read-the-tablespanels](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#displaying-the-ai-attributes-in-the-ai-personality-panel-and-how-to-read-the-tablespanels).

If you want to know the code though, it is in Sevopedia Leader py file, [/Assets/Python/Contrib/Sevopedia/SevoPediaLeader.py](/Assets/Python/Contrib/Sevopedia/SevoPediaLeader.py), as well as some helper files, that are as of now only[/Assets/Python/Contrib/Sevopedia/_sevopedia_helpers.py](/Assets/Python/Contrib/Sevopedia/_sevopedia_helpers.py) and [/Assets/Python/Contrib/Sevopedia/ai_utils_shared_with_civ4.py](/Assets/Python/Contrib/Sevopedia/ai_utils_shared_with_civ4.py)

## Displaying the AI attributes in the AI Personality Panel and how to read the tables/panels

Update (2026-12-05): the panel's EXPAND, above its right column, shows every category and row over the whole page, in as many columns as fit, where the three columns run past the page's bottom at 1920 x 1080; see [KI#1126](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1126).

Finally, the last main point to know regarding this AI personality panel is the display. We separate ai attributes by categories such as "War Strategy", "Core Personality", etc for easier read and clarity or other things etc. There are currently 3 panels, containing each:

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.806_sevopedia_mods_info_legend%20(2).JPG" alt="1.806_sevopedia_mods_info_legend (2).JPG" width="250"></img>

- first column: "label", a shortened or full descriptive text, like/such as "T.W Likely" (a shortened explanation of what iMaxWarRand means ingame), as said earlier.
  - This column contains the raw value too, for exhaustiveness, for example "T.W Likely (50)" for moctezuma, 50 is the raw value, or "T.W Likely (400)" for Gandhi, 400 is the raw value, for raw ai attributes.
  - For aggregated ai attributes, like contact probs, positive and negative memory resentments and affections, etc, the raw value is also displayed, but since there are many components (raw values) used to calculate the aggregated ai attribute, we instead display each of them "/" separated, for example for gandhi in the negative memory resentment category, the "D.W on FR (-200/120)" line shows that Gandhi has a raw ai attribute memory attitude percent of -200 (i.e. Gandhi resents quite strongly you declaring war on his friends) and a memory decay of 120.
  - And for Moctezuma, for the same "D.W on Fr" negative memory resentment, Moctezuma does not resent as much (memory attitude percent of -100, and memory decay same though of 120 (currently btw decays are same among all leaders (in civ4/advciv and thus advciv-sas too), not ideal but maybe functional))
- second column: the normalized score is displayed.
  - As we explained before at the ranking calculation part, these scores are normalized, which means score is minimum 0 and maximum 100.
  - Sometimes all leaders will have 50 (if same value among all leaders, happens sometimes in civ4 not ideal), and else leaders are ranked gradually from 0 (worse performer for better or worse) to 100 (best performer.
  - Moctezuma performs good at war attributes, and gandhi good at peace attributes, for example).
  - Note that this code is entirely dynamic, you can add more leaders and they'll get the new values and participate and possibly completely upset the best/worse performers ranking depending on their values (if they are different from current leaders ones, and how much), and you could also additionally tweak the existing leaders xml values.
  - (If you think for example the roman leaders underperform in war, you may tweak their xml.
  - As for aggregated ai attributes, they also display normalized scores, but since they are already normalized at their creation by definition, before leaders_data.py is (has finished being) generated), they are still displayed as normalized scores (min 0, max 100, unless all leaders have an equal score/value then all leaders get 50), but since they are already normalized, they are not re-normalized during caching and Sevopedia Leader computation.
  - In short, they can be interpreted similarly as raw ai attributes.
- third column: scale, this is an indicative display, raw ai attributes and aggregated ai attributes are graded graphically 10 by 10 with a symbol, but raw ai attributes use a "+" symbol, while ai aggregated symbols use a "#" symbol (trying to be visually clear while also civ4-compatible).
  - So for example maxwarrand 400 gandhi has a score of 0 normalized among all leaders (it is highest score i.e Gandhi is the least war-like leader(s (if others have a value of 400 too))) so his scale is "" (no symbol), while moctezuma has a warrand of 50, score 100 among all leaders (very war-like (in a "T.W war Likely" way highest leader(s (if other have same value of 50))), so his scale is "++++++++++".
    - Correction (2026-12-05): this example first gave Gandhi "++++++++++" and Moctezuma "", the other way round; the panel draws one symbol per 10 points of score. The score places a leader between the lowest and highest leader, as 0 and 100, so it is not a percentile either, as the example also said.
  - Aggregated ai attributes follow a similar logic, so for example for the contact offer probabilities ai aggregated attribute, shaka has a "Tr Tech (30/5)" score of 79, meanings he is likely, relatively to all leaders, to contact you for a tech trade offer, and 79 is a bit short of 80 but still 7 scales/symbols so he will be "#######".
  - If the value is 50 sharp, for raw ai attributes or ai aggregated attributes, the symbol will also be "+++++" or "#####".
  - This is especially important because the last symbol is "=====", which only happens if, for both raw ai attributes and ai aggregated attributes, if all leaders have strictly the same raw value for this attribute aggregated or raw is same in this case functionally, i.e. they'll both get an equal scale symbol, and precisely 5 scales, also all leaders will scale 50.
  - So 50 "+++++", 50 "#####", and 50 "=====" all have different meanings, one being respectively only for raw ai attributes scoring of said leader, the other of similarly same ai aggregated value of said leader, while the last being the display of an equal value among all leaders for an easier read as chatgpt (see [Authors](/README.md#authors) for details) advised me indeed, nice suggestion :)

## Notes about performance optimization of the AI Personality panel caching

Screenshots about this part of the readme are in this [google drive link folder](https://drive.google.com/drive/folders/1D8RIy6iqkADMXtCl1VuWkEInrpqtIzrU?usp=sharing) with screenshots for details or example of how we me and chatgpt implemented it together even though i skipped some prompts where i feel its response was not adequate or i mean correct or optimal or as i wanted, but it did help me lot.

I am very happy that the AI Personality panel is coded in a way that i find is very efficient and performant.

Even though i should say first that i am not an expert in this topic or too knowledgeable about these, i believe still and also thanks to the help of chatgpt i could do this as well thanks a lot, that the system is very efficient in terms of memory consumption and load times in particular.

For example, we store almost all data as cached precomputed tuples (in [SevoPediaLeaderCachePredumped.py](/Assets/Python/Contrib/Sevopedia/SevoPediaLeaderCachePredumped.py)), and if there are strings it is almost only byte strings not unicode strings.

At leader selection, there is barely anything left to do except unpack and display as is fully precomputed display with their label, normalized value, and scale.

We also do not cache at module load, and we do not cache at all if we never click at the Leaders category in Sevopedia, but we load the precomputed cache before any leader is selected, and we don't reload cache even if Sevopedia is closed or a save file loaded during the entire game session (i.e. until game is exited).

The little extra bonus is for example at least is the one that comes to my mind only we load the cache in Sevopedia Main's placeLeaders only after the item list is built (i.e. all leaders ist is loaded in items list), therefore no visual hang theoritecally (or theoritically?

May have to check if i want) of having a small theoretical lag (didn't test but i assume maybe caching may generate a micro lag that would be visible for the user on Leaders category's click), but/however after list is loaded, there is some delay until the user clicks on/selects desired leader to display, so this is perfect time to smoothly load the precomputed cache silently without it being visible in terms of performance because nothing else is changing, if such a lag even exists as i didn't check or test but i assume and find this design more plasant.

Using a function call gives us also more control than hardcoded code in Sevopedia leader and i really like this part as well so we know when and why we build it and can selectively not do so as needed wanted, i really like this design efficient and smart even though should not be of me to say and perhaps can still be improved, but i believe it is quite efficient as it is in general, even though it could still be improved though, i like as it is as of now.

This is also very nice because now in VS Code in Sevopedia leader we can also "unwrap" or rather "wrap" maybe i mean "undevelop" the function i don't know how to explain but click on the arrow at left of function name at line number, and we compress=hide all this caching code very nicely to directly and only read the Sevopedia leader remaining code we want so i hadn't planned it as such but is very nice side effect.

Also, loading the precache rather than pre-caching and recomputing at each civ4 game launch, has the advantage for players that they don't need to always recompute these values that do not change on their end, and rarely so even for modders, every time they start civ4.

Plus, as the AI Personality Panel is purely only a UI feature, no need to spend so much computation on it, only fetch the precomputed result directly rather.

Also, this should scale better computationally so it is cheaper (calculate the max among more leaders or with more xml attributes would be more than linearily more expensive if i'm not mistaken, vs just fetching the precomputed value for say Leader number 150 in a heavy mod if not more). So the burden to update it is on the modder.

Because of these and perhaps other related or other things or not, i believe this is a very very efficient design. Please look at Sevopedia leader's code for details and the tiny bits in this case in Sevopedia main as well for the time where we load the precomputed cache and the flag to not reload the cache.

Note: technically should be in modding resources but fits also here as well so duplicated this entry of the doc with a link there to this.

Update: since then the computing the values logic from sevopedia leader to [SevoPediaLeaderAIPValues.py](/Assets/Python/Contrib/Sevopedia/SevoPediaLeaderAIPValues.py) so it is tidier.

## If you want to mod

If you modify leader XML values or shared AIP display logic, the predumped cache may need to be refreshed. The current preferred path is:

1. Let CI check it automatically on commit/PR, or run [`build/runtime/aip_predump_values.py`](/.github/workflows/build/runtime/aip_predump_values.py) locally. A failure usually means the committed predump no longer matches the XML/shared AIP logic.
2. Let the [`Refresh AIP predump cache`](/.github/workflows/runtime-aip-predump-refresh.yml) workflow handle it from GitHub when possible. It runs automatically after pushes to known AIP dependency files and can also be started manually from the Actions tab; if the generated predump changes, it opens/updates a bot PR containing only `SevoPediaLeaderCachePredumped.py`.
3. To refresh locally without launching Civ4, run `python .github/workflows/build/runtime/aip_predump_values.py --write`, review the diff, and rerun the checker. The generated file has no timestamp, so no-op `--write` runs stay byte-identical when cache data is unchanged instead of producing false diffs.
4. Manual fallback: set `SAS_SEVO_LEADER_AI_CACHE_USE_PREDUMPED = 0` and `SAS_SEVO_LEADER_AI_CACHE_DUMP_TO_LOG = 1`, open the Leaders / AI Personality panel once, copy the generated `PythonDbg.log` block into `SevoPediaLeaderCachePredumped.py`, restore the defaults, and rerun `aip_predump_values.py`.

This means ordinary player builds stay fast by loading the predumped cache, while modders/LLMs get automatic stale-cache detection, bot-assisted predump refreshes, and a normal outside-Civ4 local refresh path.

During development, the full-tuple checker caught 394 stale label entries, including labels like `Build Unit (52)` that were missing the updated `%` text (`Build Unit % (52)`); write mode can now refresh that kind of drift without relying only on the old manual PythonDbg.log copy path.

## Note about some ai attributes being ignored

Some AI attributes (raw or aggregated if i were to make them anyways (maybe, not guaranteed, may or may not indeed too, etc anyways)) are not in the data, either because ai panel is incomplete yet (see below in the [Currently unfinished (todo)](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#currently-unfinished-todo)), or because i have assessed that these are not used anymore in AdvCiv (i may have forgotten some or not, but for example iLoveOfPeace XML AI attribute is not used anymore in AdvCiv if i'm not mistaken, as shown in this code comment for example from [CIV4LeaderHeadInfos.xml](/Assets/XML/Civilizations/CIV4LeaderHeadInfos.xml) (adapt if you don't use the Steam version of Civ4 (and by extension of AdvCiv-SAS etc anyways...)):

```xml
			<!-- advc.104: No AdvCiv leader uses this; for mod-mods maybe. See
				 UWAI_WEIGHT_LOVE_OF_PEACE in AI_Variables_GlobalDefines.xml.
				 Also reduces war utility counted for "greed". -->
			<iLoveOfPeace>0</iLoveOfPeace>
```

And since our mod AdvCiv-SAS is based on AdvCiv, we don't use it by extension anyways.
)

## Currently unfinished (todo)

Currently, again as of me now writing this doc, there are a few attributes missing from the table, such as:

- Attitude changes +/- limits +/- divisors aggregation (may aggregate them too for easier read), or move some of them in (other categories (like "core personality, etc))
- improvements (would be nice if i could (we? with chatgpt)) also display leader preferences for which improvements (such values exist in xml), for example some leaders prefer mines, others farms etc, with their scale and before that normalized score too (plus raw value in label too ideally) would be even nicer, but there are many improvements, would need to find a way to compact the view, perhaps only showing values > 0.
- unitais (which ai leaders build for example more ai settle units, or more ai sea explore units for example if i'm not mistaken, etc.) with scales and normalized score(s) (before that) and ranking (as thus if that is a word/expression anyways) would be very nice too, perhaps in a compact way like for improvements, especially if some room is freed somewhere in the panel (or writing under the panel xd.. works too maybe indeed)

## Note about the value of 0 not always being 0, and a value > 0 sometimes being 0

About this (improvements), last thing at least as of now if not always or not anyways to know/pay attention to ideally, is that sometimes normalized values/(i.e.)scores(/ranking among all leaders) is 0, but it does not (always indicate no behaviour), and vice versa (a normalized score > 0 does not always indicate the existence of a behaviour).

For example the flavor "espionage" has a raw value of 0 (no default espionage for all leaders), but the score is 50 since is equal among all leaders. However, default is no espionage flavor even though 50 > 0.

Similarly, and in a vice-versa (or versa-vice? but anyways...) way etc anyways, for example for moctezuma, in negative memory resentments the "Nuked Fr (-100/80); 0; " line does not mean that moctezuma does not care at all if you nuke his friends (he has a -100 raw value of attitude percent thing etc anyways so it does affect him a bit negatively), however (rather) that relatively to all leaders, he is the one(or among the ones if others have exactly (-100/80) or a combination of memory attitude percent thing etc anyways + decay that gives a final score exactly equal to the final score given by -100/80 etc anyways) that cares the less among all leaders if you nuke his friends, but does not mean that he does not care at all, nor that he cares a little too, if least caring was -1000 for example or -1500, he would still care a lot but care less than all other leaders (except those with same final score before normalizing) anyways.

These are exceptions but hopefully help the read being clearer anyways.

In some cases too, (when) we parse attitudes (we do not always) (cautious as a number (0 here in AdvCiv-SAS anyways) when we want to use attitudes thresholds and rank and compare them), so 0 in raw value of, for example in offer refuse attitude thresholds category, at the line "Strategic Bonus (0); 50; +++++", for moctezuma means that moctezuma needs to be at least more than cautious to consider (or being able to agree) any strategic bonus (ressource) trade you want with him,, here again 0 is not the absence of a value, but a specific value.

Except from this exception and a few others like distribution shifting if range is say -20 to +39 then 0 is just -20 as (i.e. because etc anyways) we shift to 0 (always the minimum after shifting) as part of our normalization process (see normalize_to_100 in [/Assets/Python/Contrib/Sevopedia/ai_utils_shared_with_civ4.py](/Assets/Python/Contrib/Sevopedia/ai_utils_shared_with_civ4.py) for details again), generally raw values, or scores more often even, can be interpreted in terms of lower to higher, but not always, however in most cases yes in such a way.

note: an older system exists, but is now deprecated and removed from code base, you may find it somewhere in older commits todo add link, which is/was called "ai aggregates".

It is/was not the same as aggregated ai attributes, as the ai aggregates are/were an older system that combined any kind of ai attributes more freely to derive correlations or rather behavorial tendencies from their combination (for example "conqueror", "pacifist", "insular researcher"), was less accurate and harder to maintain than simply displaying raw ai attributes or (their) straightforwardedly aggregating(aggregation) them when they are composed of several "components" (like memory decays, memory rands, for memory attributes, etc.)
