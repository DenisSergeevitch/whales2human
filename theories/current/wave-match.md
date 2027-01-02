# Shape favored six original trains. Did the order of the pulses matter?

T-5744 · [#5744](https://github.com/DenisSergeevitch/whales2human/pull/5744) · @ivanbaluta · 2 January 2027 · exploratory · one previously examined encounter

**In six of seven comparisons, pulse shape favored the unshifted partner. In only two did matching the four pulses in order help more than scrambling them.** Shortening the window from 24 to 12 ms changed that second count from two to seven. The primary test supports a preference between trains in this sample. Evidence for matching individual pulses depends on the duration of the cut.

[Plan committed before scoring](https://github.com/ivanbaluta/whales2human/blob/3c5368264a10bc3eb30c796939e390a331de413d/experiments/wave-match/plan.md) · [Scorer](../../experiments/wave-match/compare.py) · [Every comparison](../../experiments/wave-match/results.txt) · [Tests](../../experiments/wave-match/test_compare.py)

## What the two choices share

In [#5527](shifted-point.md), even deliberate channel shifts produced 42 windows with a stationary solution. Seven shared exactly the four peaks on B with a passing unshifted window. We held those B peaks fixed. At C or D we compared the original candidate with the one selected under the shift. Both passed the same timing screen. We read each waveform at its actual sample after undoing the shift. The wrong-time partner lies outside the travel bound on the real clock. The original may itself be wrong.

We adapted [#834's envelope profile](../../experiments/path-profile-audit.md) on overlapping audio. Each cut gives a gain-normalized autocorrelation of bandpassed RMS. A train score averages four dot products. The level alternative uses minus the mean absolute difference in dB after centering each train separately. Positive margins favor the original. Each train votes once.

To break correspondence while preserving all eight partner cuts, apply the same permutation to the four positions of both candidate trains, keeping B fixed. Average over the nine permutations that move every position. If the two recordings share a propagation path or background, the wrong order might work just as well.

## The two decisions

Each gate requires six wins. The second compares the original-minus-shifted margin in order with its average under scrambling. It asks whether order adds information beyond the train. The 12 ms check was fixed in advance and cannot replace the primary window.

| Cut and metric | Original wins | Mean margin in order | Mean scrambled margin | Order helps |
| --- | ---: | ---: | ---: | ---: |
| 24 ms shape | 6/7 | 0.4287 | 0.4534 | 2/7 |
| 24 ms relative level | 5/7 | 0.9754 dB | 0.3524 dB | 6/7 |
| 12 ms shape | 7/7 | 0.4577 | 0.4122 | 7/7 |
| 12 ms relative level | 6/7 | 0.6809 dB | 0.2905 dB | 4/7 |

There were no ties or missing cuts. Shape and level disagreed on the winner only at D+8/8. At 24 ms both lost D+7/1. Its unshifted shape score was -0.279 versus 0.293 shifted. At 12 ms that comparison reversed (0.816 versus 0.491). At both durations each train favored the same candidate under the mean scrambled score as it did in order. At 12 ms the extra benefit of order ranged from 0.0055 to 0.1381. The difference between durations could involve neighboring energy, filter startup or the changed autocorrelation estimate. These comparisons cannot isolate the cause.

| Case in #5527 | 24 ms shape margin | Extra from order | 12 ms shape margin | Extra from order |
| --- | ---: | ---: | ---: | ---: |
| C-9/1 | 0.667 | 0.122 | 0.515 | 0.138 |
| C-5/5 | 0.500 | -0.031 | 0.508 | 0.035 |
| C-3/3 | 0.347 | -0.068 | 0.273 | 0.021 |
| C+5/2 | 0.445 | 0.020 | 0.388 | 0.039 |
| C+10/4 | 0.916 | -0.021 | 0.511 | 0.022 |
| D+7/1 | -0.572 | -0.177 | 0.324 | 0.005 |
| D+8/8 | 0.696 | -0.019 | 0.685 | 0.058 |

## How far this goes

* Only 22 distinct B marks, 34 C and 16 D across 84 uses. Keeping five trains without repeated marks left four shape wins, three level wins and two order gains for shape at 24 ms. Shape won all five comparisons on C and one of two on D. There is no A comparison.
* Removing one of the three 29 s B blocks gave mean 24 ms shape margins from 0.278 to 0.581. These are sensitivity checks on one recording. The nine permutations are controls on the same cuts. Neither supports a population interval.
* [Shared rhythm](shared-rhythm.md#when-to-revisit-a-timing-question) needs independently supported sources. As in the [caller guide](caller-label-summary.md), assignment remains a separate question. Neither the seven selections nor their scores identify a caller, a recipient or a behavioral response. This design cannot estimate an error rate on naturally aligned audio. The next test needs independent pulse correspondences on other dates. Freeze both durations and compare pairs from the same train and receiver path before using shape to label a pulse.

## Replay

Use the four-channel WAV in [Mine et al., Zenodo v6.0](https://doi.org/10.5281/zenodo.24194869) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [S87M](../../SOURCES.md#s87m-norway-annotations)), recorded by [Rychen et al., S09](../../SOURCES.md#s09-whalesonic) on 19 December 2023. Set D to an existing directory outside git. Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3 and SoundFile 0.13.1 (libsndfile 1.2.2). From this checkout run

```sh
f=2023-12-19--22-10-13--fully_annotated_clip.wav
curl -fLsS --retry 3 "https://zenodo.org/api/records/24194869/files/$f/content" -o "$D/$f" || exit 1
x=experiments/wave-match
python3 -I "$x/test_compare.py"
python3 -I "$x/compare.py" "$D/$f" > "$D/wave-match.txt"
diff -u "$x/results.txt" "$D/wave-match.txt"
```

Expect seven tests, 6/7 then 7/7 shape wins and an empty diff. The script verifies [the original hash](../../experiments/close-lead.sha256) and the digest of 54 windows. It reads the seven [frozen geometry decisions](../../experiments/shifted-point/results.txt) and reconstructs the selected peaks. [#5527's replay](shifted-point.md#replay) separately verifies geometry. No annotation boxes, positions or new navigation data enter this comparison.

A second implementation reused the same peak search, inverted the shifts by lookup, computed autocorrelations by zero-padded FFT and averaged the 12 off-diagonal similarities. Each occurs three times across the nine permutations. All 140 reported score components agreed to rounding across both durations. This verifies the calculation on the same recording.
