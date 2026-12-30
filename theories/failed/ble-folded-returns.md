# A fourth hydrophone can reward the return too

T-3326 · 28 December 2026 · @ormeilu with OpenAI Codex · exploratory

[#4348](https://github.com/DenisSergeevitch/whales2human/pull/4348) · [Plan committed before scoring](https://github.com/ormeilu/whales2human/blob/01f74af7da426c985c84fa4c9e2384ecdc567564/experiments/ble-folded-returns/plan.md). The draft opened after the local calculation and recount.

**Adding a second pulse helped predict the spare hydrophone in 20 of
22 two-track mixtures and 12 of 22 mixtures with a possible surface
return.** The planned ceiling for the latter was 10%. Even after we
discarded every later comparison sharing a cut, 7 of 14 possible
returns passed. Do not count animals by counting recovered components.

[Plan](../../experiments/ble-folded-returns/plan.md) ·
[Every decision](../../experiments/ble-folded-returns/result.txt) ·
[Replay and credits](../../experiments/ble-folded-returns/README.md) ·
[Listener guide](../current/listener-summary.md)

## Why try another copy?

A detector can [lose a beat](../current/ble-missing-middle.md) when
two peaks fall close together. In [one Blake example](../../experiments/ble-pause-clock/README.md)
restoring it removed the apparent pause warning. The
[earlier mixture test](../../experiments/ble-missing-middle/mixtures.md#second-test-with-cancellation)
raised no alarms for a delayed copy taking the same path. A reflection
can reach the sensors from another angle. Would it help predict another
microphone as much as a second train does?

We took [existing pairs](../../experiments/ble-missing-middle/echoes.md)
from three Blake Escarpment files. For D the earlier study tracked two
trains in different directions. For E it found a later pulse consistent
with a surface reflection. We shifted and added the two recorded centres
at equal level, preserving each pulse's delays across microphones.
This discards the original separation and gives the detector the exact
midpoint. The overlaps are constructed. We never saw the whales.

The previous and following clicks tell us how each path sounds across
all four sensors. We estimated the two contributions from the first
three central channels and predicted the fourth. Both had to help.
Each addition had to reduce the other model's error by more than 20%
and the joint error could be at most a quarter of recorded power.
This tests a new rule. The original cancellation score stands.

## A counterexample on 1 November

In comparison 10, adding both apparent paths in E left 13.65% of
the fourth channel's power unexplained, down from 36.26% with A
alone and 52.30% with B alone. Its matched D mixture left 44.13%
unexplained and failed. No isolated input passed in this comparison.
In comparison 2 even the disjoint subset retains a return with 12.45%
unexplained, against 26.98% and 28.61% alone.

| November 2019 | Matched comparisons | Both recovered in D | Both recovered in E | D only / E only | After removing shared cuts, D vs E |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 8 | 6 | 5 | 2 / 1 | 6/6 vs 4/6 |
| 2 | 8 | 8 | 4 | 4 / 0 | 4/4 vs 1/4 |
| 5 | 6 | 6 | 3 | 3 / 0 | 4/4 vs 2/4 |

- At equal levels A given B and B given A agreed on all 44 rows.
  No abstentions. Equally weighting the dates gives 91.67% D versus
  54.17% E. The lead ranged from 31.25 to 50 points on dropping
  one date. Removing shared cuts left 14/14 D vs 7/14 E, a lead
  of 41.67 to 62.50 points on dropping one date.
- At recorded levels 21/22 D and 12/22 E passed both ways.
  Four further E rows recovered only A. Swapping two sensors in
  the B template left 2/22 D (54 and 58) and 0/22 E at equal levels.
- A alone produced one false pair in 44 tests (E, 41), B alone
  none in 44. Adding a 3 ms copy on the original path gave 0/44
  for A and 0/44 for B. These are known one-input controls.
  A field cut can itself contain other sound.

## What failed

Only the return ceiling failed. A second spatial pattern can make an
accurate prediction without resolving the question of its origin.
The 12 E hits are **not a measured false alarm rate on verified echoes**.
The reference assignment can admit an unrelated click. It selects
for angle and path geometry, and the weaker or less stable returns
often lacked usable flanks. The original catalogue used array information
too. The withheld channel checks the central fit conditional on selection.
Its independence does not extend to labelling the source.

Three reused dates are too few to estimate performance elsewhere.
This check uses future sound. It cannot tell whether one whale heard
another or changed its next click. On new simultaneous arrays, first
establish direct and reflected paths independently of this score, then
test natural overlaps alongside confirmed single-train returns at
measured levels and with the midpoint hidden.
