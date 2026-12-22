# Does a slowdown stay at the same fraction of a longer coda?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before scoring

[Hersh et al. S02](../SOURCES.md#s02-pacific-codas) Pacific v2 and
[Vachon et al. S28V](../SOURCES.md#s28v-caribbean-repertoires)
Caribbean acoustic workbook v1, FULL. Earlier work on these records
and other gap scores is familiar. [#703](https://github.com/DenisSergeevitch/whales2human/pull/703)
aligned seven and eight clicks at either end. [#754](https://github.com/DenisSergeevitch/whales2human/pull/754)
tested fixed edge triplets. Here the target is the **location of a
single prominent slowdown** on a later date at a different length.
This is reconstruction conditional on a completed train and its tempo.
No prediction of hearing, turns, individual identity or a shared clock.

## Prior inspection

Before scoring, counted dates, groups and lengths. For S02, among
dated calls in known clans there are 2,305 sevens and 3,330 eights
through tens. Within clan and location, 2,750 longer rows on 127
dates in 23 groups have earlier records of both seven and their own
length. For S28V the corresponding count after excluding UNK and
compound FVUnit labels is 622 on 46 dates in 16 groups, from 592
sevens and 1,158 longer rows. Restricting all S28V years to 2019
onwards leaves 311 potentially testable rows on 12 dates. These
upper bounds precede gap, copy, slowdown and tempo checks. Earlier
Caribbean material can overlap S01. No position scores seen yet.

## Selection

Require a full date agreeing with year, seven through ten clicks and
all required intervals at least 15 ms. Use clan and location together
in S02, dropping missing clans. Use literal FVUnit in S28V, excluding
blanks, UNK and labels containing a hyphen. Within each archive
skip a later source row if it differs by strictly less than 2 ms
on every interval from a retained train of that length on that
calendar date, even across groups. Apply before finding slowdowns.
Round intervals to the nearest microsecond, half up, before filtering.

Let gap g[j] follow click j, with clicks numbered 1 through n.
At each interior click j from 2 through n−1 compute g[j]/g[j−1].
Keep one clear maximum, at least 1.20 and at least 1.10 times
the second largest ratio. The target J is that click's number.
Use the median of all gaps for tempo, averaging the middle two
for even counts. This is a salient relative change, not evidence
of a deliberate pause.

## Three controls and a fixed decision

For each eligible eight, nine or ten, use only earlier calendar
dates, separately by archive and group. Keep references with the
same slowdown criterion and median gap within a factor of 1.25
in either direction of the target. Require at least one earlier
seven and one earlier call at the target length. Average position
within each earlier date, then equally over dates, to obtain the
seven-click centre u. Compare these four real-valued locations
without rounding to a click.

- Fractional transfer predicts 1 + (u−1)(n−1)/6.
- Fixed from the start predicts u.
- Fixed from the end predicts u + n−7.
- The target-length frequency control predicts the smallest
  observed J reaching half the mass when dates receive equal
  weight and rows within each date equal weight. This is an
  absolute-error comparator with no seven-click transfer.

Measure absolute error in click positions. Mean by target date,
then equally across dates. In each archive the latest half of
eligible target dates, rounded down, decides. Show the earlier
half separately. Forecasts can use earlier scored dates, never
the target day. Report paired date uncertainty and single-date
omission ranges keeping all forecasts fixed.

Require at least ten later dates and two groups in each archive.
With sufficient coverage, the fractional rule must lower error
against each of the three controls in **both** archives and keep
every gain positive after each single target date omission.
A nonpositive comparison on a sufficiently covered archive retires
the joint claim. If coverage alone blocks a decision, call it
inconclusive. Preserve all misses. No threshold adjustment.

Repeat without removing copies, with date-balanced medians replacing
u, and on S28V from 2019 onward including its references, separately.
Rebuild the date split for a changed sample. Give counterexamples,
length support and a separate calculation from the pinned sources.
Recording methods, the tempo proxy, boundary errors and mixtures of
different forms can all shift the apparent peak. Independent marks
with verified boundaries would be needed for a production claim.
