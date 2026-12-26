# Intersecting three-dimensional bearing lines from the deployment vessel

[T-3433](https://github.com/DenisSergeevitch/whales2human/pull/3433) · 26 December 2026 · @eugeneasib with OpenAI Codex

[Original plan](https://github.com/eugeneasib/whales2human/blob/019b4775153c13764534d2eba32ea785b8aef40b/experiments/ble-bearing-fix/plan.md) · [Code](check.py) · [Full output](result.txt) · [Interpretation and limits](../../theories/current/ble-bearing-fix.md)

## Reproduce

From the repository root with Python 3.12 and a POSIX shell, keep these four recordings, the reviewed T-3420 module and navigation archive in a separate temporary directory. The script checks SHA-256 on the original FLAC and module bytes and the GNSS member. Inspect the [module](https://github.com/eugeneasib/whales2human/blob/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py) before use. No positions are printed.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-bearing-fix
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py -o "$d/engine.py"
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/611086 -o "$d/AR40_nav.tar.gz"
base=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
for item in 384.20191028T152618Z 384.20191028T154618Z 705.20191028T151956Z 705.20191028T153956Z
do
    f=AMAR$item.flac
    curl -fsSL "$base/adeon_ble_amar${item%%.*}.1-2-3-4.16/audio/$f" -o "$d/$f"
done
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 soundfile==0.13.1 pypdf==6.21.4
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$d/env/bin/python" -I "$p/check.py" "$d" "$d" "$d/engine.py" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

The arguments are the audio directory, navigation directory and Python file. pypdf is imported by the engine. No deployment report coordinates or depth data enter the fit. The only assumed positions are those of a moving source in one horizontal plane. Effective time is filename plus block centre minus 51 s on A and minus 7 s on B. The ship clock terms are proxies. They combine several possible timing effects.

## Geometry and arithmetic checks

For a unit direction u from receiver to ship, Q = I − uuᵀ projects onto the plane perpendicular to the line. The least-squares equation for a receiver X is (ΣwQ)X = ΣwQP, where P is the corresponding navigation point. The program checks each solution against the stacked system with rows √w Q and right side √w QP. Each file contributes total weight one in the main fit. There is no line-length constraint. A negative projection (P−X)·u means the source is behind the fitted ray, which can happen for an unrelated peak. Those blocks stay in the main calculation. A synthetic case recovers a planted displacement and a parallel set is rejected.

A separate local implementation remeasured sound directions, reconstructed the navigation samples and used skew-symmetric matrices for the cross products. It recovered 278.0206 m, distance 73.5123 m to D and 203.7703 m to C. It also reproduced the two half-fit shifts and eight held angular medians. These checks concern the same recordings.

## How to read the output

- Counts always follow the file order A 15:26:18, A 15:46:18, B 15:19:56, B 15:39:56 UTC. The first four lines show the range of usable data. Only missing navigation or weak agreement removes observations in the primary calculation.
- The file lines give the median angle and perpendicular distance in metres. The instrument lines give effective height in metres, normal-matrix condition number and positive-ray count. Heights are relative to the assumed source plane. A wrong direction, nonzero source depth, a bent sound path, skew in the clocks or a displaced acoustic source can change these estimates.
- EN is the B minus A displacement in metres. Bearing is clockwise from north. D and C are horizontal vectors from [T-3317](https://github.com/eugeneasib/whales2human/blob/4ee35b63082f15632a7a04728a509f539e4b7c41/experiments/ble-vector-bounds/result.txt), respectively excluding this date and using the catalogue. The final change is Euclidean displacement from the full fit. A training-half joint verdict is separate from the prespecified stability test based on held directions and changes from the full vector.
- The control removes the association between target and sound by reversing positions within each file. The one-step trimming diagnostic drops the largest tenth of the original perpendicular errors per file, rounded down. It is a sensitivity check on residuals already seen.

## Credit

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences and the ADEON team, [NOAA NCEI, 2020](https://doi.org/10.25921/0ysj-0c90), archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, via [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) and T-3317.

[S3417N](https://github.com/eugeneasib/whales2human/blob/5a02bd88c47b101fc35260241f303e02adaf531e/SOURCES.md#s3417n-ar40-navigation-and-soundings) · Rolling Deck to Repository, Woods Hole Oceanographic Institution, [R/V Neil Armstrong AR40](https://doi.org/10.7284/908555), 2019, Jennifer Miksis-Olds, Joseph Warren and the ADEON team. Chris Olson processed [C-Nav 3050](https://doi.org/10.7284/136175) navigation in 2020. Public Domain Mark 1.0, evaluation only. [S3158N](https://github.com/lemonleks/whales2human/blob/165c04869b419bb9090265b91d7f5f25b279bf8a/SOURCES.md#s3158n-ships-near-the-recorders) · NOAA Office for Coastal Management and BOEM, USCG Nationwide AIS via Marine Cadastre (2018–2023), CC0 1.0, via @lemonleks [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158). Credit @abarsegov for [array tilt](https://github.com/DenisSergeevitch/whales2human/pull/2968), @alitsvin for T-1600, @lemonleks for T-2986 and @eugeneasib for the earlier [direction estimates](https://github.com/DenisSergeevitch/whales2human/pull/3420) and departure tests. No original audio or coordinate list is included.
