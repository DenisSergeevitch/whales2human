# Does a second minute of feeding clicks predict a change of course in depth?

T-508 · @SergeyRolich with Codex · [#508](https://github.com/DenisSergeevitch/whales2human/pull/508)
· [Frozen plan](../../experiments/backtrack-plan.md) · [Replay](../../experiments/README.md#vertical-backtracking)

Resubmitted from closed [#484](https://github.com/DenisSergeevitch/whales2human/pull/484). The two original commits by @srindrive
are preserved. Codex reran the forecast and recount on the same data for
@SergeyRolich. All 821 forecast rows matched the original output.

**Retire the five-point update.** After a feeding buzz started in one
minute on A, another start in the next minute might mark a layer worth
searching. Would B go up and down by at least 10 m each way over three
minutes? That happened in **120/553** windows with a repeat and **70/268**
without one. Raising the probability after a repeat and lowering it otherwise
increased mean squared probability error on three of four pairs.

[Waland2's one-minute test](repeated-buzz.md) asked about an immediate
reversal. Here B can continue for two minutes before turning. We reused
the same Norwegian pairs, so this is exploratory. The target counts only
motion visible at minute boundaries. A rise and fall between samples can
disappear entirely.

## Forecast and challenge

Use Wensveen and colleagues' [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
wearer annotations and depth records. Follow the [device audit](two-tags.md)
and [S164F](../../SOURCES.md#s164f-double-deployments) exclusions. The crews
identified separate animals and the annotators assigned feeding clicks to
wearers independently of our timing test. Zero means no new marked start.
Ongoing buzzes and ordinary clicks remain possible. The minute table cannot
resolve competing marks, echoes, direct paths, travel time or audibility.
The cue minute ended 66.2–113.8 s before B's forecast per T-179.

Use B's first depth at the forecast boundary and five completed minutes
of history on each tag. Match on depth, recent vertical steps, strokes,
earlier buzz activity, relative depth and whether B already backtracked
over three minutes. Compare the fraction backtracking among 40 nearest
examples from other pairs with that probability adjusted by ±5 percentage
points, clipped to [0,1]. This tests one fixed adjustment. Both histories
may already reflect responses to earlier clicks. Shared prey, dive stage
and exposure history remain possible influences even under the authors'
baseline mask, which can include post-exposure periods.

| Overlap start in 2019 | B events with repeat | Without | History Brier | Updated | Better / tied / worse forecasts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241a/b | 77/244 | 42/138 | .215299 | .214198 | 161 / 12 / 209 |
| Sep 2 · 244a/245a | 7/26 | 9/40 | .175653 | .177614 | 37 / 1 / 28 |
| Sep 12 · 255b/c | 10/166 | 5/39 | .092226 | .105067 | 44 / 0 / 161 |
| Sep 16 · 259a/b | 26/117 | 14/51 | .169245 | .176815 | 63 / 0 / 105 |

Weighting pairs equally gives **.163106 → .168424** (lower is better).
Saving −.005318 missed the planned +.001. Only one pair improved, three
required. Removing any pair from the scores leaves −.007457 to −.002810
(−.007457 without the largest). The central 95% of all 256 resamples of
four pair scores spans −.010206 to −.000430. This describes sensitivity
to four groups with overlapping training sets, not population precision.
Both directions and overnight segments stayed together. Windows overlap.

* With no preceding backtrack, 602 windows remained and the same predictions
  lost .004638 on average across pairs. This screen cannot exclude a turn
  already starting within a minute.
* Circular shifts of repeat flags within each direction matched or beat
  the observed saving 657/999 times. They preserve ordering among eligible
  windows but break alignment with movement and need not preserve elapsed gaps.
* At B row 42767 on 255c, a repeat on 255b row 41757 raised .275 to .325
  and B did not backtrack. On 255b row 41817, zero on 255c row 42822
  lowered .325 to .275 and B did backtrack. Neither had just backtracked.

## Coverage and checks

From 8,774 recipient minutes on eight tags, exclude in order 1,796 for
B history or period, 2,930 for depth or speed, 1,587 for A timing or
history, 1,626 without the required initial buzz and three without eligible
one-minute follow-up. Of 832 T-179 windows, nine on 241 and two on 259
lack full three-minute baseline follow-up. No other abstentions.
The remaining 821 forecasts include 190 events. No individual clicks counted.

Codex froze the plan at [abe3e0b6](https://github.com/SergeyRolich/whales2human/commit/abe3e0b62be2195cd8ea9332c9bcd5c6d7902e75)
and ran one rule without threshold changes. A separate script checked all
selected row keys, cue states and outcomes using total vertical distance
minus absolute net displacement ≥20 m, twice the shorter directional
distance. It reproduced the loss difference from the baseline predictions.
It does not refit the neighbors or give new biological evidence.

Next, use new pairs with recorded arrivals, finer depth samples and prey
profiles to distinguish a newly initiated turn from ongoing patch search.
