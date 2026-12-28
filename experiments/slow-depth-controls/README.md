# T-3652 · Earlier movement and the choice of a control

[Question and result](../../theories/current/slow-depth-controls.md) ·
[Plan](plan.md) · [Cases, bounds and witnesses](output.txt) ·
[Independent matching check](check.txt)

Run from the root with Python 3.11+, NumPy and SciPy. FILE is the external
experiment_clean.RData from [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
OSF v1, CC BY 4.0. Credit Burslem, Miller and Isojunno and the 3S
field and acoustic audit teams. Both readers check SHA-256
22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9.

```
python -I experiments/slow-depth-controls/audit.py FILE
python -I experiments/slow-depth-controls/check.py FILE
```

Expect output.txt and check.txt. Equally good witness assignments may
vary by solver. No manual steps or checkout of the earlier PR needed.
Adapt the [#2648 sound reader](../click-imprint/intervals.py) and use
the [#2960 minute reader](../transit-dive-boundaries/score.py). Both
read primitive vectors. We use no future dive boundaries. The seven
groups and all earlier outcomes are spent, including both directions
and every view across midnight. No fitted forecast or validation split.

## The comparison

Reconstruct the [54 comparisons](https://github.com/TeaOwl/whales2human/blob/747ed226887c212549a32c041378f92d284be299/experiments/slow-search-end/output.txt).
Use median GMTtime minus sfromtot per tag, then millisecond times.
Merge touching or overlapping positive RC intervals. Take the first
SC mark on another list A per B run after at least 15 seconds of that
run, no previous SC within 60 seconds on A and 60 seconds before and
15 after inside both lists' start spans. Abstain on tied senders.
The outcome is a recorded end in (0,15] seconds. Use any earlier B
run active at the same elapsed time whose comparison ends before the
cue and whose [-60,+15] seconds are inside both spans with no listed
SC on either. Compare the latest such choice with all alternatives.
Ranks start at one. Control status uses only records preceding the cue.

For both times use depth_first strictly before issue on the tag's own
clock (at most 60.1 seconds old), with five preceding minute samples.
Require finite values, consecutive steps within 0.1 seconds of 60
and each minute origin within one second of the sound table's median.
Use the [#378 movement scales](../slow-ascent-plan.md). The distance
is the largest absolute difference divided by its scale over depth
(200 m) and depth change over one, two and five minutes (30, 60 and
120 m). Require at most one on each tag. These are coarse controls.
Minute resolution misses recent motion. Exposure, posture and prey
state are unmatched. The archive's annotation process may use later
information. A run end is not proof of silence.

## Exact bounds

One row per eligible target, one column per earlier B run, plus an
unmatched option for every row. Each match earns 2N+1 before adding
or subtracting the binary outcome difference. No change in differences
can make up for a lost match among N targets. Thus the two assignments
give the extreme sums at maximum size. Only the bounds use outcomes.
The independent optimizer visits one control at a time and keeps both
extremes for each subset of served targets per B. It shares extraction
and eligibility. On 182b runs 24 and 81 both need control 19.

The post-score checks vary all movement limits together at every
candidate distance through twice scale. For 199c exclude comparison
windows from the earliest depth input through 15 s after issue if they
touch any one proposed gap in turn. Reuse [Oliveira et al., S378O](../../SOURCES.md#s378o-male-slow-clicks)
via [#378](../../theories/failed/slow-ascent.md) and the two clock
readings from [Teloni et al., S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and S2648R. No new figure extraction. Shift all of 199b including its
depth history together in the clock check. The subsecond omission is
an outcome sensitivity check only. No direct arrival or verified caller
is available from this calculation.
