# T-1931 · On other whales, going to the depth of a companion that already hunts was not repeated

**Not repeated under the rule set before.** A whale that began a hunt while its companion was hunting went 15% of the way to the companion's depth (67 hunts, 10 dates, p = .059, limit .05).
**The size is the same as in the Gulf of California (+14%), but it rests on one date.** Without 16 August 2010, where the clocks are only nominal, +3% is left (p = .50).
**The margin means little either way.** It depends on which of the companion's hunts serve as chance: p runs from .046 (later ones only) to .45 (the one before and the one after). And a common drift of depth passes this kind of test, see [First down](../current/first-down.md). With 67 hunts a pull of 14% had a 19% chance to be seen.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/first-down-again/plan.md) · [output](../../experiments/first-down-again/output.txt) · [replay](../../experiments/README.md#first-down-again) · follows [First down](../current/first-down.md)

## The test

[Click times with depths](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) of all tag groups on one clock known to the project (`experiments/companion-stop`). B begins a hunt while A has been hunting for six minutes or more. B's depth is foretold from its own last hunts and a level for each pair in each direction. Then the depth of A's clicks over its last five minutes is added. Chance: A's neighbouring hunts at the same time since their start.

| Hunts | Number | Way to A's depth | p |
| --- | ---: | ---: | ---: |
| **All (decides)** | **67** | **+15%** | **.059** |
| A hunting for 6 to 15 minutes | 31 | +24% | .057 |
| A hunting for longer | 37 | +30% | .031 |
| Only clocks measured from shared clicks or depth | 45 | -2% | .57 |
| Without 16 August 2010 (`pm10_228`) | 52 | +3% | .50 |
| Without 19 March 2015 (`sw15_078`) | 59 | +24% | .001 |
| Without any other one date | 57 to 66 | +13% to +17% | .061 to .11 |

**After an internal review** ([review.py](../../experiments/first-down-again/review.py)):

| Changed | Hunts | Way | p |
| --- | ---: | ---: | ---: |
| 2002 without the time of the air guns | 59 | +17% | .099 |
| Chance from A's earlier hunts only | 62 | +11% | .30 |
| from its later hunts only | 64 | +17% | .046 |
| from the one before and the one after | 65 | +13% | .45 |

Eight of the ten hunts of 11 September 2002 began while air guns were firing or in the hour after. `companion_stop.py` leaves that time out. We overlooked it, in the plan too. Without them the verdict is the same.

**A second program**, sharing no code, asks whether B is nearer to A's present hunt than to A's hunts before and after: yes, by 2% of depth in 63 hunts, p = .034. It uses other rules and was not to decide.

## What this means

- Two tests on different whales give the same size, but here nothing is left on measured clocks (-2%) or without one date (+3%), and the first test proved too easy. That is worth one good test on new pairs, and no more than that. It must be a large one.
- The result should not be read as a yes: on the 45 hunts with measured clocks nothing is left.
- **What would settle it:** about 40 dates like these, 270 hunts, for an 82% chance to see a pull of 14% (20 dates: 46%). Tags that stay on for days are the cheaper way. The two groups of the first test gave 247 dives. Calculated after the score from these ten dates drawn again.

## Limits

- All ten dates were used before in the project, for other questions ([T-1351](https://github.com/DenisSergeevitch/whales2human/pull/1351), [T-1401](https://github.com/DenisSergeevitch/whales2human/pull/1401)).
- 23 levels for pairs leave only 42 degrees of freedom for 67 hunts.
- Distances are not known, so whales far apart may be among them. The first test found the pull only within 5 km, mostly within 1.
- Hunts are cut out by clicks, not by pressure.
- A shared patch of prey would give the same result as listening.
- Both programs were written by the same agent.
