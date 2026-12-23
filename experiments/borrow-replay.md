# Replay the three-voice comparison

[Question and results](../theories/current/borrowed-rhythm.md) · [Initial plan](borrow-plan.md) · [Timing audit](borrow-audit.md) · [Overlaps](borrow-overlap.md)

Run from the root with Python 3.12.14, NumPy 2.3.5, pandas 2.2.3 and SciPy 1.17.0. Other versions may work. The scripts do not access the network. They check input hashes. Put the following in a directory outside the clone.

- [DominicaCodas.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv) from [Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, S01](../SOURCES.md#s01-dominica-dialogues) with Project CETI and the Dominica Sperm Whale Project. We used the first 4,930 historical rows, assigned IDs and inter-click gaps. [Gero, Whitehead and Rendell (2016)](https://doi.org/10.1098/rsos.150372) describe attribution using within-click pulses and photo-identification. These are different from the between-click gaps tested here. Event-level tracking is unavailable.
- The [S19A retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) from [Assayag, Gero, Paradise and Diamant](../SOURCES.md#s19a-retagged-deployment). Use its original file name. Use the same tag-release cutoffs, focal flags and duplicate-credit veto as the contact study. Role numbers stay within REC and tag. Neither the repeated wearer name nor a role number establishes identity.
- [Haifa_annotations.csv](https://drive.google.com/file/d/15y5Yt0IKtH9wzFNWkyzNdDUnhp-a62Kn/view) from [Aluma, Baron, Barrett, Baumgartner, Beguš and colleagues, S05](../SOURCES.md#s05-birth-encounter), the University of Haifa annotation team, Project CETI and the Dominica Sperm Whale Project. The article carries CC BY-NC-ND 4.0. Aggregate checks only. Compare [#104](https://github.com/DenisSergeevitch/whales2human/pull/104) and [#159](https://github.com/DenisSergeevitch/whales2human/pull/159).
- Under `wav/` place the 20 numbered files from [Orr Paradise et al., WhAM, S07](../SOURCES.md#s07-wham-clips), [DSWP audio at the pinned revision](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be), CC BY 4.0. See the `clip` column and hashes in [borrow-audio.csv](borrow-audio.csv). For example, clip 64 means `wav/64.wav`. This step is needed only for the last script's waveform analysis. Field recordings are by the Dominica Sperm Whale Project. No source recordings or original annotation files are redistributed. Respect each dataset's own terms, including unclear standalone CSV licensing.

```sh
sh experiments/borrow-replay.sh ../borrow-inputs ../borrow-output
```

## Reading the results

- `coverage.csv` counts earlier profiles. `resemblances.csv` distinguishes file-wide screening from fragments containing three labeled voices. The latter are a subset. Same-recording membership is used only for description. In these tables B and C are ordered by ID. A later appearance cannot qualify a voice for a forecast.
- `screens.csv` includes all screened historical and tag opportunities. In this table B is the most recent other role, C the next most recent. `neighbor` chooses between those two. `copy` also requires passing the producer and direction checks. `choices.csv` selects disagreements that pass those checks before scoring. Blank outcome fields mark exclusions. `summary.csv` includes all counts. Use buffer 0 for the main comparisons, 30 for sensitivity, `tags` for the first tag by date and `extra` for other views. Do not combine modes or buffers. The open mode measures the first four gaps of any series with five or more clicks but still delays the prediction until after the whole series.
- `recount.log` should end in 670 verified local profile decisions, covering all views, modes and buffers, with overlaps between tests. A separately implemented calculation recomputes role forecasts and checks the IDs and outcomes against the main ledger. `slot.txt` checks the birth labels with timing and tie order.
- `stability.csv` independently recomputes all 41 file-level 5R1 matches before changing the training pool. `order.csv` compares each adjacent cross-ID 5R1 pair against all credited calls of that type by the second caller in that file. Rank 1 means closest. `early.csv` includes the quality flag for the next mark. `audio.csv` counts click support using 2–17 kHz filtering, 0.5 ms RMS in each channel, geometric mean after normalizing by channel medians, and four times baseline within ±2 ms. The nominal row has factor 1 and zero shift. Other rows search common shifts from −450 to +450 ms in 0.25 ms steps and two alternative sample-rate ratios. These optimizations are diagnostic.

## Check the historical links

Post hoc source check following [@egbred’s #1011](https://github.com/DenisSergeevitch/whales2human/pull/1011). Save the [pinned map](https://raw.githubusercontent.com/egbred/whales2human/16f3ea48e2a1b22dea932173d39d810f1af41107/experiments/s07-join-audit/clip-rows.csv) as `../clip-rows.csv` without changing line endings. This check reads only the map, the catalogue and WAVs from the inputs above, and our own tables. It does not run #1011's detector.

```sh
python3 -I experiments/borrow_formats.py ../borrow-inputs ../clip-rows.csv
```

All **594** links in [borrow-links.csv](borrow-links.csv) agree with the map on both clip and catalogue ID. We read `codaNUM2018` from the mapped line, counting the header as line one. The script verifies the 20 selected WAV hashes and reads the rate and channel count from each header. Expect four 44.1 kHz mono clips in group 64 and 16 at 48 kHz stereo in groups 826, 1124, 1130 and 1133 (6, 2, 2 and 6 clips respectively). Locator agreement cannot validate a waveform.

For the full check, put all 594 WAVs with nonblank `clip` entries from [borrow-links.csv](borrow-links.csv) in the same `wav/` directory, using the same S07 revision. Run after the original replay. The script checks a combined digest of the WAV hashes in ascending clip order and requires uniform format within each group.

```sh
python3 -I experiments/borrow_formats.py ../borrow-inputs ../clip-rows.csv --coverage ../borrow-output/coverage.csv
```

Expect 236 mono clips at 44.1 kHz, 332 stereo at 48 kHz and 26 stereo at 96 kHz. The 48 kHz block contains 14 of 19 three-label fragments, including all nine with three earlier 5R1 profiles (13 calls). The remaining five offer zero eligible fragments. Retain the original fragment outputs for sensitivity checks only. The rejected 44.1 kHz **stereo** block of #1011 has no entries here.

## Where the clocks come from

[borrow-links.csv](borrow-links.csv) is a derived, frozen index from our earlier search. It records all 726 historical locators in 11 files including the 132 without a mapped excerpt. The recording key, eligibility indicator, clip link, sample offset and peak check are reused. The [S82R workbook by Diamant, Gruber, Gero and Beguš](../SOURCES.md#s82r-recording-identifiers) grouped the catalog rows. The earlier alignment also checked [Vachon, Hersh, Rendell, Gero and Whitehead (2022)](https://doi.org/10.6084/m9.figshare.19732274.v1) and [Zer0dot's duration runs](https://github.com/Zer0dot/sperm-whale-coda-labels/blob/f5f7a5ba19589efa341e7a33c80b3a32bff3042c/docs/FINDINGS.md). These are overlapping sources. Separate terms for the S82R workbook are unclear.

We matched ordered runs of clip lengths to call durations plus one second, then joined exact sample overlaps. Nominal start in nanoseconds is the rounded value of one billion times (start frame divided by sample rate plus 0.5). Groups have no common time origin. The 48 kHz projections cannot support historical call order. The older first4 flag requires four opening peaks in 3–16 kHz within ±3 ms, each beating at least 38 of 40 controls and reaching ten times their median. The fresh waveform audit reconstructs five groups from individual clips and verifies every overlapping sample. The historical source files contain no master clock and the audio index cannot verify attribution.
