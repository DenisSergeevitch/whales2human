# Plan · After a companion's coda, does the listener close the depth gap?

@a-sido with Cursor Grok 4.6 · 26 December 2026 · **exploratory** (every date below has been used before) · committed before any listener depth change of this study was computed.

## One sentence

The closest result is [T-1667](../../theories/current/listener-map.md), whose cell “another whale's coda → change towards the caller's depth” stayed open on six Dominica dates. This study uses the same four clocked tag pairs as [T-2437](https://github.com/DenisSergeevitch/whales2human/pull/2437), [T-2440](https://github.com/DenisSergeevitch/whales2human/pull/2440) and [T-3272](../../theories/failed/listener-tag-gap.md) (2014-04-29, 2015-03-19, 2015-03-31, 2015-04-01). Those dates are spent. The observation that would separate a listener response from a shared hunt is extra metres the listener itself moves towards the caller's depth at the coda's end, after matching the listener's own depth, recent vertical speed and the depth gap, and after checking that the same excess is not already present in the 60 s before the coda.

This is not a cutoff change of T-2437 or T-2440. Those asked whether a silent listener at 2–10 m then dives 30 m or swims harder. This asks whether a listener at 5 m or deeper moves towards an identified companion after that companion's own Focal coda.

## Stage and check

Stage 4, Listener. A timing or movement excess on spent dates cannot pass “held”, “transferred” or “settled”. The progress bar stays where it is unless a later independent collection repeats a frozen rule. This study can at most put an exploratory pattern on record, or show that these pairs cannot tell.

## What was already seen

T-1667 scored “towards the caller's depth” with another whale's coda on the listener's tag, both whales below 200 m, and found that cell underpowered for a 10 m shift (32–48%). T-3272 counted 160 eligible wearer Focal codas on these four pairs with both whales at least 5 m deep, all logged on the other tag; the median depth gap of those 160 was 1.74 m. T-2437 and T-2440 found almost no silent 2–10 m companion-coda cues. I have not computed listener depth change after companion Focal codas for this question. I have not opened the outcome windows of this plan.

## Data

- **S19A** retagged table of Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project ([SOURCES.md](../../SOURCES.md#s19a-retagged-deployment)), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns: `Tag`, `TsTo`, `Duration`, `Focal`, `nClicks`, `ICI1`–`ICI40`. Terms unclear: link only, counts only.
- **S06** prh10 records of Jacobs and colleagues ([SOURCES.md](../../SOURCES.md#s06-depth-and-posture)), v2, CC BY 4.0. Files and SHA-256 as in [experiments/inputs.sha256](../inputs.sha256): `sw14_119a` `1b7cfcc1…`, `sw14_119b` `782295a9…`, `sw15_078a` `d5ddb193…`, `sw15_078c` `88f7fb43…`, `sw15_090a` `3ea8e4fa…`, `sw15_090b` `277e832d…`, `sw15_091a` `f8a49612…`, `sw15_091b` `b7baa5cc…`. Only `p` and `fs` are used. Records are opened with [tools/s06.py](../../tools/s06.py) default repairs (`faults,end,compass`). Compass does not enter, because heading is unused. Depth faults and tag-off cuts do.
- **Wear times** from [experiments/behaviour-labels/deployments.csv](../behaviour-labels/deployments.csv): a second is on the whale if it is ≥ `on_whale_s` and < `off_whale_s`. The repaired S06 record must also still cover that second after the tag-off cut.
- **Known faults** ([tools/known_faults.py](../../tools/known_faults.py) for S06, S19A and these tags), and what this plan does:
  - S06 false first-second depths: repaired by `s06.py`.
  - S06 tag-off tails: records end at the `s06.py` cut; wear times still apply.
  - Mirrored compass on 119b: unused.
  - 091a skips 11.23 s at 6,432 s; S19A coda times go with the movement record. Any window that meets 6,420–6,450 s on 091a is dropped.
  - 078c skips 9–17 s at 16,346 s. Any time on 078c after 16,346 s is dropped, on that tag and on the mapped companion clock.
  - S19A surface listing: both whales must be ≥ 5.0 m. A gap in the table is not treated as silence.
  - Focal as a loudness-like label: caller identity is the wearer's own Focal coda on the caller's tag, then the double-credit drop below. Agreement with Focal does not prove hearing.
  - Shared clicks entered in two coda rows: the double-credit rule uses the same-call match of [unanswered_turn.py](../unanswered_turn.py), not IPI.
  - Hebrew month names: dates come from the pair list, not from parsing `Date`.
  - 119b has 51 Focal credits that also sit on 119a: double-credit drop.

S19A writes `sw119a`; S06 files are `sw14_119a`. Map `sw119a`→`sw14_119a`, `sw119b`→`sw14_119b`, `sw078a`→`sw15_078a`, `sw078c`→`sw15_078c`, `sw090a`→`sw15_090a`, `sw090b`→`sw15_090b`, `sw091a`→`sw15_091a`, `sw091b`→`sw15_091b`.

## Pairs and clocks

Copied from [experiments/unanswered_turn.py](../unanswered_turn.py) `PAIRS`:

| Date | A | B | published offset o |
| --- | --- | --- | ---: |
| 2014-04-29 | sw14_119a | sw14_119b | −1870.161 |
| 2015-03-19 | sw15_078a | sw15_078c | −2466.838 |
| 2015-03-31 | sw15_090a | sw15_090b | −1449.715 |
| 2015-04-01 | sw15_091a | sw15_091b | −2000.202 |

Convention, also from that file: `t_A = t_B + o`. Re-estimate each offset with `estimate_offset` of unanswered_turn.py: median of `t_B − t_A` for ICI-matched codas of at least 3 clicks, within 2 s of the 1-s mode. The estimate must agree with the published offset within 0.1 s, as in [cause-logged-listener/score.py](../cause-logged-listener/score.py), or the run stops. `TsTo` is seconds on the S06 record clock.

Each pair is scored in both directions. A date is one encounter. Both directions of one date stay in the same split.

## Coda rows

A listed coda needs `nClicks` ≥ 2 and every used ICI > 0. Start `s` = `TsTo`. End `e` = `s + Duration` if `Duration` is finite and > 0, else `s + sum(ICI1 … ICI_{nClicks−1})`. Focal caller: `Focal` equals `1.0` (string or number). Intervals for matching: `ICI1` … `ICI_{nClicks−1}`.

## Unit

One wearer Focal coda on the caller's tag, one listener, one direction. Listener views are not independent encounters. The date is the cluster.

## Eligibility, in order, counts reported at each step

1. Wearer Focal coda on the caller tag.
2. **Double credit:** drop if the listener tag has a Focal `1.0` row with the same click count, all intervals within 2 ms, starting within 2 s of the mapped start. Rule of `same_call` in unanswered_turn.py, as used by T-3272.
3. Mapped start and mapped end lie on the listener clock. Caller end is the prediction time on the caller clock. Listener prediction time `t_L` = mapped caller end.
4. Both tags on the whale at prediction time, and both repaired records cover `[t − 90, t + 60]` on their own clocks. Drop 091a 6,420–6,450 s and 078c after 16,346 s, including a mapped image of those seconds.
5. Depth finite at every integer second from `t − 30` through `t + 60` on both tags. Depth at time t is `p[round(t × fs)]` of the repaired record, as `at()` in cause-logged-listener/score.py.
6. Both whales ≥ 5.0 m at prediction time.
7. **Room:** absolute depth gap at prediction time ≥ 10.0 m. Cues with a smaller gap are counted and not scored. T-3272's eligible calls sat about 2 m apart; a 10 m approach cannot be read from a 2 m gap.
8. At least 8 matched controls (below). Otherwise abstain that cue.

A missing annotation is not silence. This test does not require the listener to be silent.

## Outcome

Caller's depth at prediction time is `d_C`. Listener depth `d_L(u)` at listener time u.

Primary outcome, listener metres towards the caller's depth at prediction time:

`towards = sign(d_C − d_L(t_L)) × (d_L(t_L + 60) − d_L(t_L))`

Positive means the listener moved towards the depth the caller occupied when the coda ended. The caller's later motion does not enter `towards`. If `d_C = d_L` the cue is already excluded by the 10 m gap.

Placebo: the same formula on the 60 s before prediction time, `sign(d_C − d_L(t_L − 60)) × (d_L(t_L) − d_L(t_L − 60))`. The caller's depth for the placebo is still the caller's depth at prediction time, so the placebo cannot use a future caller depth.

## Matched controls

For each scored cue, controls are integer seconds on the listener clock, on a 10 s grid: the first multiple of 10 that is ≥ overlap start + 90, through overlap end − 60. Overlap start is the latest of the two wear starts and the two record starts. Overlap end is the earliest of the two wear ends, the two record ends, and 16,346 s if 078c is in the pair.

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

Null: 999 circular shifts of the caller's Focal coda times inside the overlap interval of that direction, seed `20261226`. Each shift keeps the number of caller Focal codas and the two depth records, and moves only the coda times. The same eligibility, matching and score are recomputed. One-sided p = (1 + number of shifts whose primary statistic is ≥ the observed statistic) / 1000.

Support floor, required before any “found” or failed-response reading: at least 20 scored cues, at least 3 dates with at least one scored cue, and at least 10 scored cues with absolute gap ≥ 20.0 m. If the floor is missed, the verdict is **inconclusive**.

If the floor is met:

- **exploratory support** only if the primary statistic > 0, one-sided p ≤ 0.05, at least 3 of 4 dates have date-mean excess > 0, the primary statistic stays > 0 after leaving out the date with the most scored cues, and the placebo date-mean excess is smaller than the primary statistic.
- **failed** if the primary statistic ≤ 0, or if the 95% interval of date means (or, with 4 dates, the range of leave-one-date-out means) lies entirely below +5.0 m.
- otherwise **inconclusive**.

A 5 m extra approach is the smallest change this plan treats as worth a claim. T-1667 could not reliably see 10 m on the towards-caller cell.

## What could this study detect?

T-3272 already showed 160 eligible wearer codas at ≥ 5 m on these pairs, most with a depth gap near 2 m. After the 10 m gap rule the scored set may fall below 20. That is a coverage result, not a listener result. Four spent dates cannot reach 80% detection of a 5 m effect if only one or two dates carry the cues. If the floor is missed I will stop at inconclusive and will not relax the gap, the depth gate or the matching bands on these same encounters.

## What would count against a listener response

- Extra approach after the coda is no larger than at matched moments.
- The same extra approach is already present in the 60 s before the coda.
- The excess sits on one date.
- Shifted coda times produce an equal or larger statistic.

Shared hunt remains possible even if the planned excess appears: matching depth, gap and recent vertical speed does not measure prey or a third whale.

## Commands, after this plan is committed

Inputs live outside the repository. `$D/S19A/dswp-2014-2016-retagged-maor-2025.csv` and `$D/S06/*.mat`.

```sh
python3 -I experiments/companion-coda-depth/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/companion-coda-depth/recount.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
```

The recount is a second program. It may share no scoring function with `score.py`. Both print the eligibility counts, the scored-cue count, the date means, the primary statistic, the shift p and the verdict.

Python 3.12 with NumPy and SciPy. No manual scoring steps.

## Rival predictions on the same cues

| Explanation | Prediction |
| --- | --- |
| Listener answers the companion's coda | Mean cue excess > 0 after matching; placebo smaller; shift p ≤ 0.05 |
| Shared hunt / already converging | Matching removes the excess, or the placebo is as large as the outcome |
| Annotation or clock error | Double-credit drop or a 0.1 s clock disagreement changes the cue set; if clocks disagree the run stops |

## What this cannot show

That the listener heard the coda. That Focal names the animal. A word or a translation. A causal effect of the sound. Independence from earlier uses of these four dates.
