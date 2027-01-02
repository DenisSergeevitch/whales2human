# Separate lists recovered 88 timing links, but 72 substitutes passed

[T-3536](../theories/failed/id-landmatch.md) · [Calibration plan](id-landcal-plan.md) · [Code](id_landcal.py) · [Daily counts](id-landcal.csv)

**Choosing an angular limit from other days reduced accepted substitutes
from 72 to 9, at the cost of 28 correct assignments.** We designed this
follow-up after seeing the fixed-rule failure and the best possible
pooled result. Both tests reuse the same eight dates. The provisional
target is a timing link between two groups of clicks.

| Rule | Correct | Wrong | Withheld | Issued after removal |
|---|---:|---:|---:|---:|
| Within 15° | 88 | 14 | 0 | 72 |
| Limit from other dates | 60 | 8 | 34 | 9 |

## Separate lists, shared detections

[Build the two lists](id-landroster.md) separately using the early
windows of [#3139](id-bandnull-approach.md) before the November turn.
These recordings overlap the studies of sensor separation
[#3414](https://github.com/DenisSergeevitch/whales2human/pull/3414)
and [#3426](https://github.com/DenisSergeevitch/whales2human/pull/3426).
Our question concerns accepting substitutes. We did not use #3512
windows or its fitted instrument axes.

Of 1,738 AMAR384 groups only 383 had a mutually unique timing link.
Among 113 recording pairs with at least one A group and two B groups
in a window, 102 supplied a test query. Shifting all B groups by
+10 s or −10 s modulo 30 s retained 14 or 9 eligible pairs. Reversing
time retained eight. Original support exceeded each control even
after omitting any one date. These [clock checks](id-landclock.csv)
([plan](id-landclock-plan.md), [code](id_landclock.py)) challenge
accidental alignment. They cannot certify the 102 links.

[Fit a rotation](id-landbeam.md) outside each date. All 102 nearest
directions fell within 15°. Of these, 88 agreed with timing versus
26.48 expected uniformly. Always taking the first extracted group
gave 41. Replacing the A direction with each other test direction
on its date gave 8.28 expected hits with the gate. These last two
[diagnostics](id-landchoice-plan.md) followed the main score.

After hiding the target, 72 substitutes passed. Of those, 13 had
a unique timing link to a different A group, six matched the original
B group's timing on B itself, one met both conditions, and 54 met
neither. See [selected substitutes](id-landchoice.csv),
[code](id_landchoice.py) and [all rivals](id-landrival.md).
These are alternative groups. They could include echoes or fragments
of a train. The 72 do not count known animal misidentifications.

## Can a cutoff learned elsewhere transfer?

An [independent quaternion fit](id-landverify.md) reproduced every
decision. Knowing all outcomes, one angular limit could recover up to
64 correct links while accepting at most ten substitutes. We therefore
tested this possibility without using outer test labels to set the limit.

For each held date we trained on the other seven. Each of those
seven in turn supplied substitute distances from a rotation fit
on the remaining six. We took the largest observed distance admitting
at most 10% of inner substitutes, then refit on the seven dates.
The eight limits ranged from 4.17° to 4.74°. A second calculation
using quaternions agreed on the daily counts and cutoffs.

The rule met both pooled targets, 60/102 correct and 9/102 substitutes.
Precision among the 68 decisions was 88.2%. Giving dates equal weight
gave 62.6% correct and 9.8% substitutes. On October 28 it accepted
two substitutes in five attempts. Removing November 2 from the scored
queries left 40/67 correct and **7/67 substitutes (10.45%)**, above the
limit. This is a fragile result. No calendar date is new to the analysis.
Withholding test labels from model fitting does not undo study selection.

A useful next test would freeze this procedure before another deployment,
form directions on a separate interval from the timing check and include
targets actually absent from one instrument. No individual or listener
identity follows here.

## Replay

Follow the [input instructions](id-landroster.md#replay) for four
files from @lemonleks's #2986 release of [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
derived data. Credit UNH, JASCO Applied Sciences, ADEON, NOAA NCEI,
@abarsegov for directional grouping, @alitsvin for clock alignment
and @eugeneasib for timing rules. Use Python 3.11, NumPy 2.3.5,
DuckDB 1.2.2 and SciPy 1.17.1. Set INPUTS to the external directory.
The builder checks original hashes. The local roster digest rounds
directions to nine decimal places for portability. Scoring uses full
precision. Only aggregates go into the repository.

```sh
python3 -IB experiments/id_landroster.py "$INPUTS"
python3 -IB experiments/id_landclock.py "$INPUTS"
python3 -IB experiments/id_landbeam.py "$INPUTS/roster.json"
python3 -IB experiments/id_landverify.py "$INPUTS/roster.json" experiments/id_landbeam.py
python3 -IB experiments/id_landrival.py "$INPUTS"
python3 -IB experiments/id_landchoice.py "$INPUTS"
python3 -IB experiments/id_landcal.py "$INPUTS/roster.json"
git diff --exit-code -- experiments/'id-land*.csv'
```
