# T-1566 follow-up · Vertical pace changes within overlapping dives

**Inconclusive.** The equal-block signed agreement was +0.011 for concurrent dives and −0.048 for the phase-matched comparison dives. The +0.059 excess was below the planned +0.10 target, with a within-encounter interval of −0.109 to +0.276. At nominal tag times, restricting both comparisons to similar starting depths and prior vertical travel reversed the sign (−0.269). Together these results leave open whether the excess reflects contemporaneous movement.

@SeiOkami with OpenAI Codex · 2026-12-24 · [PR #2394](https://github.com/DenisSergeevitch/whales2human/pull/2394) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/21d6beeb265fa5d29b1b02ccfc655198fdd9537e/experiments/paired-vertical-pace/plan.md) · [T-1566 parent](../../theories/current/same-depth-again.md)

## Each overlap against two adjacent dives

The four March 2007 pressure records come from one previously studied deployment group. T-1566 compared whole-dive depths. Here each whale's vertical pace change is the difference of two successive one-minute depth displacements. Paired signs score +1 for agreement and −1 for opposition, with 0 when either change is under 3 m. For each minute in an overlapping deep span, compare the live partner with that partner at matching phases of earlier and later dives. The primary estimate gives each paired overlap equal weight within its six-hour block and each block equal weight, after averaging nine clock shifts between −120 and +120 s. The repeated anchors and dyads share tags and dives.

| Comparison | Anchors | Dive overlaps | Blocks | Agreement excess |
| --- | ---: | ---: | ---: | ---: |
| Primary, both comparison dives | 204 | 43 | 8 | +0.059 |
| Without the pair flagged in [T-1669](../../theories/current/gulf-clocks.md) | 130 | 31 | 7 | +0.057 |
| Swap which whale gets the comparison dives | 197 | 39 | 9 | +0.112 |
| Nominal time, both controls also match starting depth and prior travel | 42 | 17 | 4 | −0.269 |

The actual-versus-earlier contrast was +0.093 and actual-versus-later was +0.024. The primary raw offset comparisons yielded 508 wins, 788 ties and 540 losses across 1,836 anchor-offset cells. The 43 overlap averages yielded 23 positive, 4 tied and 16 negative contrasts before block weighting. The most negative overlap averaged −0.778.

| Relative time of the comparison whale's records, s | −120 | −90 | −60 | −30 | 0 | +30 | +60 | +90 | +120 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Excess | −0.364 | −0.082 | +0.003 | +0.261 | +0.292 | −0.105 | +0.290 | +0.318 | −0.086 |

Deleting one block at a time left −0.036 to +0.103. Deleting one dyad left −0.021 to +0.069, and deleting one tag left −0.034 to +0.086. The logged tag times have no independent relative calibration in this archive, and no offset was selected from the table. The 95% block-resampling interval describes variation within this deployment. It cannot establish precision across whale groups. Even a consistent excess could be due to a short-lived shared environmental change.

## Post hoc comparison of block and overlap weights

The [owner review](https://github.com/DenisSergeevitch/whales2human/pull/2394#pullrequestreview-6489447106) asked how overlaps were distributed across blocks. Each overlap contributes an average over its anchors and the same nine clock offsets. The block excess is the mean of those overlap averages. Blocks are assigned by the midpoint of the nominal overlap. Anchor counts are minute-by-overlap counts.

| Six-hour block start (UTC) | Anchors | Overlaps | Agreement excess |
| --- | ---: | ---: | ---: |
| 2007-03-27 18:00 | 3 | 1 | +0.203704 |
| 2007-03-28 00:00 | 99 | 15 | −0.010000 |
| 2007-03-28 06:00 | 27 | 9 | −0.035332 |
| 2007-03-28 12:00 | 20 | 4 | −0.172619 |
| 2007-03-28 18:00 | 38 | 8 | +0.056961 |
| 2007-03-29 00:00 | 7 | 4 | −0.253472 |
| 2007-03-29 06:00 | 1 | 1 | +0.722222 |
| 2007-03-29 12:00 | 9 | 1 | −0.043210 |

Under the planned weighting, the two most positive blocks each get one eighth of the weight despite contributing only one overlap apiece. One has one anchor and the other has three. Giving all 43 overlaps equal weight reduces these two blocks' combined weight from 25% to 4.7%. The mean changes from the planned **+0.058532** to **−0.019394**. Blocks with many overlaps contribute more to the latter estimate. Both estimates are below the planned +0.10 target. Shared whales, repeated dives and contemporaneous conditions can link the overlaps, so the post hoc mean is a sensitivity within the same deployment.

To reproduce the table and both means from the pinned archive, run `python -I -X utf8 experiments/paired-vertical-pace/block_weights.py PATH_TO_ACCESSORY_ZIP`. The diagnostic uses the independent verifier to reconstruct each overlap and calculates both weightings with exact rational arithmetic.

## Inputs, exclusions and replay

Use the pressure archive [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), also catalogued as [S1514G](../../SOURCES.md#s1514g-gulf-of-california-depths), released by Ladd M. Irvine, Bruce R. Mate, Daniel M. Palacios and Tomas M. Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0 1.0. The code verifies the archive digest in the frozen plan. No GPS positions or pressure rows are included.

The four tags supplied 226 qualifying deep dives, 146 deep spans of at least eight minutes, and 52 eight-minute overlaps. Of 297 geometric minute anchors, 30 lacked both controls, 19 lacked only the earlier one, and 44 lacked only the later one. The other 204 anchors covered 43 overlaps. The pre-plan geometry count of 45 included candidate overlaps as short as seven minutes when checking the 210 s margins. The frozen eight-minute gate governs the reported score. There were no duplicate, nonfinite or interrupted 1 Hz records within the selected input windows. The scored comparison followed the frozen plan.

Set numerical library thread counts to one. From the repository root with Python 3.11 and NumPy 1.26.4, run the two commands with the same downloaded archive.

~~~sh
python -I -X utf8 experiments/paired-vertical-pace/run.py PATH_TO_ACCESSORY_ZIP
python -I -X utf8 experiments/paired-vertical-pace/check.py PATH_TO_ACCESSORY_ZIP
~~~

The scorer reports `"verdict": "inconclusive"`, 43 overlaps and a primary excess of about 0.058532. The second implementation independently parses the pinned archive, rebuilds the coverage and control choices using exact rational phase arithmetic, recalculates binned scores, and checks the counts, nine comparisons, interval and robustness estimates. Replaying the source confirmed the counts and matched these estimates within 10⁻¹⁴. The next test needs independently calibrated clocks and enough deep overlaps to match absolute depth and prior motion in several separate encounters.
