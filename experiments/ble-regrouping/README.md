# Rebuilding two-track minutes from the sound

[Plan](plan.md) · [Date totals and controls](result.txt) · [All 228 classifications](decisions.csv)

University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020 ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), see NCEI for terms). Daily annotations via [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), Bruce Martin and Jennifer Miksis-Olds, [v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. [@lemonleks’s T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) supplies the screened tracks and array geometry. Credit @alitsvin [T-1600](https://github.com/DenisSergeevitch/whales2human/pull/1600) and @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) for clock and orientation work. [@GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025) supplied the original manifest and alternative grouping description. No raw audio or source click rows included.

## Reproduction

Use a clean temporary directory on Linux. We used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, PyArrow 25.0.1 and SoundFile 0.14.0. Allow about 6 GB storage plus memory for each worker. Use one worker on a small machine. [T-3063](https://github.com/eugeneasib/whales2human/blob/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/README.md) and [T-3034](https://github.com/GusevV1987/whales2human/blob/da9d9c823b06a47763a0711a3c6de4f1dde6e0a3/experiments/adeon/from-sound/sound/clicks.py) are pinned in their authors' forks so they need not merge first. Read the code before running it. Only the detector’s local load and detect functions are used. Neither script has to download audio at runtime.

From the project root, run this in a single shell. Download the original ten table inputs exactly as for T-3063. The analysis verifies the nine hashes in the pinned plan and the recorder catalogue hash. The original 16 kHz four-channel recordings cover 83 file pairs, not all recording effort.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
p=experiments/ble-regrouping
parent=https://raw.githubusercontent.com/eugeneasib/whales2human/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes
other=https://raw.githubusercontent.com/GusevV1987/whales2human/da9d9c823b06a47763a0711a3c6de4f1dde6e0a3/experiments/adeon/from-sound/sound
base=https://raw.githubusercontent.com/lemonleks/whales2human/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d
release=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
w=experiments/whale-minutes
mkdir -p "$d/primary/followup" "$d/audio" "$d/clicks" "$d/$w"
curl -fsSL "$parent/audit/windows.csv" -o "$d/windows.csv"
curl -fsSL "$parent/audit/noaa.sha256" -o "$d/noaa.sha256"
curl -fsSL "$parent/plan.md" -o "$d/primary/plan.md"
curl -fsSL "$parent/followup/check.py" -o "$d/primary/followup/check.py"
curl -fsSL "$other/clicks.py" -o "$d/clicks.py"
for table in days recorders
do
    curl -fsSL "$base/$w/$table.csv" -o "$d/$w/$table.csv"
done
for id in BLE2018-384 BLE2019-705
do
    for kind in recordings whales minutes
    do
        mkdir -p "$d/$w/$kind"
        curl -fsSL "$base/$w/$kind/$id.csv.gz" -o "$d/$w/$kind/$id.csv.gz"
    done
    curl -fsSL "$release/$id.parquet" -o "$d/clicks/$id.parquet"
done
root=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
(cd "$d" && echo 'd15166fa3ae19e62fd3381fc23b7c33a42c2afbc1df974034a4ea59a69d2b54d  noaa.sha256' | sha256sum -c -)
while read -r hash file
do
    device=${file%%.*}
    id=${device#AMAR}
    curl --retry 2 -fsSL "$root/adeon_ble_amar$id.1-2-3-4.16/audio/$file" -o "$d/audio/$file"
done < "$d/noaa.sha256"
python3 -I "$p/test_peak.py" "$d"
python3 -I "$p/detect.py" "$d" 3
python3 -I "$p/regroup.py" "$d" "$d/decisions.csv" > "$d/result.txt"
python3 -I "$p/compare.py" "$d/decisions.csv" "$d/windows.csv" >> "$d/result.txt"
diff -u "$p/result.txt" "$d/result.txt"
diff -u "$p/decisions.csv" "$d/decisions.csv"
```

Expect no differences. [detect.py](detect.py) checks all 166 audio hashes before using each file and writes local arrays of times and instrument-frame unit vectors. [regroup.py](regroup.py) implements the [fixed rules](plan.md) using T-3063's selection and input checks with an equivalent vectorised integer peak search. The cleaned-table comparison admits only the original quality-screened track marks before pooling. Actual clustering starts afresh in each minute. With no deduplication of echoes in the raw arm, two paths from one source remain a serious rival.

## Reading the changes

The columns original, raw and regrouped_table mark success under the three recipes. In the original and raw columns, 1 then 0 means a lost minute and 0 then 1 a gain. The quartet column lists zero-based groups in order A1, B1, A2, B2. The lags are matched median A minus B times after clock correction. Blank lags mean no selected quartet. Adjacent windows reuse recordings.

The first bounds use only the published margins. For two subsets of sizes x and y among N, their intersection lies between max(0,x+y−N) and min(x,y). [compare.py](compare.py) adds a descriptive check using the [comment](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025). It reports no positives on 28 October and 11 November and reports two delays in each of five named windows. Fix these exclusions and five positives before bounding the unlisted remainder. This tighter comparison assumes that those five pairs of reported delays indicate passes. The report also prints the bounds without this assumption. No missing individual decision is imputed.
