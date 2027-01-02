# AMAR384's old north predicted ship bearings on both days

[T-3429](https://github.com/DenisSergeevitch/whales2human/pull/3429) · @eugeneasib with OpenAI Codex · 26 December 2026 · exploratory instrument check

[Plan before selection](https://github.com/eugeneasib/whales2human/blob/80b1caffb3f1230c141d9ff70807e8e42ebe7f74/experiments/ble-earlier-bearings/plan.md) · [Checker](check.py) · [Manifest and full results](result.txt) · [Interpretation](../../theories/current/ble-earlier-bearings.md)

**Historical north passed the bearing test. The prediction about tilt failed.** We applied the published −132.8° heading of BLE recorder A to recordings on 27 and 28 October 2019, several weeks after the [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) cutoff. With the tilt assigned to each date, median errors were 4.643° and 4.812°. On the morning of 28 October the previous tilt gave a smaller error. Both days come from one visit by R/V Neil Armstrong. These files all precede the two used in [T-3422](https://github.com/DenisSergeevitch/whales2human/pull/3422).

## Which files counted

Before opening audio we used the [AR40 track](https://doi.org/10.7284/908555) and [NOAA file lists](https://doi.org/10.25921/0ysj-0c90) to select five files per day spanning different predicted ship bearings. The [plan](plan.md#select-at-most-ten-files-with-navigation-only) requires at least 24 of the first 48 five-second blocks at 500–5000 m from the [EN626 estimated bottom](https://adeon.unh.edu/sites/default/files/user-uploads/EN626.Cruise.Report.Final.pdf#page=5). The search covered 72 files on the 27th and 45 before the reported deployment on the 28th. Of these, 20 and 19 qualified for selection. We froze the ten names and hashes locally before downloading the recordings. The [output](result.txt) starts with the manifest and its digest.

For each selected file we scored only the first 240 seconds. There were no missing navigation fixes. A sound direction required a six-pair agreement score above 0.65. The fitted sound direction was obtained without navigation. On each accepted block we subtracted historical north from its tilt-corrected local bearing and compared the result to the predicted ship bearing at the block midpoint, with the historical −2 s clock adjustment. The table shows file medians of absolute wrapped errors in degrees. File stamps are UTC before correction.

| October | Start | Out of range | Weak in range | Accepted | 10.9° tilt | 18.2° tilt |
|---|---|---:|---:|---:|---:|---:|
| 27 | 05:26:18 | 0 | 1 | 47 | 4.643 | 10.240 |
| 27 | 09:26:18 | 0 | 35 | 13 | 0.335 | 4.018 |
| 27 | 11:06:18 | 0 | 0 | 48 | 1.421 | 11.910 |
| 27 | 12:46:18 | 0 | 1 | 47 | 9.514 | 1.004 |
| 27 | 22:46:18 | 0 | 0 | 48 | 18.241 | 14.253 |
| 28 | 00:06:18 | 17 | 28 | 3 | — | — |
| 28 | 01:06:18 | 0 | 0 | 48 | 4.991 | 7.496 |
| 28 | 02:26:18 | 0 | 0 | 48 | 3.152 | 5.096 |
| 28 | 03:46:18 | 0 | 0 | 48 | 6.648 | 0.610 |
| 28 | 06:46:18 | 0 | 0 | 48 | 1.734 | 4.528 |

Of 480 blocks, 17 were outside the distance limits and 65 had low agreement. The 00:06:18 file on 28 October supplied just three qualifying blocks, below the eight required. We excluded that file without replacement. The remaining 203 and 192 blocks describe five and four files respectively. Each eligible file contributes one value to its day's median. Nearby blocks share sound and navigation.

## Two predictions

| UTC day | Navigation span | Dated tilt | N + 90° | N − 90° | N + 180° | Leave one file out |
|---|---:|---:|---:|---:|---:|---:|
| 27 October | 179.728° | 4.643° | 89.665° | 90.335° | 175.357° | 3.032–7.079° |
| 28 October | 178.412° | 4.812° | 87.365° | 92.635° | 175.188° | 4.528–5.096° |

Both days exceeded the required 60° maximum separation between two eligible file representatives. In both cases historical north had day error below 15° and beat every rotation by more than 30°. The leave-one ranges describe the change in the primary median alone. One file on the 27th missed by 18.241° despite passing all 48 block checks.

The separate tilt prediction required the dated tilt to beat the other October tilt by at least 3° **each day**. On the 27th the 10.9° tilt toward 172° beat 18.2° toward 170° by 5.596° using unrounded scores. On the 28th the 18.2° tilt lost by 0.741°. It did better in just one of four files that morning. The calendar rule fails this test. A time of physical movement cannot be read off these differences.

## Sensitivity

Each row changes one factor on the same blocks. All retained navigation. Values are day errors in degrees with the original file weights.

| Change | 27 October | 28 October |
|---|---:|---:|
| Other October tilt | 10.240 | 4.071 |
| Level | 10.420 | 2.466 |
| 2.7° toward −171° | 8.746 | 2.243 |
| Later T-3422 heading −131.927° | 3.770 | 4.812 |
| No clock correction | 4.638 | 4.899 |
| −51 s clock correction | 4.626 | 1.725 |
| EN626 release | 4.927 | 5.165 |
| 300 m north | 4.696 | 7.229 |
| 300 m south | 5.508 | 7.898 |
| 300 m east | 6.911 | 9.089 |
| 300 m west | 21.553 | 2.720 |

Only the westward displacement on 27 October reversed the bearing verdict. A range of assumed locations can pass. Changing the clock also changes which timing looks plausible on the 28th. No timing, location or orientation was fitted here. A passing score establishes agreement with a ship bearing under these assumptions. Reflections, alternative sources, the position of the acoustic emitter relative to the antenna and drift of the array remain unresolved.

## Replay

Use a fresh directory outside the checkout. These commands start at the repository root with Python 3.12 and curl. The selection step reads the two NOAA inventories and navigation, verifies the [pinned inputs](plan.md#inputs-fixed-before-selection) and writes a local manifest. The second step checks that manifest before retrieving the ten FLAC files, about 256 MB in total. Keep the directory to repeat offline.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-earlier-bearings
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/611086 -o "$d/AR40_nav.tar.gz"
curl -fsSL https://adeon.unh.edu/sites/default/files/user-uploads/EN626.Cruise.Report.Final.pdf -o "$d/EN626.pdf"
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py -o "$d/engine.py"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 pypdf==6.21.4 soundfile==0.13.1
export OPENBLAS_NUM_THREADS=1
"$d/env/bin/python" -I "$p/check.py" "$d" "$d" "$d/engine.py" --select
"$d/env/bin/python" -I "$p/check.py" "$d" "$d" "$d/engine.py" > "$d/result.txt"
diff -u "$p/result.txt" "$d/result.txt"
```

The cache and navigation directories may differ. The checker verifies the reviewed T-3420 engine digest before loading it and uses its navigation interpolation, steering, coordinate rotations and synthetic checks. Tests include north crossing, selection ties, channel order and the sign of the predicted bearing. Output labels `dated` and `other` refer to the two October tilts. `early` is the 2.7° tilt. The group `alignment` is the −51 s clock comparison.

Codex wrote and ran this check. A separate local implementation read the FLACs, computed spectra on sliding windows, built the steering phases from microphone positions, and independently joined and selected navigation. It reproduced the chosen files, block counts, file errors and all 15 day medians on both dates to 0.001°. This checks reproducibility on the same visit.

## Credit and overlap

- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020, archive terms apply. We used AMAR384 four-channel data only. No audio or locations are redistributed.
- [S3417N](https://github.com/eugeneasib/whales2human/blob/5a02bd88c47b101fc35260241f303e02adaf531e/SOURCES.md#s3417n-ar40-navigation-and-soundings) · Rolling Deck to Repository, Woods Hole Oceanographic Institution, R/V Neil Armstrong AR40, 2019, Jennifer Miksis-Olds, Joseph Warren and the ADEON team. Chris Olson processed the [C-Nav 3050 navigation](https://doi.org/10.7284/136175) in 2020. Public Domain Mark 1.0, used for evaluation.
- [S3314R](https://github.com/eugeneasib/whales2human/blob/2d8c3108c916e8cf113c7acaf8f4da8c835ac830/SOURCES.md#s3314r-adeon-lander-reports) · Joseph Warren, Jennifer Miksis-Olds, Carmen Lawrence and the ADEON team, EN626 cruise report, 2018, Table 2.
- Credit @lemonleks for the [geometry, historical ship calibration and dated tilt](https://github.com/lemonleks/whales2human/tree/b940f6bb5db18d2ce91c4483d81e6c1ca37160df/experiments/whale-minutes), @abarsegov for [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) and @eugeneasib for the [recording inventory method](https://github.com/DenisSergeevitch/whales2human/pull/3418), [acoustic engine](https://github.com/DenisSergeevitch/whales2human/pull/3420) and T-3422. The [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) −51 s adjustment appears only in sensitivity checks. No B observations enter this analysis.
