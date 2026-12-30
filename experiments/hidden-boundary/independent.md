# Independent check of the erasure costs

T-4557 · 28 December 2026 · @weals-theater with OpenAI Codex

A separate Codex agent read the [main plan](plan.md) and the
earlier work. The primary program and its output were not used
to derive or run this check. The same S19A observations and
registered screen are reused. This checks the calculation only.

[Code](independent.py) · [Aggregate output](independent.txt)

## Calculation

Break at invalid credits, ties and recording boundaries as in the
plan. Keep a connected chain wherever consecutive eligible events
could still be joined with one insertion per gap, allowing up to
20 seconds. A candidate final block is a segment of consecutive
original blocks within one such chain. All its interior long gaps
must take a bridge. All short gaps that satisfy the eligibility
rule are optional in the two designs that allow them.

Adding the opposite credit between two equal endpoints raises
the number of changes by two compared with adding their own
credit. Replacing that addition by the endpoints' credit changes
the permutation mean by at most 2(n−1)/n for final length n. Thus
an optimum even at an exact budget may always avoid the opposite
credit on these gaps. At unlike endpoints either inserted credit
makes exactly one change across the gap.

For the forced insertions count one on equal positive endpoints,
zero on equal negative endpoints, and allow either at unlike
endpoints. Denote by a the original number of positive credits
plus the forced positive ones, by b the number of forced bridges
at unlike endpoints. Among optional short gaps let z, m, o count
two zeros, unlike endpoints and two ones. With j optional insertions
the attainable positive counts fill the integer interval

~~~text
[a + max(0,j−z−m),  a + b + min(j,m+o)].
~~~

Indeed for j positions the optional part can assign x ones if
x ≤ m+o and j−x ≤ m+z with 0 ≤ x ≤ j ≤ z+m+o. The flexible
positions cover the deficits after using equal endpoints. Choose
the count closest to half the final length. This maximizes the
permutation mean for the same number of changes.

Minimize over the start of the last joined block and all splits
of the exact budget with its prefix. Combine disconnected pieces
by minimum over the same budget splits. Finally allow all smaller
budgets. The calculation uses exact integers scaled by a common
multiple of all possible block lengths. A direct comparison with
all insertion choices on 768 short test cases includes the 10
and 20 second boundaries and the one-second spacing requirement.

## Results

| Screen | Fixed | Rejoin | Reduction | Smallest score with bridges alone |
|---|---:|---:|---:|---:|
| Corrected roster | 340 | 239 | 29.71% | +205.928843 |
| Drop largest date | 207 | 195 | 5.80% | +130.398180 |
| Drop two clock-break dates | 275 | 190 | 30.91% | +168.809335 |

The strongest single bridge on the corrected roster increases
the permutation mean by 143/30 while adding **zero** observed
changes. Without the largest date the corresponding increase
is 1163/580, again with no additional changes. This was checked
by directly rescoring all candidate single insertions.

The prespecified ten-percent improvement fails without the largest
date. The one-second spacing check gives 378 versus 261 on all
dates and 219 versus 207 without the largest. These are possible
edits under the stated rules, with no estimate of field detection
probabilities. The range after one-date exclusions, scores at
the budget fractions and both sides of the main crossings are
in the output.

From the repository root run
`python3 -IB experiments/hidden-boundary/independent.py PATH_TO_S19A_CSV tools/encounters.csv`.
Use Python 3.12 with no additional packages. The input digests
are checked. No row-level outputs are written.
