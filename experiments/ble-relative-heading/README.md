# Checking relative bearings across the BLE tilt change

[T-3431](https://github.com/DenisSergeevitch/whales2human/pull/3431) · 26 December 2026 · @eugeneasib with OpenAI Codex

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/24755450ce2e2819704759a5d9c3d40589c82ac8/experiments/ble-relative-heading/plan.md) · [Program](check.py) · [Expected output](result.txt) · [Result and limits](../../theories/current/ble-relative-heading.md)

## Repeat from the repository root

Python 3.12.14, NumPy 2.3.5, PyArrow 25.0.1 and a POSIX shell. Allow about 123 MB of input tables outside the checkout. No raw audio is needed.

```sh
set -eu
p=experiments/ble-relative-heading
d=$(mktemp -d)
mkdir -p "$d/whales" "$d/minutes"
u=https://raw.githubusercontent.com/lemonleks/whales2human/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/experiments/whale-minutes
release=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for id in BLE2018-384 BLE2019-705
do
    curl -fsSL "$release/$id.parquet" -o "$d/$id.parquet"
    curl -fsSL "$u/whales/$id.csv.gz" -o "$d/whales/$id.csv.gz"
done
curl -fsSL "$u/minutes/BLE2018-384.csv.gz" -o "$d/minutes/BLE2018-384.csv.gz"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 pyarrow==25.0.1
"$d/env/bin/python" -I "$p/check.py" "$d" "$d" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

The first argument holds the two click files. The second contains the whales and minutes folders. The program verifies SHA-256 on these five inputs and [windows.csv](../two-track-minutes/audit/windows.csv), also accepted in the first directory. The window list fixes dates, paired filenames and minute starts. We read the published group IDs for one sensitivity only.

## How to read the output

A link means one pair of local track IDs connected by click times within one minute. A single track can supply links in several minutes. Only 370 of 570 windows have tracks with enough marks on both devices. The two shifts rotate B times within the minute. A zero under either shift means no surviving links for that control. It gives no error rate for wrong assignments at the actual timing.

- The first table counts combinations, passing time matches, mutually unique matches, then exclusions for diffuse or steep directions. `missing` counts links without A range among those retained before range screening.
- Angles are in degrees. `loss` is mean absolute wrapped error with equal weight per link within file pair, pair within date, date within period. `bias` is the argument of the corresponding mean residual phasor. `raw_hits15` counts links within 15°, while `within15` is the weighted fraction. After the initial run we added the input dates and unweighted hit counts for transparency. Repeating the analysis reproduced every original output value.
- `constant` and `mirror` train on the other dates in the same period. `rotate90` adds 90° to the fixed prediction. The last interval gives the range of mean errors after deleting one date at a time. The transition row has no trained alternatives.
- The variants use every range including missing, below 2 km, above 4 km, IDs in the T-3063 two-link groups, 5 November with the late dates, the 28 October ship calibration or the 28 October tilt throughout. The last variant preserves the original eligibility and range estimates.

Synthetic tests check the heading sign, a known rotation, local axes, clock match and duplicate partners. Rebuilding A directions from rounded arm components with the dated tilts gave a median absolute difference of 0.0253° from the stored bearings across 19,013 clicks and a maximum of 0.0906°. In a separate local calculation Codex used matrices of all pairwise time differences, Boolean row and column counts for uniqueness and complex ratios for angles. It reproduced the daily primary link counts, signed biases and losses and the period errors of both trained alternatives to the displayed precision.

## Credit

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. Archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [presence tables v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, through the original panel screen. Credit @lemonleks for the [T-2986 click and range tables](https://github.com/DenisSergeevitch/whales2human/pull/2986) and [T-3158 ship headings](https://github.com/DenisSergeevitch/whales2human/pull/3158), @abarsegov for tracking and [T-2968 tilt analysis](https://github.com/DenisSergeevitch/whales2human/pull/2968), @alitsvin for [T-1600 clock alignment](https://github.com/DenisSergeevitch/whales2human/pull/1600) and @eugeneasib for [T-3063 windows and timing rules](https://github.com/DenisSergeevitch/whales2human/pull/3063) and [T-3422 departure heading](https://github.com/DenisSergeevitch/whales2human/pull/3422). Published here only as aggregate checks.
