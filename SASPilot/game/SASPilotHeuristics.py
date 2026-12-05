# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotHeuristics: every value SASPilot assumes rather than reads from the game, in one place: judgment thresholds, ranges, reply caps and a timeout.
# Why (the user, 2026-11-29): such guesses sat as constants and bare numbers across the command modules, where a modmod or a rule change could leave them wrong unseen, and no one could see at a glance what SASPilot assumes. The game's own values are read from the game instead: the city work area through NUM_CITY_PLOTS and getCityPlotIndex, the screens' rules through their collectors, promotion healing through CyUnit.promotionHeal.
# So a value belongs here only when the game has no figure for it. Each says what it is, its unit, why that value (or that it was a first guess, never measured), and what changing it does.
# Not here: format versions (SNAPSHOT_FORMAT), MAX_HEAL_TURNS (the DLL's own "never heals" sentinel), and the error buffer's 400 lines, kept inside _ErrorTee as that class must not read module globals across a reload.
# The core reloads this file when it changes, as the command modules, and keeps the last good values if an edit fails to load. Read as saspilot._heuristics().NAME.
# ci_pure_module: only plain values, which CI checks; the core reads the file as text, each line a comment or NAME = integer, so an edit cannot run code, and the file stays a list to read. (Claude code Opus 5.5 + GPT-6.2-Sol) -->


# <!-- custom: Culture (Claude code Opus 5.5) -->

# <!-- custom: A rival's culture share on a plot, as a percent of ours, from which the plot counts as under pressure ('culture detail=pressure', the borderPressure reminder). A first guess, never measured; the site AI's SAS_SITE_CULT_PRESSURE_HARD is also 70 but measures distance to a rival city, another scale. Lower flags more plots sooner. (Claude code Opus 5.5) -->
CULTURE_PRESSURE_PCT = 70


# <!-- custom: City sites and expansion (Claude code Opus 5.5) -->

# <!-- custom: Total yield (food + hammers + commerce) from which a plot without a bonus counts as strong when two cities share it: Dublin's Fish (5/0/1) is strong, plain coast (1/0/2) and grassland (2/0/0) are not.
# Also the borderPressure filter. (Claude code Opus 5.5) -->
SHARED_STRONG_YIELD = 4

# <!-- custom: The city size a site's natural food is checked against ('plansites' foodAtSize, with this size as foodSize): mid-game size, before health and happiness cap most cities.
# Raising it judges sites for larger cities. (Claude code Opus 5.5) -->
SITE_FOOD_SIZE = 6

# <!-- custom: Plots a rival city may be farther from a site than our nearest city for the site to still count as contested. (Claude code Opus 5.5) -->
SITE_CONTEST_MARGIN = 2

# <!-- custom: Plots from our nearest city within which a new city can be held: units reach it in a few turns. (Claude code Opus 5.5) -->
SITE_HOLD_DISTANCE = 6

# <!-- custom: Plots from our nearest government centre beyond which an uncontested site waits until the ring around the capital is filled. (Claude code Opus 5.5) -->
SITE_RADIAL_DISTANCE = 8

# <!-- custom: Unknown plots in a site's radius from which the site is to be scouted before it is judged. (Claude code Opus 5.5) -->
SITE_SCOUT_UNKNOWN = 4

# <!-- custom: Sites the sitesChanged reminder follows, best by found value. (Claude code Opus 5.5) -->
SITES_FOLLOWED = 12

# <!-- custom: Unowned land plots on our landmass from which 'geography' speaks of room to settle: a 3x3 block, as at turn 120 of the SAS48 islands save a single unowned plot was called room. (Claude code Opus 5.5) -->
ROOM_TO_SETTLE_PLOTS = 9

# <!-- custom: Natural food plus hammers from which a known land plot counts as good land in 'directions': a plot that pays for working it. (Claude code Opus 5.5) -->
GOOD_LAND_FOOD_PRODUCTION = 2

# <!-- custom: The radius 'directions' looks around a city when none is given. (Claude code Opus 5.5) -->
DIRECTIONS_RADIUS = 12


# <!-- custom: Exploration (Claude code Opus 5.5) -->

# <!-- custom: Far targets 'scout' gives: the nearest known land bordering the unknown. (Claude code Opus 5.5) -->
SCOUT_FRONTIER_TARGETS = 6

# <!-- custom: Plots from a scouting step within which a seen enemy or animal is listed beside that step. (Claude code Opus 5.5) -->
SCOUT_ENEMY_NEAR = 2

# <!-- custom: Rows from the north or south edge of a map that does not wrap there within which a reachable target is marked nearMapEdge: at turn 78 of the islands replay (2026-11-15) the boat went round by the north, where the ice and the edge end the way. (Claude code Opus 5.5) -->
MAP_EDGE_ROWS = 4

# <!-- custom: Plots from a city within which unknown land still matters for the empire's shape: the next sites and the threats that could reach us lie there. (Claude code Opus 5.5) -->
HOME_UNKNOWN_RADIUS = 6

