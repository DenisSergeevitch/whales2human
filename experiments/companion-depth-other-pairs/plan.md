# Plan · On the other same-day pairs, does a companion coda come before the listener closes the depth gap?

@a-sido with Cursor Grok 4.6 · 27 December 2026 · **exploratory** (every date below has been used before) · committed before any listener depth change of this study was computed.

## One sentence

The closest result is [T-4057](../../theories/current/companion-coda-depth.md) ([#4057](https://github.com/DenisSergeevitch/whales2human/pull/4057)): on four clocked Dominica pairs, 12 companion Focal codas had both whales at least 5 m deep and at least 10 m apart, and none had 8 matched quiet controls. This study asks the same frozen question on the three same-day pairs that T-4057 did not score: 106a/b on 2014-04-16, 114a/b on 2014-04-24 and 100a/b on 2015-04-10. Those dates are spent for other questions. The observation that would separate a listener response from a shared hunt is extra metres the listener itself moves towards the caller's depth at the coda's end, after matching the listener's own depth, recent vertical speed and the depth gap, and after checking that the same excess is not already present in the 60 s before the coda.

This is not a cutoff change of T-4057. The gap, depth gate, matching bands and 8-control floor stay as written there. Only the pairs change.

## Stage and check

Stage 4, Listener. A timing or movement excess on spent dates cannot pass “held”, “transferred” or “settled”. The progress bar stays where it is. This study can at most put an exploratory pattern on record, or show that these pairs cannot tell.

## What was already seen

T-4057 scored 0 cues on 119a/b, 078a/c, 090a/b and 091a/b. After that score, its 12 gap-pass cues had gaps of 300–521 m. [T-3272](../../theories/failed/listener-tag-gap.md) later counted, post hoc, wearer codas without a copy on other same-day pairs: among deep calls without a copy, 106a/b had 3, 114a/b 17 and 100a/b 41, and many of those gaps were at least 100 m. That count is not this study's eligibility list and does not give matched controls or a depth change. [T-2501](../../theories/current/three-more-pairs.md) used the same three pairs for hunt length after a companion's silence. [T-2023](../../theories/current/dive-order.md) checked their clocks with cameras. I have not computed listener depth change after companion Focal codas on these three pairs. I have not opened the outcome windows of this plan.

Pairs left out, and why:

- 119, 078a/c, 090a/b and 091a/b: scored by T-4057.
- 078b and 090c: same dates as T-4057 pairs. A date stays together.
- 061: S19A has coda rows for sw061b only.
- 133a/b: sw133b has no `Focal` values, the wearer is presumed young, and sw133a has no `TagOnTime`.
- 115: sw115a has no S19A rows, and sw115b is left out of posture work.

## Data

- **S19A** retagged table of Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project ([SOURCES.md](../../SOURCES.md#s19a-retagged-deployment)), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns: `Tag`, `TsTo`, `Duration`, `Focal`, `nClicks`, `ICI1`–`ICI40`. Terms unclear: link only, counts only.
- **S06** prh10 records of Jacobs and colleagues ([SOURCES.md](../../SOURCES.md#s06-depth-and-posture)), v2, CC BY 4.0. Files and SHA-256 as in [experiments/inputs.sha256](../inputs.sha256): `sw14_106a` `22565bea…`, `sw14_106b` `88b6b45e…`, `sw14_114a` `f01720a1…`, `sw14_114b` `f0a42b09…`, `sw15_100a` `7e86b54c…`, `sw15_100b` `4d379bf1…`. Only `p` and `fs` are used. Records are opened with [tools/s06.py](../../tools/s06.py) default repairs (`faults,end,compass`). Compass does not enter, because heading is unused. Depth faults and tag-off cuts do.
- **Wear times** from [experiments/behaviour-labels/deployments.csv](../behaviour-labels/deployments.csv): a second is on the whale if it is ≥ `on_whale_s` and < `off_whale_s`. The repaired S06 record must also still cover that second after the tag-off cut. These differ a little from the off times in [three_more_pairs.py](../three-more-pairs/three_more_pairs.py). This plan uses deployments.csv, as T-4057 did.
- **Known faults** ([tools/known_faults.py](../../tools/known_faults.py) for S06, S19A and these tags), and what this plan does:
  - S06 false first-second depths: repaired by `s06.py`.
  - S06 tag-off tails: records end at the `s06.py` cut; wear times still apply. S19A lists wearer calls on 106a after that tag's wear end; those rows fail the wear rule.
  - Mirrored compass on 106b and 114b: unused.
  - Drifting pitch on these tags: unused.
  - S19A surface listing: both whales must be ≥ 5.0 m. A gap in the table is not treated as silence.
  - Focal as a loudness-like label: caller identity is the wearer's own Focal coda on the caller's tag, then the double-credit drop below. Agreement with Focal does not prove hearing.
  - Shared clicks entered in two coda rows: the double-credit rule uses the same-call match of [unanswered_turn.py](../unanswered_turn.py), not IPI.
  - `TagOnTime` of 100a and 100b is an hour early for time of day ([T-2023](../../theories/current/dive-order.md)). Both tags share that hour, so the pair offset below is unchanged. This plan does not use time of day.

S19A writes `sw106a`; S06 files are `sw14_106a`. Map `sw106a`→`sw14_106a`, `sw106b`→`sw14_106b`, `sw114a`→`sw14_114a`, `sw114b`→`sw14_114b`, `sw100a`→`sw15_100a`, `sw100b`→`sw15_100b`.

## Pairs and clocks

These three pairs have no shared-coda clock of the unanswered_turn kind: 106 and 114 have 0 ICI matches of the T-4057 rule, and 100 has 1. The offsets are the camera-checked `TagOnTime` differences already used by [three_more_pairs.py](../three-more-pairs/three_more_pairs.py) `ON` and by [T-2023](../../theories/current/dive-order.md):

| Date | A | B | published offset o | camera bound |
| --- | --- | --- | ---: | --- |
| 2014-04-16 | sw14_106a | sw14_106b | +12898 | pair agrees within 2 s |
| 2014-04-24 | sw14_114a | sw14_114b | +4286 | pair agrees within 2 s |
| 2015-04-10 | sw15_100a | sw15_100b | +2751 | pair agrees within 5 s |

Convention, copied from unanswered_turn.py: `t_A = t_B + o`. Here A is the earlier tag-on. `TsTo` is seconds on the S06 record clock. A caller's time `t_C` maps to the listener clock by `t_L = t_C - o` when the caller is A, and `t_L = t_C + o` when the caller is B.

The run does not re-estimate these offsets from shared codas. If a later shared-coda check is added after this plan, it is a dated note and is not used to change the primary clock.

Clock check, after the primary score and not used to choose the verdict: repeat eligibility and the scored-cue count with every offset moved by the camera bound, plus and minus: 2.0 s on 106 and 114, 5.0 s on 100. Report whether the scored-cue set changes. The primary score keeps the published offsets.

Each pair is scored in both directions. A date is one encounter. Both directions of one date stay in the same split.

## Coda rows

A listed coda needs `nClicks` ≥ 2 and every used ICI > 0. Start `s` = `TsTo`. End `e` = `s + Duration` if `Duration` is finite and > 0, else `s + sum(ICI1 … ICI_{nClicks−1})`. Focal caller: `Focal` equals `1.0` (string or number). Intervals for matching: `ICI1` … `ICI_{nClicks−1}`.

## Unit

One wearer Focal coda on the caller's tag, one listener, one direction. Listener views are not independent encounters. The date is the cluster.

## Eligibility, in order, counts reported at each step

1. Wearer Focal coda on the caller tag.
2. **Double credit:** drop if the listener tag has a Focal `1.0` row with the same click count, all intervals within 2 ms, starting within 2 s of the mapped start. Rule of `same_call` in unanswered_turn.py, as used by T-3272 and T-4057.
3. Mapped start and mapped end lie on the listener clock. Caller end is the prediction time on the caller clock. Listener prediction time `t_L` = mapped caller end.
4. Both tags on the whale at prediction time, and both repaired records cover `[t − 90, t + 60]` on their own clocks.
5. Depth finite at every integer second from `t − 30` through `t + 60` on both tags. Depth at time t is `p[round(t × fs)]` of the repaired record, as `at()` in cause-logged-listener/score.py. Read `fs` from each file.
6. Both whales ≥ 5.0 m at prediction time.
7. **Room:** absolute depth gap at prediction time ≥ 10.0 m. Cues with a smaller gap are counted and not scored. Copied from T-4057: a 10 m approach cannot be read from a 2 m gap.
8. At least 8 matched controls (below). Otherwise abstain that cue.

A missing annotation is not silence. This test does not require the listener to be silent.

## Outcome

Caller's depth at prediction time is `d_C`. Listener depth `d_L(u)` at listener time u.

Primary outcome, listener metres towards the caller's depth at prediction time:

`towards = sign(d_C − d_L(t_L)) × (d_L(t_L + 60) − d_L(t_L))`

Positive means the listener moved towards the depth the caller occupied when the coda ended. The caller's later motion does not enter `towards`. If `d_C = d_L` the cue is already excluded by the 10 m gap.

Placebo: the same formula on the 60 s before prediction time, `sign(d_C − d_L(t_L − 60)) × (d_L(t_L) − d_L(t_L − 60))`. The caller's depth for the placebo is still the caller's depth at prediction time, so the placebo cannot use a future caller depth.

## Matched controls

Copied from T-4057, with one repair named before scoring: the grid is on the listener clock, as that plan wrote, not on the caller clock that its programs used.

For each scored cue, controls are integer seconds on the listener clock, on a 10 s grid: the first multiple of 10 that is ≥ overlap start + 90, through overlap end − 60. Overlap start is the latest of the two wear starts and the two record starts. Overlap end is the earliest of the two wear ends and the two record ends.

A control second qualifies if:

- it meets eligibility 4–7 with the companion as “caller” at that mapped second (the companion need not be calling);
- listener depth is within 20.0 m of the cue's listener depth;
- absolute depth gap is within 20.0 m of the cue's gap;
- listener vertical speed over the previous 20 s, `(d_L(t) − d_L(t − 20)) / 20`, is within 0.10 m/s of the cue's value;
- the second is more than 40.0 s from the cue's listener prediction time;
- neither tag has a wearer Focal coda whose start lies in `[t − 60, t + 60]` on that tag's clock.

The control score of a cue is the mean `towards` of its qualifying controls. The cue excess is cue `towards` minus that mean.

## Score, null, floor

Primary statistic: unweighted mean of date means of cue excess. A date mean is the mean of that date's scored cue excesses, both directions pooled.

Null: 999 circular shifts of the caller's Focal coda times inside the overlap interval of that direction, seed `20261227`. Each shift keeps the number of caller Focal codas and the two depth records, and moves only the coda times. The same eligibility, matching and score are recomputed. One-sided p = (1 + number of shifts whose primary statistic is ≥ the observed statistic) / 1000.

Support floor, required before any “found” or failed-response reading: at least 20 scored cues, at least 3 dates with at least one scored cue, and at least 10 scored cues with absolute gap ≥ 20.0 m. If the floor is missed, the verdict is **inconclusive**.

If the floor is met:

- **exploratory support** only if the primary statistic > 0, one-sided p ≤ 0.05, all 3 dates have date-mean excess > 0, the primary statistic stays > 0 after leaving out the date with the most scored cues, and the placebo date-mean excess is smaller than the primary statistic.
- **failed** if the primary statistic ≤ 0, or if the range of leave-one-date-out means lies entirely below +5.0 m.
- otherwise **inconclusive**.

A 5 m extra approach is the smallest change this plan treats as worth a claim, copied from T-4057.

## What could this study detect?

T-3272's post hoc table already showed that some deep wearer codas on these pairs have depth gaps of 100 m or more. That does not show that those calls have 8 matched quiet controls, or that 20 such cues exist. Three spent dates cannot reach 80% detection of a 5 m effect if only one or two dates carry the cues. If the floor is missed I will stop at inconclusive and will not relax the gap, the depth gate or the matching bands on these same encounters.

## What would count against a listener response

- Extra approach after the coda is no larger than at matched moments.
- The same extra approach is already present in the 60 s before the coda.
- The excess sits on one date.
- Shifted coda times produce an equal or larger statistic.

Shared hunt remains possible even if the planned excess appears: matching depth, gap and recent vertical speed does not measure prey or a third whale. A camera clock bound of 2–5 s is small beside a 60 s outcome, but a cue near a depth change could still move.

## Commands, after this plan is committed

Inputs live outside the repository. `$D/S19A/dswp-2014-2016-retagged-maor-2025.csv` and `$D/S06/*.mat`.

```sh
python3 -I experiments/companion-depth-other-pairs/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/companion-depth-other-pairs/recount.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
```

The recount is a second program. It may share no scoring function with `score.py`. Both print the eligibility counts, the scored-cue count, the date means, the primary statistic, the shift p and the verdict.

Python 3.12 with NumPy and SciPy. No manual scoring steps.

## Rival predictions on the same cues

| Explanation | Prediction |
| --- | --- |
| Listener answers the companion's coda | Mean cue excess > 0 after matching; placebo smaller; shift p ≤ 0.05 |
| Shared hunt / already converging | Matching removes the excess, or the placebo is as large as the outcome |
| Annotation or clock error | Double-credit drop or a clock move inside the camera bound changes the cue set |

## What this cannot show

That the listener heard the coda. That Focal names the animal. A word or a translation. A causal effect of the sound. Independence from earlier uses of these three dates. A confirmation of T-4057: these pairs were not used to choose that rule, but the dates are not new to the repository.

## Dated notes before scoring

27 December 2026, after the plan commit and before any listener depth change of this study. Rules settled while writing the programs:

- Overlap for the control grid is on the listener clock. The companion's wear window and repaired record are mapped onto that clock. Overlap start is the latest of the two wear starts and the two record starts. Overlap end is the earliest of the two wear ends and the two record ends. A record starts at 0. A record ends at the last sample time of the repaired file.
- Overlap for a circular shift is the same interval mapped onto the caller clock. Only wearer Focal rows of the caller whose start lies inside that overlap are moved. Start and Duration move together. Listener Focal times stay. Each direction draws one shift uniform in `[0, overlap length)` from NumPy Generator seed `20261227`.
- "Mapped start and mapped end lie on the listener clock" means both times fall in `[0, last repaired listener sample]`.
- Integer seconds from `t − 30` through `t + 60` are the integers `k` with `t − 30 ≤ k ≤ t + 60`.
- If no cue is scored, the primary statistic and the shift p are undefined and the verdict is inconclusive. The 999 shifts still run only when the observed scored set is non-empty.
- Wear remains half-open: `on_whale_s ≤ t < off_whale_s`.
