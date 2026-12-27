# Plan: does a marked call end where its clicks fade below what anyone could mark? (S62R audio)

Owner: @aklto. Agent: Claude Code (Opus 5.5). Track: T03 ([where a call ends](../theories/current/endings.md)). Written 2026-12-23 before any click level in this study was computed. Branch `s62r-end-level-margin`.

## Question and the rival it targets

Every ending test on this site (W01, W04, the matched peers) scores where an annotated row stops. One named rival to a real ending is that **the recorder or the annotator lost faint clicks**: the train went on, but the next click was too faint to be marked, so the row ends where the level fell below a floor. The other named rivals (an annotation convention that cuts at a gap, a click-count ceiling, two calls merged) are not tested here.

The two explanations predict different things about the **level of the last marked click**:

* **Real ending (rule):** the last click is about as loud as the other clicks of its row, well above the faintest clicks annotators still marked in that file. A missed next click would need a drop in level far larger than ordinary click-to-click changes.
* **Faint tail (rival):** the last marked click sits near that floor, so one ordinary drop, or the row's own falling trend, would put the next click below it.

## Data (examined before, but not for levels)

[S62R](../SOURCES.md#s62r-remote-codas): the 33 Haifa remote sheets (2022–2023, CETI22-027 and CETI23-037 to -239) and their 33 WAV files, hash-checked against `experiments/paired-opening.sha256` by the imported loaders. These recordings were not used to choose W01 or any ending rule. They were used by #1058 and W04 (sharp sevens), #1178 and `s62r-seven-merge` (merged sevens), T-1033 and T-1056 (pulse intervals, loudness asymmetry of joins), #1851 (which ending sounds closer) and #1592 (seven-click ceiling: an unannotated click with the row's pulse interval followed 28 of 92 sevens and 31 of 83 sixes, and was at least as common before the first click). I know those results. I have not looked at the level of any first or last click relative to a floor.

W01 itself cannot run on S62R: the sheets hold at most 10 clicks per row (seen in earlier work; the script prints the maximum), so the trigger at click nine leaves no room to fail. This study therefore tests the ending of the **annotated row**, which is the outcome every ending score uses, on a collection that chose none of them.

## Rows and clicks

1. Rows: the kept rows of `w04_remote.build` (sheet 1 of each xls; rows with a non-increasing gap dropped; duplicate views dropped when click count matches and every gap agrees within 2 ms, first in file order kept). Unchanged from #1058.
2. Keep rows with **n ≥ 4 clicks**.
3. Signal: `remote_shortage.prep` (channels averaged, 4th-order Butterworth band-pass 2–24 kHz, zero phase). Click level: `s62r_seven_merge.click_measure` — 20·log10 of the largest absolute sample from −2 to +4 ms around the marked time (dB, file-relative). A row is **measurable** if every click has a level (no window leaves the file).
4. **Crowded ends** excluded: a row is excluded if its first or last click lies within 10 ms of a marked click of any other row in the same file (a neighbour's click could set the level). Counted and listed by reason.
5. Units: rows within an **encounter group** (`remote_shortage.merged`: same year, encounter numbers at most 5 apart, chained). Groups are the resampling unit. Rows, files and groups are reported.

## Floor and margins

* **Floor F (per file):** the 5th percentile (numpy default linear interpolation) of the levels of all **interior** clicks (not first, not last) of measurable kept rows with n ≥ 4 in that file. Interior clicks only, so the ends being tested do not set the floor. Files with fewer than 20 interior clicks borrow the floor of their encounter group's pooled interior clicks; if the group also has fewer than 20, the rows abstain.
* **End margin** M_end = L_last − F. **Start margin** M_start = L_first − F.
* **Interior drops:** for each row, Δ = L_k − L_(k+1) for consecutive pairs with both clicks interior (2 ≤ k, k+1 ≤ n−1). Pooled over all eligible rows. Rises (−Δ) are the backward drops used for the start mirror.

## Scores

* **Fade share at the end** E_end = mean over rows of p_row, where p_row is the fraction of pooled interior drops Δ with Δ ≥ M_end (and p_row = 1 if M_end ≤ 0). It estimates the share of endings at which one ordinary click-to-click drop would take the next click below the floor.
* **Start mirror** E_start: the same with M_start and pooled backward drops (−Δ ≥ M_start). A faint-tail effect specific to endings needs E_end > E_start.
* **Trend share**: fraction of rows with L_last + min(0, L_last − L_(n−1)) ≤ F, i.e. the row's own last step, repeated once, reaches the floor.
* **Below-floor share**: fraction with M_end ≤ 0.
* Descriptive: median M_end, median M_start, median of (M_end − M_start); split by "slowed ending" (last gap ≥ 1.5 × median of the earlier gaps, a W01-like slowdown) versus others, and by n.
* Uncertainty: 10,000 bootstrap draws of encounter groups (seed 20261223), resampling whole groups with their rows; the pooled drop distribution is recomputed in each draw from the drawn rows. Leave-one-group-out range. Per-group table.

## Verdict (frozen)

* **FAINT TAIL RULED OUT on S62R** if E_end ≤ 0.10, its bootstrap 95% upper bound ≤ 0.15, the trend share ≤ 0.10, and the leave-one-group-out maximum of E_end ≤ 0.15.
* **FAINT TAIL SUPPORTED** if E_end ≥ 0.30 and E_end − E_start ≥ 0.10 with the bootstrap 95% lower bound of E_end − E_start above 0.
* Otherwise **INCONCLUSIVE**.

## Sensitivities (do not change the verdict)

S1 floor at the 1st percentile and at the minimum interior level; S2 a local noise floor per row, N_loc + 6 dB, where N_loc = 20·log10 of the median absolute sample in the 200 ms starting 20 ms after the last click (for the start, the 200 ms ending 20 ms before the first click), with the end score then using that floor; S3 rows not overlapping another kept row (`overlap` flag of #1058); S4 without the largest encounter group; S5 n ≥ 5 only. Report F − median N_loc per file as an instrument check: if annotators marked clicks barely above the noise, F is a detection floor; if F sits far above the noise, faint clicks were present but unmarked, which points at an annotation choice, not at the recorder.

## Strongest competing explanation and limits

* A **real fade** in the whale's emission (or a turn of the head away from the hydrophone) would make ends fainter than starts without any missed click. The score asks only whether the fade reaches the floor; a fade that stays above it cannot hide a click.
* **Annotation choice:** clicks above the floor that annotators chose not to mark (#1592 found same-pulse-interval candidates after and before rows). This study cannot exclude that rival; it is the next one to test.
* Masking of the next click by another whale's loud click is not modelled.
* One recorder type, Dominica population, 2022–2023; the margins are file-relative.

## Which check this could move

Stage 1 (Hear), check **settled** (3 of 4). A "ruled out" verdict would remove one named rival (lost faint clicks) for where an annotated call ends, on recordings that chose no ending rule. It leaves the annotation-convention and merged-call rivals open, and Hear's caller attribution is also disputed (#1950 found no open caller ground truth). **Even a pass leaves the bar at 3 of 4**; the PR will say so. A "supported" verdict would qualify every ending result that rests on annotated row ends.

## Related open PRs (searched for ending, last click, boundary, W01, faint, level, S62R, remote, fade, noise, detect)

* [#1592](https://github.com/DenisSergeevitch/whales2human/pull/1592) seven-click ceiling on S62R: searched for unannotated same-IPI clicks after rows; inconclusive. Different measure (presence of a candidate click, not the level margin of the last marked click) and a different rival (ceiling).
* [#1564](https://github.com/DenisSergeevitch/whales2human/pull/1564) blind raw-audio W01 test with own detectors on other audio; inconclusive. Different collection and question (the forecast itself).
* [#1968](https://github.com/DenisSergeevitch/whales2human/pull/1968) stereo delay versus level for ending profiles on tag recordings (pooling, failed). Not about a detection floor.
* [#1033](https://github.com/DenisSergeevitch/whales2human/pull/1033) remote loudness asymmetry of joins on S62R. Joins, not endings.
* [#1960](https://github.com/DenisSergeevitch/whales2human/pull/1960) S01/S19A segmentation and the within-rhythm forecast; annotation-only, other collection.
* [#1029](https://github.com/DenisSergeevitch/whales2human/pull/1029) the 2005–2012 Dominica catalogue stops at 10 clicks; a ceiling, not a floor.
* Merged and local: [#1941](https://github.com/DenisSergeevitch/whales2human/pull/1941) one missed click inside the marked intervals of S02 (annotations only); this study measures the audio after the last mark.

## Commands

```sh
python3 -I experiments/s62r_end_level.py "$D/S62R" "$D/S62R/wav"
python3 -I experiments/s62r_end_level_check.py "$D/S62R" "$D/S62R/wav"   # separately written recount
```
