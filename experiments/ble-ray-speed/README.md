# A continuous source can fit each of 51 short Blake sequences

[T-3543](../lag-conflict/README.md) follow-up · [#4355](https://github.com/DenisSergeevitch/whales2human/pull/4355) · 28 December 2026 · @ormeilu
with Codex · exploratory HEAR audit · [first plan](plan.md) ·
[original scores](result.txt) · [later checks](followup.md) ·
[paths and counterexamples](arc.txt)

A different source position for each click might hide jumps that a
swimming whale could never make. We predicted at least one such failure
in each of two recording pairs. **The prediction failed in both.**
At 5 m/s, with ranges from 500 to 4000 m, the same 51 sequences admit
independent positions and continuous paths. We found a stationary
solution for 39 and built short arcs for the remaining 12 after the
first score. Each solution has its own constant clock offset. We do
not join solutions across ten-second intervals or tracks.

There is an important qualification. The sphere model has no seabed.
**15 solutions go below the level of recorder B.** If the source must
stay at or above B, 49 solutions have been demonstrated and two sequences
are impossible even click by click. This test
does not measure bottom relief.

The [first plan](plan.md) was committed locally before scoring. The
first results, [follow-up plans](followup.md) and checks were all
committed locally before opening the draft. There was no public
preregistration. The 5 m/s speed limit, 3° cone, arrival errors and
range limits are scenarios. None was measured for these sources.

## What was measured

We used the five diagnostic minutes of [T-3543](../lag-conflict/README.md),
not its three conflict dates. Both file pairs are from 11 November 2019
at Blake Escarpment. All 141 timed minutes had been analysed already.
We left out 136 under [T-3448](../panel-overlap/README.md)'s date buffer.
12 November supplied none. Of 651 matched clicks, 61 fall outside the
26 ten-second intervals with at least two matches on each track. One
track in one interval contributes only two more clicks. This leaves 588
on 51 track intervals. A click heard twice counts once. No missing
match implies silence. Removing this single date leaves no data.

For each matched click we have B's direction and the A minus B arrival
lag. Neither device carries an animal. Timing helped select the links,
the non-echo filter can miss reflections and the selected tracks use the
full minute. There is no independent bearing at the animal, verified
direct peak, pressure record or clock reference. The data cannot tell
whether a second animal heard anything or was already turning. See
the [listener guide](../../theories/current/listener-summary.md) and
the [alternating-path counterexample](../../theories/failed/intermittent-path.md).

| File starts at A / B (UTC) | Matched track intervals | Independent paths | Stationary | Further arc witnesses | Exclusions at a 1 km floor |
|---|---:|---:|---:|---:|---:|
| 14:46:18 / 14:39:58 | 22 | 22 | 22 | 0 | 0 |
| 15:06:18 / 14:59:56 | 29 | 29 | 17 | 12 | 2 |

Thus neither omission rescues the prediction. All variation in the
stationary count and both longer-range exclusions come from the second
pair. These are deterministic feasibility results with shared errors,
not independent trials. No numerical abstentions.

## Why the speed limit can matter

Use the [T-3612 direction fitted without this date](../ble-baseline-transfer/result.txt)
and its horizontal length 280.387 m. For B range r and angle θ to the
A-to-B vector, the spherical path difference is
√(r² + L² + 2rL cos θ) − r. Its extrema in each observed cone and range
interval give the full possible clock interval for that click. Intersect
these intervals. A common offset exists exactly when the intersection
is nonempty. This leaves each position free.

For motion, the gradient of the difference of two distances is the
difference of unit vectors, with magnitude at most two. A distant
baseline subtends only a small angle α at the source, reducing this
factor to 2 sin(α/2). The [first plan](plan.md) bounds it along the
entire chord, allowing for travel time and position uncertainty.
This can exclude a jump even where twice the available travel distance
covers the observed lag change. Passing this check alone gives no path.

At a **1000 m minimum range**, independent positions still fit all 51.
Only 49 have continuous solutions. In A's minute 1, track link 2,
bin 1 hits 0 and 1 and bin 2 hits 4 and 6 exceed the gradient bound
by 0.075082 and 0.123166 m. Indices start at zero except links (1, 2).
Both pass the factor-two test. Using the measured cones to tighten the
gradient gives 0.089114 and 0.181698 m. The first margins correspond
to only about 13 and 21 microseconds per arrival if split four ways,
less than one 16 kHz sample. The range floor and timing precision are
unverified. We cannot infer that an actual whale jumped.

## Attempts to break the result

- Across 537 adjacent steps, median and 95th percentile changes were
  0.080 and 1.428 ms in lag and 0.806° and 2.406° in direction. These
  include motion. They do not calibrate the chosen 0.5 ms per arrival
  and 3° cone. At 2.5 ms and 5° all 51 admit stationary solutions.
- Lowering the range floor to 1 m, doubling speed or pointing the
  baseline backwards each leaves zero initial exclusions. Even a
  wrong heading can pass. Rotating lags by one click leaves 49 paths
  and excludes two at the **500 m** floor. The two affected units are
  the same as in the real 1 km stress. This screen is weak against
  broken links.
- The [constructive follow-up](followup.md) checks both receiver
  distances and emission times. The 12 primary arcs reach at most
  4.982 m/s and approach both error limits. They allow abrupt turns.
  A fit on each short arc supplies no evidence for constant velocity,
  constant clock across the minute, or the number of sources.
- After observing the negative heights we repeated the construction
  at the horizontal for those 15. Seven stationary and five arc
  solutions worked. Two units had a click more than 3° below horizontal
  (second file, minute 1, link 1, bins 1 and 4). Bin 2 of that link
  remained open in that search. One elevation was exactly −3°. The
  separate [boundary check](followup.md#the-remaining-boundary-case)
  puts that source on the horizon at the same bearing. The other
  angular errors reach 2.943° and timing errors reach 0.42525 ms.
  This resolves the last case at the inclusive boundary only.
  No original vertex exceeded 868 or 900 m above B. The two height
  exclusions are different from the two speed exclusions.

## Replay and cross-check

Python 3.12.13, DuckDB 1.4.3. From the repository root in a POSIX shell,
keep both files outside the checkout. The scripts check the
[hashes](plan.md) before reading the selected tracks. No manual matching.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-ray-speed
for f in BLE2018-384 BLE2019-705
do
  curl -fsSL "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$f.parquet" -o "$d/$f.parquet"
done
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install duckdb==1.4.3
"$d/env/bin/python" -I "$p/check.py" "$d" > "$d/score"
"$d/env/bin/python" -I "$p/arc.py" "$d" > "$d/arc"
diff -u "$p/result.txt" "$d/score"
diff -u "$p/arc.txt" "$d/arc"
```

[check.py](check.py) also runs without inputs for synthetic stationary,
moving, impossible-jump and clock controls. [arc.py](arc.py) reuses the
matcher and tests arc witnesses by Cartesian substitution.

Codex wrote and ran both scripts. A separate local recount enumerated all
admissible pairs and used the algebraic inverse
r = (L² − F²) / (2(F − L cos θ)) when the floor did not already work.
It recovered the same 588 matches, exclusion margins and stationary
counts, then checked the generated vertices by reconstructing emission
times from both ends and measuring successive arcs by dot products.
The initial SQL recount multiplied single precision seconds by a million
before conversion, changing individual marks. Cast to double **before**
multiplying to match the parent method. In single precision the same two
long-range cases fail by 0.046549 and 0.127672 m. This checks arithmetic
on reused clicks, with the same agent and data.

[The calibration correction in #4314](https://github.com/DenisSergeevitch/whales2human/pull/4314)
concerns rebuilding older depth and course tables from audio. Here the
input is the pinned T-2986 direction per click. We never load the
older array fit or independently verify T-2986’s vertical.

## Sources

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
· University of New Hampshire and JASCO Applied Sciences (2020),
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
ADEON team and NOAA NCEI, accessed via derived tables on 28 December
2026, archive terms. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)
· Bruce Martin and Jennifer Miksis-Olds, [v2](https://doi.org/10.6084/m9.figshare.16595684.v2),
CC BY 4.0, day selection inherited from T-3063.
[@lemonleks's release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
supplied click marks and orientations, with @alitsvin and @abarsegov's
alignment and calibration work. @eugeneasib supplied the
[panel](../two-track-minutes/audit/README.md), [matching rules](../ble-bin-geometry/plan.md)
and [curvature bound](../curvature-bound/README.md). No source rows,
coordinates or audio redistributed. Separate release terms unclear.
