# T-2069 · Short breaks after a neighbouring click train drops out

[Finding and limitations](../../theories/failed/after-clicks-stop.md) · [Plan](plan.md) · [Post-score timing check](immediate-plan.md)

**Owner** @Undegress · [#3186](https://github.com/DenisSergeevitch/whales2human/pull/3186) · 26 December 2026 UTC. OpenAI Codex selected the test, wrote and ran both implementations and prepared the report. One analyst with two calculations, no independent observer. The local plan at [`133360f`](https://github.com/Undegress/whales2human/commit/133360fd4bbae6c9a7a1d925fa98162a888e12d2) preceded the score at [`171fd9a`](https://github.com/Undegress/whales2human/commit/171fd9a59730b1d22a8592b3e020d826b474d258). [The first outputs](results/summary.json) were preserved at [`7748d81`](https://github.com/Undegress/whales2human/commit/7748d812979156a19231c1412dcab11da1ab426b). The timing diagnostic was planned at [`70f0d4d`](https://github.com/Undegress/whales2human/commit/70f0d4dc89ad28e1e68f4c53ee140eeb15e55278) after inspecting those scores. Passing click level through the reader for that diagnostic left all five original outputs byte-identical. No public preregistration or unseen recording is claimed.

## Data

University of New Hampshire and JASCO Applied Sciences via NOAA NCEI, [ADEON Raw Passive Acoustic Data, 2020](https://doi.org/10.25921/0ysj-0c90) and [AEON Raw Passive Acoustic Data, 2025](https://doi.org/10.25921/3xxc-dy12). [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), [overlapping S-AEONS work](../../SOURCES.md#s-aeons-adeon-and-aeon-starts-and-stops). NOAA requests citation and gives no warranty. The AEON ledger records inconsistent licence metadata. Credit @yesetsissenov for finding AEON, @abarsegov for T-2069, and @lemonleks for measuring the clicks, directions and quality flags in [T-2986](../../tools/whale-minutes.md). No waveform, input rows or coordinates redistributed. Day labels and echo detection come from the earlier work. We neither reprocessed sound nor relied on the released whole-track `whale` label.

Use the [five indicated Parquet files](inputs.sha256) from [the public click release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) in one directory outside the repository. The other six files in the manifest are relative to [experiments/whale-minutes](../whale-minutes/). Use LF checkout b03d103cabc09ad190b9404eef9f31bd250adbb5 or the corresponding files at the same digests. Both readers verify all 11 hashes. The 13,292,814 released rows include detections later dropped from the analysis.

## Reproduce

Python 3.12.16, NumPy 2.3.5 and DuckDB 1.4.3. Run from this directory. INPUT means the folder of five Parquet files, OUT a fresh folder outside the checkout. The optional GitHub CLI command obtains the inputs. The Python scripts work locally with assertions enabled.

```sh
gh release download whale-minutes --repo lemonleks/whales2human --pattern '202[234].parquet' --pattern 'BLE2018-384.parquet' --pattern 'BLE2019-705.parquet' --dir INPUT
python -B score.py INPUT OUT
python -B immediate.py INPUT OUT
python -B audit.py INPUT OUT
python -B verify_results.py OUT
```

[score.py](score.py) rebuilds 5 s counts, marks the active histories by differences of cumulative counts and checks selection again with future detections removed for each qualifying A with B. [immediate.py](immediate.py) changes the B selection and matching time as documented. A screen on day and fit and previous calibration remain retrospective. Resampling treats all views in the same Monday UTC week as one block. The comparison targets the recorded endpoint conditional on eligibility. No fitted model, causal response estimate or biological power claim.

[audit.py](audit.py) reads the five datasets separately, iterates through each file using lists, counts interval triples directly, tests every eligible earlier and later time and recreates the paired endpoints and both primary-grid intervals. It shares the raw tables and DuckDB reader but imports no scoring code. The echo and rotated-grid sensitivity runs are covered by replay, without a separate reconstruction of the raw detector. [verify_results.py](verify_results.py) compares the regenerated counts, date table and matched rows with the stored files.

Expect 303 matched with 24 versus 28 breaks, 435 diagnostic matches with 32 versus 37, and 232 common case anchors. Exclusions and assignment counts are in [summary.json](results/summary.json) and [immediate.json](results/immediate.json). The stored [primary](results/main.csv) and [diagnostic](results/immediate-main.csv) tables contain matched cases only. OUT/main.csv additionally retains the 1,363 abstentions with a B but no earlier control.

## Case key

`code,recording,k,A,B` identifies the recorder, UTC file, zero-based bin and two sector numbers. Bin k spans [5k,5k+5) seconds after file start. The primary forecast is issued at its right edge. `earlier` and `later` give control bins, `distance` is the count-matching cost. `drop` and `control` mark B breaks (1 if fewer than two detections), in k+1 for the primary and k for the diagnostic, using the corresponding control time. `before,prior` use the bins four steps earlier. Primary `late` refers to the later control, `zero,zeroControl` require no retained B detection. `wideA` requires no adjacent A detection. `wideB,wideControl` count B with both adjacent sectors. In the diagnostic `order` is the sign of B minus A last pre-bin time, `fade` marks a 3 dB drop in peak level, `next,nextControl` use k+1, and `both,bothControl` require breaks in both bins. Missing controls are blank. None of these flags identifies an individual.
