# Replay: T-3944 Replication on BLE2019-705 and SAV2018-509 and Paired Angular Masking

- **Plan (frozen before any audio was downloaded or scored):** [`plan.md`](plan.md) (commit `3c897ff4c0ce8d02d95edf48d3187e75707fa433`)
- **Report:** [`theories/current/already-clicking-second-recorders.md`](../../theories/current/already-clicking-second-recorders.md)
- **Summary outputs:** [`results/summary.txt`](results/summary.txt), [`results/summary.json`](results/summary.json)
- **Independent raw-audio checks:** [`results/BLE2019-705/second_check.txt`](results/BLE2019-705/second_check.txt), [`results/SAV2018-509/second_check.txt`](results/SAV2018-509/second_check.txt)

## Offline recount (seconds, stdlib only, zero downloads)

From the repository root, verify every headline rate, background-adjusted share, rhythm continuity ratio, table-only rule gap, loudness-standardized companion gap, and paired angular masking difference directly from the saved per-event tables:

```sh
python3 -I experiments/already-clicking-replication/recount.py experiments/already-clicking-replication/results
```

Expected output:

```text
Recount BLE2019-705: PASS
Recount SAV2018-509: PASS
ALL RECOUNTS PASSED EXACTLY (tol=1e-9)
```

To regenerate `summary.txt`, `summary.json`, and `replication_and_masking.png` from the saved `.csv.gz` tables (requires `numpy` and `matplotlib`):

```sh
python3 -I experiments/already-clicking-replication/analyze.py experiments/already-clicking-replication/results
python3 -I experiments/already-clicking-replication/plot.py experiments/already-clicking-replication/results experiments/already-clicking-replication/replication_and_masking.png
```

## Full reproduction from raw audio and single-click tables

### Pinned inputs (kept outside the repository in `$WORK`)

- Single-click parquets from [T-2986](../../tools/whale-minutes.md) (`whale-minutes` release):
  - `BLE2019-705.parquet` — SHA-256 `52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8`
  - `SAV2018-509.parquet` — SHA-256 `a15278bc56f6211e8289d3f8b34ff8fcd5d29a1b0f59abccffc5b4583b8fd194`
- Public 4-channel 16 kHz FLAC recordings from NOAA NCEI ADEON ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)), verified against MD5 hashes in `experiments/start-stop/inputs.csv`:
  - `BLE2019-705`: 1,784 files (`adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio/`, listing SHA-256 `a6ee25dc85bcd20cbb0fd37de2aa7b872ad6d98ba95eac1b467f1dfece85f6a3`; 373 files downloaded, 8.28 GB)
  - `SAV2018-509`: 543 files (`adeon/audio/sav/adeon_sav_amar509.1-2-3-4.16/audio/`, listing SHA-256 `9a2eb315e53be88ec2f31656e4e366faac0c8ffb7a5ea0b068bab19074001db0`; 188 files downloaded, 4.08 GB)

### Commands (Python 3.12 with `numpy`, `scipy`, `numba`, `pyarrow`, `soundfile`, `matplotlib`)

```sh
WORK=$(mktemp -d)
export WHALES_CKPT_DIR="$WORK/ckpt"
OUT="$WORK/results"
mkdir -p "$WORK/clicks" "$OUT"
curl -sSL https://github.com/lemonleks/whales2human/releases/download/whale-minutes/BLE2019-705.parquet -o "$WORK/clicks/BLE2019-705.parquet"
curl -sSL https://github.com/lemonleks/whales2human/releases/download/whale-minutes/SAV2018-509.parquet -o "$WORK/clicks/SAV2018-509.parquet"

for REC in BLE2019-705 SAV2018-509; do
  python3 -I experiments/already-clicking-replication/run_recorder.py pick "$REC" "$WORK/clicks" "$WORK/$REC.json"
  python3 -I experiments/already-clicking-replication/run_recorder.py cut  "$REC" "$WORK/$REC.json" "$WORK/audio/$REC" 12
  python3 -I experiments/already-clicking-replication/run_recorder.py run  "$REC" "$WORK/clicks" "$WORK/$REC.json" "$WORK/audio/$REC" "$OUT/$REC" 4 all
  python3 -I experiments/already-clicking-replication/second_check.py "$REC" "$WORK/$REC.json" "$WORK/audio/$REC" "$OUT/$REC"
done

python3 -I experiments/already-clicking-replication/analyze.py "$OUT"
python3 -I experiments/already-clicking-replication/recount.py "$OUT"

# Compare freshly rebuilt outputs against tracked results
diff -u experiments/already-clicking-replication/results/summary.txt "$OUT/summary.txt"
diff -u experiments/already-clicking-replication/results/summary.json "$OUT/summary.json"
for REC in BLE2019-705 SAV2018-509; do
  diff -u "experiments/already-clicking-replication/results/$REC/second_check.txt" "$OUT/$REC/second_check.txt"
  for f in beginnings.csv.gz near.csv.gz beside.csv.gz rhythm.csv.gz planted.csv.gz angular_masking.csv.gz; do
    gzip -dc "experiments/already-clicking-replication/results/$REC/$f" > "$WORK/tracked.csv"
    gzip -dc "$OUT/$REC/$f" > "$WORK/rebuilt.csv"
    diff -u "$WORK/tracked.csv" "$WORK/rebuilt.csv"
  done
done
```

## Expected key numbers

- `BLE2019-705` (502 beginnings, 32 weeks, 0 overlap with `BLE2018-384`): raw `62.0%`, 12–16° background `10.6%`, adjusted `57.4%` (`52.3 to 63.6%`), unbounded rhythm-continuity ratio `80.6%` (`63.0 to 99.4%`), table-only rule `26.4%` vs `69.8%` (`+43.5 pp`), noise drops `1/502` (`0.2%`), paired angular masking at `5.8 dB` (`15° vs 90°`, `n = 115` paired hosts: `68` vs `103` recoveries, `125` total hosts): `-30.4 pp` (`-43.5 to -16.5 pp`, `41/47` misses failed unsigned `off <= 5.0°` while passing `score >= 3.6`), raw companion gap `-18.4 pp` -> loudness-standardized `-11.9 pp` -> loudness + masking adjusted `-4.6 pp` (`-24.8 to +17.1 pp` with calibration refitted per weekly draw; `-21.8 to +13.7 pp` fixed calibration), far companion `>= 45°` loudness-standardized `+0.8 pp` (`-17.9 to +14.3 pp`) (inconclusive on behavior per `plan.md:85`), independent raw-audio check `20/20` (`max |Δscore| = 0.00`, `max |Δoff| = 0.0°`).
- `SAV2018-509` (241 beginnings, 24 weeks, ~330 km north): raw `63.5%`, 12–16° background `10.5%`, adjusted `59.2%` (`50.3 to 67.3%`; non-overlapping dates `63.4%`), unbounded rhythm-continuity ratio `110.8%` (`79.6 to 150.9%`), table-only rule `45.7%` vs `67.7%` (`+22.0 pp`; fails `< 35%` cap), noise drops `51/241` (`21.2%`, `51/51` in the `:41` slot), independent raw-audio check `20/20` (`max |Δscore| = 0.00`, `max |Δoff| = 0.0°`).
