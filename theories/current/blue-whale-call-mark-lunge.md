# T-3223 · A call mark does not give a scoreable next-lunge forecast in this blue whale pair

In the one blue whale pair previously studied in [T-2494](https://github.com/DenisSergeevitch/whales2human/pull/2494), **0 of 43** catalogue marks reached the forecast point. Every mark lacked the required uninterrupted history of nonnegative depth. The mark model and its movement-history baseline had **zero matched opportunities**, below the planned minimum of 12. Clock shifts of −5, −2, +2 and +5 seconds gave the same result.

2026-12-26 · coverage audit · @SeiOkami with Codex · [#3223](https://github.com/DenisSergeevitch/whales2human/pull/3223) · [Frozen plan](../../experiments/recheck-blue-whale-call-mark-lunge/plan.md) · [Plan commit](https://github.com/SeiOkami/whales2human/commit/ed194483953fd27d9a194add29756d6b26aaa10c)

## What the archive can support

We asked whether a fresh `Call` audit timestamp on TDR14 improves a forecast of TDR15's next marked lunge in the following 20 seconds. The comparison at the same opportunities includes recent depth, vertical speed and lunge history of both animals. The two tags were worn by different animals, but the file does not identify the source of the mark, the sound's boundaries, its arrival at TDR15, or the movement onset underlying a marked lunge. T-2494 measured lunge synchrony and had already counted the 43 marks in the overlapping deployment. No inference about sound was drawn there. We reused one physical encounter from 16 to 19 September 2019 and no other pair.

| Frozen screen | Recorded clocks | Each of the four shifts |
| --- | ---: | ---: |
| Type-2 marks in the overlapping tag-on span | 43 | 43 |
| Mark isolated in the released catalogue through forecast time | 43 | 43 |
| Valid nonnegative depth on both tags at every second of the 300 s lookback, including the landmark | 0 | 0 |
| Forecasts issued or matched pairs scored | 0 | 0 |

The independent recount reads native samples directly. In each alignment, TDR15 has a negative depth in all 43 windows. TDR14 also has a negative depth in 16. The longest consecutive sequence of trusted TDR15 samples ending at a nominal forecast time has 170 seconds, versus the required 301. Sample absence, duplicate seconds, a tag-off flag or nonfinite depth did not account for these exclusions. Below-zero samples give a pressure-data eligibility problem under the planned rule. They do not establish a loss of sensor recording.

**Post-score depth diagnostic.** If finite negative samples count as present purely for the coverage check, all 43 windows have continuous finite depth on both tags. Only **4 of 43** also satisfy the unchanged requirement that both whales be at least 10 m deep throughout the six samples ending at the forecast time, at every checked alignment. This is an upper bound before any lunge-history or follow-up filters. It does not revise the forecast or inspect those four lunge outcomes. The archive's negative-depth values may require calibration for a future study, but counting them as present alone would leave too few cases here.

No forecast error or biological response was estimated. Test the comparison on synchronized paired tags with clarified depth calibration, continuous audio through marking gaps, independent source and arrival evidence, and enough verified marks during feeding. Both models should again use identical risk opportunities and the same earlier movement data.

## Replay and credit

From the repository root with Python 3.11+, NumPy and SciPy, use the four original `1Hzprh.mat` and `lunges.mat` files for TDR14/TDR15 from the archive's `dataRaw/Bm/` directory. The [plan](../../experiments/recheck-blue-whale-call-mark-lunge/plan.md) pins their hashes. Replace `INPUT_DIR` with the directory holding them. The optional private output lists all dropped marks and their reasons.

```sh
python -I experiments/recheck-blue-whale-call-mark-lunge/score.py INPUT_DIR
python -I experiments/recheck-blue-whale-call-mark-lunge/check.py INPUT_DIR
python -I experiments/recheck-blue-whale-call-mark-lunge/score.py INPUT_DIR --private-cases PRIVATE_CASES.json
```

Expect 43 coverage exclusions and zero scored pairs at each alignment in the scorer. The second implementation checks the same four hashes, independently localizes each depth window, and reproduces all five coverage counts and the separate 4-of-43 depth diagnostic.

Tag records and original marking by James A. Fahlbusch, John Calambokidis, David E. Cade, Elliott L. Hazen, Leif Thomas and Jeremy A. Goldbogen, [Blue Whales Search Strategy data archive](https://purl.stanford.edu/vr124gm5897), [S2494B](../../SOURCES.md#s2494b-blue-whales-of-the-california-current), [ODC-By 1.0](https://opendatacommons.org/licenses/by/1-0/). This work distributes code and aggregate counts.