# <!-- custom: The most fog-busting posts the fogBusting reminder proposes at once. (Claude code Opus 5.5) -->
FOG_POSTS_SHOWN = 8


# <!-- custom: Military (Claude code Opus 5.5) -->

# <!-- custom: A seen enemy counts as a threat to a unit when it would win an attack on it with more than this chance (per mille)... (Claude code Opus 5.5) -->
THREAT_THEY_WIN_PER_MILLE = 500

# <!-- custom: ...or when our unit could attack it but would win with less than this chance (per mille). (Claude code Opus 5.5) -->
THREAT_WE_WIN_PER_MILLE = 700

# <!-- custom: Percent of its hit points lost from which a unit outside our borders is reminded to heal, as a share of maxHitPoints rather than points, which assumed the usual 100 (Codex's review): the scout that fought on at 15 HP and died at turn 35 of the turn-0 game (2026-11-14). (Claude code Opus 5.5) -->
WOUNDED_DAMAGE_PCT = 30

# <!-- custom: Plots around a wounded unit searched for a better place to heal. (Claude code Opus 5.5) -->
HEAL_SEARCH_RADIUS = 4

# <!-- custom: Plots around a city site within which a Settler's guard is looked for. (Claude code Opus 5.5) -->
FOUND_GUARD_RADIUS = 3

# <!-- custom: Plots from a city within which a seen rival city makes its only defender stay home. (Claude code Opus 5.5) -->
GARRISON_RIVAL_RANGE = 8

# <!-- custom: Plots around a city of ours within which enemy units in sight are listed (the enemiesNear reminder).
# A first guess: 4 plots are two turns for most land units. (Claude code Opus 5.5) -->
ENEMIES_NEAR_CITY_PLOTS = 4

# <!-- custom: Plots around an idle garrison within which threats are counted. (Claude code Opus 5.5) -->
IDLE_GARRISON_THREAT_PLOTS = 4

# <!-- custom: Plots between our cities and a rival's within which 'relations' counts the rival's city as near. (Claude code Opus 5.5) -->
RIVAL_CITY_NEAR_DISTANCE = 10


# <!-- custom: Cities (Claude code Opus 5.5) -->

# <!-- custom: Hammers a turn below which a city's production is named as a concern: at turn 54 of the 2026-11-19 validation run Dublin made 2, so each Archer took 13 turns. (Claude code Opus 5.5) -->
LOW_PRODUCTION_HAMMERS = 3

# <!-- custom: Hammers from which an unworked tile is named to a city low in production. (Claude code Opus 5.5) -->
IDLE_TILE_HAMMERS = 2

# <!-- custom: Faces of happiness or health to spare at or under which a city counts as needing more. (Claude code Opus 5.5) -->
ROAD_NEED_MARGIN = 1

# <!-- custom: Turns of growth a food-as-production build may cost before the foodProductionTiming reminder speaks; beyond that, growing first delays the build more than it gains. (Claude code Opus 5.5) -->
FOOD_PRODUCTION_GROW_TURNS = 2

# <!-- custom: Turns within which a whipped citizen regrows for the whip check to call the city food-rich. (Claude code Opus 5.5) -->
WHIP_REGROW_TURNS = 6

# <!-- custom: Workers per city, less WORKERS_LESS, that the expansionSupport reminder aims for: 2N - 1, the user's rule of thumb. (Claude code Opus 5.5) -->
WORKERS_PER_CITY = 2
WORKERS_LESS = 1


# <!-- custom: Reply sizes and timing (Claude code Opus 5.5) -->

# <!-- custom: Single swaps of a worked plot for a free one that 'citizens' shows, for the build and for growth. (Claude code Opus 5.5) -->
SWAPS_SHOWN = 6
SWAPS_SHOWN_GROWTH = 3

# <!-- custom: Cases a tech's needs list shows before counting the rest. (Claude code Opus 5.5) -->
MEETS_NEEDS_SHOWN = 3

# <!-- custom: Plots around the selected unit, the open city or the capital that 'plots' and 'grid' give when no area is named.
# The user's choice, as radius= widens it. (Claude code Opus 5.5) -->
NEARBY_PLOTS = 3

# <!-- custom: The most messages one reply's news carries; 'messages' gives them all. (Claude code Opus 5.5) -->
MESSAGES_SHOWN = 20

# <!-- custom: Items a diplomacy offer lists before a "truncated" entry; 'reply' refuses such a screen, as a change past the limit would not show in its comparison (Codex's review). (Claude code Opus 5.5) -->
DIPLO_OFFER_MAX_ITEMS = 64

# <!-- custom: Seconds 'contact' waits for the diplomacy screen to open, timed with time.clock(), as Direct3D's single-precision FPU makes time.time() move in 128-second steps inside Civ4. See KI#1093. (Claude code Opus 5.5) -->
CONTACT_PENDING_SECONDS = 10
