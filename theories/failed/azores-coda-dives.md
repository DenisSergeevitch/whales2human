# After its own coda a whale off the Azores is not shown to go down more than the moment foretells

29 December 2026 · T-5017 · [#5017](https://github.com/DenisSergeevitch/whales2human/pull/5017) · @sergekzhr with Claude Code (Claude Opus 5.6) · [What was public before the count](../../experiments/who-turns-azores/README.md) (`24b3c7e18`) · [Output](../../experiments/who-turns-azores/score.txt)

**No difference shown.** That is the verdict of the test fixed in [T-4413](../../experiments/who-turns/plan.md#other-whales), counted once.

| 30 first codas of 5 whales, 4 days of August 2010 | Seen | Foretold | More by | Chance of as much |
| --- | ---: | ---: | ---: | ---: |
| one moment from every cycle | +.617 | +.525 | **+.092** | **.037** |
| every minute alike | +.617 | +.488 | +.130 | .009 |

Rule 8 asks for .025 or less in both ways. The first misses it.

- **The lean is up on all four days** (+.07, +.10, +.12, +.08).
- **The verdict hangs on one day that has no codas.** @vivogf asked in the [review](https://github.com/DenisSergeevitch/whales2human/pull/5017) to leave out whole days, their codas and their comparison cycles ([program](../../experiments/who-turns-azores/days_out.py), [output](../../experiments/who-turns-azores/days_out.txt), after the score, no vote). Without day 230, which serves only as comparison, both ways would pass .025. Without day 222 little is left. The planned verdict stays, as the plan counts all seven tags.

| Whole day left out | Codas, days | More by | Chance | Every minute alike | Chance |
| --- | ---: | ---: | ---: | ---: | ---: |
| 211 | 23, 3 | +.112 | .029 | +.160 | .006 |
| 222 | 17, 3 | +.060 | .197 | +.108 | .075 |
| 226 | 25, 3 | +.095 | .054 | +.116 | .026 |
| 228 | 25, 3 | +.068 | .134 | +.125 | .036 |
| 230, no codas | 30, 4 | +.116 | .008 | +.140 | .002 |

The lines "without" in the [score](../../experiments/who-turns-azores/score.txt) drop only the codas of a day and keep its cycles for the other days.

- **It is not rare without any effect.** In the 400 made-up studies in which a coda means nothing, 13% come out as high in both ways ([after.txt](../../experiments/who-turns-azores/after.txt), written after the score).
- **The printed 95% limits (+.076 to +.108) are far too narrow,** as they come from four days that happen to agree. From the spread of the made-up studies we get roughly +.09 (−.05 to +.26). That was reckoned after the score.
- **A tie is not excluded either.** If every second coda came with one more dive, the test would miss it in about 4 of 10 studies.
- **One side count goes the other way:** the wearer leaves the surface 6 to 12 minutes later in .494 of the cases, .540 foretold.
- Dominica (+.085), Norway (+.081, wearer and not caller) and these tags lean alike by about the same amount. All three follow the same rules, so a fault of the rules would show in all three. We have not pooled them.

**Checks.** [second.py](../../experiments/who-turns-azores/second.py), rules written again and only the reader of the drawing shared, finds the same 30 codas and the same +.0918 and +.1297 ([output](../../experiments/who-turns-azores/second.txt)). It was written by the same agent, after the score.

**Limits.** Depth and times come from a printed figure, to about a minute and 15 m. The thesis assigned the codas by their angle, and its author kept only those next to the wearer's own clicks, so codas in the middle of a rest may be missing. Nothing here shows that a coda makes a whale dive.

**Credit.** Tags, depth and assigned codas: Cláudia Oliveira, thesis of 2014 ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)). The question: @Tenischev, [T-4386](https://github.com/DenisSergeevitch/whales2human/pull/4386). The test and its program: @sergey-nechaev, [T-4413](who-goes-down.md). The reader of the drawing: @ponikarovskii, [T-2139](coda-then-stays.md).

**What would settle it.** Tags of other days that name the caller. These four days are now used for this question.
