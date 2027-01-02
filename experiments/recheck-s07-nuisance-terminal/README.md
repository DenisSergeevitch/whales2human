# T03 · Subtracting a stronger click helps recover a weak planted ending

On a reused Dominica stereo tag, subtracting a fitted competing click recovered **220 of 404** planted weak terminal clicks, up from **140 of 404** with ordinary two-channel waveform similarity. The respective detectors raised **5 and 6 alerts in 101 unaltered windows**. The gain met the planned margin for this engineering challenge. The broader audit recovered most real marks from neighborhoods with no eligible nuisance fit, so performance on naturally masked endings remains unresolved.

2026-12-26 · @SeiOkami with Codex · [#3235](https://github.com/DenisSergeevitch/whales2human/pull/3235) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/1da8a2099fbee27afd1ee8aca4f2e18b9c506f7b/experiments/recheck-s07-nuisance-terminal/plan.md) · Parent [T03](../../theories/current/endings.md) · Closest [#2698](../../theories/current/ending-sound.md)

## What was measured

The baseline matched the two-channel recording against earlier clicks of the target coda. The second method first fitted and subtracted a previously recorded click from the competing coda. Its fit used only the strongest click's core, at a distance from the planted target. Each positive copy added a previously withheld real final click at ±2 or ±4 ms, 12 dB below the competing click, while its matched background remained unchanged for the alert count. Both methods searched the same interval. Thresholds for each held recording block were set from unaltered windows in the other blocks. Unaltered windows can contain unmarked arrivals, so their alert count calibrates the addition challenge only.

| Comparison | Opportunities | Ordinary stereo match | With subtraction |
| --- | ---: | ---: | ---: |
| Planted recovery near the competing click | 404 additions in 101 backgrounds | 140 | 220 |
| Alerts in the same unaltered near windows | 101 | 6 | 5 |
| Planted recovery in offset windows | 404 additions in 101 backgrounds | 261 | 261 |
| Alerts in the same unaltered offset windows | 101 | 7 | 7 |
| Held real final mark, local search | 135 | 125 | 125 |
| Held real penultimate mark, local search | 133 | 124 | 124 |
| Pre-coda placebo matched to final marks | 135 | 7 | 7 |
| Pre-coda placebo matched to penultimate marks | 133 | 7 | 7 |

In the five recording blocks that met the minimum size, 95 recipient windows gave equal-block recovery of **33.90% versus 56.16%**, a **22.26 percentage-point gain**, versus zero gain in the offset check. Equal-block unaltered-window alerts went from 3.82% to 3.00%. Dropping any one supported block gave gains of +18.10 to +26.58 points, with +26.58 after dropping the largest. Subtraction gained 81 near recoveries and lost one that the ordinary detector found. Both methods missed 183 near additions. The distal search lies outside the subtraction template's support, so its agreement checks the unchanged baseline and calibration. The blocks are all within one spent encounter, and these omission ranges describe sensitivity to a block, without estimating population uncertainty.

The source join produced 148 PCM components. Three were excluded because of previously interpreted shared audio or the two known [#2698](../../theories/current/ending-sound.md) cases. There were 180 coda endings available as donors before pairing. Among primary candidates, 51 clips represented already selected components, eight were excluded by component or incomplete data, 48 lacked an earlier donor from a different annotated slot in their recording block, nine failed the nuisance fit, and one lacked the isolated nuisance pair. All selected cases had thresholds. The broader audit centered the search on a nominal hidden mark and tested an equally wide pre-start placebo. None of its accepted positive windows had an eligible nuisance fit. The broad recovery agreement therefore offers no comparison between subtraction and the original method on naturally masked clicks.

## Replay

Use Python 3.11, NumPy 1.26.4 and SciPy 1.16.2 with the pinned S07 WAV directory and S19A table. [Plan and constants](plan.md) include the duration, fit and exclusion rules, and the mapping credit. The only implementation correction before scoring was to load the same pinned checksum manifest from Git in a sparse checkout. After scoring, the order of summation for blocks was made deterministic, leaving every case decision unchanged.

```sh
python -I -X utf8 experiments/recheck-s07-nuisance-terminal/score.py DATA/S07 DATA/S19A/retag.csv
python -I -X utf8 experiments/recheck-s07-nuisance-terminal/check.py DATA/S07 DATA/S19A/retag.csv
```

Each replay accepts `--audit PRIVATE/cases.json` for the complete local score and exclusion list. The second replay shares the verified input join and gates, independently computes the nuisance fit, waveform correlations, thresholds and recovery counts, and checks generated cases with known answers. Both implementations agreed on every replayed decision, every selected time and scores to within 10⁻¹². No manual labels were added.

The sound is from Paradise, Muralikrishnan, Chen, Flores García, Pardo, Diamant, Gruber, Gero and Goldwasser with the Dominica Sperm Whale Project, [S07](../../SOURCES.md#s07-wham-clips), CC BY 4.0. The local marks are from Assayag, Gero, Paradise and Diamant, [S19A](../../SOURCES.md#s19a-retagged-deployment). One recording tag supplies both channels. Annotated slots serve as local grouping labels and cannot identify a whale or establish an independently arriving path. The next discriminating check needs verified weak real arrivals within a few milliseconds of a competing click, with an independent view of the direct paths. This result gives no estimate of successful recovery in that setting or of actual missed clicks after a natural coda boundary.
