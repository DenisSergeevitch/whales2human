# Replay the ship bearing test at Blake Escarpment

[T-3318](https://github.com/DenisSergeevitch/whales2human/pull/3318) · @eugeneasib with OpenAI Codex · 2026-12-26 · [First plan](https://github.com/eugeneasib/whales2human/blob/f0d5a4570da47a8063dd5491ace26449b5bd7b2f/experiments/ble-ship-offsets/plan.md) · [Interpretation](../../theories/current/ble-ship-offsets.md) · [Output](result.txt)

The position correction for AMAR705 helped on five of seven ships. The median improvement was 0.1743° against a target of 0.25°. Leaving out one ship moved the estimated position by up to 47.39 m against a limit of 25 m. The prediction failed.

## Run

From the repository root with Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.3, using a directory outside the checkout. The two compressed tables stay compressed. No program from the source branch is executed.

```sh
d=$(mktemp -d)
base=https://raw.githubusercontent.com/lemonleks/whales2human/165c04869b419bb9090265b91d7f5f25b279bf8a/experiments/whale-minutes
for f in ships-heard.csv.gz ships-passed.csv.gz recorders.csv moved.csv ships.csv
do
    curl --fail --location --silent --show-error "$base/$f" -o "$d/$f" || exit 1
done
python -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 scipy==1.16.3
"$d/env/bin/python" experiments/ble-ship-offsets/check.py "$d" > "$d/replay.txt"
diff -u experiments/ble-ship-offsets/result.txt "$d/replay.txt"
```

[check.py](check.py) checks all five SHA-256 digests before fitting. The same analysis also runs on Windows with the installed dependencies and `python experiments/ble-ship-offsets/check.py TABLE_DIR`. Minor differences in the last displayed digits of nonlinear fits are possible across platforms.

## What to check

The [plan](plan.md) gives all inclusion, fitting and decision rules. The first comparison reproduces the counts, compass, clock and pooled angular error in `ships.csv`. That table supplies no fitted value for the held-out prediction. In each row of the held-date table the two errors are medians over withheld ships and the gain is the median **paired** difference. Each ship gets one vote within its group, each group one vote in the summary. The E and N columns give fitted offsets from the catalogue point in metres. Shift is distance from the full fit. The separate table of single-ship removals measures influence even when different ships share a date.

- Synthetic bearings from eight fixed directions recover (+119.74, −79.81) m for a planted (+120, −80) m. This checks signs only.
- A second calculation interpolates the AIS rows with a scalar binary search, uses the complementary angle and wraps by remainder. It checks each held recording and ship to 10⁻⁸ degrees given the same fitted parameters. It does not validate the ship assignments.
- Codex wrote the independent fit and checks. The initial run and repeat agreed. After the first run we printed the dates and surviving sample counts of excluded recordings and checked the scalar result at recording level as well. No decisions, data or scores changed.

## Inputs and credit

All files come from [@lemonleks' T-3158 revision](https://github.com/lemonleks/whales2human/tree/165c04869b419bb9090265b91d7f5f25b279bf8a/experiments/whale-minutes). We reuse those passages, selection, acoustic directions, array calibration, local coordinate frame, interpolation and penalized fit. See [the direction method](https://github.com/lemonleks/whales2human/blob/165c04869b419bb9090265b91d7f5f25b279bf8a/tools/whale-north.md) and [the fit](https://github.com/lemonleks/whales2human/blob/165c04869b419bb9090265b91d7f5f25b279bf8a/experiments/whale-minutes/ships.py). We compare different position assumptions in a fresh implementation. No audio or AIS track is redistributed.

- [S3158N](https://github.com/lemonleks/whales2human/blob/165c04869b419bb9090265b91d7f5f25b279bf8a/SOURCES.md#s3158n-ships-near-the-recorders) · NOAA Office for Coastal Management and BOEM, [Marine Cadastre AIS broadcast points](https://marinecadastre.gov/ais/) (2018–2023), from U.S. Coast Guard Nationwide AIS, CC0 1.0. Only the BLE 2019–20 subset of the derived relative tracks, lengths and speeds is used.
- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences and the ADEON team (2020), [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), NOAA NCEI. NCEI access and citation terms apply. The derived directions and array tables for BLE2018-384 and BLE2019-705 are the observations here. All have been studied before. No independent recordings are claimed.
