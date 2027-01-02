# S07 interior-click compactness and adjacent gaps

The matched result is **inconclusive**. There were 11 pairs in five recording sections, below the planned minimum of 30. A post hoc check using the click sheet alone gave 28 greedy pairs and a maximum of 32 before the acoustic screens and loudness limits. The planted positive test recovered the predicted direction in 92/92 trials on each channel, while the ordinary no-shape-change trial missed its accuracy tolerance on channel 1. A wider comparison on 358 clicks found higher held-section loss after adding compactness.

@SeiOkami with Codex · local exploratory analysis of the spent 2015-03-02 sw061b encounter. [Frozen plan](plan.md), [calibration locator correction before scoring](addendum.md). Local analysis preceded any public draft. Prior results [#3208](https://github.com/DenisSergeevitch/whales2human/pull/3208), [#2001](https://github.com/DenisSergeevitch/whales2human/pull/2001), [#2026](https://github.com/DenisSergeevitch/whales2human/pull/2026) and [#2075](https://github.com/DenisSergeevitch/whales2human/pull/2075) used this deployment for other measurements. The present question is whether an interior pulse is more compact when the longer of its two adjacent gaps comes first.

## Recorded contrasts

218 WAVs mapped to codas carrying 1,321 nominal marks. Seven malformed or repeated-sample rows were omitted from candidate selection. The remaining rows had 848 interior marks. The gap rule excluded 422, and another 42 had a nearby mark from a different train. No further candidates were excluded as competing views within 2 ms. Of the 384 measured opportunities before waveform screening, 23 failed the raw headroom screen and three had nonpositive corrected energy. There were no further losses from edge or SNR gates. The remaining 358 opportunities came from 174 WAVs and seven of the ten recording sections, with 240 longer-preceding and 118 longer-following gaps. Exact stereo sample overlap produced 70 file links in 149 components. No link joined distinct recording sections.

## Post hoc annotation coverage

[@crimeacs's review](https://github.com/DenisSergeevitch/whales2human/pull/3978#issuecomment-8123309564) checked how many pairs the annotation geometry could supply before audio. On the same 384 candidates, we reproduced 131 feasible candidate edges using the frozen section, ordinal, click count, time, file-edge and gap rules, with file lengths derived from the tabulated durations. Sorting by the five geometric distance terms and the original ties gave 28 pairs in five sections. Maximizing the number of feasible pairs subject to at most one use of each WAV gave 32. The waveform and loudness requirements can only remove feasible edges. The audio-based greedy result of 11 pairs is 39% of the annotation-only greedy count. The two greedy selections can differ because the audio-based ordering also uses loudness differences.

The median absolute difference between the adjacent gaps was 19.54 ms among the 56 marks in the annotation-only pairs, compared with 36.58 ms among all 384 candidates. The pairing geometry thus also narrows the gap contrast. The frozen 30-pair gate still governs the acoustic result.

## Acoustic results

| Comparison | Matched amount | Channel 0 | Channel 1 |
| --- | ---: | ---: | ---: |
| Corrected compactness, pooled | 11 pairs | 4/11 | 6/11 |
| Corrected compactness, equal section weights | 5 sections | 28.33% | 40.00% |
| Raw compactness, same pairs with a sham | 11 pairs in 5 sections | 28.33% | 40.00% |
| Sham 12 ms earlier, equal section weights | same 11 pairs | 35.00% | 30.00% |
| Corrected compactness after omitting largest matched section | 7 pairs in 4 sections | 29.17% | 37.50% |

The within-pair orientation benchmark is 50%. Both channels were correct in four pairs and incorrect in five. In two pairs only channel 1 was correct. Exchanging labels preserved the pairs and exchanged scores. Removing one eligible file at a time and rematching gave equal-section accuracies of 18.33–48.33% and 30.00–60.00%. Removing one recording section at a time gave 18.75–35.42% and 25.00–50.00%. These ranges describe leverage within one encounter.

The broader seven-fold comparison used all 358 opportunities with a target-gap-order label and valid bilateral measurements. Nuisance-only loss was 0.43172 nats per mark after averaging by coda and section. With compactness, same-channel losses were 0.44232 and 0.44265 for channels 0 and 1. Transferring the compactness feature to the other channel gave 0.44142 (0 → 1) and 0.44359 (1 → 0). Those losses describe a different comparison on a larger denominator. The matched and sham results each lacked their minimum coverage.

## Calibration and interpretation

Of 106 selected background windows, 92 met the mark and raw criteria. Each regime used these same 92. All 92 per channel were scoreable in the ordinary, gain and noise conditions. Positive recovery was 92/92 per channel in all three. Ordinary null ranks were 41/92 and 34/92, against the 0.50 target with tolerance ±0.10. The wider-gain null gave 40/92 and 34/92, and the noise stress gave 41/92 and 37/92. The rail condition rejected 92/92 per channel for both label scenarios. The planted uncertainty includes the fixed realization of gains. The ordinary randomization allocated the larger gain to the positive copy in 53/92 trials. None of these plants models a calibrated emitted whale signal.

Within a single tag deployment, the channels share propagation, clipping opportunities, local activity and uncertain multipath. Gap orientation and pulse compactness may capture how a recorder measures a click and its background. The observed matched result falls below coverage and one calibration gate, so the registered directional candidate is unresolved. These recordings do not identify a caller or recipient, demonstrate independent recurrence, or establish an animal's response. A future external test can apply the same measurement to previously studied S04 recordings with separate click sheets and the two matching receiver cuts identified in [#749](https://github.com/DenisSergeevitch/whales2human/pull/749). For that new test, count geometric matches on the S04 click sheets first and set the coverage gate before measuring compactness.

## Offline replay

Use Python 3.11 or later with NumPy and SciPy. The scorer and independent checker each limit numerical threads to one. Use Paradise et al. and the Dominica Sperm Whale Project [S07 WhAM](../../SOURCES.md#s07-wham-clips) release a2e5d6dd02fc60343e1288c33314e14e8b7aa5be (CC BY 4.0), and Assayag, Gero, Paradise and Diamant/DSWP [S19A retag](../../SOURCES.md#s19a-retagged-deployment), SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. The raw folder needs the pinned WAVs 1204–1422 excluding 1390. Use the pinned retagged CSV. These views describe the same audio encounter. S19A tables have no separate reuse terms identified here. Neither waveforms, annotation rows nor case lists are distributed. Keep commands' case files private.

    python -I -X utf8 experiments/recheck-s07-click-compactness/score.py WAV_DIR RETAG_CSV PRIVATE_CASES
    python -I -X utf8 experiments/recheck-s07-click-compactness/check.py WAV_DIR RETAG_CSV PRIVATE_CASES
    python -I -X utf8 experiments/recheck-s07-click-compactness/annotation_coverage.py RETAG_CSV

The checker rebuilds the selected candidates and both channels' acoustic measurements from the pinned WAVs and annotation table, then recalculates pairing, coverages, omissions, trial calibration and the larger loss comparison with an independent logistic optimizer. It verifies the 70 exact-overlap witnesses against true PCM and reconstructs the joined section groups from them. It recounts 358 measured candidates, 11 matched pairs and 1,482 calibration records including donor exclusions. The case file records exclusions, unmatched cases and counterexamples.
