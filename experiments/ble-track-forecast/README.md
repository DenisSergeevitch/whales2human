# Do two trajectories predict later arrivals better than one and its image?

[Plan](plan.md) · [Code](run.py) · [Output](result.txt) · [Interpretation](../../theories/current/ble-track-forecast.md)

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3305](https://github.com/DenisSergeevitch/whales2human/pull/3305) · #3249, #3297, #3300, #3301, #3303 and #3304

Replayed T-3063 timing, T-3249 membership and paired SADEON waveforms. Comparison uses the other 126 linked minutes as a separate descriptive set.

From the repository root follow the [T-3238 replay at 6cc3a11](https://github.com/eugeneasib/whales2human/blob/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/README.md) in the same shell through the detector step. Keep its directory `$d`, ten pinned T-3063 inputs, original audio and derived caches. Reuse verified caches if available. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, PyArrow 25.0.1, SoundFile 0.14.0. Read pinned code before running. The following downloads pin the grouping helper and the [T-3249](https://github.com/DenisSergeevitch/whales2human/pull/3249) locators. Hashes checked in code.

## How to read the data

[Shortlist](forecasts.csv) · [Other linked minutes](comparison.csv) · [Comparison summary](comparison.txt) · [Independent recount](recount.py). A fast offline check needs only Python 3.12 and the two committed CSVs. Run the two recount commands below with p set to this folder. The waveform analysis uses Linux, calls fork and may use several GB. Reduce the last integer to 1 for limited memory. After the final command compare forecasts.csv in the output directory with the committed version. Small differences from nonlinear fitting across numerical libraries are possible, especially where optimization hits its evaluation cap.

One line per minute and trial spacing L, or a single line with empty scores when either half lacks coverage. The counts early and late are qualifying bins. Image assumes one mirror trajectory. Two allows independent velocities. Constant holds both rays and lag fixed at early estimates. Lower loss is better. A physical flag reports the necessary spatial and speed checks, without changing the fit. Cap means the selected fit exhausted 100 evaluations, caps counts such starts among four. The db fields are absolute errors in the change of the received level difference at 280 m. Missing db means incomplete audio coverage or an untested spacing. No ranking is used to reselect minute IDs.

## Full replay

```sh
p=experiments/ble-track-forecast
u=https://raw.githubusercontent.com/eugeneasib/whales2human
curl -fsSL "$u/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/regroup.py" -o "$d/regroup.py"
v=$u/6bb92777fba8e7a6a6312f189dd4f974dc4624a2/experiments/ble-stable-pairs
curl -fsSL "$v/shortlist.csv" -o "$d/shortlist.csv"
export OPENBLAS_NUM_THREADS=1
out=$(mktemp -d)
python3 -I "$p/recount.py" "$p/forecasts.csv" | diff -u "$p/recount.txt" -
python3 -I "$p/recount.py" "$p/comparison.csv" | diff -u "$p/recount-other.txt" -
python3 -I "$p/run.py" "$d" "$out" comparison 6 | diff -u "$p/comparison.txt" -
diff -u "$p/comparison.csv" "$out/comparison.csv"
python3 -I "$p/run.py" "$d" "$out" shortlist 2 | diff -u "$p/result.txt" -
```

Expect no difference. Replayed the shortlist with two workers after the serial pass with byte-identical outputs. Recounted date-weighted scores, coverage, physical flags and deletion rankings from the CSVs using the Python standard library.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020, archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [presence and metadata v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. Derived via [@lemonleks T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @alitsvin T-1600 and @abarsegov T-2968, [our T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) and [@GusevV1987's check](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025). Same Blake Escarpment panel throughout, possible repeated animals even across dates. No raw audio or source click lists distributed.
