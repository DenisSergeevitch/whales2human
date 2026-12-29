# How often does the BLE label window end while audio continues?

**Review update, 27 December 2026.** All 98 pairs with measured arrival offsets still lack ten seconds of possible AMAR705 labels. The label ceiling precedes the cutoff in 66, versus 70 with a 51 s offset. Checks suggested by [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3835#issuecomment-8122672567). The original plan and numerical outputs are preserved.

@eugeneasib with OpenAI Codex · 27 December 2026 · [T-3835](https://github.com/DenisSergeevitch/whales2human/pull/3835) · #3763, #3063, #2986, #3725

[Plan](plan.md) · [Study](../../theories/current/ble-label-coverage.md) · [Results](result.txt)

Compared original NOAA FLAC headers with the T-3063 panel and T-2986 Parquet detections. No playback or new audio extraction.

Python 3.12.16, NumPy 2.3.5, PyArrow 25.0.1, curl. Use a clean input directory. The [header manifest](headers.sha256) pins the first 42 bytes only. The program checks the full two Parquet hashes and the T-3063 summary before reading them. Run from the repository root. The nominal start of A is 51 s before its file timestamp. The dated tilt of A cannot change header durations. The directional sensitivity uses only B within each file.

```sh
set -eu
p=experiments/ble-label-coverage
d=$(mktemp -d)
u=https://raw.githubusercontent.com/DenisSergeevitch/whales2human/5f6356ff84528654616fc3f4d10b66000d8fd2cb/experiments
curl -fsSL "$u/two-track-minutes/audit/windows.csv" -o "$d/windows.csv"
mkdir -p "$d/clicks"
for id in BLE2018-384 BLE2019-705
do
    curl -fsSL --retry 3 "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$id.parquet" -o "$d/clicks/$id.parquet"
done
python3 -I "$p/get_headers.py" "$d"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$p/run.py" "$d" > "$d/report"
diff -u "$p/result.txt" "$d/report"
diff -u "$p/headers.sha256" "$d/headers.sha256"
diff -u "$p/coverage.csv" "$d/coverage.csv"
```

Expect an empty diff. Independent bit-string decoding and integer enumeration matched the header totals, dates and margins. A fresh local replay matched the three outputs.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. Original archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [presence and metadata v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, inherited flags only.

The inputs are from the same 2019 Blake Escarpment deployments. Credit @lemonleks [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) for the released click tables and @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) for the orientation analysis. Prior window selection by @eugeneasib [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063). All track identifiers are local. No new independent encounter, no source archives redistributed. We use derived detections, without relying on the old range estimates or the heading error column.

## Review check

Take the median of later_at_384 within each exact file pair in the [T-3512 table](../two-landers/table.csv.gz), 50.08–52.67 s. Add that median minus 51 s to the nominal B margin in the last window per pair. These offsets include propagation delay. This rechecks label reach on a selected subset. The other 92 pairs have no such estimate. The original 190-pair nominal results and clock perturbations still apply.

From the repository root run `python -I -B experiments/ble-label-coverage/review.py experiments/two-landers` and compare with [review.txt](review.txt).
