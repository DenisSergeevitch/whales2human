# Which first clicks are likely to begin a series?

[T-3274](../../theories/current/slow-click-summary.md) · [Study](../../theories/failed/first-low.md) · [#5992](https://github.com/DenisSergeevitch/whales2human/pull/5992) · @maximlafe with Codex · 2 January 2027

## Versions and split

1. [Plan and hashes before extraction](https://github.com/maximlafe/whales2human/blob/c1b95723168e80ba20b21a4866304dac271c5b1e/experiments/first-low/PLAN.md). [#5961](https://github.com/DenisSergeevitch/whales2human/pull/5961) already measured the low rate of catalogue matches for single alerts with a possible listener at the Northeast Channel.
2. [Code, fit signature and thresholds before external transfer](https://github.com/maximlafe/whales2human/commit/7a10c7f81bec1ba2314f5116bec5f4623c98c689). The signature uses all intercepts and slopes on original columns in model order and three cutoffs to seven decimals. Coefficients are rebuilt locally. The constant ties every score in a deployment.
3. [Same-file comparison and hindsight adjustment](https://github.com/maximlafe/whales2human/blob/59753899c86008047a5250132797c8e587e764b1/experiments/first-low/RANK.md), after the Northeast Channel results and two transfer case counts, before opening the external scores.
4. [Hindsight bounds](https://github.com/maximlafe/whales2human/blob/f19fc34e900aa5acf369a6b97b717a88f28b5fcb/experiments/first-low/CEILING.md) after external scores and before scanning thresholds. [Counts and loss decomposition](ceiling.txt).

The [plan](PLAN.md) lists deployments, dates, gates and the dilution calculation. Only T-2986 detections, recording lengths and slow row tables at the [listed hashes](inputs.sha256) are used. Obtain the 16 named Parquet files from @lemonleks's [whale-minutes release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) in a private directory. The CSV paths in the manifest are relative to [whale-minutes](../whale-minutes). The analysis uses no audio or downloaded programs.

- [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI, 2025. All three [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) Northeast Channel deployments used by @abarsegov on the [listener question](../../discoveries/slow-click-listeners.md). Reused for all fitting.
- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and the ADEON team, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), NOAA NCEI, 2020. All 13 deployments in the [#5538](../onset-single-clicks/README.md) 16 kHz primary subset, with a January 2022 calendar exclusion. No recovery of labels for absent recordings. No relabelling of repeated views as independent whales.
- Both sources use [T-2986](../../tools/whale-minutes.md) by @lemonleks, including the direction work by @abarsegov. The [slow catalogue](../whale-minutes/tables.py) applies the [multi-event rules](../slow-listeners/slow.py) to the same detector's clicks. The single-click features overlap those rules. The two later events are derived separately. Neither target has human caller verification. Follow archive terms and citation requirements. No separate redistribution terms assumed for derived release files.

## Commands

From the repository root with Bash, Python 3.12.3, NumPy 2.6.0 and PyArrow 19.0.1. The scripts use the data folder for private first-*.csv tables. Use a fresh directory with only the original Parquet files. No credentials, network access or manual decisions during replay.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
data=../signal-work
d=experiments/first-low
python3 -IB "$d/extract.py" "$data" train | diff -u "$d/train.txt" -
python3 -IB "$d/fit.py" "$data" | diff -u "$d/fit.txt" -
python3 -IB "$d/score.py" "$data" train | diff -u "$d/internal.txt" -
python3 -IB "$d/extract.py" "$data" test | diff -u "$d/test.txt" -
python3 -IB "$d/score.py" "$data" test | diff -u "$d/external.txt" -
python3 -IB "$d/verify.py" "$data" | diff -u "$d/verify.txt" -
python3 -IB "$d/rank.py" "$data" | diff -u "$d/rank.txt" -
python3 -IB "$d/ceiling.py" "$data" | diff -u "$d/ceiling.txt" -
```

[Training](train.txt) and [external](test.txt) extraction list counts per recorder. Absent is a listed, retained file without any released rows. The last three counts are distinct matched starts, the subset of those inside the time margins, then all catalogue starts in those margins. Alert CSVs contain the stamp, ISO week, admitted index, B flag, two binary targets, matched row indices within file, 21 context columns and 12 acoustic columns. No measured outcome in B is exported.

[Internal](internal.txt) and [external](external.txt) reports use P and R for precision and recall on eligible alerts. AP is average precision. The B columns restrict both numerator and denominator to the earlier activity screen. Log loss is per alert, lower is better. The [fit](fit.txt) is fixed across all external deployments. [Secondary ranks](rank.txt) give one vote per informative file. Ranks of low and loud alone treat larger values as more likely to begin a row.

[Verification](verify.txt) shares the source reader. On every 23rd file with released marks from index zero it re-enumerates all eligible alerts, checks B by searching sorted bearings, verifies both labels, and tests the effect of deleting every mark after issue on alert status and all features. It also checks disjoint dates, training gradients and average precision via positive ranks. Same analyst. These checks do not exclude later information used upstream to select files or detect clicks.
