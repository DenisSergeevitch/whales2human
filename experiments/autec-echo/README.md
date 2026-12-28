# Previous delay wins on one date and shifted predictions beat both fits

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory HEAR test

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/5addb2f3368d0a0d168d8ebdead3d978b83a188c/experiments/autec-echo/plan.md) · [Code](check.py) · [All scores](result.txt) · [Listener evidence guide](../../theories/current/listener-summary.md)

**Neither set passed.** In the Bahamas recording described as multiple vocalizers, carrying forward a recurrent interval at the hidden receiver did better by 83.891 ms. In the one-vocalizer recording, the fitted path did better by 96.530 ms. On both dates at least one circular shift of the predictions improved their score.

## What the third receiver can check

[Nosal and Frazer (2006)](https://doi.org/10.1016/j.apacoust.2006.05.005) use direct and surface-reflected timing to constrain a source. [T-3251](https://github.com/DenisSergeevitch/whales2human/pull/3251) compared range estimates with tracks. [T-3313](https://github.com/DenisSergeevitch/whales2human/pull/3313) calibrated three channels early, then checked late absolute arrivals. Only the one-vocalizer example beat all its shifts, depending on one block. Here the third waveform stays out of the entire path fit. We predict the lag of a repeated peak in its interval histogram.

The [plan](plan.md) fits a single path using two within-channel histograms and one cross-channel histogram on the first two receivers. These are the three input windows in the output. Each permits ±15 ms of timing spread. The strongest peaks need not originate from the same emissions. The fitted path can move between adjacent minutes. We carry both equally plausible reflections of its horizontal position across the line between the inputs. Their predicted delay distribution is scored by continuous ranked probability score in ms, lower is better. For one fixed prediction the score equals absolute error.

Each held minute needs a clear recurring interval in that minute and the immediately preceding one. The path gets contemporary sound at two sensors. Persistence gets only the earlier interval at the third. This compares methods of estimating a missing measurement offline. A repeated delay may instead come from regular clicks, a competing voice or another path. A strong score alone could never label the target as the same click arriving by the surface route.

| Set in March 2002 | Eligible markers / minutes | Consecutive scores | Model | Persistence | Best wrong shift | Shifts beaten |
|---|---:|---:|---:|---:|---:|---:|
| 25th, B C → E | 14/20 | 10 | 204.091 | 120.200 | 166.508 | 7/19 |
| 30th, G H → I | 22/25 | 19 | 205.418 | 301.947 | 189.394 | 21/24 |

- Five-minute blocks contributed 3, 1, 5 and 1 scores on the 25th. Dropping any block gave a mean gain against persistence between −88.929 and −73.157 ms. On the 30th the counts were 3, 5, 5, 4 and 2 and the gain ranged from +77.581 to +133.759 ms. The second row met the 15 ms margin against persistence. It missed the requirement to beat **every** whole-minute rotation. Rotations share data and carry no independent sample count.
- The first two sensors supplied six or more pairs in each of the three winning windows in just 10/20 and 4/25 minutes. All predictions stayed in the comparison whenever the held markers qualified. With only nonempty held peaks required, 19 and 24 minutes qualified and the gains were −74.426 and +78.426 ms. Again both sets missed the shift criterion.
- When given ideal direct and reflected arrival times for 12 emissions at the horizontal midpoint, the estimator recovered a recurring target with scores 0.306 and 0.180 ms respectively. This checks the timing algebra on an easy path. It bypasses detection and overlapping rhythms, and the mirror alternatives coincide there.

Unknown travel paths, tilt of the reflecting surface, clock drift, clipping and differing detectability all remain possible. These are two already studied encounters, one per recording condition. The day contrast cannot isolate vocalizer count. No listener behaviour, identities or new validation of a Blake Escarpment echo follow. A stronger test would have independent direct and reflected labels from additional synchronized receivers and compare those labels with the recurring-interval proxy first.

## Reproduce

Run at the project root with Python 3.12, curl, a POSIX shell and about 0.8 GB for the recordings outside the checkout. The program checks the LF manifest, every WAV and the workbook by SHA-256. It outputs no locations or waveforms.

```sh
set -eu
p=experiments/autec-echo
d=$(mktemp -d)
u=https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2005/dclde_2005
r=https://raw.githubusercontent.com/eugeneasib/whales2human/f4146a78d77327aed555d00938905c99213a9655
curl -fsSL "$r/experiments/third-hydrophone-check/recordings.csv" -o "$d/recordings.csv"
curl -fsSL "$u/biological/Monaco2005_hyd_XYZ.xls" -o "$d/geometry.xls"
tail -n +2 "$d/recordings.csv" | cut -d, -f3 | while read -r f
do
    curl -fsSL --retry 3 "$u/data/$f" -o "$d/$f"
done
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 scipy==1.16.3 xlrd==2.0.2
"$d/env/bin/python" -I "$p/check.py" "$d" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

Codex implemented the comparison. The script checks smoothed lag counts by direct enumeration on synthetic arrivals and recomputes each empirical score using ordered interval endpoints. A separate local calculation reused the peak detector, obtained histogram supports by binary search, computed the reflected difference through the difference of squared ranges, extended paths by three one-dimensional maxima and reconstructed the rotation comparison. It reproduced both primary rows.

## Credit

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings) · NAVSEA Newport and AUTEC, March 2002, 2nd International Workshop on Detection and Localization of Marine Mammals using Passive Acoustics, Monaco 2005. [NOAA DCLDE archive](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2005/dclde_2005/docs/Readme.txt), accessed 26 December 2026. [Adam, Motsch, Desharnais, DiMarzio, Gillespie and Gisiner (2006)](https://doi.org/10.1016/j.apacoust.2006.05.013), WHOI observers and Eva-Marie Nosal for clock guidance. [T-3313 manifest and method](https://github.com/eugeneasib/whales2human/tree/f4146a78d77327aed555d00938905c99213a9655/experiments/third-hydrophone-check) by @eugeneasib. Set 1 overlaps the recordings used by @abarsegov in [T-1254](https://github.com/DenisSergeevitch/whales2human/pull/1254). Both settings were previously examined by @Tenischev and T-3313. The two-channel estimator here is our own. Credit Eva-Marie Nosal and L. Neil Frazer for the earlier reflected-path approach, Applied Acoustics 67 (2006), 1187–1201, and [the subsequent study](https://doi.org/10.1121/1.2775423). Archive licence unspecified. Publisher terms apply. No original data or paper content redistributed.
