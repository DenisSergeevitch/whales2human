# T-1894 adjacent-click audit: result

**PR #2282 follow-up · exploratory same-recording audit · 2026-12-23**

## Result

Applying T-1894’s rule on the 16 eligible tags in our subset gave a mean `sideways.fit` slope **−1.048530**, negative on **16/16** eligible tags. But the direct adjacent-click step estimate had higher residual RMS of log step than the original 20-second turn-rate × median-gap product. The equal-tag difference, `D = RMS(log A) − RMS(log P)`, was **+0.065573 RMS(log) units** (95% whole-deployment bootstrap **+0.055927 to +0.075120**, 10,000 draws). At the same time, same-window residuals aligned strongly (`r = +0.917004`). Both within-dive circular phase controls gave **p = .0010**.

The frozen decision rule is **inconclusive**. At this filter setting, neither endpoint distinguishes a fixed step from the window product: residual dispersion favors the product, while actual-window alignment beats the shifted control. These outcomes do not weigh against an even step. They qualify what can be inferred from a 0.08 Hz smoothed trace and provide no held-out confirmation or unsmoothed movement per click.

## Phase-control correction · 2027-01-02

The [January 1 review](https://github.com/DenisSergeevitch/whales2human/pull/2282#pullrequestreview-6580187820) found a deviation from [plan 3](../plan-3.md#score-uncertainty-and-shifted-control). The original scorer rotated the fitted `log(A)` residuals. The plan rotates `log(A)` first, then fits it against the original window controls, with `log(P)` residuals held fixed. Both replays now report both controls on the same 999 seed-9 draws. Three dives with fewer than five paired windows receive no rotation in either control.

| Within-dive phase control | Full null range | Central 95% | One-sided p |
| --- | ---: | ---: | ---: |
| Planned rotation of `log(A)`, then refit | −0.124589 to +0.038669 | −0.096162 to −0.007732 | .0010 |
| Original rotation of fitted residuals (plan deviation) | −0.129139 to +0.032203 | −0.096438 to −0.009423 | .0010 |

The observed r exceeds every draw under both controls. The planned replay gives the same inconclusive verdict.

## Post hoc diagnostics after review

The [independent review](https://github.com/DenisSergeevitch/whales2human/pull/2282#pullrequestreview-6485424497) replicated the primary values. A separate diagnostic script, `posthoc_diagnostics.py`, then reproduced these controls using the same pinned recordings and nuisance adjustment. Arithmetic mean absolute adjacent-click increments compared with the original product gave D **+0.002105** (deployment bootstrap 95% **−0.002906 to +0.006552**) and r **+0.987586**. The mean of each absolute increment divided by its actual gap, multiplied by that window's median gap, gave D **+0.001663** (95% **−0.004913 to +0.006712**) and r **+0.991797**. Both overlap zero and align strongly with the product. An even grid sampled from the original left edge, `s + arange(0, 20, median_gap)`, using the median grid increment gave D **+0.064354** and r **+0.923453**. The reviewer obtained about +0.068 and r=.920. The review did not specify the grid origin, so we cannot attribute the small difference to a particular implementation choice. The grid control preserves the dispersion difference, while alignment remains high; neither endpoint discriminates at this smoothing level.

The reviewer also reports shuffled-gap and half-gap controls, r=.916 and r=.914 respectively. At the frozen filter, the two-pass Butterworth amplitude response is about **2.5% at 0.2 Hz** and **0.06% at 0.5 Hz**, showing that faster motion is largely removed.

The 18-tag frozen roster excluded `sw16_134a` because that S429C label is a Norwegian whale. Adding the three pinned S06 files `sw15_061a`, `sw15_061c`, and `sw15_090c` gives 19 tags, 12 groups, 2,583 paired windows; D **+0.062516**, r **+0.916681**, and mean slope under the original formula **−0.999183**, negative on 18/19 tags. This is the 19-tag sensitivity without the Dominica alias. None of the 84,285 increments was zero. Some windows on `sw15_090b` and `sw15_100b` contained just seven intervals. The precision of a median varies with the number of intervals.

As a clock sensitivity, subtracting 11.23 s from `sw15_091a` click times after 6,432 s, then sorting them, gives 2,222 windows overall; that tag has 141 eligible windows and original-code slope **−1.703941**. Overall D is **+0.067965**, r **+0.915332**, and mean slope **−1.108035** (negative 16/16). Depth cannot independently calibrate this clock; see [the 11-second clock failure](../../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off). This sensitivity does not resolve the smoothing limitation.

### Dominica 134ad alias sensitivity

Added 2026-12-24 after [review](https://github.com/DenisSergeevitch/whales2human/pull/2282#pullrequestreview-6489265820). The S429C [source ledger](../../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and [clock audit](../../../theories/failed/thirty-checks.md#the-sources) identify `sw16_134ad` as the Dominica record for S06 `sw16_134aprh13.mat`. Keep S429C `sw16_134a` separate as a Norwegian namesake and depth-mismatch control. The added sensor file matches SHA-256 `c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6` in the S06 manifest. The script also verifies the S429C and [T-1632 attachment inventory](../../behaviour-labels/deployments.csv) hashes and the three extra S06 inputs used in the 19-tag diagnostic.

On 16,023 alias marks with finite listed depth and full ±5 s lag support within attachment, zero-lag pressure fit gives r **+.999889** and median listed-minus-pressure difference **−8.442 m**. After removing the median difference, the median absolute error is **0.873 m**. Searching ±5 s in 0.25 s steps gives a minimum of **0.796 m at +0.50 s**. The namesake gives r **+.330002** and centered error **75.274 m** at zero lag, with minimum **74.474 m** over the same search. These checks support source alignment at the scale of dive depth. They do not independently calibrate exact click timing. Use the recorded clock with no fitted lag or depth offset in the score. The 12.5-Hz S06 pressure and orientation are finite throughout the documented attachment interval. All 69 eligible alias windows, across four dives and 2,715 intervals, have their full click eligibility envelopes inside that interval. The latest envelope ends 153 s before recorded release. The filter still uses the full released trace as in the original analysis.

With the alias, the post hoc panel gives **20 tags, 13 deployment groups and 2,652 windows**, mean sideways slope **−0.987459** (19/20 negative), D **+0.061416** (deployment bootstrap 95% **+0.053551 to +0.069650**) and r **+0.916484**. The extra tag's slope is **−0.764693**. The independently adapted direct-loop checker reproduced all 2,652 windows, D, its interval, r and the mean slope to six decimals. The archived 20-tag run had 2,674 windows and slope about −0.94 with the namesake. This is a roster sensitivity on previously studied material at the same smoothing bandwidth. The frozen roster and decision remain as registered.

```sh
python -I -X utf8 experiments/scan-step/posthoc_134ad.py "$D/clall.txt" "$D/S06" "$D/S06-extra"
```

### Independent cross-dive check · 2027-01-02

In a [January 1 recount](https://github.com/DenisSergeevitch/whales2human/pull/2282#pullrequestreview-6582605055), @YevgeniyMovsesov with Claude Code independently recovered the primary slope, D, r and the 20-tag sensitivity on the same pinned recordings. Their post hoc control assigned each dive clicks from another randomly chosen dive in 100 trials. With those substitute clicks, D stayed positive (+0.034 to +0.061) and r stayed high (+0.916 to +0.940). The reviewer also fit the slope of `log(A)` on log median gap with the same window controls.

| Click times | Slope of `log(A)` on log gap | Slope of sideways turning on log gap |
| --- | ---: | ---: |
| Recorded clicks, 16 tags | −0.12 (date bounds −0.41 to +0.09) | −1.05 |
| Clicks from another dive, trial mean | +0.89 (reported bounds +0.46 to +1.28) | −0.01 (reported bounds −0.36 to +0.33) |

A fixed step predicts a slope near zero for `log(A)`. If turning rate is independent of the gap, the angle covered scales with the gap, giving a slope near +1. The change under click substitution is compatible with an even step in the smoothed 20-second windows. It uses the same turning and timing as the T-1894 slope and cannot distinguish scanning from gaze.

The recount also reports sensitivity to known source faults. False depths left the slope unchanged. The worn-time, 078c skip and posture-frame corrections applied separately gave slopes of about −1.04 to −1.05, the 091a clock correction gave −1.11, and applying the corrections together gave −1.12. With repaired posture frames the slopes for 061b and 090a were −0.80 and −1.60, respectively, and all 20 tags were negative in that panel. The reviewer also independently obtained −0.87, −0.88 and +0.06 for the posture-repaired second-plan trio, close to the [#3765 audit](https://github.com/DenisSergeevitch/whales2human/pull/3765). The cross-dive control, its slopes and these fault sensitivities are reviewer-reported post hoc results.

## Sample and exclusions

The source roster was fixed to 18 exact S06 v2 files whose tags also appear in S429C `clall.txt`; SHA-256 checks passed for each S06 file and the click table. The 3 faulty-axis tags `sw14_106b`, `sw14_114b`, `sw14_119b` were excluded, and the sensor file `sw16_134aprh13.mat` was excluded from the frozen roster because T-1953/#1953 identifies S429C `sw16_134a` as a Norwegian male. `sw16_133b` was absent. Of the 18 retained tags, `sw15_100a` supplied 39 and `sw16_115b` 25 original-eligible windows, below the frozen 40-window tag threshold. Thus 16 tags in 12 deployment/date groups contributed 2,223 paired windows and 84,285 adjacent click intervals across **111 contributing dives**. No paired window was excluded for a zero or nonfinite direct/product estimate. Three eligible dives with fewer than five paired windows were left unshifted. Leave-one-deployment D stayed positive, **+0.062664 to +0.067757**.

| Tag | Windows | RMS(log A) | RMS(log P) | Original slope |
| --- | ---: | ---: | ---: | ---: |
| sw14_106a | 108 | 0.526521 | 0.455305 | −1.029443 |
| sw14_114a | 150 | 0.399298 | 0.355423 | −0.673062 |
| sw14_119a | 210 | 0.469857 | 0.400513 | −1.478262 |
| sw15_061b | 113 | 0.503061 | 0.456524 | −0.291183 |
| sw15_078a | 179 | 0.508951 | 0.485521 | −0.301214 |
| sw15_078b | 117 | 0.605441 | 0.510815 | −1.305359 |
| sw15_078c | 122 | 0.571625 | 0.491690 | −1.118731 |
| sw15_085a | 103 | 0.511624 | 0.455781 | −1.067691 |
| sw15_090a | 179 | 0.531924 | 0.451811 | −2.131642 |
| sw15_090b | 109 | 0.462900 | 0.377431 | −1.398290 |
| sw15_091a | 142 | 0.497085 | 0.436918 | −0.751855 |
| sw15_091b | 93 | 0.560388 | 0.497146 | −1.083753 |
| sw15_097a | 172 | 0.545204 | 0.435994 | −1.231492 |
| sw15_100b | 136 | 0.365763 | 0.332948 | −0.759569 |
| sw16_103a | 91 | 0.521290 | 0.439829 | −0.939608 |
| sw16_133a | 199 | 0.455280 | 0.403389 | −1.215323 |

## Reproduction and checks

From the repository root with Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2, with pinned source inputs outside the checkout:

```sh
python -I experiments/scan-step/adjacent_step.py ../private/clall.txt ../private/S06
python -I experiments/scan-step/adjacent_step_check.py ../private/clall.txt ../private/S06
```

The independent direct-loop check, which imports no scorer code, matched **16 tags, 12 groups, 2,223 paired windows, 84,285 intervals, D +0.065573, interval +0.055927 to +0.075120, r +0.917004, both phase-control ranges and p-values in the table above, three short dives left unshifted, and original mean slope −1.048530 (16/16 negative)**. The coordinator’s separate dive count found **111 contributing dives**, including the same 3 unshifted short dives.

Failures retained in the development history: the first scorer attempt selected the wrong `clall.txt` fields and stopped before computing outcomes; a dated pre-score plan correction records that the data lines carry an unlabelled leading ordinal. After that fix, a first run computed but failed to print because the Windows console encoding lacked U+2212; UTF-8 output was committed and the same frozen rule rerun. The first independent check recomputed the result but stopped at an unpacking error before printing; that checker bug was committed and the independent recount then passed. No failed attempt produced a published score. Earlier malformed-plan commit `f42b969f29ccccdd20ecaf2ea7fd554c64ccdd3d` was also preserved and disclosed; the complete frozen plan is the following corrective commit `b3473b69f6d1a332dc60e1531d888f55eca37868`, amended before scoring for roster, windows, comparator and parser details.

## Limits

S429C does not independently establish that each click came from the tag wearer. Clicks from another whale could alter the median gap and the product. Both estimates use the same smooth trace. Sampling it on a regular grid produces similar agreement without using the exact click times. The p-value of .001 is the smallest attainable with 999 shifts.

S06 body orientation was low-pass filtered at 0.08 Hz with zero-phase `sosfiltfilt`, and the direct arm linearly interpolates that already-smoothed vector at click times. Filtering uses samples on both sides of each click. The audit therefore cannot reveal faster turns removed by smoothing, actual head motion, gaze, a target, prey range, or intention. S429C has no separate license identified; only code, source credits, and these aggregate summaries are published. All dates were used by T-1894 and other analyses, so this is a calculation/measurement audit on reused Dominica records, not biological replication.
