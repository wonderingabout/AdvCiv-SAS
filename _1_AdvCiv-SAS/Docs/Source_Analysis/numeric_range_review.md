# Numeric Range and Economy Overflow Review

## Menu

- [Status and scope](#status-and-scope)
- [Main conclusions](#main-conclusions)
- [Current representations](#current-representations)
- [Confirmed arithmetic hazards](#confirmed-arithmetic-hazards)
  - [City final commerce multiplication](#city-final-commerce-multiplication)
  - [Additional-commerce helpers](#additional-commerce-helpers)
- [Compact serialized storage](#compact-serialized-storage)
  - [City yield and commerce components](#city-yield-and-commerce-components)
  - [Player whole-commerce cache](#player-whole-commerce-cache)
- [Other reviewed arithmetic](#other-reviewed-arithmetic)
  - [Production](#production)
  - [Research](#research)
  - [Culture](#culture)
- [Runtime evidence](#runtime-evidence)
- [External C2C comparison](#external-c2c-comparison)
- [Related SAS precedents](#related-sas-precedents)
- [Recommended repair order](#recommended-repair-order)
- [Deferred wider audit](#deferred-wider-audit)
- [Update 2026-11-30: repairs and comparison](#update-2026-11-30-repairs-and-comparison)

## Status and scope

This is a read-only numeric-range audit of AdvCiv-SAS practical 6691 (`1629edc69a023bebc5ec8f1f47dc603087551e76`) using the 2026-10-27 13:48:33 light-source snapshot and the supplied 2026-10-27 runtime logs. It does **not** widen serialized fields or change gameplay arithmetic.

The immediate trigger was the reminder that a logged 32-bit `INT_MAX` does not establish the usable range of every gameplay field. [`EnumMap.h`](/CvGameCoreDLL/EnumMap.h) deliberately compacts many values to `char` or `short`, some city commerce values use times-100 precision, and several formulas multiply before dividing back to gameplay units.

The audit therefore distinguishes four separate questions:

- What type actually stores the value?
- What units or fixed-point scale does that type represent?
- Can an intermediate expression overflow before the final value is stored?
- Would widening the storage alter save serialization?

The focus is large-economy modding and related city/player output paths. Narrow counters elsewhere in the DLL were sampled for analogous risks, but this is not a claim that every `char`/`short` member is defective or should become `int`.

## Main conclusions

1. **A concrete current-SAS city-commerce arithmetic hazard exists independently of compact storage.**
   - `CvCity::updateCommerce` multiplies a times-100 base commerce value by a percentage modifier in signed 32-bit `int` before dividing by 100.
   - The multiplication reaches `INT_MAX` when the resulting displayed city commerce is about **214,748**, matching the scale reported externally by C2C issue #1604.
   - A future repair can use a wider intermediate without changing serialized field widths.
2. **The same multiply-before-divide pattern exists in additional-commerce preview/value helpers.** `getAdditionalCommerceTimes100ByBuilding` and `getAdditionalCommerceTimes100BySpecialist` can overflow their `int` products at similarly extreme values, even though they do not store the city's main commerce rate.
3. **City component maps have real signed-16-bit ceilings.** `YieldTotalMap` and `CommerceTotalMap` are backed by `short`; release builds normally compact through a cast rather than a checked conversion. Individual stored components therefore cannot safely represent arbitrary large modded values above the signed-short range.
4. **The player-wide whole-commerce cache is also signed-short-backed.** `CvPlayer::m_aiCommerceRate` stores whole units in `EagerEnumMap<CommerceTypes,int,short>`, so a player-wide commerce type rate above 32,767 cannot be represented safely there even though `m_aiCommerceRateTimes100` is full-width `int`.
5. **Those compact maps are serialized in their compact representation.** Widening them is not equivalent to changing a temporary local variable; it changes save-format representation and requires an explicit compatibility/versioning decision. This is especially important while current saves remain useful for pending AI comparisons.
6. **Production inventories are not subject to the same short ceiling.** Project, building and unit production stores use full `int`. Production and research still contain multiply-before-divide expressions that can overflow at sufficiently extreme values, but the supplied runtime evidence is far from those ranges.
7. **The supplied game does not demonstrate any overflow.** Current observed city/player economy values are orders of magnitude below the identified boundaries. The audit establishes source-level limits and hazards, not a reproduced SAS gameplay failure.

## Current representations

| Value family | Current representation | Units / practical range concern | Save impact if widened |
| --- | --- | --- | --- |
| City base/trade/corporation/extra-specialist yields | `YieldTotalMap` -> compact `short` | Individual stored component is signed-16-bit-backed; nonnegative gameplay values above 32,767 are not safely representable | Yes |
| City building/specialist/religion/corporation commerce | `CommerceTotalMap` -> compact `short` | Individual stored component is signed-16-bit-backed | Yes |
| City commerce-rate modifiers | `CommercePercentMap` -> compact `short` | Percentage values have a signed-16-bit compact representation; current normal values are far smaller | Yes |
| City final commerce rate | `EagerEnumMap<CommerceTypes,int>` | Stored at times-100 precision in full `int`; displayed storage scale is roughly 21.47 million before the stored `int` itself reaches `INT_MAX`, but intermediate arithmetic can fail much earlier | Yes, if storage width changed; no, for arithmetic-only intermediate repair |
| Player summed commerce rate, times 100 | `EagerEnumMap<CommerceTypes,int>` | Full 32-bit `int` | Yes, if changed |
| Player summed commerce rate, whole units | `EagerEnumMap<CommerceTypes,int,short>` | Signed-short-backed whole rate; 32,767 is the positive representation ceiling | Yes |
| City culture by player | `EagerEnumMap<PlayerTypes,int>` | Times-100 culture in full `int`; approximately 21,474,836 displayed culture before the stored value itself reaches `INT_MAX` | Yes, if changed |
| Project/building/unit production | `ListEnumMap<...,int>` | Full 32-bit `int` | Yes, if changed |
| Player research overflow / team research progress | Full `int` fields/maps | No short ceiling, but multiplication intermediates remain relevant at extreme values | Yes, if stored types changed; no, for arithmetic-only intermediate repair |

[`EnumMap.h`](/CvGameCoreDLL/EnumMap.h) defines `YieldPercentMap` and `CommercePercentMap` with compact `short` values and aliases them as `YieldTotalMap` and `CommerceTotalMap`. Its normal `_compact` path is a C-style cast unless `ENUM_MAP_EXTRA_ASSERTS` is enabled. The extra-assert define is not enabled in the current source, so release behavior does not provide a range check before narrowing.

The same enum-map implementation serializes the compact value array. For an `ArrayEnumMap<..., int, short>`, the persisted representation is therefore the `short` array, not an abstract full-width `int` API. Changing the compact type changes the bytes written/read and cannot be treated as a save-neutral optimization.

## Confirmed arithmetic hazards

### City final commerce multiplication

[`CvCity::updateCommerce`](/CvGameCoreDLL/CvCity.cpp) currently computes the main commerce contribution as:

```cpp
(getBaseCommerceRateTimes100(eCommerce) *
        getTotalCommerceRateModifier(eCommerce)) / 100
```

Both operands and the multiplication are signed 32-bit `int`. `getBaseCommerceRateTimes100` is already at times-100 precision, while the modifier uses `100` for 100%.

For positive values, the multiplication is safe only while:

```text
baseCommerceTimes100 * modifier <= 2,147,483,647
```

Because the final stored rate remains times 100, this implies a strikingly stable final displayed-output boundary:

```text
maximum displayed final commerce before the multiplication reaches INT_MAX
~= INT_MAX / 10,000
~= 214,748.36
```

The base-commerce amount required to reach that same final-output boundary depends on the modifier:

| Total modifier | Maximum base commerce before multiplication exceeds `INT_MAX` |
| ---: | ---: |
| 100% | 214,748.36 |
| 200% | 107,374.18 |
| 235% | 91,382.28 |
| 275% | 78,090.31 |
| 300% | 71,582.78 |
| 315% | 68,174.08 |

The 235%, 275%, 300% and 315% examples correspond to modifier magnitudes actually observed in the supplied logs; the observed base/output values themselves were nowhere near the thresholds.

Signed overflow in C++ is not a supported wraparound contract. A later repair should therefore widen the **intermediate** multiplication (for example to a 64-bit integer), perform the division at that width and then decide explicitly how to handle a result that itself cannot fit the destination `int`.

The second term in `updateCommerce`, `getYieldRate(YIELD_PRODUCTION) * getProductionToCommerceModifier(eCommerce)`, also multiplies two `int` values. It does not have the times-100-times-percent shape above and therefore reaches the 32-bit boundary at a much larger displayed contribution, but it belongs to the same arithmetic review family.

### Additional-commerce helpers

The building and specialist preview/value helpers also multiply potentially large rates/modifiers before division:

```cpp
((iModifier + iExtraModifier) *
        (100 * iExtraRate + iRateTimes100) / 100)
        - (iModifier * iRateTimes100 / 100)
```

and:

```cpp
(iModifier * (100 * iExtraRate + iRateTimes100) / 100) -
        (iModifier * iRateTimes100 / 100)
```

These are not the authoritative city-rate store, but overflow here can still corrupt building/specialist valuation or UI/help calculations at the same large-economy scales. A future arithmetic-only repair should treat these together with `updateCommerce` so preview logic and real output do not diverge.

## Compact serialized storage

### City yield and commerce components

[`CvCity.h`](/CvGameCoreDLL/CvCity.h) uses `YieldTotalMap` for:

- `m_aiBaseYieldRate`
- `m_aiTradeYield`
- `m_aiCorporationYield`
- `m_aiExtraSpecialistYield`

and `CommerceTotalMap` for:

- `m_aiBuildingCommerce`
- `m_aiSpecialistCommerce`
- `m_aiReligionCommerce`
- `m_aiCorporationCommerce`

All of those compact through signed `short` storage. For example, `CvCity::setBaseYieldRate` accepts an `int`, checks only that the new value is nonnegative, and then stores it in the compact map. There is no current explicit upper-bound guard at 32,767.

This does **not** mean a city's total displayed yield or commerce is globally capped at 32,767. The compact fields are components that can be combined and modified later. It means an individual compact component cannot safely preserve an arbitrary value beyond the compact range.

The percentage maps are also `short`-backed. Their practical values are normally hundreds rather than tens of thousands, so they are a much lower current concern than absolute component totals.

### Player whole-commerce cache

[`CvPlayer.h`](/CvGameCoreDLL/CvPlayer.h) deliberately keeps two aggregate commerce caches:

```cpp
EagerEnumMap<CommerceTypes,int> m_aiCommerceRateTimes100;
EagerEnumMap<CommerceTypes,int,short> m_aiCommerceRate;
```

`CvPlayer::updateCommerceRates` sums/reads the full-width times-100 value, performs rounding redistribution, divides each result by 100, and stores the whole-unit rate into the short-backed map.

That creates a distinct range ceiling: a player-wide whole commerce type rate greater than 32,767 cannot be represented safely in `m_aiCommerceRate`, even if all individual city rates and the summed times-100 value still fit their own storage.

The local `aiError` map in the same function is also `short`-backed, but it stores only signed remainder values from modulo 100. Its intended range is therefore approximately -99 to +99 and it is not a problem merely because its type is narrow.

Both player aggregate maps are serialized. Widening `m_aiCommerceRate` would therefore need an explicit save-format plan rather than a direct type substitution while old comparison saves remain important.

## Other reviewed arithmetic

### Production

City project, building and unit production inventories are full-width `int`, so they do not share the compact short ceiling.

There are still arithmetic-only overflow opportunities in very large modded economies. Examples include:

- `CvCity::getProductionDifference`: `100 * (...)`, `(iRate + iFeatureProduction) * iModifier`, and `iOverflow * (100 + iProductionModifier)`.
- `CvCity::unmodifyOverflow`: `100 * iRawOverflow` before division.
- overflow-to-gold calculations that multiply stored overflow by a percentage before dividing.

These are valid future range-hardening candidates, but the supplied run's maximum `productionStored` was 1,838 and maximum `productionNeeded` was 1,880. No current practical proximity was observed.

### Research

Research progress and overflow use full-width `int`, but `CvPlayer::doResearch` contains the same general multiply-before-divide pattern:

```cpp
(100 * calculateResearchRate()) / modifier
```

and:

```cpp
(iIncomingOverflowUnmodified * iResearchModifier) / 100
```

The supplied logs reached `researchOverflow=84,171` and player `researchRate=1,948`, far from the 32-bit multiplication boundary for ordinary modifiers. These remain medium/low-priority large-mod safeguards rather than a reproduced SAS defect.

### Culture

City culture is stored at times-100 precision in a full-width `int` map, not a compact `short`. The largest supplied `ownerCultureTimes100` value was 4,612,529, or 46,125.29 displayed culture.

Culture formulas that multiply by 100 still deserve the same intermediate-width discipline at extreme values, but the current storage is materially different from the short-backed commerce/yield components. Prior SAS work has already fixed at least one culture-pressure multiplication overflow by widening its intermediate rather than widening unrelated stored state.

## Runtime evidence

The supplied `Logs(20261027-125040).zip` contains two SASGameRecord logs. Across their `GAME_RECORD_CITY` / `GAME_RECORD_PLAYER` snapshots, the following maxima were observed:

| Logged value | Maximum observed |
| --- | ---: |
| City snapshots examined | 614 |
| Player snapshots examined | 757 |
| City food | 51 |
| City production yield | 166 |
| City commerce yield | 156 |
| City gold rate | 282 |
| City research rate | 289 |
| City culture rate | 508 |
| City espionage rate | 334 |
| City gold modifier | 315% |
| City research modifier | 235% |
| City culture modifier | 275% |
| City espionage modifier | 300% |
| City production stored | 1,838 |
| City production needed | 1,880 |
| City owner culture times 100 | 4,612,529 |
| Player research rate | 1,948 |
| Player gold per turn | 2,001 |
| Player gold | 18,111 |
| Player cities | 27 |
| Player population | 343 |
| Player power | 11,868 |
| Player research overflow | 84,171 |

These records show that the tested game is comfortably inside all compact economy ranges discussed above. They do not prove that larger maps, longer games or modmods cannot reach the source-level boundaries.

The same telemetry records the process as 32-bit with `intMax=2147483647`. That is useful context for arithmetic intermediates, but it does not override the narrower `short`/`char` storage deliberately used by individual enum maps.

## External C2C comparison

[C2C issue #1604](https://github.com/caveman2cosmos/Caveman2Cosmos/issues/1604) reports that a city's science/culture/etc. output drops to zero somewhere between 210,000 and 220,000. The issue remains open and its discussion does not establish a root cause. A related [issue #1605](https://github.com/caveman2cosmos/Caveman2Cosmos/issues/1605) reports a national-culture hang but likewise provides no diagnosis.

The SAS source independently exposes a signed-32-bit multiplication boundary at approximately 214,748 displayed city commerce in `CvCity::updateCommerce`.

That numerical agreement is strong evidence that this inherited-style arithmetic deserves repair in SAS, but it is **not proof that current C2C fails for the same reason**.

C2C has diverged substantially from AdvCiv/BtS, and the external report alone cannot establish the implementation path.

The useful lesson is therefore local: the C2C report prompted an audit that found a real SAS arithmetic hazard at the same scale.

## Related SAS precedents

AdvCiv-SAS has already encountered several distinct numeric-range failure modes:

- **KI#304:** the found-value pipeline had largely moved to `int`, but the Python callback still narrowed results to `short`; large legal values could wrap. The repair completed the full-width pipeline rather than merely asserting the old range.
- **KI#552:** a full-width sponsored-war utility/bounty was compacted into signed-short storage. The repair saturates the compact value before storage so a large legal overpayment cannot wrap negative and erase the obligation.
- **KI#850:** a culture-pressure calculation required a wider arithmetic intermediate; the stored domain itself did not need blanket widening.
- **KI#892:** the pending real-population analysis distinguishes a wide destination/output from multiplication that can overflow before conversion/truncation.

These cases reinforce the audit rule: identify whether the failure is in **storage width, narrowing, scaling or intermediate arithmetic** before choosing the repair.

## Recommended repair order

No repair is applied by this review. When save-dependent AI comparisons no longer constrain the branch, the following order minimizes compatibility risk:

1. **Harden city commerce arithmetic first.** Use a 64-bit intermediate for the `getBaseCommerceRateTimes100 * modifier` path, then define/assert the behavior if the final times-100 result itself exceeds signed 32-bit range. Add boundary tests around approximately 214,748 displayed commerce and several modifiers.
2. **Harden the matching building/specialist preview arithmetic in the same change or immediately after.** Real output and estimated additional output should have the same numeric-domain assumptions.
3. **Audit player `m_aiCommerceRate` as a separate save-format decision.** Its 32,767 whole-rate ceiling is much lower than the city's full-width rate and may matter for huge empires/modmods. Because it is serialized, widening or removing/recomputing the cache needs a version/compatibility plan.
4. **Decide whether large-economy modding is intended to support individual city components above 32,767.** If yes, widening `YieldTotalMap` / `CommerceTotalMap` needs explicit save-format and memory-layout assessment rather than a blanket typedef change.
5. **Then review production/research multiply-before-divide expressions.** These can be made overflow-resistant independently of compact map widths, but current telemetry does not make them urgent.

Arithmetic-only fixes are save-layout-neutral but can still change gameplay in extreme states. They should therefore be tested separately rather than mixed into an AI-comparison commit merely because they do not change serialization.

## Deferred wider audit

A broad source scan finds many intentionally compact `char`/`short` counters beyond city economy: specialist counts, building counts/times, domain experience/modifiers, bonus counts, diplomacy values and other small-domain state. Some have obvious bounded semantics; others could become modmod limits if XML values or stacking rules are expanded dramatically.

This review does not recommend widening those fields pre-emptively. A useful continuation would classify each candidate by:

- intended logical maximum;
- whether callers clamp/assert before storage;
- whether release builds can narrow unchecked;
- whether the field is serialized;
- observed real-game maxima if telemetry exposes it;
- whether a wider intermediate is sufficient without changing stored representation.

That continuation should remain evidence-driven. A narrow type is not a defect by itself, just as `INT_MAX` in runtime metadata is not a guarantee that every gameplay quantity can safely approach 2.1 billion.

## Update 2026-11-30: repairs and comparison

This review, written by ChatGPT-5.6-Sol on 2026-10-27 and delivered as a ZIP outside the repository, was added here on 2026-11-30, its wording unchanged above this section, the first main conclusion's soft line breaks turned into sub-bullets and one C2C paragraph's into paragraph breaks, for the repository's Markdown checks; the user asked whether it had been read and compared with the implementation, which it had not been at first: the first attempt followed only a short summary in the agent's working notes.

- Its storage items 3 and 4 were widened first, together with [KI#915](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-915)'s building years, so saves would break once. Its caution about the memory layout held: three or four `int`s pass `EagerEnumMap`'s 8-byte inline limit (Codex's review).
- Read in full, it put the arithmetic first, and rightly: storage alone moved the first failure from 32,767 to the 214,748 computed here. SASPilot reproduced it live: base commerce 400,108 gave a capital -93,385 research.
- 64-bit intermediates for items 1 and 2 worked, but each step exposed another 32-bit product beyond this review's list (`getCommerceFromPercent`, `getYieldRate`, the player's running sum), and Codex's review of the result found the tooltip, the Culture Breakdown, the previews and the rounding still disagreeing.
- Since real SAS games peak around 300 commerce per city, as this review's runtime evidence shows, the user chose to keep the code simple: only KI#915's building years, a real bug in ordinary SAS games, was widened.
  - Storage and arithmetic stay as described above, documented as pending in [KI#915.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-915.2) with the reproduction, each step's result and what a coherent fix would need.
- Later the same day the storage items were taken up again on their own: the city yield and commerce totals and the player's commerce are plain `int` maps now, as BtS had them, so their 32,767 limit is gone, while the arithmetic described above stays; KI#915.2's last update records why, including the real peaks from 2,839 SASGameRecord logs (player research 5,696 per turn) and why the inline budget this review's storage concern suggested was not used.
- Also found while testing: one building's XML yield or commerce is stored in a `char`, so 200 gold reads -56 ([KI#915.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-915.3)).
