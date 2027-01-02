# Replay the noise-window comparison

[T-4442](../../theories/current/slow-inserts.md) · [#5995](https://github.com/DenisSergeevitch/whales2human/pull/5995) · [Result](../../theories/current/second-edge.md) · @maximlafe with Codex · 2 January 2027

1. [Grid plan and input manifest](https://github.com/maximlafe/whales2human/blob/3a6efbc3d364cef24c9bed19dce2d0827f8ee290/experiments/second-edge/PLAN.md) before detection. Published T-2827 counts and insertion work were known. The download and hash checks began during planning. [Grid scores](score.txt).
2. [Replace the later half in the median](https://github.com/maximlafe/whales2human/blob/66a6c26d8d78ade377dd0231c1e5d317ea539d56/experiments/second-edge/FUTURE.md) after those scores, before the substitution. [Results](halves.txt).
3. [Original file clock](https://github.com/maximlafe/whales2human/blob/27a07e95a082c726fc8684d48fbfe1a71629c280/experiments/second-edge/CLOCK.md) after both, before changing just one original block. [Results](clock.txt). Sharing the substitution function across the two checks left the first substitution outputs identical.

## From public counts

Run at repository root with Python 3.12.3 and NumPy 2.6.0. No data downloads needed for this part.

```bash
set -eo pipefail
d=experiments/second-edge
python3 -IB "$d/files.py" | diff -u "$d/files.csv" -
python3 -IB "$d/score.py" | diff -u "$d/score.txt" -
python3 -IB "$d/halves.py" | diff -u "$d/halves.txt" -
python3 -IB "$d/clock_score.py" | diff -u "$d/clock.txt" -
```

[Weeks](weeks.csv) gives file and case counts followed by sums for C (actual), E (2 s earlier) and L (2 s later). Marks counts distinct file samples retained, bad counts cases failing the train match. Miss counts discrepancies between full and local grouped counts in the first quarter second. Up and down count positions with a higher or lower grouped count. Noise columns sum differences in dB. The split post window begins at +125 ms, the mirror ends at −125 ms. The windows named ordinary and fixed use quarters starting at −250 ms (Before), 0 and +250 ms (After).

[Halves](halves.csv) and [file clock](clock.csv) give the old and new counts for grouped times G and all accepted sector peaks P. Gains and losses compare sets of exact samples, so a change of representative in the same group can count both ways. Gate counts a change when that sample also entered or left the raw set and changed acceptance under the individual power or SNR tests. Power and SNR can fail together. Outside counts changed timestamps beyond the affected second. All uses every position and one keeps the first case number for each distinct file sample. Phase totals split all positions by the quarter of the original second in which the anchor falls, 0 to 3. Quarter −1, 0, 1 indicates the scoring window relative to the anchor. Offsets are 0 and ±2 s. Weekly intervals use all three offsets jointly. The last three columns of interval rows in the substitution outputs are deployment estimates in order AMAR511, AMAR700, AMAR370.

## From audio

[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) and [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences (2025), [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI, accessed 2 January 2027. NOAA asks for citation and provides the data without warranty. No separate licence assumed. Keep audio private. [Original file hashes](../slow-listeners/sha256.csv) from T-2038. [Selected sources](files.csv) are whole four-channel recordings at 16 kHz, start at file zero, one per week. Dates appear in the recording IDs. No duplicate test split. The same bytes and positions enter all detector variants. No overlap of file-start dates with the ten [T-4442 donors](../slow-inserts/dates.csv). All 70 files overlap T-2827 and T-2038.

Also install SciPy 1.17.1 and soundfile 0.14.0 (libsndfile 1.2.2 here). Used the repository fallback without Numba. Allow several minutes. Use empty private folders outside the repository. The optional download reads about 4.75 GB from the public NOAA bucket. To use an existing local archive, place files by basename in the audio folder and omit the download command. No network during subsequent commands.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/second-edge
audio=../aeon-source
w=../aeon-replay
mkdir -p "$w"
python3 -IB "$d/download.py" "$audio"
python3 -IB "$d/files.py" "$audio" | diff -u "$d/files.csv" -
python3 -IB "$d/native.py" "$audio" "$w" 2 > "$w/native.csv"
python3 -IB "$d/shift.py" "$audio" "$w" 3 > "$w/grid.csv"
python3 -IB "$d/weekly.py" "$w" | diff -u "$d/weeks.csv" -
python3 -IB "$d/verify.py" "$audio" "$w" | diff -u "$d/verify.txt" -
python3 -IB "$d/future.py" "$audio" "$w" 3 > "$w/future.csv"
python3 -IB "$d/halves.py" "$w" | diff -u "$d/halves.csv" -
python3 -IB "$d/clock_pass.py" "$audio" "$w" 3 | diff -u "$d/clock.csv" -
```

## Checks and boundaries

- [Native](native.py) uses [T-2827](../slow-click-beat/beat.py) listing indices, the T-2038 array for each deployment, [T-4442 kernels](../slow-inserts/detector.py) and the [lander detector](../adeon/lander.py). It processes all selected files directly, without the original quiet-file prescreen. Both trains in all 139 exported cases match to 0.05 ms, consistent with printing four decimals. Previously interpolated times enter the replay check only. Score only the interior observed arrivals retained in the plan.
- [Shift](shift.py) filters each five-second excerpt once. The median uses one in eight centred eight-sample energy values. Complete blocks only. Peaks must exceed 15 times the block median, compete within 128 samples, satisfy the coherence and array tests and exceed 11.8 dB. Use the first click within 6 dB of the strongest in a group anchored at its first peak and shorter than 200 ms. Times refer to the first mark of the low event at the recorder. No propagation correction.
- [Verification](verify.py) uses a separate energy calculation, the original detector peak loop and separate grouping for the first retained case-position of each week at all three times. It checks power and SNR and reproduces all grouped and ungrouped target counts on the two main grids. [Output](verify.txt). Shared signal processing, direction fit, analyst and cases. The synthetic example tests only the energy threshold.
- [Later half](future.py) and [file clock](clock_pass.py) compare the same raw B sample under both cutoffs. The centred energy uses samples i−4 through i+3. Before the intervention the median can use later sound. The replacement ends before the anchor. Earlier background can differ for other reasons. Neither version supplies a causal real-time detector, since case selection, grouping and direction checks still use later samples.
