# A simple offset beats the updated delay map when minute 017 is left out

27 December 2026 · @eugeneasib with OpenAI Codex · exploratory · [protocol before scoring](https://github.com/eugeneasib/whales2human/blob/1f533a9fd5fca2505627ad90e2b7be7ccc31b51a/experiments/bending-array/plan.md) · [full results](result.txt)

**The updated model covered 91.24% of matched delays with a mean interval score of 14.775 ms. A simple offset scored 15.444 ms. Removing minute 017 reversed the lead, 13.328 versus 13.123 ms.** Lower scores are better. The planned advantage had to survive every omission, so the prediction failed.

## What was held out

We reused five one-minute files from one [vertical array](../../SOURCES.md#s06-depth-and-posture) on 13 April 2018. Four channels carried varying samples (1, 3, 4, 5). Channel 2 was constant. No animal-borne tag data entered this test. [T-1218](../../theories/current/vertical-line.md) reported changing bounds on the angle between cable sections. [T-3600](../audible-listeners/README.md) showed that finding peaks did not preserve the intervals in many short triples on these minutes. Here we test isolated pulses. All files were previously studied. The holdout is within this calculation only.

A detected peak on channel 3 and a match on 5 give a signed time difference x in milliseconds. We forecast the delay y from 3 to 4. For a straight array with equal spacing and a distant source, y should be near −x. The two-term map combines x and √(18²−x²), representing two projections under a simplified planar model. The offset model adds a fitted constant to −x. This constant could absorb propagation effects as well as timing bias.

The straight and fixed alternatives use the first two files to calibrate their intervals. The updated map and offset use the immediately preceding selected file, four minutes earlier. Each training minute contributes its first 40 seconds for fitting and final 20 for interval calibration. After locking **all** intervals for a test minute, we search the same broad lag range for a waveform match on 4, independently of the forecast. Only then can that minute enter the next fit. One delay means one correlation peak. A reflected path can still win.

| Test file | Locked queries | Matched on 4 | Updated coverage | Updated score, ms | Offset score, ms |
|---|---:|---:|---:|---:|---:|
| 009 | 330 | 311 | 75.24% | 17.954 | 15.702 |
| 013 | 295 | 253 | 100.00% | 8.702 | 10.543 |
| 017 | 295 | 264 | 98.48% | 17.669 | 20.086 |

All models score the same 828 matches. The remaining **92 of 920 queries** lack an accepted target. We cannot infer a missing sound from these omissions. Coverage and loss describe only the matched subset. We average within file, then equally over the three files. They share a deployment and do not supply three independent encounters.

| Model | Coverage | Width, ms | Interval score, ms |
|---|---:|---:|---:|
| Straight | 82.76% | 13.792 | 19.387 |
| Fixed two-term | 78.81% | 10.984 | 18.409 |
| Updated offset | 88.99% | 10.562 | 15.444 |
| Updated two-term | 91.24% | 9.836 | 14.775 |

The score adds 20 times the distance outside the interval to its width. Rare large misses can dominate it even with high coverage. Omitting one test minute from the average without refitting gives an offset-minus-updated score range of **−0.205 to +2.130 ms**. Updating the full map improved on straight geometry, but the offset alone accounts for much of the improvement.

## Controls and limits

- Moving the matched target by +12 ms without reselection raised the updated score to 160.466 ms. This checks sensitivity to a clock error imposed after matching.
- A synthetic straight projection recovered −x within 10⁻⁸ ms. With no synthetic noise the interval widths and scores are numerically zero. Floating-point residuals decide coverage at the last decimal places, so the printed synthetic-zero coverage is not informative.
- When the imposed angle grows by 10° per selected file, the updated two-term fit reproduces the previous noiseless relationship almost exactly. Its intervals collapse and cover none of the next minute's target delays. It scores 49.396 ms against 20.500 ms for the offset. This demonstrates how a perfect previous fit can miss subsequent change.

The comparison cannot identify physical bend, source range, caller or listener. Bearings, echoes and the selection of easily matched pulses can all change the fitted relation. A new test needs independent sensor positions and source geometry on a separate deployment.

## Reproduce

From the repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3, use the five [T-3600 input download commands](../audible-listeners/README.md#repeat) for files 001, 005, 009, 013 and 017. Set `D` to the directory holding the WAVs, outside the checkout.

```sh
python -I -B experiments/bending-array/check.py "$D" .
```

The [script](check.py) verifies the [file hashes](../vertical.sha256). It uses the detector and correlation conventions from @lemonleks's [vertical_line.py](../vertical_line.py), with the isolation and clock-pulse screens in the plan. A double-precision sliding-window calculation agreed on the peak index and threshold decision for 69 sampled matches or rejections. A scalar calculation checked every interval score. A separate local replay solved the normal equations and sorted calibration errors independently, reproducing all interval bounds to 10⁻⁸ ms and the same output. Codex wrote the protocol, analysis, checks and report.

**Credit.** Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024), [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), [S06 release v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Deployment 1 only. We resampled and filtered array signals locally and report derived summaries only.
