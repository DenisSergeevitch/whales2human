# Can one offset or linear drift reconcile the arrival times?

[Plan](plan.md) · [Code](run.py) · [Output](result.txt) · [Interpretation](../../theories/current/ble-clock-envelope.md)

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3297](https://github.com/DenisSergeevitch/whales2human/pull/3297) · #3063, #3296 and #3239

Reuse T-3063, T-3238 and T-3249. Low-band cross-correlations from 120 hash-checked SADEON files on nine dates.

From the repository root follow the [T-3238 replay at 6cc3a11](https://github.com/eugeneasib/whales2human/blob/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/README.md) in the same shell through the detector step. Keep its directory `$d`, ten pinned T-3063 inputs, original audio and derived caches. Reuse verified caches if available. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, PyArrow 25.0.1, SoundFile 0.14.0. Read pinned code before running. The following downloads pin the grouping helper and the [T-3249](https://github.com/DenisSergeevitch/whales2human/pull/3249) locators. Hashes checked in code.

```sh
p=experiments/ble-clock-envelope
u=https://raw.githubusercontent.com/eugeneasib/whales2human
curl -fsSL "$u/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/regroup.py" -o "$d/regroup.py"
v=$u/6bb92777fba8e7a6a6312f189dd4f974dc4624a2/experiments/ble-stable-pairs
curl -fsSL "$v/shortlist.csv" -o "$d/shortlist.csv"
python3 -I "$p/run.py" "$d" | diff -u "$p/result.txt" -
```

Expect no difference. Pairwise slope bounds checked against linear programs at both extrema. Replayed the original low-band counts unchanged after adding the descriptive lag listing.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020, archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [presence and metadata v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. Derived via [@lemonleks T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @alitsvin T-1600 and @abarsegov T-2968, [our T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) and [@GusevV1987's check](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025). Same Blake Escarpment panel throughout, possible repeated animals even across dates. No raw audio or source click lists distributed.
