# T-4249 · Two first clicks, two possible continuations

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Result](../../theories/failed/second-pairing.md) · [Plan](plan.md) · [Follow-up after the first grid](extra-plan.md) · [Error criterion and proof](geometry.md)

The predicted agreement failed. Codex formulated the measurement question, implemented the extraction and the numerical methods, and checked with a second implementation. This comparison uses annotated times on one previously examined deployment. It tests a necessary measurement step for [#4246](https://github.com/DenisSergeevitch/whales2human/pull/4246). No biological response is being scored.

## Replay

From repository root use Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.2 as tested. The first two commands use constructed examples only.

```sh
D=experiments/second-pairing
python -BI "$D/verify.py"
python -BI "$D/extra.py"
```

For the field replay set DATA to the local directory containing the S19A and S07 subdirectories named in [the existing input manifest](../stereo-caller-label.sha256). The root of a full project checkout containing this manifest and [the paired-recording map](../stereo_caller_label.py) may be supplied separately with `--root`. The two reference files are read as data. No downloaded program is run. Input versions, overlap checks and rules are fixed in the [plan](plan.md#data-and-non-overlap).

* [S07 WhAM](../../SOURCES.md#s07-wham-clips), [Paradise et al. (2025)](https://arxiv.org/abs/2512.02206), Dominica Sperm Whale Project via Project CETI. [Recording archive at a2e5d6d](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be), CC BY 4.0. The calculations select short windows and transform channel spectra. No sound is supplied.
* [S19A](../../SOURCES.md#s19a-retagged-deployment), the same field project via [Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665). [Retagged annotations at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Separate dataset terms unclear. Link only.

```sh
python -BI "$D/score.py" "$DATA"
python -BI "$D/drift.py" "$DATA"
python -BI "$D/extra.py" "$DATA"
python -BI "$D/verify.py" "$DATA"
```

Expected summaries are [score.txt](score.txt), [drift.txt](drift.txt), [extra.txt](extra.txt) and [verify.txt](verify.txt). Keep assertions enabled. [recordings.py](recordings.py) supplies the common extraction. All scripts print only aggregate results.

## What counts as an observation?

We use the existing mapping by @egbred ([#748](https://github.com/DenisSergeevitch/whales2human/pull/748), [#914](https://github.com/DenisSergeevitch/whales2human/pull/914)) and check its version, headers, durations, bytes and overlap. Of 219 verified WAV files the mapping uses 218. All 71 predicted intersections of mapped clips have a unique exact alignment within one frame of the predicted offset. One overlap supplies one observation. The second crop verifies the samples and does not supply independent evidence.

A pair requires two adjacent, oppositely assigned onsets with both second clicks still to come. All four marks must have clean, separate cuts on a single common recording. Both crops must contain those same raw cuts. Of 25 nominations two failed the clipping screen and one lacked disjoint windows. The remaining 22 cover five activity blocks. Of 101 isolated calls, three failed clipping. The 98 retained references provide 59–89 controls in four other blocks for each test block. A mark may appear in at most one retained pair. A reference never comes from the current block. The repeated peak-signature check and the interval check address exact copies and overlapping crops. Neither rules out shared animals or behavioral state.

The template in [#914](../../theories/current/stereo-caller-label.md) compared coda directions. Here each pulse is measured independently inside a 721-frame raw cut. Subtract the cut mean on each channel. Find the first maximum of summed absolute amplitude within 240 frames of the nomination and check clipping and strength as in the [plan](plan.md#pulse-measurement). The pulse segment contains 120 frames with symmetric Hann weighting. Use 33 bins from 3 to 35 kHz. A candidate assignment partitions these four spectra into two pairs. All scores receive the same cuts. We do not train on later clicks of the same row.

## Reading the summaries

* [score.py](score.py) reports order, level, spectrum and the [shared stereo transfer](geometry.md). Each pair contributes one vote and ties count half. The block comparison averages first within block, then equally across blocks. Omissions remove one block's votes with the original decisions fixed. The threshold check asks whether exactly one assignment falls within the observed variation of isolated calls. No matter how far apart the two costs, both can be outside this tolerance.
* [drift.py](drift.py) holds that tolerance fixed and gives each proposed path its own gain and delay change. The first grid bounds the minimum correction and, separately, how often a decision stays unique for **every** prescribed change. For instance, nine to ten listed assignments are unique even under every correction. A different question is whether exactly one assignment is feasible under **some** correction. Only this latter question goes to [extra.py](extra.py). Subdivision at two ambiguous assignments checked 1,900 centers, down to one quarter of the original cell widths. The bounds leave no cases undecided on this panel.
* [extra.py](extra.py) also uses one constructed path, applying the two opposite channel phases to each frequency while keeping total spectral amplitude and the same four observed centers. The cosine and quarter-cycle profiles differ in initial phase. The linear profile uses future timing by construction. The empirical cuts and tolerances stay fixed. These controls are conditioned on the original nomination and screening. They are not replications or biological false-alarm rates.
* [verify.py](verify.py) reconstructs the retained peaks with integer arithmetic and computes direct Fourier sums. It confirms the 284 retained spectra, all 44 assignment costs, the thresholds and decisions, and 264 additional grid checks using a generic complex eigensolver with a different scalar optimizer. It checks every retained evaluation peak against the calibration cuts used for its block and conversely. This is a separate numerical calculation sharing the nominated rows, filters and mapping. No independent acoustic source labels are available.

## Limits

The [overlap audit](../../theories/current/second-voice.md) and [audio check](../../theories/current/caller-audio.md) both caution against reading the assignments as known identities. Our screening cannot identify missing direct pulses, unknown echoes or an unlabelled intervening source. Role assignments, waveform clipping and crop availability can select on the outcome. The common sample clock does not locate the listener, reconstruct hearing times or separate a moving transfer from two sources. The finite window itself can disrupt a constant transfer. This is why a discrepancy with a row or a better level score cannot establish the true assignment.
