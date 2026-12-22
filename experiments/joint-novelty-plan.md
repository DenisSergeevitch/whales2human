# Are pairs first catalogued together unusually close in earlier files?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory, before scoring

Use only Hellenic [S782M](../SOURCES.md#s782m-mediterranean-dialects),
Hersh et al., OSF hvj6k. [#1118](https://github.com/DenisSergeevitch/whales2human/pull/1118)
selected common types by previous frequency.
[#1142](https://github.com/DenisSergeevitch/whales2human/pull/1142)
asked about a two-file budget and triple constraints. Here condition
on later joint first records in a *different* probable social unit.
Ask whether the two labels were concentrated in the same earlier
file beyond their separate frequencies. No test of imitation,
contact, independent identities, listening time or true first use.

The archive and earlier file tests are familiar. Before scoring,
screened dates, first appearances, frequencies, file capacities
and whether an allocation can change overlap. No observed earlier
pair overlap or score read for this test. Requiring two previous
survey dates per unit leaves three target dates in three units
after length and control requirements. The exploratory primary
uses one previous date, giving up to 177 combinations, eleven
target dates in eight units, eleven earlier units and 22 earlier
dates (before validation). Keep the two-date check separately.

## Conditional sample

Keep dated HEL calls with positive gaps, 3–10 clicks, type =
(length, codatype) and supplied socunit except empty names,
UNK strings, Zakpylos and PylosVeneti. Keep all copies, as each
row counts toward file capacity. Also rerun after discarding
later rows strictly within 2 ms on every gap of a retained row
of the same day and length in input order.

For every unit U and date D with earlier observations, consider
each different unit V and prior date E < D. Thus U and V each have
≥1 date before D. Use all earlier HEL calls in the eligible population
before D to define rare forms (share ≤5%). In V on E require ≥2 files.
Files are identified within V and E by the file field.

Enumerate pairs of distinct rare forms present in V on E but
never earlier than D in U. Use only pairs for which the number
of files containing both can change when reassigning labels
within V, E and length, preserving each form count and every
file's counts by length. Verify this from the margins alone.
Cases have both forms observed in U on D. Controls have at
least one form missing on D and the same unordered two lengths
in the same U,D,V,E stratum. Skip cases without controls.
Thus location, calendar separation, observation windows and
the units compared are identical in a contrast. Compare all
matched controls equally.

## Score and falsification

For each pair count files containing both and subtract the exact
conditional expectation from uniform assignments within length
(hypergeometric inclusion-exclusion, or independent draws across
lengths). Average case residuals and their differences from
matched control means equally over cases in a stratum, strata
within U,D, dates per U and U equally. Require both means
positive. Preserve these signs after dropping any one unit
from both roles. Require ≥6 target units, ≥8 target dates and
≥8 earlier dates. Less coverage is unresolved.

Compute upper-tail ranks for both scores over 4,999 uniform
reassignments, seed 47. Reuse one assignment per V,E,length
across every occurrence in a draw. Keep all dates, memberships
and label totals fixed. Add one to numerator and denominator.
Require both ranks ≤.05. This is a joint requirement for a
single prediction. A supported miss retires it. Report year
or date breakdown, counterexamples, the two-date sensitivity,
and a separate calculation of eligibility and both scores.

The conditional comparison accounts for file size and observed
sample counts. Earlier types can cluster in files for reasons
shared by later groups, including recording protocol and annotation.
Recording duration and independent attendance were unavailable.
No inference about contact or transmission follows.
