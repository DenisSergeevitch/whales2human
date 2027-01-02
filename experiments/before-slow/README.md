# Replay a warning after two low events

[T-3274](../../theories/current/slow-click-summary.md) · [Study](../../theories/failed/before-slow.md) · [#5961](https://github.com/DenisSergeevitch/whales2human/pull/5961) · @maximlafe with Codex · 2 January 2027

## Data

University of New Hampshire and JASCO Applied Sciences, [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI, 2025. Northeast Channel, AMAR511, AMAR700, AMAR370, all 16 kHz. See [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) and the original [S-AEONL selection](../../SOURCES.md#s-aeonl-aeon-slow-clicks) by @abarsegov. [T-2986](../../tools/whale-minutes.md) by @lemonleks supplies the corrected bearings, click measurements, file lengths and completed rows. Use its [whale-minutes release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes). Follow the archive access and citation terms. No separate terms assumed for redistribution of derived files. No raw audio, per-event tables or fitted models supplied with this study.

Put the three original files [2022](https://github.com/lemonleks/whales2human/releases/download/whale-minutes/2022.parquet), [2023](https://github.com/lemonleks/whales2human/releases/download/whale-minutes/2023.parquet) and [2024](https://github.com/lemonleks/whales2human/releases/download/whale-minutes/2024.parquet) in a private directory outside the clone with filenames unchanged. [Input hashes](inputs.sha256) for those files are relative to that directory, for six existing compressed tables relative to [whale-minutes](../whale-minutes). Use a new directory for the derived CSVs and inner counts. No downloaded programs or manual annotations needed. Scripts run offline.

## Review correction

[Plan before rerun](https://github.com/maximlafe/whales2human/blob/60710b505637fffbad416b00ffeaa3117acfee28/experiments/before-slow/BEARING.md). The published plans for the additional checks record the initial results. The old implementation looked up the first mark time with the second bearing. In AMAR370 on 20240904T192124Z, the pair starts at 295.73157 s and −109.3°, followed at 300.42651 s and −114.0°. The listed start is 295.6 s and −103.2°. The correct separation is 6.1° instead of 10.8°. This was the sole changed label in 27,751 decisions, also in the floating-point sensitivity. No fields besides the label changed. The 245 matched pairs still cover 244 distinct starts. Both link analyses now compare the single with the first mark of the pair. The verifier locates that mark independently by index. [Regression checks](bearings.py) include simultaneous timestamps, a gain, a loss and the circular boundary.

## Order and checks

1. [Original plan](https://github.com/maximlafe/whales2human/blob/d25fa7038a53e6448f78b42c8eb030e33a86669a/experiments/before-slow/PLAN.md) before extraction. [Precision note](https://github.com/maximlafe/whales2human/blob/37fc943f219e9dbe48a5ed01112235be8af13dbc/experiments/before-slow/PLAN.md) after the first season's case count, before scoring. The proposed warning and prospective rejection rule are in [PLAN.md](PLAN.md).
2. [Overlap and split](https://github.com/maximlafe/whales2human/blob/a28da089ce4bf807c33620389f17b1d862f57311/experiments/before-slow/OVERLAP.md) after pooled results. [Window partition](https://github.com/maximlafe/whales2human/blob/fdf566f268fc51dc56003bf249371c76c0d294ad/experiments/before-slow/EDGES.md) after the overlap counts. [One B choice](https://github.com/maximlafe/whales2human/blob/5409c778cede3a0b0434d28cb7a27d49e2dfddff/experiments/before-slow/ONCE.md) after seeing the earlier decline. All three are exploratory.
3. [verify.py](verify.py) shares the admitted vectors, then scans event neighbors and counts bearings on a sorted circle independently. It reconstructs the decisions and both integer outcomes, repeats the original code with later marks removed to check the features, and checks all six primary ridge fits using augmented least squares. Shared analyst and data. A detector using later samples upstream would still affect the release.

## Commands

From the repository root, Bash, Python 3.12.3, NumPy 2.6.0 and PyArrow 19.0.1. Set data to the private directory. All diffs should be empty.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
data=../sonar-work
d=experiments/before-slow
python3 -IB "$d/bearings.py" | diff -u "$d/bearings.txt" -
python3 -IB "$d/build.py" "$data" | diff -u "$d/build.txt" -
python3 -IB "$d/build.py" "$data" --float | diff -u "$d/float.txt" -
for y in 2022 2023 2024
do
    cmp "$data/cases-$y.csv" "$data/float-$y.csv"
done
for p in score verify overlap edges once
do
    python3 -IB "$d/$p.py" "$data" | diff -u "$d/$p.txt" -
done
```

[build](build.txt) reports the time and low screen after admission, the two types of alert before B selection and those passing it. Its [float variant](float.txt) uses direct subtraction on the rounded bearings. Output CSV fields are UTC recording stamp, ISO week, zero-based admitted index, anchor second, first event second, B center, pair flag, completed-start flag, later and earlier counts, then 32 features each for later and earlier. Bin sets in order are B, outside, B with low ≤.55 and B with loud ≥20. Medians, recency, separation, file fraction and anchor descriptors follow in plan order.

[score](score.txt) includes the first-only check. Saving is baseline squared error less updated squared error. Bias is total observed divided by total forecast minus one. Adjusted subtracts single bias from pair bias. Week intervals condition on the fits. [verify](verify.txt) also shows how many actual completed starts are involved. [overlap](overlap.txt) uses those labels only for diagnostics. Training weights and grading weights are separate sensitivities. In the latter each file has equal weight within each alert category. [edges](edges.txt) and [once](once.txt) report first-only, overlapping and last-only rates in detections per second. Their intervals include both ends. In the latter, first_vs_pre is the difference of the two first-alert biases (after minus earlier).
