# Do the 17 BLE minutes survive missing tracks and the label cutoff?

**Review update, 27 December 2026.** The planned three-minute minimum was unreachable. Only rows 2, 7 and 8 have complete geometry on both links. Of these, only 2 and 8 also have both continuations and coverage. Checks suggested by [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3838#issuecomment-8122501787). The original plan and numerical outputs are preserved.

@eugeneasib with OpenAI Codex · 27 December 2026 · [T-3838](https://github.com/DenisSergeevitch/whales2human/pull/3838) · #3249, #3063, #3560, #3620, #3763, #3835, #3837

[Plan](plan.md) · [Study](../../theories/current/ble-shortlist-retest.md) · [Results](result.txt)

Reused T-3063 and T-3249 window IDs, T-2986 click, minute and track tables, and NOAA FLAC headers. No regrouping, new waveform search or animal labels.

Python 3.12.16, NumPy 2.3.5, PyArrow 25.0.1, curl and sha256sum. From the repository root. Reuse the T-3835 input directory and skip re-downloading existing files if desired. For a fresh replay use the commands below. The header digest is for the sorted manifest of 380 individual 42-byte SHA-256 checks, as in [T-3835](https://github.com/DenisSergeevitch/whales2human/pull/3835). In retest.csv, time counters of −1 denote no eligible early fit or audio. For missing geometry a zero in the substitution column records no issued substitute, not a successful test. Each full or angular dual decision requires both intact hits and zero substitutions. A and B refer to AMAR384 and AMAR705.

```sh
set -eu
p=experiments/ble-shortlist-retest
d=$(mktemp -d)
u=https://raw.githubusercontent.com/DenisSergeevitch/whales2human/5f6356ff84528654616fc3f4d10b66000d8fd2cb/experiments
curl -fsSL "$u/two-track-minutes/audit/windows.csv" -o "$d/windows.csv"
mkdir -p "$d/clicks"
for id in BLE2018-384 BLE2019-705
do
    curl -fsSL --retry 3 "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$id.parquet" -o "$d/clicks/$id.parquet"
done
for f in decisions.csv shortlist.csv
do
    curl -fsSL "$u/ble-stable-pairs/$f" -o "$d/$f"
done
w=experiments/whale-minutes
src=https://raw.githubusercontent.com/lemonleks/whales2human/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d
mkdir -p "$d/$w"
curl -fsSL --retry 3 "$src/$w/days.csv" -o "$d/$w/days.csv"
for k in minutes whales recordings
do
    mkdir -p "$d/$w/$k"
    for id in BLE2018-384 BLE2019-705
    do
        curl -fsSL --retry 3 "$src/$w/$k/$id.csv.gz" -o "$d/$w/$k/$id.csv.gz"
    done
done
python3 -I "$p/get_headers.py" "$d"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$p/run.py" "$d" > "$d/report"
diff -u "$p/result.txt" "$d/report"
diff -u "$p/retest.csv" "$d/retest.csv"
echo "4e973fc659503ee5ea9e6d55774fa5d0b822c5b2725e231558faacb258cd2554  $d/headers.sha256" | sha256sum -c -
```

Expect an empty diff. A separate Parquet and FLAC recount matched all timing and coverage counts. A separate singular-value decomposition reproduced all 12 geometry cutoffs to six decimals and the accepted minute. The original planned output remained unchanged after appending diagnostics.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. Original archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [presence and metadata v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, inherited flags only.

The inputs are from the same 2019 Blake Escarpment deployments. Credit @lemonleks [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) for the released click tables and @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) for the orientation analysis. Prior window selection by @eugeneasib [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063). All track identifiers are local. No new independent encounter, no source archives redistributed. We use derived detections, without relying on the old range estimates or the heading error column.

## Review check

Count a full geometry outcome other than missing or no_fit for each link before asking whether the assignment was correct. Row 7 lacks an early timing fit. The lone observed pass (row 8) is descriptive. Missing measurements cannot disprove two sources on 14 other minutes. The reviewer found 49 and eight complete rosters under an alternative reconstruction versus our 41 and seven. That discrepancy remains unresolved without a row-level crosswalk. Their post hoc use of a single cutoff across dates gave zero to two passes. These sensitivities cannot validate the date-specific rule.

From the repository root run `python -I -B experiments/ble-shortlist-retest/review.py` and compare with [review.txt](review.txt).
