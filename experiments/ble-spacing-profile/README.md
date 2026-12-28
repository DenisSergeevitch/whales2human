# Does the short baseline fail even with a free compass direction?

[Plan](plan.md) · [Code](run.py) · [Output](result.txt) · [Interpretation](../../theories/current/ble-spacing-profile.md)

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3296](https://github.com/DenisSergeevitch/whales2human/pull/3296) · #3063, #3158 and #3249

Reuse the T-3063 audit windows and T-2986 recorder coordinates. No new clicks.

Python 3.12 and NumPy 2.3.5. Run from the repository root.

```sh
p=experiments/ble-spacing-profile
set -eu
d=$(mktemp -d)
old=https://raw.githubusercontent.com/eugeneasib/whales2human/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes
curl -fsSL "$old/audit/windows.csv" -o "$d/windows.csv"
w=experiments/whale-minutes
mkdir -p "$d/$w"
curl -fsSL "https://raw.githubusercontent.com/lemonleks/whales2human/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/$w/recorders.csv" -o "$d/$w/recorders.csv"
python3 -I "$p/run.py" "$d" | diff -u "$p/result.txt" -
```

Expect no difference. Verified the free fits with both least squares and normal equations, the input hashes and catalogue distance. Direction is local to B.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020, archive terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [presence and metadata v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. Derived via [@lemonleks T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @alitsvin T-1600 and @abarsegov T-2968, [our T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) and [@GusevV1987's check](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025). Same Blake Escarpment panel throughout, possible repeated animals even across dates. No raw audio or source click lists distributed.
