# Are smaller recorded repertoires nested in larger ones?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory pilot before scoring

Use [S01](../SOURCES.md#s01-dominica-dialogues), Sharma et al. and
DSWP, DominicaCodas.csv at 7228c8e, keys 1–4930 only.
[#767](https://github.com/DenisSergeevitch/whales2human/pull/767)
compared unit repertoires over dates and
[#808](https://github.com/DenisSergeevitch/whales2human/pull/808)
used a unit's earlier frequencies. Here the target is strict set
containment between different units of one clan within a year.
No individual recognition, chronology of acquisition or hearing claim.

## Known before scoring

The historical records are familiar. An opportunity count found
39 same-clan unit pairs with two dates per unit across EC1 in 2008,
2009 and 2010. The two units in 2009 cannot distinguish nesting
from a null fixing both margins. With four dates per unit there
are 13 pairs in 2008 and 2010. We have not measured nesting or
compared it with the conditional distribution. Use 2010 as the
later pilot and show earlier seasons separately. This cannot
demonstrate replication over multiple later seasons.

## Sample and score

Use calendar dates in 2005–12, known Clan and Unit, all lengths
with positive required gaps and a nonempty CodaType excluding
NOISE labels. In file order within date and length remove later
copies differing from a retained gap vector by less than 2 ms
at every position, even across units. Use nearest microseconds,
half up. Repeat without copy removal. Require two distinct dates
per unit and two units per clan-year. Keep years separate.

For each sampled unit write the set of observed types. The score
is the proportion of unordered unit pairs of unequal richness for
which the smaller set is entirely included in the larger. Equal
richness gives no direction and no eligible pair. Track empty
denominators explicitly. The pairs share units and are not trials.

In each clan-year form 63 reproducible draws without replacement
for each of these panels. Use deterministic pseudo-random ranks
from the SHA-256 of the UTF-8 text "40|draw|kind|unit|key" with
draw 1–63, kind date or row, unit the Unit code and key the ISO
date or CSV line number including header. Sort ascending by digest,
breaking any tie by key. Use common ranks across panels.

- Equal calls. Take the minimum unit count from each unit.
- Equal dates and calls. Select two dates per unit. Take the same
  number of calls per unit-date, the smallest available count among
  those selected. Report the resulting depth.
- Disjoint date halves. First require four dates per unit. Split
  the sorted union of their calendar dates into odd and even ranks.
  Keep the same units with at least two dates in each half, then
  apply the equal dates and calls rule separately to each half.
  Mark missing comparisons explicitly.

## Conditional comparison and failure rule

For each draw hold every unit's type count and every type's unit
count exactly fixed. Give every binary matrix with those labelled
row and column sums equal weight. Count possible matrices by exact
completion counts. Enumerate all when there are at most 2,000.
Otherwise use 999 independent uniform matrices sampled by weighting
each feasible next assignment by its number of completions, with
a fixed reproducible seed. No unconstrained shuffles or finite
switch chains. Verify margins. Take the median null score. Report
the number of constant or uninformative draws. A unique feasible
matrix and a varying matrix with a constant score are distinct.
A sampled null showing no variation alone cannot prove constancy.

Subtract the conditional median from the observed fraction within
each draw. Assign zero evidence to absent denominators, constant
nulls and unresolved variation. Report medians and ranges across
all draws, including those zeros. Require variation on at least
32 of 63 draws per panel. On adequately supported panels require
strictly positive median gain for both whole-season approaches
and both halves in 2010. A nonpositive adequately supported result
retires the joint prediction. Otherwise any inadequate required
panel leaves the pilot unresolved. Earlier years and restored copies
are diagnostics only. Recalculate separately, show counterexamples
and disclose sampling uncertainty. Resampling rows does not create
new seasons. Recording effort and the shared type catalogue remain
possible explanations even if the test passes.
