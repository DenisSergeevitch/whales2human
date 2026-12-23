# Replay the skipped-turn experiment

[T02 report](../theories/current/skipped-turns.md) · [Initial plan](skipped-plan.md) · [Follow-ups](skipped-challenge.md) · [Overlap](skipped-wave-plan.md) · [Pulse search](skipped-paths.md)

Owner @yes-i-like-pina-coladas. Codex designed and ran the analysis, independently recounted the main decisions and audited candidate calls. These dates have been used for other analyses, including [#398](https://github.com/DenisSergeevitch/whales2human/pull/398). The plan preceded the primary score. The deadline, phase, waveform and movement checks followed it. No independent confirmation sample.

## Original inputs

Use local copies outside the checkout. Field recordings by the Dominica Sperm Whale Project. The scripts check SHA-256 against [inputs](inputs.sha256), [additional depth files](recipient-pace.sha256), [May cases](skipped-may.sha256) and the constant in [skipped.py](skipped.py). Only the following entries are needed.

- **D** contains [S19A](../SOURCES.md#s19a-retagged-deployment) `dswp-2014-2016-retagged-maor-2025.csv` from Assayag, Gero, Paradise and Diamant ([2026](https://doi.org/10.1080/09524622.2026.2684665), [pinned table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)). Use all tags to detect competing wearer credits and the first alphabetical tag each date for forecasts. We reconstruct click marks using onset and intervals and keep local roles. The repository has an Apache 2.0 license. No separate dataset license identified.
- **D/S06** contains `sw15_061bprh10.mat`, `sw15_085aprh10.mat`, `sw15_090aprh10.mat` and `sw16_103aprh10.mat`. [S06](../SOURCES.md#s06-depth-and-posture) by Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen ([2024](https://doi.org/10.1242/jeb.246442), [version 2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). We interpolate tag depth at selected times to check for movement.
- **M** contains the 27 nonduplicate [S04](../SOURCES.md#s04-may-recordings) first-sheet files listed under S04 in the input manifest, plus `sw140b_Coda_25.flac` and `sw143a_Coda_7.flac`. Gubnitsky, Mevorach, Gero, Gruber and Diamant ([2025](https://doi.org/10.1038/s41598-025-97009-z), [worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K), [audio](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE)). Focal 1 maps to role 1, nonfocal 0 to pooled role 2. Blank labels are unassigned. No standalone data license identified.
- **L/S01** contains [S01](../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv` from Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas with Project CETI ([2024](https://doi.org/10.1038/s41467-024-47221-8), [pinned file](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)). Used for duplicate annotation and competing start checks. Original terms apply.

## Run

From the repository root with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, xlrd 2.0.1 libsndfile and FFmpeg on PATH. Set D, M and L to the parent directories above. O should be a fresh directory. No raw samples are written.

```sh
sh experiments/skipped.sh "$D" "$M" "$L" "$O"
```

## Inspect

- `primary/ledger.csv` includes all decisions. `forecast.csv` includes 340 timing candidates. The 61 history exclusions comprise 53 close starts, five competing credits and three invalid histories. `cases.csv` contains all nine of 247 scored forecasts meeting the skip rule. IDs are S19A codaNUM2018 or S04 sheet rows counting the header. Labels A and B in uppercase are anchor times in seconds. Lowercase a and b are IDs. The next marks are na and nb, the periods pa and pb, and ra and rb are observed intervals in periods. `after` tests whether the full A slot follows the final click in the anchor series. `past` tests whether B started after the slot closed.
- `rates.csv` splits baseline errors and outcomes by date. `matches.csv` has the actual pair differences. `landmarks.csv` uses the end of A’s window as the decision time. Here `kind=skip` means still outstanding, regardless of later return. A blank `b_hit` means unknown. See `scores.log` for matched contrasts and the weaker history (`short/`).
- `context.csv` and `chronology.csv` locate the nine cases, earlier and later intervals, depth and legacy marks. `single.csv` and `phase.log` check single-role forecasts and rotated timing errors. Conditional on usable second returns, the updated clock wins 9/9, 131/185 and 23/43 in the three groups. The assignments in the log ignore date dependence and are descriptive.
- `levels.csv` compares a 15-sample RMS in the whole predicted slot to the weakest local peak within 2 ms of each reference mark. Mono, 60 kHz, fourth-order Butterworth, 3–20 kHz forward and backward. Expect −13.06 dB and −56.07 dB against the preceding three A trains. On May 23 the broader reference gives −52.84 dB. The values are digital level ratios.
- `overlap.log` gives the best delayed-copy fit among earlier marked series. `wave-events.csv`, `wave-controls.csv` and `echo-control.csv` describe the initial search. Four seed times were chosen by inspection. `pulse-search.csv` and `pulse-spacing.csv` record a second search. For 3–20 kHz, 5 ms, inspect unmarked peaks inside row 10 in `paths.log`. Expect six times near 30.065, 30.157, 30.245, 30.289, 30.378 and 30.496 s. The template is derived from the first four, so its recovery of those four is circular. Other likely sources and multipath are unresolved. No inferred mark changes the main analysis.

## Independent checks on the same recordings

The final three commands in [skipped.sh](skipped.sh) run an independent [integer and fraction recount](skipped-check/recount.py), a [second detector](skipped-check/blind.py) with [sensitivity checks](skipped-check/checks.py), and a [comparison](skipped-check/compare.py). The recount reads the source files separately. It checks all 247 scored histories against the main run, including both return IDs, classes and interval ratios. Inspect `recount/retained.csv` and `recount/pairs.csv`.

The second detector was told the first four times and the suspected total of six. It did not receive the last two times. It uses row 11 and row 10 marks as references, never the unmarked peaks. The [partial blind check](skipped-check/PLAN.md) returns seven peaks. A [follow-up](skipped-check/CHECKS.md) collapses one possible tail 3.30 ms after a stronger peak. See `overlap/peaks.csv`, `overlap/power.csv` and `overlap/grid.csv`. The retained six agree with the first search within one sample. Raw first differences and a forward filter show the impulses too. The template contrast fails to recover known nonwearer clicks in rows 4, 6, 8, 14 and 17 and admits a wearer click in row 12. It cannot reliably identify the source.
