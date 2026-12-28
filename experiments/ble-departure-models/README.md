# Compare fixed AMAR705 positions on the AR40 departure

[T-3423](https://github.com/DenisSergeevitch/whales2human/pull/3423) · @eugeneasib with OpenAI Codex · 26 December 2026 · exploratory

[Original plan](https://github.com/eugeneasib/whales2human/blob/fe7d3cf80e44c0eca0b91f7fe9c8ac0e6d601fd2/experiments/ble-departure-models/plan.md) · [Program](check.py) · [All results](result.txt) · [What the comparison means](../../theories/current/ble-departure-models.md)

## Repeat

From the repository root, with Python 3.12, curl and a POSIX shell. The four arguments are the audio, navigation and table directories and the reviewed [T-3420 direction code](https://github.com/eugeneasib/whales2human/blob/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py). The example uses one temporary directory outside the checkout. The program checks that code against the SHA-256 in the plan before loading it. Keep the original LF bytes.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-departure-models
u=https://raw.githubusercontent.com/eugeneasib/whales2human
curl -fsSL "$u/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py" -o "$d/engine.py"
curl -fsSL "$u/f38672a5abafbc957a5c0823450ac5994f591d9c/experiments/ble-ship-offsets/result.txt" -o "$d/ships.txt"
curl -fsSL "$u/4ee35b63082f15632a7a04728a509f539e4b7c41/experiments/ble-vector-bounds/result.txt" -o "$d/delay.txt"
curl -fsSL https://raw.githubusercontent.com/lemonleks/whales2human/165c04869b419bb9090265b91d7f5f25b279bf8a/experiments/whale-minutes/recorders.csv -o "$d/recorders.csv"
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/611086 -o "$d/AR40_nav.tar.gz"
for id in AR040 EN626
do
    curl -fsSL "https://adeon.unh.edu/sites/default/files/user-uploads/$id.Cruise.Report.Final.pdf" -o "$d/$id.pdf"
done
f=AMAR705.20191028T153956Z.flac
curl -fsSL "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio/$f" -o "$d/$f"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 soundfile==0.13.1 pypdf==6.21.4
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$d/env/bin/python" -I "$p/check.py" "$d" "$d" "$d" "$d/engine.py" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

## Reading the output

The program remeasures the four-channel recording. It uses the published shifts at their displayed precision, without refitting either. It checks the input hashes and the T-3420 count and median. Of 107 full blocks, 100 passed the acoustic threshold and had qualifying navigation. Each model is scored at the same times. R uses the AR040 bottom estimate, C uses catalogue B, S adds the later-ship correction to C and D adds the delay projection to EN626 bottom A. The projection excludes the entire departure date from its fit. The two reversed shifts use the same anchors. The seven omitted-ship variants follow their printed order in T-3318.

The columns give the median absolute error, median signed error (heard minus predicted), count within 15°, median absolute errors by half, median absolute error holding the model at its middle bearing, minutes beating R and minutes compared. The nine intervals include the partial last minute. The first and second halves contain 47 and 53 accepted blocks. All times stay in the common range for the four primary models. Clock labels denote seconds **subtracted** from the recorded time.

## Correction and checks

During the first local run, stripping spaces joined a time digit to the bottom latitude in EN626. That invalid reading gave D 5.840°, a nearly identical reversed-shift error and zero common-range blocks. A separate computation disagreed. We discarded those invalid scores, preserved the time separator and added coordinate validity checks and a reproduction of the 24.935 m distance between the two reports in [T-3314](https://github.com/DenisSergeevitch/whales2human/pull/3314). No eligibility rule, model or decision threshold changed. The valid result is D 4.520°, reversed shift 40.573° and 100 common-range blocks. Both versions failed the main prediction.

The checker tests a planted east and north displacement and verifies wrapped angles by dot and cross products. An independent implementation using physical baselines and complex north-plus-east bearings reproduced the fixed, shifted and reversed comparisons, both halves and the clock variants. These are arithmetic checks on the same data.

## Inputs and credit

- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences and the ADEON team, [NOAA NCEI, 2020](https://doi.org/10.25921/0ysj-0c90), archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, via [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) and [T-3317](https://github.com/DenisSergeevitch/whales2human/pull/3317).
- [S3417N](https://github.com/eugeneasib/whales2human/blob/5a02bd88c47b101fc35260241f303e02adaf531e/SOURCES.md#s3417n-ar40-navigation-and-soundings) · R2R, Woods Hole Oceanographic Institution, [AR40](https://doi.org/10.7284/908555), 2019, Jennifer Miksis-Olds, Joseph Warren and the ADEON team. Chris Olson, processed GNSS, 2020, Public Domain Mark 1.0, evaluation only. [S3314R](https://github.com/eugeneasib/whales2human/blob/2d8c3108c916e8cf113c7acaf8f4da8c835ac830/SOURCES.md#s3314r-adeon-lander-reports) · ADEON team, [EN626](https://adeon.unh.edu/sites/default/files/user-uploads/EN626.Cruise.Report.Final.pdf#page=5) and [AR040](https://adeon.unh.edu/sites/default/files/user-uploads/AR040.Cruise.Report.Final.pdf#page=6) Table 2.
- [S3158N](https://github.com/lemonleks/whales2human/blob/165c04869b419bb9090265b91d7f5f25b279bf8a/SOURCES.md#s3158n-ships-near-the-recorders) · NOAA Office for Coastal Management and BOEM, Marine Cadastre AIS broadcast points (2018–2023), USCG Nationwide AIS, CC0 1.0, via [T-3318](https://github.com/DenisSergeevitch/whales2human/pull/3318). Credit @lemonleks for [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) and [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @abarsegov for [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968), @alitsvin for T-1600 and @eugeneasib for the earlier BLE comparisons. No source positions or audio distributed.
