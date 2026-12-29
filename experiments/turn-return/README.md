# A temporary turn toward the caller can register as drift away

[T-3626](../../theories/current/steering-onset.md) · [#4272](https://github.com/DenisSergeevitch/whales2human/pull/4272) · @ivan-magda with OpenAI Codex · 28 December 2026

Imagine a hunting whale moving half a degree toward a slow caller's
bearing over one minute, then returning to its original path over the
next minute. Its displacement is always toward the caller or zero.
Yet on **145 of 195** recorded sampling schedules, adding that movement
**decreases** the fitted drift toward the caller. Keep the same first
minute and leave the whale half a degree off its old path, and **none**
decrease. These are imposed movements. We do not know which whales turned.

## Why the sign flips

On 11 June 2024 (17:01 UTC file, local track 0, onset 181.30 s),
the first later bearing centre is 28.70 s after onset. The next is
near maximum displacement. Six of the ten later centres are already
back on the original path. A line through these offsets slopes down
(−0.084°/min). Keeping the offset gives +0.029°/min. A straight line
through the later bearings measures recovery as well as approach.

The opposite happens on 15 August 2024 (23:41 UTC, track 0, onset
109.91 s). Four centres from 10.09 to 100.09 s give **+0.065°/min**.
The other positive cases are on 19 September 2022 at 21:01 and
20 September at 21:41 and 22:01 UTC. On 12 June 2024 at 09:01,
track 0 starts more than two minutes after the click. Neither imposed
movement changes its slope.

## Same earlier path, different recovery

[Plan frozen before scoring](https://github.com/ivan-magda/whales2human/blob/b67f1916200a5e32e9d08572375d9187fea21d98/experiments/turn-return/plan.md).
The [slow-click guide](../../theories/current/slow-click-summary.md) and
[T-2038](../../discoveries/slow-click-listeners.md) ask whether whales
swim toward a caller. [#2570](https://github.com/DenisSergeevitch/whales2human/pull/2570)
compares earlier and later motion. T-3626 fitted later bearings and
tested imposed changes of rate. Here the new feature is a reversal of
the added rate that brings the track back to the **same line**.

For each pair, hold the measured path and caller side fixed. Add the
planned offsets at the actual observation times. Subtracting the old
least-squares slope from the new one gives exactly the slope of the
offsets alone, because both fits use the same times and an intercept.
Thus a negative entry below means a negative **change** in drift.
The final drift could still be positive. The retained offset is
nondecreasing so every pairwise slope must be nonnegative.

| Fit and imposed path | Negative | Zero | Positive | Mean change (°/min) |
| --- | ---: | ---: | ---: | ---: |
| Later centres, return | 145 | 46 | 4 | −0.0695 |
| Later centres, retain offset | 0 | 71 | 124 | +0.0650 |
| Return, AMAR511 | 78 | 21 | 3 | −0.0747 |
| Return, AMAR370 | 67 | 25 | 1 | −0.0639 |
| Return, earliest qualifying bout per track | 125 | 45 | 3 | −0.0660 |
| Return, average over each minute window | 156 | 35 | 4 | −0.0646 |
| Return, two earlier or simultaneous centres and full recovery coverage by centre time | 45 | 0 | 0 | −0.0920 |
| Return, whole track on same pairs | 102 | 46 | 47 | −0.0330 |

The predicted majority held in each deployment and after dropping
each week (73.5–75.3% negative). Whole tracks bring the share down to
52.3%. These are exact counts for fixed schedules. Week deletions
measure influence, not population uncertainty. Pairs share tracks,
dates and potentially animals.

## Scope and replay

Use the same spent Northeast Channel files as T-3626. Of 737 bouts,
414 lack a listed drift in the file. The rest give 453 combinations,
97 outside the angle range, then 161 of 356 with fewer than four later
centres. Left are 150 bouts on 173 local tracks in 133 files, 79 dates
and 40 weeks. [Output by date](results.txt) includes zeros and misses.

From the repository root with Python 3.12 (standard library only):

```sh
python3 -I experiments/turn-return/audit.py | diff -u experiments/turn-return/results.txt -
```

Expect no differences. Codex wrote the plan and analysis and checked
all 195 recovery slopes independently via squared-time-weighted pairwise
slopes using a triangular height function. The join is shared. Input
hashes are checked before scoring. No manual choices or new recordings.
University of New Hampshire and JASCO Applied Sciences (2025),
[AEON](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI, archive work by
@yesetsissenov, [eight derived tables](../steering-onset/inputs.sha256)
by @abarsegov, [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)
and [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). Licence unclear.
No audio or source tables republished.

This audit conditions on detected tracks, treats each pairing separately
and uses bearings estimated with future clicks. It does not refit the
standardized score or simulate detection, missing clicks, window medians
or reassignment. A different bearing cannot establish identity or hearing.
To test a real response, follow independently located animals through
silence, estimate arrival at the listener and compare displacement from
its earlier course at one and two minutes against matched times without
a bout under similar conditions. Recovery predicts an early displacement
that fades, retained offset predicts persistence.
