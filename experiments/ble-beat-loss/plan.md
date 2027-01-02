# Which recorder will lose the next beat?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory measurement audit

On the same Blake panel as [T-3725](../../theories/current/ble-angle-loss.md)
and the same October 31 file pair as [#3763](https://github.com/DenisSergeevitch/whales2human/pull/3763),
a falling level that predicts **which** recorder misses the next beat better
than the latest level alone, with a weaker pulse there at the time projected
from the other recorder, would support selective fading over a shared pause.

I know the 17/18 recoveries selected on later counts, the [510 s label
ceiling](../../theories/current/ble-label-coverage.md), the [case 7
reversal](../ble-pause-clock/README.md), [#3354's](https://github.com/DenisSergeevitch/whales2human/pull/3354)
five collision warnings and [T-1877's](../../theories/failed/bearing-loss.md)
failed angle forecast. [T-3377](../../theories/current/fade-warning.md)
found no consistent fade warning in Canada. Here two stations observe
the same beat. No final track, label or future count enters beat selection.
An apparent pause after a companion clicks could be B disappearing from
one view. Test that measurement prerequisite of the [listener question](../../theories/current/listener-summary.md).
No verified A, B, movements, receipt or direct paths. Even an exact
recovery could be an echo. No claim about a response, species, true beam
angle, or a progress check.

## Fixed sample

University of New Hampshire and JASCO Applied Sciences (2020),
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
Use first zero-shift row per date in @wargoblin's [T-3326 cases](../ble-missing-middle/cases.csv),
just the two file stamps. All six dates spent. Earlier work used later sound
to choose these files. Dates include all views, overlapping minutes,
annotations and earlier analyses. No midnight crossings, holdout or fit.
Prior labels uncertain for 384 on Nov 11. Show deletion of each date.

| 2019 UTC day | AMAR384 start stamp | AMAR705 start stamp |
|---|---|---|
| Oct 30 | 100618 | 095956 |
| Oct 31 | 094618 | 093958 |
| Nov 1 | 210618 | 205956 |
| Nov 2 | 074618 | 073958 |
| Nov 5 | 194618 | 193956 |
| Nov 11 | 150618 | 145956 |

Read four channels, 16 kHz, [0,180) s on 384 and [325,516) s on 705
from file start, verified [headers](../ble-label-coverage/headers.sha256)
and decoded hashes before scoring. Use nominal start of 384 minus 51 s
([T-1600](../id-twoarrays.md)), so subtract 331 s from 705 times for
:56 files and 329 s for :58. Match locally, allowing ±2 s as in
[T-3326](../ble-missing-middle/plan.md). Never use absolute bearings,
compass, range, depth, speed or tilt. Local delay differences need no
vertical correction. These recordings cannot resolve absolute clock drift.

## Freeze independent histories

Integer samples, inclusive bounds unless specified, earliest maximum on
ties. Convert signed little endian int32 to float64 full scale by dividing
by 2^31. Use first differences (initial zero at slice start). At t sum
squared differences over all channels and [t−4,t+4). Background for
each whole slice second after the first is the median of this energy
every eighth sample starting eight samples into the previous second,
ending eight before its end. Drop nonpositive background. Take the first
maximum within ±64 samples if ≥10 dB above background (10 log10 ratio),
at least 128 samples from either slice edge. Drop if any raw channel
reaches absolute 0.999 in [t−32,t+32).

For each of channels 1,2,4, maximize signed normalized dot product of
its differences at shifts −7…7 against channel 3 in [t−16,t+16).
Zero norm fails. Require each maximum ≥0.45. Compare the three integer
shifts directly. A local match has Euclidean distance ≤2 samples from
the anchor's triple. Strong means ≥18 dB, a deliberately higher gate
than [the 15 dB picker](../adeon/lander.py) to leave room for recovery.
These are different energy measures. No clustering from later clicks.

At each strong anchor, take its three immediately preceding strong local
matches (all compared to anchor). Require all three gaps 0.3–1.2 s,
each within 12% of their median P. Pair every qualifying 384 anchor in
[10,175) s with each qualifying 705 anchor within ±2 nominal seconds
whose three earlier times relative to anchor each agree within 8 ms.
No future veto or tie pruning. Report repeated anchors. Issue after reading
through t+128 samples on each local clock (8 ms, including picker delay).
Verify by physically cutting both inputs there and rerunning histories
for the first decision of each date. Paired prefixes assume corresponding
anchors. No online exchange between recorders or proof of simultaneous
emission. Local clock mismatch could link two cycles of a steady train.

## Forecast and try to break it

For each side forecast the next received level by L4 + (L4−L1)/3
using the four strong levels in time order. Predict a miss on the side
with lower forecast. Baseline uses L4 alone. Same rhythm, same beat
and concurrent surroundings. A reversed trend subtracts the increment.
Ties choose 384. A side continues if it has a strong local match in
[0.85P,1.15P] after its anchor. Choose nearest to P, earlier tie.
Report both, neither and each side alone. Primary score +1 for picking
the sole miss, −1 for picking its opposite and 0 for both or neither,
averaged within date then equally across dates. Show all decisions.
Also count wins on disagreements and report outcomes by device.

After a one-sided miss project the witness's actual interval onto
the missing side. Seek a 10 to <18 dB local match within ±6 ms
(96 samples), versus shifting that projection ±120 ms separately,
nearest then earliest. Count recovered decisions, including those
the rule got wrong. Repeat at ±2 ms and count strong marks of any
other delay within 8 ms of projection as a collision alternative
(distance >2). For an explicit return of the train also require strong
local matches at both stations between 1.7P and 2.3P from each anchor
whose anchor-relative times agree within 8 ms. Report this subset with
each control. A weak peak alone cannot show continuity. Never call
an empty window silence.

Require ≥5 dates with at least one unilateral miss (five independent
unanimous signs would give 1/32 one-sided), both miss orientations,
positive advantage over both rivals overall and after each date deletion,
and more flanked recoveries than either shift. With support but no
advantage retire this forecast here. With insufficient support or no
recovery contrast leave the explanation open. Days and paired windows
can share animals and pulses. No power to exclude biological effects.
Check recoveries and scores separately from exported marks or raw slices.
Replay from root with python3 -I experiments/ble-beat-loss/fetch.py DATA
then python3 -I experiments/ble-beat-loss/score.py DATA OUT.

### Implementation note, 28 December 2026 before scoring

The right edge is the exclusive slice length. A cut at t+128 retains
samples through t+127. A truncated current second still uses its whole
preceding second, including the energy at its end minus eight samples.
A zero norm at a particular shift disqualifies that shift. For the last
possible anchor at 705 the 2.3P window ends before file second
175 + 331 + 2 + 2.76 = 510.76. No censoring by the label grid.
Report zero-opportunity dates separately and compute means on dates
with decisions. Export a private intermediate list of all detected
marks for the independent check. No amplitude fitting.
