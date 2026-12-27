# Can a third hydrophone check a predicted sequence of arrivals?

[Plan](plan.md) · [Code](run.py) · [Output](result.txt) · [Interpretation](../../theories/current/third-hydrophone-check.md)

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3313](https://github.com/DenisSergeevitch/whales2human/pull/3313) · #3063, #3251, #3311

Retrospective BLE coverage audit plus a planned prediction of later arrivals on a third receiver in two other encounters. Reuse the T-3249 minute list and compare T-3308, T-3310 and T-3311 only for a post hoc review list.

Use Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and curl at the repository root. Allow 0.8 GB of disk for 27 original 48 kHz mono files. SHA-256 pins in [recordings.csv](recordings.csv). The [inventory](inventory.py) reads the T-3249 minute list, live BLE catalogue, metadata and first 42 bytes of the preceding 512 kHz FLACs. It fails on a changed listing. It assumes consecutive files within a stream do not overlap. No waveform downloads for BLE. Archive and signal checks can be run separately. After the last command also run `diff -u "$p/windows.csv" "$d/windows.csv"`. In that CSV, early counts precede the two extra post hoc columns. Delays are in 1/240000 s ticks, received time minus first hydrophone time. A blank score means no usable early model. Shift zero uses the original late third stream. The remaining columns shift that stream by 1 to 26 s.

```sh
p=experiments/third-hydrophone-check
set -eu
d=$(mktemp -d)
u=https://raw.githubusercontent.com/eugeneasib/whales2human
v=$u/6bb92777fba8e7a6a6312f189dd4f974dc4624a2/experiments/ble-stable-pairs
for f in shortlist.csv decisions.csv
do
    curl -fsSL "$v/$f" -o "$d/$f"
done
python3 -I "$p/inventory.py" "$d/ble" "$d" > "$d/inventory.txt"
diff -u "$p/inventory.txt" "$d/inventory.txt"
python3 -I "$p/run.py" "$d/monaco" "$d" | diff -u "$p/result.txt" -
```

Expect no difference. Replayed the archive inventory from an empty cache and offline. Checked triangle distances against the workshop sheet, boundary cases and a simulated train. Independently recounted all 45 rows and block controls. The post hoc replay preserves all planned fields.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020, archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [presence and metadata v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. Derived via [@lemonleks T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @alitsvin T-1600 and @abarsegov T-2968, [our T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) and [@GusevV1987's check](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025). Same Blake Escarpment panel throughout, possible repeated animals even across dates. No raw audio or source click lists distributed.

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings) · NAVSEA Newport, AUTEC, WHOI observers, Eva-Marie Nosal's timing note, [Adam et al. (2006), §3 and Table 1](https://doi.org/10.1016/j.apacoust.2006.05.013). [NOAA DCLDE 2005 data](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2005/dclde_2005/docs/Readme.txt), checked 26 December 2026. Used original WAVs from both sets, the workshop SoundCuts and TapeData mappings, and 3D distances rounded to 0.001 m from [hyd_XYZ](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2005/dclde_2005/biological/Monaco2005_hyd_XYZ.xls) (SHA-256 369ba6f6dcaed05d2f0ab60990815867ab186cd15ab5c9e4910bc699f2f2694e). Terms unspecified. Only derived scores, file names, checksums, offsets and distances here. Same encounters as [T-3251](https://github.com/DenisSergeevitch/whales2human/pull/3251). The absolute start times for set 2 differ between the paper and the tape sheet. Relative time only.

**Optional BLE follow-up list** (post hoc, not an input to the Bahamas experiment). Reproduce [targets.csv](targets.csv) in the same shell. Empty reciprocal scores mean insufficient clicks. Use the alternative-choice and 89 m columns when judging how fragile a row is.

```sh
curl -fsSL "$u/9ed5e2e861eda22eb2b2ee4fb509e6860f91d397/experiments/ble-pulse-transfer/pulse.csv" -o "$d/pulse.csv"
curl -fsSL "$u/25a177c980a87094f8e2dc3576849d16bcc7cbd1/experiments/ble-copy-test/echo.csv" -o "$d/echo.csv"
curl -fsSL "$u/61df8efab4260f0688c9d391aad510fb7a9df672/experiments/ble-joint-assignment/assignments.csv" -o "$d/assignments.csv"
python3 -I "$p/targets.py" "$d/shortlist.csv" "$d/pulse.csv" "$d/echo.csv" "$d/assignments.csv" | diff -u "$p/targets.csv" -
```

