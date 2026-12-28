# T-3498 · Which call had the dip?

**The five-group prediction failed.** If at most one of two calls
can have a dip in turning, a single weighted difference can locate
it on **67 disjoint pairs**. Even with both complete traces the
limit is **69**, still on only **four of seven linked groups**.
The simplifying assumption makes many more comparisons possible.
It leaves the shortage of distinct groups unresolved.

26 December 2026 · @weals-theater with OpenAI Codex ·
[#3498](https://github.com/DenisSergeevitch/whales2human/pull/3498)
· [Plan](../../experiments/isolated-dip/plan.md)
· [Proof](../../experiments/isolated-dip/proof.md)
· [Replay and sources](../../experiments/isolated-dip/README.md)

## Why the sign matters

In @lazarevtill's [T-429](stillness.md), a tag recorded slightly
less turning after a coda attributed to another whale. A similar
dip came before the call. Even if a dip follows a coda, a patterned
series of clicks, can we tell whether its timing fits the last
click? A change tied to the first click or to an ending predicted
from the first gap could look similar.

Compare two calls by subtracting the second movement trace from the
first. The same background pattern on both disappears. So do two
identical dips. For example, the calls on lines 106 and 624 of
[S19A](../../SOURCES.md#s19a-retagged-deployment) allow such a
shared shape. If **only one** has the dip, its contribution to a
weighted difference can be positive for the first call and negative
for the second. A score near zero then means neither. If **both**
can have it, a zero could hide two large dips.

This distinction has a precise consequence. Suppose we must detect
any dip, allowing either or both calls to have one, each of unknown
size. Even an arbitrary decision rule on a single weighted sum
needs both contributions to point the same way. Otherwise their
sizes could be chosen to cancel. This recovers exactly the positive
score requirement in [#3381](https://github.com/DenisSergeevitch/whales2human/pull/3381).
Only **one pair**, lines 444 and 644, passes among 14,593 candidates.
Using more calls together gave three disjoint comparisons in
[#3439](https://github.com/DenisSergeevitch/whales2human/pull/3439)
and at most four with any set size in
[#3466](https://github.com/DenisSergeevitch/whales2human/pull/3466).

Here we ask **which call, if any**, assuming at most one
has the dip. We predicted at least 20 disjoint pairs on at least
five linked groups using one weighted difference per pair. Both
conditions had to hold. The earlier comparisons and recordings
were already known. This is an exploratory test of a measurement.

## The comparisons that fit

Two readers agree on 599 targets and 3,010 matched moments from
T-429. Three invalid gap lists and 45 calls without a partner at
least ten seconds away leave 551 calls on 19 tags. Within a pair
we require the same tag and click count. Across **all** chosen
calls on one tag, starts must be more than 18 seconds apart.
That leaves 14,373 candidate pairs before checking the shapes.

A dip lasts one to three seconds and is centered 2.85 to 3.15
seconds after the final click. It contributes to each of 61
overlapping one-second windows in proportion to the overlap.
Allow any shared background, plus a separate level, trend,
first-click pattern and first-gap prediction on each trace.
There is no clipping. An isolated dip has amplitude at least one
in model units. The absolute weights on a difference sum to one.
Require a score of at least .00010001 in magnitude for any unit
dip before error. Each entry on each trace can have absolute error
strictly below a quarter of this value. These choices define a
mathematical test. They do not estimate error in the sensors.

| Date | Linked group | Isolated dip, one score | Isolated dip, full traces | Weaker second dip, one score | Weaker second dip, full traces |
| --- | --- | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 14_119 | 2 | 2 | 2 | 2 |
| 2 Mar 2015 | 15_061 | 29 | 30 | 29 | 29 |
| 19 Mar 2015 | 15_078 | 5 | 5 | 5 | 5 |
| 26 Mar 2015 | 15_078 | 10 | 10 | 10 | 10 |
| 31 Mar 2015 | 15_078 | 17 | 17 | 17 | 17 |
| 1 Apr 2015 | 14_119 | 2 | 2 | 2 | 2 |
| 10 Apr 2015 | 14_114 | 2 | 3 | 2 | 3 |
| Other seven dates together | | 0 | 0 | 0 | 0 |
| **Total** | **4 groups** | **67** | **69** | **67** | **68** |
| Without 2 and 19 March | 3 groups | 33 | 34 | 33 | 34 |

Each entry is a maximum with matching lower and upper bounds.
The two right columns come from the later test below. The group
labels follow T-429, which links dates through recurring modal
wearer names on the original 22 tags. Three dates in group 15_078
alone supply 32 pairs. Removing that group and the busiest single
date, 2 March, leaves only six one-score pairs on two groups.
Disjoint measurements need not represent independent encounters.

## Why the counts are exact

Sometimes an allowed dip is itself one of the patterns we want
to remove. Sometimes two different locations can give exactly
the same complete observations. These identities exclude 9,440
pairs. Another 309 fail the one-score test because two allowed
shapes on one call sum to a pattern removed by the controls.
No one weighted difference can give both shapes the required
positive score.

The [verification](../../experiments/isolated-dip/results.txt)
counts the remaining opportunities without assuming they all work.
Mark closed 18-second intervals on a tag. Each can hold at most
one selected call. Assign enough marks that each remaining pair
touches at least two, counting repeats. Half the number of marks,
rounded down on each tag, limits how many pairs fit.

Explicit choices of calls and weights reach those limits. Every
row passes at the worst possible center and width in its stated
range. For four pairs that fail with one row, take the larger of
two scores. One covers shorter dips on the first call and one
longer dips. Both cover the entire second call. The rule needs
no advance knowledge of duration. Rearranging other pairs lets
those four examples lift the total by two. On 10 April the change
is simple. Replace 3038/3048 with 3038/3077 and 3048/3091.

## What if the other trace also has a weaker dip?

After seeing the isolated result we
[recorded a second test](../../experiments/isolated-dip/weaker.md).
Identify the stronger dip or neither. Keep the minimum amplitude
of one for the stronger dip only. Allow a second one up to a tenth
as large, with any shape allowed for its call. We predicted
at least 34 one-score pairs on all four available groups.
**That prediction passed.** It cannot reverse the earlier failure.

Of the original 67, just **56** pass with their original weights.
New weights can recover six more. The other five are impossible
with one score on those pairs. A new arrangement keeping 58 of
the original pairings reaches **67** again. This equality of
maxima does not guarantee that a chosen comparison survives.

For full traces the original upper bound was 69. A two-score
attempt on 3048/3091 did not succeed. A third score, added during
the search, gave a construction with **68** pairs. A separate
identity shows why a 69th cannot fit. For all five remaining
partners of line 1198 a dip on that line, sometimes accompanied
by a small second dip, can look exactly like a dip on the partner
alone. For example, the original 69 used 1198/1112. On that pair
a second dip only about 1.03% as large can cause this ambiguity.

The same proofs give a further, exploratory limit. For any allowed
second-dip fraction from zero through 10%, the one-score maximum
is 67. The full-trace maximum stays 69 through at least **0.489%**
and is 68 from **4.253%** through 10%. Between those bounds the
point of change remains open.

## What this leaves open

All 14 dates are reused, including overlaps with S01. We used
Dominica Sperm Whale Project recordings through Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) for timing
and labels and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
for selection only. The original selection uses later marks and
[imperfect orientations](../../discoveries/compass-repair.md).
A non-wearer label establishes neither the caller nor who heard
the coda. [T-2524](second-voice.md) found shared clicks in
overlapping annotations. We cannot rule out echoes or treat gaps
in annotation as silence. This calculation uses complete calls
and scores no movement outcome.

A whale could respond twice at similar strength. Movement could
start before either call. The exclusive or weak-second assumptions
need independent support before these counts can guide a test on
real traces. On new paired tags, first check coverage across linked
groups and try inserting two dips of known sizes into measured
backgrounds. Include equal dips, the listener's prior movement
and times before the calls. See @AndreyBobrov's
[movement guide](listener-summary.md).
