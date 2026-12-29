# Plan · After a companion coda, does the third tagged whale move towards the caller's depth?

@a-sido with Cursor Grok 4.6 · 27 December 2026 · **exploratory** (every date below has been used before) · committed before any listener depth change of this study was computed.

## One sentence

The closest results are [T-1667](../../theories/current/listener-map.md), whose cell “another whale's coda → change towards the caller's depth” stayed open, and the open matched tests [#4057](https://github.com/DenisSergeevitch/whales2human/pull/4057) and [#4219](https://github.com/DenisSergeevitch/whales2human/pull/4219), which scored 0 cues because the joint depth-and-gap state rarely repeated. This study asks a different listener question: on the three Dominica dates that carried three tags, does the **third** tagged whale, the one those matched tests did not use as the listener, move towards the caller's depth in the 60 s after a Focal coda. The dates are spent. The observation that would separate a listener response from a shared hunt is extra metres the third whale itself moves towards the caller's depth after the coda, beyond the same signed change in the 60 s before the coda, and beyond circularly shifted coda times.

This is not a cutoff change of #4057 or #4219. Those pairs stay closed. The 8-control matching floor is not reused, because three of the four listener tags have no S19A coda table, so a quiet Focal control cannot be read.

## Why not the frozen rule on new pairs

The frozen #4057 rule needs two synchronized tags, a Focal coda table on the caller, a coda table on the listener for the quiet-control window, and continuous depth on both. Public files do not give a new pair of that kind:

- Every Dominica date with two S19A Focal tables and a published pair clock has already been scored by #4057 or #4219, or shares one of those dates.
- `sw15_078b` shares 19 March 2015 with #4057. Its table is short, and a missing row is not silence.
- `sw15_061a`, `sw15_061c` and `sw15_090c` have S06 depth and clocks, but S19A lists no coda rows for them.
- `sw16_133b` has empty `Focal` values. `sw16_115a` has no S19A rows.
- May 2018 `sw18_140a/b` has coda sheets and click-time depths, not S06 10 Hz records. The Gulf of California tags have depth and no sound. Norway paired tags have click trains, not S19A Focal social-coda labels.
- [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) has not delivered a new synchronized encounter.

So the next test uses the leftover third tags as listeners.

## Stage and check

Stage 4, Listener. A timing or movement excess on spent dates cannot pass “held”, “transferred” or “settled”. The progress bar stays where it is. This study can at most put an exploratory pattern on record, or show that these third tags cannot tell.

## What was already seen

#4057 scored 0 cues on 119a/b, 078a/c, 090a/b and 091a/b. #4219 scored 0 cues on 106a/b, 114a/b and 100a/b. [T-2858](../../theories/current/tag-names.md) gave camera clocks for 061a and 090c. [T-3279](../../theories/current/partner-coda-first-click.md) used 061c as a listener for first search clicks and noted that S19A lists none of its codas. I have not computed the third whale's depth change after a companion Focal coda. I have not opened the outcome windows of this plan. I have read tag inventories, wear times, published clocks and known faults.

## Data

- **S19A** retagged table of Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project ([SOURCES.md](../../SOURCES.md#s19a-retagged-deployment)), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns: `Tag`, `TsTo`, `Duration`, `Focal`, `nClicks`, `ICI1`–`ICI40`. Terms unclear: link only, counts only.
- **S06** prh10 records of Jacobs and colleagues ([SOURCES.md](../../SOURCES.md#s06-depth-and-posture)), v2, CC BY 4.0. Files and SHA-256 as in [experiments/inputs.sha256](../inputs.sha256): `sw15_061a` `bab1873b…`, `sw15_061b` `3d3e087e…`, `sw15_061c` `be609b63…`, `sw15_078a` `d5ddb193…`, `sw15_078b` `d72d1eeb…`, `sw15_078c` `88f7fb43…`, `sw15_090a` `3ea8e4fa…`, `sw15_090b` `277e832d…`, `sw15_090c` `a28ceb5e…`. Only `p` and `fs` are used. Records are opened with [tools/s06.py](../../tools/s06.py) default repairs (`faults,end,compass`). Compass does not enter. Depth faults and tag-off cuts do. Read `fs` from each file.
- **Wear times** from [experiments/behaviour-labels/deployments.csv](../behaviour-labels/deployments.csv), SHA-256 `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`. A second is on the whale if it is ≥ `on_whale_s` and < `off_whale_s`. The repaired S06 record must also still cover that second after the tag-off cut.
- **Known faults** ([tools/known_faults.py](../../tools/known_faults.py) for S06, S19A and these tags), and what this plan does:
  - S06 false first-second depths: repaired by `s06.py`.
  - S06 tag-off tails: records end at the `s06.py` cut when that cut exists; wear times still apply. 061a and 078b have no `s06.py` end cut; wear end is the deployments.csv value.
  - 078c skips 9–17 s at 16,346 s. Any time on 078c after 16,346 s is dropped, on that tag and on the mapped companion clock.
  - Drifting pitch and heading: unused.
  - S19A surface listing: both whales must be ≥ 5.0 m. A gap in a table is not treated as silence.
  - Focal as a loudness-like label: caller identity is the wearer's Focal coda on the caller's tag, then the double-credit drop below. Agreement with Focal does not prove hearing.
  - Shared clicks entered in two coda rows: the double-credit rule uses the same-call match of [unanswered_turn.py](../unanswered_turn.py), plus a 2 s start window, as #4057 did.
  - 090a/b have known double Focal credits. Those rows are dropped when another tag of the date has the same call.
  - Hebrew month names: dates come from the day list, not from parsing `Date`.
  - 061b rows 52 and 129 have click errors. This plan does not use long gaps or endings. Those two rows stay in if they otherwise qualify, and the result page will say so if either is scored.

S19A writes `sw061b`; S06 files are `sw15_061b`. Map `sw061a`→`sw15_061a`, `sw061b`→`sw15_061b`, `sw061c`→`sw15_061c`, `sw078a`→`sw15_078a`, `sw078b`→`sw15_078b`, `sw078c`→`sw15_078c`, `sw090a`→`sw15_090a`, `sw090b`→`sw15_090b`, `sw090c`→`sw15_090c`.

## Days, callers, listeners and clocks

A date is one encounter. All tags and both caller directions of one date stay together.

| Date | Caller tags | Listener tags | Why this listener |
| --- | --- | --- | --- |
| 2015-03-02 | sw15_061b | sw15_061a, sw15_061c | S19A has coda rows for 061b only |
| 2015-03-19 | sw15_078a, sw15_078c | sw15_078b | 078a/c were the #4057 pair; 078b is the unused third tag |
| 2015-03-31 | sw15_090a, sw15_090b | sw15_090c | 090a/b were the #4057 pair; 090c is the unused third tag |

078b is not a caller here: it has 9 Focal rows, and 078a/c already served as listeners on that date. 061a, 061c and 090c cannot be callers: S19A lists no rows.

Clocks, copied from the named sources. `TsTo` is seconds on that tag's S06 record clock.

| Pair | Mapping | Source | Bound used later |
| --- | --- | --- | --- |
| 061b → 061a | `t_061a = t_061b + 4986` | [T-2858](../../theories/current/tag-names.md), [after.txt](../tag-names/after.txt) | ±5 s |
| 061b → 061c | `t_061c = t_061b − 3833.84` | shared clicks, [T-3279](../../theories/current/partner-coda-first-click.md) | ±2 s |
| 078a → 078b | `t_078b = t_078a − 1224.22` | T-1229 sound clock, [three-tag-history](../three-tag-history/plan.md) | ±5 s |
| 078c → 078b | `t_078b = t_078c + 1242.6144` | [hear-who-clocks.tsv](../hear-who-clocks.tsv), `tA − tB` | ±1 s |
| 090a → 090c | `t_090c = t_090a − 4789` | [T-2858 after.txt](../tag-names/after.txt) | ±5 s |
| 090b → 090c | `t_090c = t_090b − 3340` | [T-2858 after.txt](../tag-names/after.txt) | ±5 s |

The run does not re-estimate these offsets. Clock check, after the primary score and not used to choose the verdict: repeat eligibility and the scored-cue count with every mapping moved by its bound, plus and minus. The primary score keeps the published mappings.

## Coda rows

A listed coda needs `nClicks` ≥ 2 and every used ICI > 0. Start `s` = `TsTo`. End `e` = `s + Duration` if `Duration` is finite and > 0, else `s + sum(ICI1 … ICI_{nClicks−1})`. Focal caller: `Focal` equals `1.0` (string or number). Intervals for matching: `ICI1` … `ICI_{nClicks−1}`. ICI reads stop at 40.

## Unit

One wearer Focal coda on the caller's tag, one third-tag listener. On 2 March one coda can meet two listeners. Those two views are not independent. The date is the cluster.

## Eligibility, in order, counts reported at each step

1. Wearer Focal coda on the caller tag.
2. **Double credit:** drop if any other S19A tag of that date has a Focal `1.0` row with the same click count, all intervals within 2 ms, starting within 2 s of the mapped start on that other tag. If the listener has no S19A rows, this step can still drop a coda that matches another caller-side tag of the day. It cannot drop a coda that only the unlisted listener made.
3. Mapped start and mapped end lie on the listener clock, inside `[0, last repaired listener sample]`. Caller end is the prediction time on the caller clock. Listener prediction time `t_L` = mapped caller end.
4. Caller and listener on the whale at prediction time, and both repaired records cover `[t − 90, t + 60]` on their own clocks. Drop 078c after 16,346 s, including a mapped image of those seconds.
5. Depth finite at every integer second `k` with `t − 30 ≤ k ≤ t + 60` on both tags. Depth at time t is `p[round(t × fs)]` of the repaired record, as `at()` in cause-logged-listener/score.py, using that file's `fs`.
6. Both whales ≥ 5.0 m at prediction time.
7. **Room:** absolute depth gap at prediction time ≥ 10.0 m. Cues with a smaller gap are counted and not scored. A 10 m approach cannot be read from a 2 m gap.

A cue that passes steps 1–7 is scored. There is no matched-control floor. A missing annotation is not silence. This test does not require the listener to be silent.

## Outcome

Caller's depth at prediction time is `d_C`. Listener depth `d_L(u)` at listener time u.

Primary outcome, listener metres towards the caller's depth at prediction time:

`towards = sign(d_C − d_L(t_L)) × (d_L(t_L + 60) − d_L(t_L))`

Positive means the listener moved towards the depth the caller occupied when the coda ended. The caller's later motion does not enter `towards`. If `d_C = d_L` the cue is already excluded by the 10 m gap.

Placebo: the same formula on the 60 s before prediction time, `sign(d_C − d_L(t_L − 60)) × (d_L(t_L) − d_L(t_L − 60))`. The caller's depth for the placebo is still the caller's depth at prediction time.

Cue excess = cue `towards` − placebo `towards`.

## Score, null, floor

Primary statistic: unweighted mean of date means of cue excess. A date mean is the mean of that date's scored cue excesses, all callers and listeners of that date pooled.

Null: 999 circular shifts of the caller's Focal coda times inside the overlap interval of that caller–listener direction, seed `20261227`. Each shift keeps the number of caller Focal codas and the two depth records, and moves only the coda times. The same eligibility and score are recomputed. One-sided p = (1 + number of shifts whose primary statistic is ≥ the observed statistic) / 1000.

Support floor, required before any “found” or failed-response reading: at least 20 scored cues, at least 3 dates with at least one scored cue, and at least 3 listener tags with at least one scored cue. If the floor is missed, the verdict is **inconclusive**.

If the floor is met:

- **exploratory support** only if the primary statistic > 0, one-sided p ≤ 0.05, all 3 dates have date-mean excess > 0, the primary statistic stays > 0 after leaving out the date with the most scored cues, and the mean of date-mean placebo `towards` is smaller than the mean of date-mean cue `towards`.
- **failed** if the primary statistic ≤ 0, or if the range of leave-one-date-out means lies entirely below +5.0 m.
- otherwise **inconclusive**.

A 5 m extra approach is the smallest change this plan treats as worth a claim, copied from #4057.

## What could this study detect?

Three spent dates cannot confirm a listener response. If every date mean is positive, the smallest one-sided sign probability is 1/8. A 5 m extra approach, if present on every scored cue, could still appear as a date-mean excess, but three dates cannot hold it. What this study can resolve is whether the third tagged whales have scoreable deep, separated windows at all, and whether a large excess appears on all three dates. If the floor is missed I will stop at inconclusive and will not relax the gap or the depth gate on these same encounters. I will not reopen the #4057 or #4219 pairs by changing their matching floor.

## What would count against a listener response

- Extra approach after the coda is no larger than in the 60 s before it.
- Shifted coda times produce an equal or larger statistic.
- The excess sits on one date.
- The two third listeners of 2 March disagree in sign.

Shared hunt remains possible even if the planned excess appears: own prior motion does not measure prey or an untagged whale. A camera clock bound of 5 s is small beside a 60 s outcome, but a cue near a depth change could still move. On 061a, 061c and 090c the listener's own calling is unknown, so a “companion” coda may be the listener's own call heard on the other tag.

## Commands, after this plan is committed

Inputs live outside the repository. `$D/S19A/dswp-2014-2016-retagged-maor-2025.csv` and `$D/S06/*.mat`.

```sh
python3 -I experiments/third-listener-depth/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/third-listener-depth/recount.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
```

The recount is a second program. It may share no scoring function with `score.py`. Both print the eligibility counts, the scored-cue count, the date means, the primary statistic, the shift p and the verdict.

Python 3.12 with NumPy and SciPy. No manual scoring steps.

## Rival predictions on the same cues

| Explanation | Prediction |
| --- | --- |
| Third whale answers the companion's coda | Mean cue excess > 0; cue towards larger than placebo towards; shift p ≤ 0.05; all three dates positive |
| Shared hunt / already converging | Placebo as large as the outcome, or shifted times do as well |
| Annotation or clock error | Double-credit drop or a clock move inside the bound changes the cue set |

## What this cannot show

That the third whale heard the coda. That Focal names the animal. A word or a translation. A causal effect of the sound. Independence from earlier uses of these three dates. A confirmation of #4057 or #4219. Silence of 061a, 061c or 090c.

## Dated notes before scoring

27 December 2026, after the plan commit and before any listener depth change of this study. Rules settled while writing the programs:

- Helper clocks used only for the double-credit drop, copied from [unanswered_turn.py](../unanswered_turn.py): `t_078a = t_078c + 2466.838` and `t_090a = t_090b + 1449.715`. The 078a/078b and 078b/078c clocks already in the table then agree with 078a/c to 0.004 s.
- Focal caller: `Focal` equals `1`, `1.0`, `"1"` or `"1.0"`.
- A record starts at 0. A record ends at `(n − 1) / fs` of the repaired file.
- Overlap on the listener clock: latest of the two wear starts and the two record starts, earliest of the two wear ends and the two record ends, after mapping the caller window onto the listener clock. The circular shift is drawn on the caller clock over that same overlap mapped back. Only wearer Focal rows of the caller whose start lies inside that caller-clock overlap are moved. Start and Duration move together. Each direction draws one shift uniform in `[0, overlap length)` from one NumPy Generator seeded `20261227`, directions in the order 061b→061a, 061b→061c, 078a→078b, 078c→078b, 090a→090c, 090b→090c.
- If no cue is scored, the primary statistic and the shift p are undefined and the verdict is inconclusive. The 999 shifts still run only when the observed scored set is non-empty.
- A shift that scores no cue is counted as not ≥ the observed statistic. The output reports how many such shifts occurred.
- Wear remains half-open: `on_whale_s ≤ t < off_whale_s`.
- Clock check moves only the six listener mappings in the table, each by its own bound.

27 December 2026, after a first score run that dropped one 54-click Focal coda because the program required `nClicks − 1` readable intervals. The plan already said ICI reads stop at 40. The programs now read the first 40 intervals of a longer coda. That 54-click row still fails the coda rule, because `ICI40` is 0. The first run scored 246 cues; the repaired run is the score.
