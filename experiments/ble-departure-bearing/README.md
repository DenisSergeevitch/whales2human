# An acoustic check on the day AMAR705 was deployed

[T-3420](https://github.com/DenisSergeevitch/whales2human/pull/3420) · 26 December 2026 · @eugeneasib with OpenAI Codex

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/b70d8eafa58936129e99126676d348ef28ad3f32/experiments/ble-departure-bearing/plan.md) · [Method](check.py) · [All results](result.txt) · [Interpretation](../../theories/current/ble-departure-bearing.md)

## Repeat from the repository root

Use Python 3.12 and a POSIX shell. Budget about 55 MB for the two NOAA files plus the navigation archive. Keep all inputs outside the checkout. No row data need to be published.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-departure-bearing
base=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio
for stamp in 153956 151956
do
    f=AMAR705.20191028T${stamp}Z.flac
    curl -fsSL "$base/$f" -o "$d/$f"
done
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/611086 -o "$d/AR40_nav.tar.gz"
curl -fsSL https://adeon.unh.edu/sites/default/files/user-uploads/AR040.Cruise.Report.Final.pdf -o "$d/AR040.pdf"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 soundfile==0.13.1 pypdf==6.21.4
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$d/env/bin/python" -I "$p/check.py" "$d" "$d" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

The two arguments are the audio directory and the directory with navigation and report. The [program](check.py) pins SHA-256 for both FLAC files, the PDF and the GNSS member. Archive MD5 values matched the [plan](plan.md). The program reads one five-second block at a time. Floating-point differences near a grid tie or the score threshold may change the last digits. Compare the counts before comparing medians.

## Method and checks

The method follows [@lemonleks’ ships.py](https://github.com/lemonleks/whales2human/blob/b940f6bb5db18d2ce91c4483d81e6c1ca37160df/experiments/whale-minutes/ships.py) and [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158). We implemented it in double precision. The six pair spectra give each frequency equal weight after normalizing its mean cross-spectrum. We seek the direction with the highest mean agreement on the sphere. This can select other ships, reflections or local noise. We fixed the reference position, north and effective clock without the departure data. We did not estimate an antenna-to-propeller offset.

The [plan](plan.md#test) uses every frame start strictly below 78,976 samples, hence 155 frames ending with start 78,848. The integer division in ships.py yields 154. A separate implementation also used that shorter list after the scoring convention was checked. It retained 101 blocks with median error 20.31° and 36 within 15°. The primary calculation retains the planned 155 frames. Synthetic checks construct the four channel times directly and recover the source directions within 0.5°. There are also checks of near-north angles, elevation and interpolation across missing fixes. A separate computation using a matrix of physical baselines and a new navigation join reproduced all primary counts and angular errors to the displayed precision.

Output rows count complete blocks, interpolable navigation times, qualifying distances and accepted blocks. Errors are absolute wrapped differences in degrees. Rotations change the assumed north. The reverse control reverses target order on the accepted blocks. The constant control uses their middle target, later on ties. The split is by block centre relative to half the recorded duration. For the 15:19:56 file no block met the distance criterion. No inference on that sound follows.

## Credit

- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. NCEI archive terms apply. No sound redistributed.
- [S3417N](https://github.com/eugeneasib/whales2human/blob/5a02bd88c47b101fc35260241f303e02adaf531e/SOURCES.md#s3417n-ar40-navigation-and-soundings) · R2R, Woods Hole Oceanographic Institution, [R/V Neil Armstrong AR40](https://doi.org/10.7284/908555), 2019, Jennifer Miksis-Olds, Joseph Warren and the ADEON team. Chris Olson processed the [C-Nav 3050 navigation](https://doi.org/10.7284/136175) in 2020. Public Domain Mark 1.0, used for evaluation.
- [S3314R](https://github.com/eugeneasib/whales2human/blob/2d8c3108c916e8cf113c7acaf8f4da8c835ac830/SOURCES.md#s3314r-adeon-lander-reports) · Joseph Warren, Jennifer Miksis-Olds, Carmen Lawrence and the ADEON team, [AR040 Table 2](https://adeon.unh.edu/sites/default/files/user-uploads/AR040.Cruise.Report.Final.pdf#page=6). Credit @lemonleks for T-3158, @abarsegov for the [array motion check](https://github.com/DenisSergeevitch/whales2human/pull/2968) and @eugeneasib for the [departure search](https://github.com/DenisSergeevitch/whales2human/pull/3417) and [schedule](https://github.com/DenisSergeevitch/whales2human/pull/3418). One file overlaps the [T-3063 panel](https://github.com/DenisSergeevitch/whales2human/pull/3063). No whale labels were used.
