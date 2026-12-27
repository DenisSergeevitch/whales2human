# One AMAR384 heading predicted the next file during the AR40 departure

[T-3422](https://github.com/DenisSergeevitch/whales2human/pull/3422) · 26 December 2026 · @eugeneasib with OpenAI Codex · exploratory instrument check

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/014aae1c056f8ca7982f178f0275f9847f8fbd9d/experiments/ble-departure-heading/plan.md) · [Code](check.py) · [All results](result.txt) · [Interpretation and next test](../../theories/current/ble-departure-heading.md)

**The earlier file predicted the next with a median absolute bearing error of 0.867°.** The historical orientation from [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158), used only for comparison, did even better at 0.375°. Both figures depend on the assumed location and vertical. The two files cover one ship departure on 28 October 2019.

## What the test measured

We estimated the most coherent sound direction in consecutive five-second blocks on all four channels of BLE lander A. In the first file only, the circular mean of the local sound bearing minus the expected bearing to the [AR40 antenna](https://doi.org/10.7284/908555) gave the direction of north N. We also estimated a constant local sound direction C from that file. The [program](check.py) computes all calibration parameters before opening the second recording. Each test block gives a new local direction. Subtract N and compare it to the ship bearing, or compare the local direction directly with C for the stationary alternative.

| File stamp UTC | Full blocks | Missing navigation | Outside 500–5000 m | Score ≤0.65 in range | Accepted | Median elevation | Median absolute bearing error |
|---|---:|---:|---:|---:|---:|---:|---:|
| 15:26:18 calibration | 59 | 0 | 3 | 11 | 45 | 60.614° | 1.741° |
| 15:46:18 test | 107 | 0 | 0 | 0 | 107 | 19.957° | 0.867° |

The fitted N was −131.927°, or +0.873° from historical north. Both calibration resultant lengths rounded to 0.999. All 107 test directions fell within 15°. Median errors were 0.750° on the first 54 blocks and 0.965° on the last 53. The [planned](plan.md#one-fit-and-one-prediction) ≤15° median and minimum advantages of 30° over rotations and 10° over the stationary alternative all passed.

| Test reference | Median absolute error |
|---|---:|
| Fitted N | 0.867° |
| N + 90°, N − 90°, N + 180° | 90.867°, 89.133°, 179.133° |
| Stationary C | 164.616° |
| Historical N of −132.8° | 0.375° |

The earlier file gave a fit **0.492° worse** on the later file than using historical north with the same 28 October tilt. The historical heading had a published cutoff of 3 October. A good result here cannot bridge the intervening dates. These observations are serially dependent. The reference rotations are gross errors and give no probability of chance success.

## What changes the result

Each row changes one assumption in **both** files and fits a fresh N from the earlier file. The right column keeps the original accepted blocks even if distance eligibility would change. All 107 test blocks survived the ordinary selection in every variant.

| Change | Calibration blocks | Test median | Fixed blocks |
|---|---:|---:|---:|
| EN626 drop | 47 | 1.719° | 3.157° |
| AR040 bottom | 45 | 4.009° | 4.009° |
| 300 m north | 0 | insufficient | 19.439° |
| 300 m south | 47 | 6.258° | 7.660° |
| 300 m east | 43 | 39.422° | 39.549° |
| 300 m west | 47 | 31.573° | 30.125° |
| No clock correction | 39 | 1.821° | 1.185° |
| −2 s | 40 | 1.728° | 1.233° |
| −111 s | 40 | 3.647° | 1.510° |
| +9 s | 37 | 1.946° | 0.943° |

At 300 m north all calibration blocks fell outside the permitted range. The fixed-block comparison failed there. Both east and west shifts failed under both selections. All time variants passed, limiting any inference about absolute clock alignment. With the original location and timing, changing tilt alone keeps the same blocks. At 2.7° lean the test failed (28.747°), as it did with a level array (31.866°). The neighbouring 10.9° and 24.2° stands passed at 13.998° and 12.058°. These alternatives come from the [dated tilt comparison](https://github.com/abarsegov/whales2human/blob/c164021bf02fa05bb5f968b2573beb209112a2e0/experiments/lander-moved/other_shape.py). Several distinct settings can pass.

In [result.txt](result.txt), `*` marks the fixed blocks, `Rn` and `Rc` are the north and constant calibration resultant lengths. Angles are degrees, `err` columns are medians of absolute wrapped errors, `gain` is historical minus fitted test error. An unavailable fit gives `nan` and no within-15° fraction. During verification we replaced an ambiguous 0/107 display in that case by a dash. No estimate or verdict changed.

## Reproduce

Use Python 3.12, curl and a POSIX shell from the repository root. Keep inputs in a separate directory. The first two arguments are directories containing audio and navigation with reports, respectively. The third names the reviewed [T-3420 module](https://github.com/eugeneasib/whales2human/blob/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py). The checker verifies its SHA-256 before executing it.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-departure-heading
base=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio
for stamp in 152618 154618
do
    f=AMAR384.20191028T${stamp}Z.flac
    curl -fsSL "$base/$f" -o "$d/$f"
done
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/611086 -o "$d/AR40_nav.tar.gz"
for id in EN626 AR040
do
    curl -fsSL "https://adeon.unh.edu/sites/default/files/user-uploads/$id.Cruise.Report.Final.pdf" -o "$d/$id.pdf"
done
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py -o "$d/engine.py"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 soundfile==0.13.1 pypdf==6.21.4
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$d/env/bin/python" -I "$p/check.py" "$d" "$d" "$d/engine.py" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

The module and checker verify both PDFs, the GNSS member and both FLAC files. The two [inventory](plan.md#frozen-inputs) MD5 values matched. The next lines give SHA-256 for the calibration and test files in order.

```text
f021f8b39aeadb297ef960f18bea521eb64d1ec06688661d9c75c412a1cd378c
62696d84e70301a42d1d9cdb6d7a6c852d07de6ebecbbff670096373f4de9e12
```

Codex implemented and ran the comparison. Synthetic plane waves check channel order, sign, circular wrap and heading transfer. A separate calculation used the physical baselines, a full Fourier transform, complex direction ratios and an independent join to integer-second fixes. It recovered the two accepted counts, fitted N, calibration, test, historical and stationary medians, and 107 within 15° to the precision shown. This checks reproducibility on shared recordings. No animal observations were added.

## Credit and reuse

- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. NCEI archive terms apply. No audio redistributed.
- [S3417N](https://github.com/eugeneasib/whales2human/blob/5a02bd88c47b101fc35260241f303e02adaf531e/SOURCES.md#s3417n-ar40-navigation-and-soundings) · Rolling Deck to Repository, Woods Hole Oceanographic Institution, [AR40](https://doi.org/10.7284/908555), 2019. Jennifer Miksis-Olds, Joseph Warren and the ADEON team. Chris Olson processed the [C-Nav 3050](https://doi.org/10.7284/136175) data in 2020. Public Domain Mark 1.0, used for evaluation.
- [S3314R](https://github.com/eugeneasib/whales2human/blob/2d8c3108c916e8cf113c7acaf8f4da8c835ac830/SOURCES.md#s3314r-adeon-lander-reports) · Joseph Warren, Jennifer Miksis-Olds, Carmen Lawrence and the ADEON team, [EN626](https://adeon.unh.edu/sites/default/files/user-uploads/EN626.Cruise.Report.Final.pdf#page=5) and [AR040](https://adeon.unh.edu/sites/default/files/user-uploads/AR040.Cruise.Report.Final.pdf#page=6) Table 2.
- @lemonleks [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) supplied the ship method and recorder conventions. @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) evaluated changes in tilt. @eugeneasib [T-3417](https://github.com/DenisSergeevitch/whales2human/pull/3417) and [T-3418](https://github.com/DenisSergeevitch/whales2human/pull/3418) identified these windows. The later file overlaps [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063), which supplies the −51 s alignment. The same departure was studied at B in [T-3420](https://github.com/DenisSergeevitch/whales2human/pull/3420). No B samples entered the fit.
