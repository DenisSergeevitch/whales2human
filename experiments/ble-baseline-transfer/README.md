# Can a spacing fitted on one BLE table predict excluded dates in the other?

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3612](https://github.com/DenisSergeevitch/whales2human/pull/3612) · #3414, #3512, #3063, #3325

[Plan](plan.md) · [Study](../../theories/current/ble-baseline-transfer.md) · [Results](result.txt)

Reused the T-3063 timing reduction as in T-3414 and the T-3512 parallax fit and table. No new audio.

From the repository root with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. Inspect the [pinned fit](https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/scale.py) before execution. SHA-256 checks in run.py on every input. Never use a pickle. Numerical differences across optimizers and platforms are possible. The CSV contains the file keys, each held decision.

```sh
set -eu
p=experiments/ble-baseline-transfer
d=$(mktemp -d)
mkdir -p "$d/other"
url=https://raw.githubusercontent.com/abarsegov/whales2human/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers
for f in scale.py table.csv.gz
do
    curl -fsSL "$url/$f" -o "$d/other/$f"
done
u=https://raw.githubusercontent.com/DenisSergeevitch/whales2human/5f6356ff84528654616fc3f4d10b66000d8fd2cb/experiments
curl -fsSL "$u/two-track-minutes/audit/windows.csv" -o "$d/windows.csv"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$p/run.py" "$d" > "$d/report"
diff -u "$p/result.txt" "$d/report"
diff -u "$p/pair-scores.csv" "$d/pair-scores.csv"
```

Expect an empty diff. An independent implementation matched all 300 pair decisions, daily scores and all six angular profiles. Individual recorder files stayed on one side of each split.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. Original archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [presence and metadata v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0.

Prior reductions and calibration by @lemonleks [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) and [T-3512](https://github.com/DenisSergeevitch/whales2human/pull/3512), @eugeneasib [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) and [T-3414](https://github.com/DenisSergeevitch/whales2human/pull/3414). Reused derived tables from the same 2019 Blake Escarpment overlap. Local acoustic tracks can repeat animals. No original recordings or third-party tables redistributed.
