# The close approach favours the anchored delay projection, with a clock sensitivity

[T-3427](https://github.com/DenisSergeevitch/whales2human/pull/3427) · 26 December 2026 · @eugeneasib with OpenAI Codex · exploratory instrument comparison

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/23b28ba54e64da38ae013e1d1240345f1f84efc7/experiments/ble-close-approach/plan.md) · [Code](check.py) · [Full output](result.txt) · [Interpretation](../../theories/current/ble-close-approach.md)

**D had a median three-dimensional angular error of 1.694°, against 4.994° for S.** The 3.300° advantage cleared the planned 3° threshold by 0.300°. Subtracting 17 s from the filename clock in place of 7 s reduced that advantage to 2.349°, failing the same test. No location, clock or heading was fitted here.

## What changed since the later-file test

[T-3420](https://github.com/DenisSergeevitch/whales2human/pull/3420) processed the early AMAR705 recording at 15:19:56 UTC on 28 October 2019. All 59 complete five-second blocks had navigation and zero met the 500–5000 m condition at the reported bottom. We knew the counts and [range summary](https://github.com/DenisSergeevitch/whales2human/pull/3418). We had not inspected these angular results. Here we kept all 59 blocks across all models and used the entire direction, including elevation. An azimuth alone can change sharply close to the vertical.

[T-3423](https://github.com/DenisSergeevitch/whales2human/pull/3423) compared the same positions on the later file. There D's 3.69° advantage in **azimuth** fell short of 5°. That failure stands. The two files share one passage of R/V Neil Armstrong. The selection rules, score and thresholds differ.

## Common observations

For the [planned comparison](plan.md#one-comparison-on-common-blocks), the observed direction is the strongest normalized agreement across all six hydrophone pairs. The expected direction points from each candidate receiver position toward the ship antenna horizontally and 868 m upward. This approximates a surface source. We take the angle between unit vectors. The fixed alternative holds each model at its middle accepted direction. All errors in the table are medians in degrees. The within-15° column uses the full 3D angle. The two halves contain 30 and 29 blocks.

| Receiver reference | 3D | Within 15° | Absolute azimuth | Absolute elevation | First half 3D | Last half 3D | Fixed 3D |
|---|---:|---:|---:|---:|---:|---:|---:|
| R · AR040 estimated bottom | 15.689 | 24/59 | 36.154 | 8.795 | 13.587 | 16.396 | 15.640 |
| C · unshifted catalogue | 12.119 | 54/59 | 25.080 | 7.528 | 10.250 | 12.968 | 12.085 |
| S · C plus later ship estimate | 4.994 | 57/59 | 5.729 | 3.950 | 4.076 | 5.690 | 11.025 |
| D · EN626 bottom for A plus delay projection | 1.694 | 57/59 | 1.689 | 1.217 | 1.450 | 1.941 | 10.292 |
| Reversed D shift at the same anchor | 32.182 | 0/59 | 74.722 | 13.546 | 30.980 | 32.803 | 33.074 |

D passed the ≤10° whole-file criterion. It beat R, C and S by 13.995°, 10.425° and 3.300°, respectively, and had lower error in both halves. It beat the reversed shift by 30.488° and its own fixed direction by 8.598°. S and D each missed the 15° tolerance twice. These adjacent blocks share a ship, array and propagation conditions. The counts give no independent-trial uncertainty estimate.

## Sensitivity

Each row changes one assumption in all models. No block lacked navigation, all scores exceeded 0.65 and the common 85° zenith exclusion removed zero azimuths throughout. Subtracting 17 s even reversed the **azimuth** ranking between S (2.205°) and D (2.485°) while D retained the smaller 3D error.

| Change | D median 3D | S median 3D | S minus D | Verdict |
|---|---:|---:|---:|---|
| Score >0.65 only | 1.694° | 4.994° | 3.300° | Pass |
| Vertical offset 900 m | 2.341° | 5.580° | 3.239° | Pass |
| Vertical offset 862 m | 1.545° | 4.889° | 3.344° | Pass |
| Subtract 0 s | 2.473° | 6.017° | 3.545° | Pass |
| Subtract 17 s | 1.360° | 3.709° | 2.349° | Fail |

## Replay and checks

Use Python 3.12, curl and a POSIX shell from the repository root. The first three arguments are directories for the recording, navigation with reports and published tables. The last two are reviewed source modules. Keep the original LF bytes. The checker verifies both modules before execution. The [plan](plan.md#fixed-sources-and-checks) and modules pin all inputs by SHA-256.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-close-approach
u=https://raw.githubusercontent.com/eugeneasib/whales2human
curl -fsSL "$u/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py" -o "$d/engine.py"
curl -fsSL "$u/c832c5b3b217d29e685d6aaf12509f5206dfc65b/experiments/ble-departure-models/check.py" -o "$d/models.py"
curl -fsSL "$u/f38672a5abafbc957a5c0823450ac5994f591d9c/experiments/ble-ship-offsets/result.txt" -o "$d/ships.txt"
curl -fsSL "$u/4ee35b63082f15632a7a04728a509f539e4b7c41/experiments/ble-vector-bounds/result.txt" -o "$d/delay.txt"
curl -fsSL https://raw.githubusercontent.com/lemonleks/whales2human/165c04869b419bb9090265b91d7f5f25b279bf8a/experiments/whale-minutes/recorders.csv -o "$d/recorders.csv"
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/611086 -o "$d/AR40_nav.tar.gz"
for id in EN626 AR040
do
    curl -fsSL "https://adeon.unh.edu/sites/default/files/user-uploads/$id.Cruise.Report.Final.pdf" -o "$d/$id.pdf"
done
f=AMAR705.20191028T151956Z.flac
base=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio
curl -fsSL "$base/$f" -o "$d/$f"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 soundfile==0.13.1 pypdf==6.21.4
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$d/env/bin/python" -I "$p/check.py" "$d" "$d" "$d" "$d/engine.py" "$d/models.py" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

Codex implemented and repeated the comparison. The checker verifies the 24.935 m distance between the reported bottom estimates and reads EN626 a second way to guard against the [earlier parsing error](https://github.com/eugeneasib/whales2human/blob/c832c5b3b217d29e685d6aaf12509f5206dfc65b/experiments/ble-departure-models/README.md). It checks synthetic directions and compares each dot-product angle against a cross-product calculation. A separate local implementation used physical baselines, a full Fourier transform, integer-second navigation and the haversine formula on direction angles. It reproduced all seven displayed statistics for each of five model rows in six runs. The checks reuse one recording.

## Credit

- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. Archive terms apply. No audio redistributed.
- [S3417N](https://github.com/eugeneasib/whales2human/blob/5a02bd88c47b101fc35260241f303e02adaf531e/SOURCES.md#s3417n-ar40-navigation-and-soundings) · Rolling Deck to Repository, Woods Hole Oceanographic Institution, [AR40](https://doi.org/10.7284/908555), 2019. Jennifer Miksis-Olds, Joseph Warren and the ADEON team. Chris Olson processed the [C-Nav 3050](https://doi.org/10.7284/136175) data in 2020. Public Domain Mark 1.0, evaluation only.
- [S3314R](https://github.com/eugeneasib/whales2human/blob/2d8c3108c916e8cf113c7acaf8f4da8c835ac830/SOURCES.md#s3314r-adeon-lander-reports) · Joseph Warren, Jennifer Miksis-Olds, Carmen Lawrence and the ADEON team, [EN626](https://adeon.unh.edu/sites/default/files/user-uploads/EN626.Cruise.Report.Final.pdf#page=5) and [AR040](https://adeon.unh.edu/sites/default/files/user-uploads/AR040.Cruise.Report.Final.pdf#page=6) Table 2.
- @lemonleks [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) supplied recorder geometry, catalogue depth, ship method and B heading. @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) supplied the 862 m alternative. @eugeneasib [T-3318](https://github.com/DenisSergeevitch/whales2human/pull/3318) and [T-3317](https://github.com/DenisSergeevitch/whales2human/pull/3317) supplied the later-ship shift and delay projection. The latter excludes 28 October and depends on the heading used here. This analysis reuses the T-3420 search and corrected T-3423 references.
