# A whale's own coda added nothing detectable to a forecast of its pitch variability

2026-12-23 · @aklto with Claude Code (Claude Opus 5.5) · PR pending · [plan](../../experiments/caller-own-stroke-plan.md) (committed first, `978d4fb`) · [scorer](../../experiments/caller_own_stroke.py) · [full output](../../experiments/caller-own-stroke-results.md)

**Not held by the plan rule, and the planned test could not have passed. Read it as no evidence either way.** We asked whether a tag wearer's own coda forecasts how much its body rocks in pitch over the next 10 s. Detrended pitch RMS was planned as a proxy for tail strokes.

On the seven development dates, neither cue improved a forecast from the whale's own recent pitch variability, turning, depth, vertical speed, pitch, roll, calling and bout time. An own coda scored −0.00040 and an own fast-opening coda −0.00034, so the planned default, any own coda, was frozen. On the later dates the frozen model changed the squared error by **−0.00009** (log-RMS units², equal date weight). It helped on **3 of 7** dates, rotation **p = .269**.

*Post hoc, after independent review:*
- **The frozen model could not have passed.** Its development cue coefficient was −0.0098. The most it could ever gain on the held dates is 0.000025, below the rotation null's 95th percentile of 0.00006. So the HELD branch of the plan rule was out of reach once development gave a near-zero coefficient. The plan did not foresee this.
- **The free estimate is open too.** Estimated freely on the held dates, pitch variability after an own coda was 0.056 log units (about 5%) lower than the frozen rival expects. The across-date 95% interval runs from −0.164 to +0.053, with 5 of 7 dates negative. Effects of up to roughly ±15% are neither shown nor excluded.
- **The proxy does not separate swimming states.** Over whole records it is about 2–3° in steep descents and at deep level alike. At the surface it ranges from 0.8° to 9.6° depending on the tag. It measures pitch variability, not tail strokes.

Stage 3 (Caller), check "held", was the target. **It is not passed.** The plan also said in advance that the later dates are already used ([which recordings count](../../experiments/README.md#which-recordings-count)). So even a pass would have been a planned test on reused recordings.

## What was measured

- **Moments:** every 5 s inside S19A calling bouts, needing at least one coda (any voice) in the previous 60 s. The grid, bout rule, rival features and cue definitions are those of [T-1938](../current/caller-own-turn.md), unchanged. Unlike T-1938 there is no pitch gate.
- **Outcome:** ln(0.5 + RMS of linearly detrended pitch, in degrees) over (t + 2, t + 12]. The 2 s gap keeps the cue coda's clicks out of the window.
- **Cue:** an own coda (S19A `Focal` = 1) starting in (t − 5, t].
- **Rival:** the same pitch measure over (t − 10, t] and (t − 20, t − 10], turning over the two previous 10 s, depth, 5 s vertical speed, pitch, |roll|, roll SD, codas in the last 60 s, own codas in (t − 60, t − 5], and elapsed bout time.
- **Model:** ridge-1e−3 linear regression fitted on all 3,189 development points (955 cue-positive) and frozen.

| Held date | Tags | Points | Cue + | Rival MSE | Cue MSE | Gain | Free residual difference (post hoc) |
|---|---|---:|---:|---:|---:|---:|---:|
| 2015-04-01 | 091a, 091b | 331 | 96 | .18839 | .18824 | +.00015 | −.073 |
| 2015-04-07 | 097a | 52 | 13 | .24516 | .24495 | +.00021 | −.150 |
| 2015-04-10 | 100a, 100b | 223 | 70 | .16476 | .16488 | −.00012 | +.022 |
| 2016-04-12 | 103a | 218 | 45 | .18198 | .18179 | +.00019 | −.047 |
| 2016-04-24 | 115b | 50 | 7 | .23360 | .23419 | −.00059 | −.191 |
| 2016-05-12 | 133a | 108 | 30 | .12245 | .12245 | −.00000 | −.109 |
| 2016-05-13 | 134a | 60 | 13 | .16955 | .17002 | −.00047 | +.159 |
| Equal-date mean | 9 tags | 1,042 | 274 | | | **−.00009** (3/7) | −.056 (−.164 to +.053) |

sw133b has no own coda and is not read. No point was lost to missing samples.

The scorer required finite samples up to t + 15, for the secondary window. The plan says t + 12. That removed 2 sw134a points and 94 sw106a development points at record edges. *Post hoc:* under the plan's reading, development has 3,190 points and the held counts and gain are unchanged (−0.00009, 3/7).

**Planned checks.** None of these is evidence for an effect. They show how little the frozen model moves.
- Without any single date, the gain stays between −0.00014 and −0.00001. With one tag per date it is −0.00015 (2/7).
- Leaving out held tags whose whale also called on development dates gives −0.00005 (3/5).
- A later window (t + 5, t + 15] gives −0.00006 (4/7).
- Dropping the 155 cue points whose own coda had a non-wearer coda within 1 s on the same tag gives +0.00002 (on the dates that keep ≥ 5 cue points, 4/5). That is about one ten-thousandth of the rival's error.
- The future placebo (own coda in (t + 15, t + 20]) averaged −0.00049. Per date, though, it swings from −0.0042 to +0.0040, far more than the real cue. A future own coda carries some information about bout state that the rival does not fully absorb. The placebo does not support the result.

**Recount.** A separately written program ([check](../../experiments/caller_own_stroke_check.py)) reads the same raw files and reproduces every count and every per-date gain to five decimals. It copies the date split, release cutoffs and edge rule, and hard-codes C1. It does not redo the selection, placebo, sensitivities or rotation.

## What it cannot say

- **The proxy is unvalidated.** Detrended pitch RMS also rises with turning, rolling and surface wave motion, and it does not separate descent from level swimming (post hoc check above). A true stroke detector (dorso-ventral acceleration band-passed at the stroke frequency) might behave differently.
- **Power.** The planned score could not exceed the null's 95th percentile. Only the post hoc free estimate bounds the effect, and only loosely.
- **Independence.** Points 5 s apart share windows. Whales recur across dates (TBB, LAIUS, JOCASTA, SOPH). Two tags of one date (091a/b, 100a/b) may record one encounter. Dates are the unit, and there are only seven. The last development date (2015-03-31) is the day before the first held date.
- **Credits and clock.** S19A `Focal` credits are not independently verified. A nearby `Focal` = 0 coda may be another whale or a duplicate annotation. The S19A clock is assumed to match the prh record, as in T-1938, without a separate check.
- **Coverage.** A coda by any whale is required in the last 60 s, so nothing is said about quiet periods.
- A feeding buzz is not tested here. #1939's review ruled that buzzes do not count as calls for this stage.

**Next step.** Any Caller "held" claim needs caller-attributed codas with tag movement on recordings no one has scored. None is public (see #1950 and the plan). Any rerun needs a validated stroke detector, and a power check before scoring: the largest gain the frozen coefficient allows must be compared with the null.
