# A whale's own coda did not forecast its own tail strokes

2026-12-23 · @aklto with Claude Code (Claude Opus 5.5) · PR pending · [plan](../../experiments/caller-own-stroke-plan.md) (committed first, `978d4fb`) · [scorer](../../experiments/caller_own_stroke.py) · [full output](../../experiments/caller-own-stroke-results.md)

**Not held.** We asked whether a tag wearer's own coda forecasts how hard it strokes with its tail over the next 10 s. On the seven development dates, neither an own coda nor an own fast-opening coda improved a forecast from the whale's own recent strokes, turning, depth, vertical speed, pitch, roll, calling and bout time (−0.00040 and −0.00034). So the planned default, any own coda, was frozen. On the later dates, the frozen model changed the squared error by **−0.00009** (log-RMS units², equal date weight). It helped on **3 of 7** dates. Rotating the whale's own codas within each tag gave a gain at least this large in 27% of draws (**p = .269**). The rival, mostly the stroke intensity of the previous 10 s, already says what the coda would add.

Stage 3 (Caller), check "held", was the target. It is not passed. The plan also said in advance that the later dates are already used ([which recordings count](../../experiments/README.md#which-recordings-count)), so even a pass would have been a planned test on reused recordings.

## What was measured

- **Moments:** every 5 s inside S19A calling bouts, needing at least one coda (any voice) in the previous 60 s. The grid, bout rule, rival features and cue definitions are those of [T-1938](../current/caller-own-turn.md), unchanged. Unlike T-1938 there is no pitch gate.
- **Outcome:** ln(0.5 + RMS of linearly detrended pitch, in degrees) over (t + 2, t + 12]. Fluking rocks the body, so this is a proxy for stroke intensity. The 2 s gap keeps the cue coda's clicks out of the window.
- **Cue:** an own coda (S19A `Focal` = 1) starting in (t − 5, t].
- **Rival:** stroke intensity over (t − 10, t] and (t − 20, t − 10], turning over the two previous 10 s, depth, 5 s vertical speed, pitch, |roll|, roll SD, codas in the last 60 s, own codas in (t − 60, t − 5], and elapsed bout time.
- **Model:** ridge-1e−3 linear regression fitted on all 3,189 development points (955 cue-positive) and frozen.

| Held date | Tags | Points | Cue + | Rival MSE | Cue MSE | Gain |
|---|---|---:|---:|---:|---:|---:|
| 2015-04-01 | 091a, 091b | 331 | 96 | .18839 | .18824 | +.00015 |
| 2015-04-07 | 097a | 52 | 13 | .24516 | .24495 | +.00021 |
| 2015-04-10 | 100a, 100b | 223 | 70 | .16476 | .16488 | −.00012 |
| 2016-04-12 | 103a | 218 | 45 | .18198 | .18179 | +.00019 |
| 2016-04-24 | 115b | 50 | 7 | .23360 | .23419 | −.00059 |
| 2016-05-12 | 133a | 108 | 30 | .12245 | .12245 | −.00000 |
| 2016-05-13 | 134a | 60 | 13 | .16955 | .17002 | −.00047 |
| Equal-date mean | 9 tags | 1,042 | 274 | | | **−.00009** (3/7) |

sw133b has no own coda and is not read. No point was lost to missing samples. Two sw134a points fell at the record edge (on development, 94 sw106a points did).

**Attempts to disprove the null result.**
- A future placebo (own coda starting in (t + 15, t + 20]) gained −0.00049.
- Without any single date, the gain stays between −0.00014 and −0.00001. With one tag per date it is −0.00015 (2/7).
- Leaving out held tags whose whale also called on development dates gives −0.00005 (3/5).
- A later window (t + 5, t + 15] gives −0.00006 (4/7).
- The only positive variant drops the 155 cue points whose own coda had another whale's coda within 1 s: +0.00002 on 4/5 dates. That is a hundredth of the rival's error and is not tested against rotation.
- The raw means go both ways. After own codas, mean Y was lower on 3 dates and higher on 4 (for example 0.672 vs 0.963 on 2015-04-07, and 0.904 vs 0.635 on 2016-05-13).

**Recount.** A separately written program ([check](../../experiments/caller_own_stroke_check.py)) reads the same raw files and reproduces every count and every per-date gain to five decimals.

## What it cannot say

- Detrended pitch RMS is a proxy. It also rises with turning, rolling and surface wave motion. A true stroke detector (dorso-ventral acceleration band-passed at the stroke frequency) might behave differently. It was not tried, to keep to the plan.
- Points 5 s apart share windows, and whales recur across dates (TBB, LAIUS, JOCASTA, SOPH). Dates are the unit, and there are only seven.
- S19A `Focal` credits are not independently verified. 57% of own-coda cue points have another coda within 1 s.
- A coda by any whale is required in the last 60 s, so this says nothing about quiet periods.
- A feeding buzz is not tested here. #1939's review ruled that buzzes do not count as calls for this stage.

**Next step.** Caller-attributed codas with tag movement on recordings no one has scored are needed for any Caller "held" claim. None is public (see #1950 and the plan). Until then, report own-coda movement tests on these dates as sensitivity checks.
