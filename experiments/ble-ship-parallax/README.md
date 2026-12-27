# Subtract two surface-source rays at Blake Escarpment

[T-3426](https://github.com/DenisSergeevitch/whales2human/pull/3426) · @eugeneasib with OpenAI Codex · 26 December 2026

[Plan before the calculation](https://github.com/eugeneasib/whales2human/blob/d750e9c8716a5033b724cc492c342dd8c4eb68cd/experiments/ble-ship-parallax/plan.md) · [Program](check.py) · [Output](result.txt) · [Interpretation](../../theories/current/ble-ship-parallax.md)

## Replay

From the repository root use Python 3.12, curl and a POSIX shell. Keep the files outside the repository. The script checks the two audio hashes and the reviewed [T-3420 direction module](https://github.com/eugeneasib/whales2human/blob/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py) against the [frozen digests](plan.md#fixed-inputs). Use the original LF bytes.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-ship-parallax
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py -o "$d/engine.py"
base=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
for item in 384.20191028T154618Z 705.20191028T153956Z
do
    f=AMAR$item.flac
    curl -fsSL "$base/adeon_ble_amar${item%%.*}.1-2-3-4.16/audio/$f" -o "$d/$f"
done
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 soundfile==0.13.1 pypdf==6.21.4
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$d/env/bin/python" -I "$p/check.py" "$d" "$d/engine.py" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

No PDF, depth trace, ship positions or event delay table are read. The engine imports pypdf. North, tilt, nominal height and comparison vectors are fixed constants in the [plan](plan.md). The quoted hundredths describe the calculation. Grid choice and numerical ties can affect final digits.

## What is measured

Both recordings yield 107 full five-second blocks. Their file names differ by 382 s. With A shifted by −51 s, the first A centre is 331 s later than the first B centre. Nearest centres differ by one second. The first 41 A blocks have a partner under the 2.5 s rule. None failed either the agreement or elevation screen. The two local arrays estimate direction independently of each other.

For a source at P, the horizontal legs of the rays are P − A and P − B. Their difference gives B − A only for a common point and appropriate propagation model. The vertical distance divided by the tangent of elevation sets each horizontal length. A small change in elevation near the horizon can move the endpoint substantially. The horizontal distances are projected east and north, then subtracted for each matched pair. We compare these vectors to D, the projection fitted excluding 28 October, and C, the catalogue difference, with no rotation fitted here.

Each scenario prints losses for pairing, score and elevation, the component medians, their norm and azimuth, then the quartiles of individual lengths. Errors are median Euclidean distances to each candidate. Half scores are listed in D,C order twice. The rightward unit normal to D is (north, −east) divided by its length. Reversing B is a time-order comparison on exactly the same retained blocks. Clock changes use all matches available under each adjustment.

## Checks and credit

The checker reconstructs a synthetic separation, tests an exact tie, checks the engine and independently projects Cartesian rays to the surface. A separate local implementation formed physical hydrophone baselines, reconstructed spectra and multiplied complex horizontal directions by a phase for north. It recovered 41 matches, 278.365 m at 79.080° and the same D and C errors, including all three clock alternatives to the reported precision. These calculations check arithmetic on one departure.

- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences and the ADEON team, [NOAA NCEI, 2020](https://doi.org/10.25921/0ysj-0c90), archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, via [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) and the [T-3317 vectors](https://github.com/eugeneasib/whales2human/blob/4ee35b63082f15632a7a04728a509f539e4b7c41/experiments/ble-vector-bounds/result.txt).
- [S3158N](https://github.com/lemonleks/whales2human/blob/165c04869b419bb9090265b91d7f5f25b279bf8a/SOURCES.md#s3158n-ships-near-the-recorders) · NOAA Office for Coastal Management and BOEM, Marine Cadastre AIS broadcast points (2018–2023), USCG Nationwide AIS, CC0 1.0, via @lemonleks [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158). Credit @abarsegov for [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968), @alitsvin for T-1600, @lemonleks for T-2986 and @eugeneasib for the earlier [A](https://github.com/DenisSergeevitch/whales2human/pull/3422) and [B](https://github.com/DenisSergeevitch/whales2human/pull/3423) comparisons. No tracks, raw audio or absolute positions are supplied.
