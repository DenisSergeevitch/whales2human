# Replay the two WhaleWay chart checks

[T-5835](../../theories/current/trio-clock.md) · [Plan before measurement](https://github.com/maximlafe/whales2human/blob/94daf0d4acefa7271ca22d607e0174548eb8251c/experiments/trio-clock/PLAN.md) · [S5835W](../../SOURCES.md#s5835w-whaleway-mediterranean-mission)

Open the [WhaleWay Mediterranean mission report](https://www.longitude181.org/wp-content/uploads/2026/04/Rapport-missions-cachalots-2024-2025-Mediterranee-Longitude181-CIAN.pdf) by Véronique and François Sarano, Longitude 181 and CIAN. Save it privately outside the checkout. The PDF has 23 pages and SHA-256 `4b8d12eae09b0be836691af8e34000b7db79871c0efce575f491691fb43db461`. No redistribution license identified. No raw tracks required. The inputs here are two published illustrations and their accompanying text.

## Run from the repository root

Use Bash with Python 3.12.3, PyMuPDF 2.3 (MuPDF 1.28.7) and NumPy 2.6.0 as tested. Replace the filename with your local path. Both comparisons should be empty. The cross-check should print `Anchors, counts, gaps and durations agree.`.

```bash
set -eo pipefail
report="../longitude181-2025.pdf"
d=experiments/trio-clock
python3 -I -B "$d/panel.py" "$report" | diff -u "$d/panel.txt" -
python3 -I -B "$d/surface.py" | diff -u "$d/surface.txt" -
python3 -I -B "$d/verify.py" "$report"
```

## Manual checks

1. Inspect pp. 14–17. Read the small track title on the left of the page 15 sound panel at high zoom. Compare its six digits against the day in the page 17 caption. Check for an excerpt offset, a shared clock, coda annotations on the timeline and a separate recipient record. The scripts do not decide whether a join is valid.
2. On p. 15 locate the two brackets and the ruler on the embedded 2187 × 925 image. The [pixel rules](PLAN.md) apply to the decoded image at original size. The script checks the PDF digest and 28 tick positions, then counts excursions in two halves of one waveform. Forecast slots start after the second anchor and end four seconds later. Matching tolerates 150 ms either way. No timing is interpolated from the printed title.
3. On p. 17 skip the earlier two-animal observations. On the lower two strips find all four groups of three names. Read the printed minute under the upward arrows and under the downward arrows in each group. Check those four pairs against `rows` in [surface.py](surface.py). That script uses only this transcription. It neither reads the PDF nor infers timing from the colored lines. Cross-check the three durations by subtracting the next surface stay (12, 11, 9 min) from the departure cycles above the strips (54, 53, 51 min).

## Secondary checks

After reading the waveform, before scoring the spectrogram, we chose the mean green channel across rows 550–759. Keep maxima within ±2 columns exceeding or equaling the local median within ±10 columns by 15, 25 or 35 units. Apply the same grouping and matching. Both views show the same sound.

Two further diagnostics were added after scoring. Shift the prediction train by 0 to 999 thousandths of its own period, counting at least as many hits as at zero shift. Include zero and keep the four-second horizon (seven or eight opportunities). Also measure the longest empty span in the first ten seconds, edges included, adding four pixels for two uncertain endpoints with membership held fixed. Neither changes the planned decision.

For a separate arithmetic check, scan RGB triples row by row, flag a column when both counts qualify and find maximal runs matching `1(?:0{0,2}1)*` in that binary string. This gave the same two anchor positions, all three four-second counts and gap lengths. This was a second implementation by the same analyst.
