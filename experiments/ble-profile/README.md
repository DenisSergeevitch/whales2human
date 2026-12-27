# The local cast reduced the later elevation error by 0.344°

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory check of one ship passage

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/deb80fc7ffdf7fb0d2f511031f8af306e8a694f4/experiments/ble-profile/plan.md) · [Code](check.py) · [Output](result.txt)

**The prespecified 0.5° margin failed.** After calibration on the approach, the median absolute elevation error on departure fell from 3.444° with straight rays to 3.100° with the measured Blake Escarpment profile. Savannah Deep and a reversed local profile both did worse. This helps bound one source of disagreement in [T-3426](https://github.com/DenisSergeevitch/whales2human/pull/3426) and [T-3433](https://github.com/DenisSergeevitch/whales2human/pull/3433). It does not resolve receiver geometry or test the hunting-depth finding in [T-3136](../../discoveries/bent-sound.md).

## A cast about 27 hours before the sound

[AR040 Table 1](https://adeon.unh.edu/sites/default/files/user-uploads/AR040.Cruise.Report.Final.pdf#page=2) lists CTD work. The [processed R2R archive](https://doi.org/10.7284/609583) identifies the BLE cast at 12:30:41 UTC on 27 October 2019 and SAV at 12:03:13 on 26 October. Both sensors on both casts passed the [depth and gap checks](plan.md#common-observations-and-ray-models). The local cast covers the receiver depth. The SAV comparison holds the final measured temperature and salinity constant below its shorter cast. It approximates a different water column.

We used the known 28 October 2019 AMAR705 files from [T-3420](https://github.com/DenisSergeevitch/whales2human/pull/3420). Each model got one additive correction from 59 early blocks at 15:19:56 UTC. The later 15:39:56 file contributed 107 blocks, 54 in the first half and 53 in the last. No navigation gaps or zenith exclusions affected the primary scores. Each entry below is a median absolute elevation error in degrees, apart from the signed correction and the paired median change in predicted travel time relative to uniform water.

| Model | Early raw | Correction | Later raw | Later corrected | First half corrected | Last half corrected | Time change (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Uniform 1500 m/s | 1.217 | −1.217 | 2.254 | 3.444 | 3.671 | 2.717 | 0.000 |
| BLE | 1.708 | −1.708 | 1.447 | 3.100 | 3.548 | 1.622 | −9.344 |
| SAV | 1.458 | −1.458 | 1.864 | 3.308 | 3.625 | 2.178 | +0.306 |
| BLE reversed | 0.749 | −0.748 | 3.064 | 3.779 | 3.767 | 3.870 | −9.344 |

The correction learned near the ship **increased** later error for all four models. Without it the raw BLE advantage was 0.807°, but the question required calibration. The corrected gain was 0.122° in the first half and 1.095° in the last, calculated before rounding. All models had 4.600° median absolute bearing error. Horizontal layers preserve bearing by construction. Reversing layer order changes the speed at arrival and hence elevation, while preserving the sums for range and travel time. Equal travel times thus cannot select the correct layer order in this model. No synchronized emission time was available to measure a timing error.

## How much does the result move?

Keeping agreement above 0.65 dropped seven later blocks and gave 0.392° corrected gain. Subtracting 0 or 17 seconds instead of 7 gave 0.178° and 0.388°. Switching to the secondary temperature and salinity sensors gave 0.344°. At 17 seconds the **raw** comparison reversed, with 1.359° error for BLE versus 1.152° for uniform water. No sensitivity run reached the primary margin. These time blocks share the same passage and cannot supply a between-passage confidence interval.

The fixed steering model uses 1500 m/s in every comparison. Only the predicted path changes. Unknown sound origin relative to the antenna, receiver reference error, a reflected arrival or another source can all matter. The strongest array direction need not be the vessel. One cast cannot represent the other recording dates. A useful next check would combine a simultaneous profile with independently timed sounds from a known surface source.

## Replay

Review the two linked modules in the [plan](plan.md#fixed-inputs) first. From the repository root, use Python 3.12, curl and a POSIX shell. Keep LF source bytes. The program checks SHA-256 for both modules before use and verifies inputs including members inside each R2R archive.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-profile
u=https://raw.githubusercontent.com/eugeneasib/whales2human
curl -fsSL "$u/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py" -o "$d/engine.py"
curl -fsSL "$u/c832c5b3b217d29e685d6aaf12509f5206dfc65b/experiments/ble-departure-models/check.py" -o "$d/models.py"
curl -fsSL "$u/f38672a5abafbc957a5c0823450ac5994f591d9c/experiments/ble-ship-offsets/result.txt" -o "$d/ships.txt"
curl -fsSL "$u/4ee35b63082f15632a7a04728a509f539e4b7c41/experiments/ble-vector-bounds/result.txt" -o "$d/delay.txt"
curl -fsSL https://raw.githubusercontent.com/lemonleks/whales2human/165c04869b419bb9090265b91d7f5f25b279bf8a/experiments/whale-minutes/recorders.csv -o "$d/recorders.csv"
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/611086 -o "$d/AR40_nav.tar.gz"
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/609583 -o "$d/ctd.tar.gz"
curl -fsSL https://adeon.unh.edu/sites/default/files/user-uploads/EN626.Cruise.Report.Final.pdf -o "$d/EN626.pdf"
base=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio
for stamp in 151956 153956
do
    f=AMAR705.20191028T${stamp}Z.flac
    curl -fsSL "$base/$f" -o "$d/$f"
done
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 soundfile==0.13.1 pypdf==6.21.4
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$d/env/bin/python" -I "$p/check.py" "$d" "$d" "$d" "$d/ctd.tar.gz" "$d/engine.py" "$d/models.py" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

Codex implemented and checked the calculations. The script reproduces the [T-3427](https://github.com/DenisSergeevitch/whales2human/pull/3427) early straight-ray error, verifies the analytic uniform solution and checks travel time under reversal. A separate local implementation reused the acoustic engine and reference tables, parsed the downcasts separately, interpolated between integer-second fixes, solved for the sine of the arrival angle by Brent's method and reproduced every numerical entry in the main table to the displayed precision.

## Credit

- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. NCEI archive terms apply. No audio redistributed.
- SAR40CTD · Rolling Deck to Repository, Woods Hole Oceanographic Institution, R/V Neil Armstrong, Jennifer Miksis-Olds, Joseph Warren and the ADEON team (M16PC00003). [AR40](https://doi.org/10.7284/908555), 2019, processed [SBE-911+ CTD fileset 609583](https://doi.org/10.7284/609583), 2020, Laura Stolp processor, Suzanne O'Hara resource provider. Public Domain Mark 1.0. The [plan](plan.md) pins both 1 dbar files. We implemented Kenneth V. Mackenzie's [1981 equation](https://doi.org/10.1121/1.386920) using the [NPL Technical Guide](https://resource.npl.co.uk/acoustics/techguides/soundseawater/underlying-phys.html). Publisher terms apply.
- [S3417N](https://github.com/eugeneasib/whales2human/blob/5a02bd88c47b101fc35260241f303e02adaf531e/SOURCES.md#s3417n-ar40-navigation-and-soundings) · R2R and WHOI, same cruise, C-Nav 3050 data processed by Chris Olson, 2020, Public Domain Mark 1.0. [S3314R](https://github.com/eugeneasib/whales2human/blob/2d8c3108c916e8cf113c7acaf8f4da8c835ac830/SOURCES.md#s3314r-adeon-lander-reports) · Joseph Warren, Jennifer Miksis-Olds, Carmen Lawrence and ADEON, [EN626](https://adeon.unh.edu/sites/default/files/user-uploads/EN626.Cruise.Report.Final.pdf#page=5) and AR040 reports.
- @lemonleks [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) supplied recorder conventions and vessel steering. @eugeneasib [T-3317](https://github.com/DenisSergeevitch/whales2human/pull/3317), T-3420, [T-3423](https://github.com/DenisSergeevitch/whales2human/pull/3423) and T-3427 supplied the frozen reference, search and prior comparison. The T-3423 helper checks the [T-3318](https://github.com/DenisSergeevitch/whales2human/pull/3318) table as well. Its alternative shift was unused.
