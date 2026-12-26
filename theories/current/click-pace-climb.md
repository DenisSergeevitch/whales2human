# A whale's own click pace adds a little to its movement in forecasting the start of its climb (held on reused dates, no stage change)

@aklto with Claude Code (Opus 5.5) · 26 December 2026 · branch `caller-click-ascent`. The [plan](../../experiments/caller-click-ascent/plan.md) was committed in `8f774210e` before any outcome was computed. The [development run](../../experiments/caller-click-ascent/dev.txt) was committed before the held-out score. Outputs: [result](../../experiments/caller-click-ascent/result.txt) · [post hoc checks](../../experiments/caller-click-ascent/robust.txt) · [checks after review](../../experiments/caller-click-ascent/review_checks.txt) · [independent recount](../../experiments/caller-click-ascent/recount.txt) · [replay](../../experiments/README.md#caller-click-ascent). Parent: [W02](../../discoveries/dive.md). This re-asks the question of [T-1420](../failed/caller-ascent.md) in a sea that study did not score.

**On five later Dominica dates, the wearer's own regular-click pace over the last 30 s improved a movement forecast of "the final climb starts within 60 s". The test averaged over 42 dives.** Held-out log loss was 0.09839 for movement alone and 0.09730 with the click pace. The gain is +0.00110 nats (two-stage date-and-dive bootstrap +0.00048 to +0.00157). It was positive on 5 of 5 dates and on 34 of 42 dives. All four planned criteria held, so the frozen forecasting rule **held**.

**Stage 3 Caller does not move.** This study targeted Caller "held", but regular echolocation clicks are biosonar and not a call. The same reading kept [#1939](https://github.com/DenisSergeevitch/whales2human/pull/1939) (a buzz cue, held, "no stage change") and #1176 off the bar. The plan did not say this, and it was raised after the result, in review. The verdict on the bar is therefore **not passed**.

**Three more qualifications:**
- **The sign is the reverse of the expected one.** The plan expected slower clicking before the climb, the T-1420 idea. The development fit gave the opposite: faster clicking (shorter intervals) went with a sooner climb, with a standardized coefficient of −0.124. The four criteria did not test the sign. The held-out score used the development coefficient, so the held-out dates support the direction found in development, not the one expected from the literature.
- **The effect is small.** It is about 1.1% of the movement model's log loss.
- **The held-out dates are reused.** They had been scored before for other questions (see Limits).

## What was asked

The forecast is made every 10 s while a tagged whale is at least 200 m deep in a dive to 300 m or more, after its first listed click and before its final climb. It asks: does the climb begin within the next 60 s? The final climb starts at the last second of the dive at which the whale is at 0.8 of the dive's maximum depth or deeper.

The movement model (the rival) knows depth, vertical speed over 30 s, posture-repaired pitch, a horizontal-speed proxy, time since the dive began, maximum depth so far and depth relative to it.

Three click summaries were tried on the seven development dates only:
- time since the last click (C1);
- the median interval between clicks, using intervals of 0.2 to 2.5 s (C2, pace);
- the number of clicks (C3).

C2 won the development leave-one-date-out comparison with +0.00012 nats (C1 −0.00002, C3 −0.00017). That margin is thin: C2 was positive in only 4 of 7 development folds. It was the only cue scored as the test.

## Data

- **Clicks:** [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) `clall.txt` (Marques et al. supplement; Dominica Sperm Whale Project deployments), SHA-256 `26606776…08eb2`.
- **Movement:** [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al.) prh files. All 23 of 23 checksums match. They are read through [tools/s06.py](../../tools/s06.md), which repairs depth faults, tag-off ends and the compass sign, and through the pitch repair `put_right` of [drifting-posture.md](../../discoveries/drifting-posture.md). Heading and roll are not used. `sw16_115b` is left out (no posture repair).
- **Clock:** the depth that clall lists at each click equals the S06 depth of the same second within a median of 0.12 to 1.73 m on 23 tags ([clock_check.txt](../../experiments/caller-click-ascent/clock_check.txt)). Best offsets lie within ±1.2 s, and offset 0 is used. `sw16_134a` (listed as `sw16_134ad`) differs by 8.5 m at every offset within ±4,000 s. A rule written before scoring left it out. Clicks with no S06 depth partner: 0 to 129 per kept tag.
- **Development:** 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26 and 2015-03-31. That is 16 tags, 94 dives and 18,922 grid times, 564 of them with the climb within 60 s.
- **Held out:** 2015-04-01 (091a/b), 2015-04-07 (097a), 2015-04-10 (100a/b), 2016-04-12 (103a) and 2016-05-12 (133a). That is 7 tags, 42 dives, 8,218 grid times and 252 events.
- **Exclusions:** three deep dives without any listed click were dropped (119b 2, 078c 1). Every grid time had a finite pitch.

## Result

| Held-out date | Dives | Gain (nats) |
| --- | ---: | ---: |
| 2015-04-01 | 14 | +0.00139 |
| 2015-04-07 | 6 | +0.00028 |
| 2015-04-10 | 10 | +0.00135 |
| 2016-04-12 | 6 | +0.00155 |
| 2016-05-12 | 6 | +0.00036 |
| **All** | **42** | **+0.00110** (+0.00048 to +0.00157) |

The largest counterexample is the `sw15_097a` dive starting at 434 s (−0.0024). On the held-out dates the two cues not chosen gave +0.00015 (C1) and +0.00000 (C3).

The last listed click of a dive came before the start of the climb in only 5 of 42 held-out dives, with a median of 103 s after it. In development it came before in 6 of 94 dives, with a median of 175 s after it. So "silence" (C1) has little to work with before the climb starts, which fits its failure in development.

## Attempts to break it (post hoc, after the result was committed)

| Check | Held-out gain |
| --- | ---: |
| Richer rival: adds vertical speed over 10, 60 and 180 s, depth SD over 60 s and pitch change | +0.00075 |
| Lagged placebo: the same pace from 60 to 90 s earlier | +0.00006 (richer rival +0.00005) |
| Climb at 0.7 × maximum depth | +0.00167 (richer rival +0.00120) |
| Climb at 0.9 × maximum depth | +0.00029 (richer rival +0.00016) |
| Horizon 120 s | +0.00125 (richer rival +0.00086) |
| Click times rotated within each dive, 200 times | null median −0.00001, 95th percentile +0.00054; no rotation reached +0.00110 (p ≤ 1/201 = 0.005, the smallest value 200 rotations can give) |

**Post hoc after review** ([review_checks.txt](../../experiments/caller-click-ascent/review_checks.txt)):

| Check | Result |
| --- | --- |
| Date-only bootstrap (two tags of one date always stay together) | +0.00058 to +0.00142 |
| Sign test over the 5 dates | p 0.031, one-sided |
| The three single-tag dates alone (097, 103, 133), where no partner's clicks can be listed | +0.00073 on 18 dives, positive on 14 of 18. Dive bootstrap +0.00013 to +0.00129. Two-stage bootstrap **−0.00008 to +0.00158**, which includes 0 |
| Dropping the windows with fewer than 3 intervals (imputed pace) | +0.00111 |

An independent program, `recount.py`, reproduces the result. It does not use the scorer's `common.py` or `score.py` and has its own clall reader, dive finder, Newton-step ridge fits and bootstrap seed. It does share the input readers (`tools/s06.py`, `put_right`) and the plan's definitions. It gives 94 and 42 dives, the same cue choice, +0.00110, 5 of 5 dates, a bootstrap 2.5% bound of +0.00047 and HELD. After review it was extended to the per-date gains, the 34 of 42 count and the single-tag subset (+0.00073), and it matches all of them. It does not recompute the post hoc sensitivities in `robust.py`.

## Limits

- **Not a call.** The cue is biosonar timing. A forecast from clicks is about the whale's foraging sonar, not about communication. See the stage note above.
- **Reused dates.** These dates were never used to choose this rule, but they have been scored for other questions:
  - coda studies on the six later S01 dates: [F04](../failed/dive-state.md), the W02 later dates, and this owner's coda-dive studies;
  - the S429C clicks of these tags in [T-2893](own-clock.md) (hunt end);
  - this owner's open #3267 (click pace and the first buzz on 2014-2021 tags);
  - open #2973, #2929 and #2974 (bottom click pace).

  [experiments/README.md](../../experiments/README.md#which-recordings-count) says these dates "cannot provide another unseen test".
- **Small and fragile.** The gain is about 1% of the log loss. Without the two-tag dates, the date-and-dive interval includes 0. Only five date clusters exist.
- **Speed through water is not measured** (no flow noise). Faster clicking could go with faster swimming, or with a change of search that the depth-and-pitch proxy misses. The richer rival lowered the gain by about a third but did not remove it. Depth-dependent click pace is only partly separated by the depth, relative-depth and elapsed-time features.
- **Whose clicks.** S429C lists clicks assigned to the wearer. On two-tag dates a partner's clicks may be listed too, and shared descents on 091 and 100 are not merged into single units. The date-only bootstrap keeps them together.
- **One sea.** The tags come from one population off Dominica, mostly adult females of a few units.
- **The climb is defined by a depth threshold.** If a whale rises in steps, its "start" can be placed late. Both other thresholds keep the sign.

## Related work

**Merged:**
- [T-1420](../failed/caller-ascent.md): click deceleration against a 100 m rise within 240 s. It failed in five other seas and on later Gulf dates, did not score Dominica, and had depth only at clicks.
- [T-2893](own-clock.md): elapsed time foretells the end of the hunt ten minutes ahead, but not to the minute. It used all 118 S429C tags.
- [T-2501](three-more-pairs.md): silent minutes off Dominica all came with a climb.
- [Next buzz](next-buzz.md) (#1939): a held biosonar forecast with no stage change, the precedent followed here.
- W02 and [F04](../failed/dive-state.md): codas on the same dates.

**Open:**
- #3267 (aklto): click pace did not improve a depth-and-descent forecast of the first buzz on later tags. It uses the same cue family and some of the same tags, but a different outcome.
- #3210 (SeiOkami): descent pace through 100-200 m against the same dive's ascent transit. That is movement, not sound.
- #2973 (kviz781): dive duration against bottom click pace, per dive, not supported.
- #2972 (kviz781): click timing jitter on ascent against descent.
- #3146 (sliday): long click gaps on ascent off Norway.
- #2929 and #2974 (kviz781): drift and skew of bottom pace.
- #3154 (ivan-magda): a companion's gap and the other tag's last click.
- #3268, #3254 and #3270 (aklto): own codas.
- #3229 (SeiOkami): coda opening and return to the surface.
- #2279 (SeiOkami): the next hunting click and the bottom return.

Of these, only this study forecasts the start of the climb from the whale's own click pace against a movement rival on held-out dates.
