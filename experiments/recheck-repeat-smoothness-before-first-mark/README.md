# Quick repeats and earlier smoothness

[T-2079 follow-up, #3042](https://github.com/DenisSergeevitch/whales2human/pull/3042) В· @SeiOkami with Codex В· 25 December 2026

**The archived dates give no matched comparison.** We recovered all 102
linked five-click opportunities with a predecessor from the [parent
analysis](../../theories/current/paired-smooth.md). Sixty-three had
the required history coverage. Zero quick/slow pairs met the frozen
match criteria, so the early and late contrasts are undefined.

The [frozen plan](plan.md) compares two changes in the fraction of
acceleration variance occurring within seconds. One uses two five-second
windows ending before the preceding marked coda. The other compares a
five-second window ending at issue (the repeat's last mark plus one second)
with the five seconds afterwards. A repeat-associated change should be
stronger in the latter contrast than it was in the earlier one. A common
dive phase or motion already changing before either marked call could
explain the small gain in the original forecast.

| 2015 date | Linked five-click calls | With predecessor, quick / slow | History eligible, quick / slow | Eligible bouts | Upper bound from bouts alone | Matched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 19 March | 6 | 2 / 2 | 0 / 0 | 0 | 0 | 0 |
| 31 March | 72 | 45 / 14 | 18 / 6 | 5 | 2 | 0 |
| 1 April | 45 | 31 / 8 | 31 / 8 | 3 | 1 | 0 |
| Total | 123 | 78 / 24 | 49 / 14 | 8 | 3 | 0 |

The 39 history exclusions were all failures to observe the required
common pressure run. A bout here joins overlapping time spans covering
both comparisons across both tags, including chains of overlapping
spans. Sixteen bouts were available before history exclusions. After
those exclusions there were at most two distinct-bout pairs on 31 March
and one on 1 April, even before requiring a common tag and pressure run
or matching phase, time, depth and earlier acceleration. The frozen
minimum was five pairs on each of at least two dates.

Of 108 opposite-class combinations on 31 March, 17 shared a bout and
81 of the remainder used different measured tags or pressure runs. The
remaining 10 failed the requirement for the same vertical motion class
in both epochs. On 1 April, 144 of 248 shared a bout and the remaining
104 used different measured tags or pressure runs. The В±0.5 s timing
checks and the acceleration-magnitude control also gave zero matches.
No target windows contributed values to the comparison. The independent
check reproduced linked marks, history eligibility and match counts and
recomputed the starting fractions from pairwise squared distances.
The initial empty-cohort run used the wrong tag prefix in the input
parser. The corrected parser recovered the parent cohort before the
coverage result was accepted.

This establishes a coverage limit for the specified comparison on
these reused dates. The original forecast result remains inconclusive.
A new comparison needs confirmed paired callers and direct arrival timing,
continuous acceleration and depth on both tags, and both repeat classes
on distinct bouts within the same pressure run and phase. Count such
opportunities before opening the acceleration targets.

## Replay

Use the CSV and six S06 v2 files described in the [input ledger](plan.md#inputs-and-replay),
with Python, NumPy and SciPy. The paths below stand for files in a private
input directory. Keep the scorer's JSON private because it includes
source-line locators for exclusions and unmatched opportunities.

~~~
python -B -I experiments/recheck-repeat-smoothness-before-first-mark/score.py RETAG MAT078A MAT078C MAT090A MAT090B MAT091A MAT091B
python -B -I experiments/recheck-repeat-smoothness-before-first-mark/check.py RETAG MAT078A MAT078C MAT090A MAT090B MAT091A MAT091B
~~~

Expect 245 clock-compatible edges, 123 five-click links, 102 with a
predecessor and zero matched pairs in all four runs. The checker prints
each date and run, then confirms the independent checks. Co-recordings and
reannotations stay with their date. Credit and terms follow the pinned
[S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S06](../../SOURCES.md#s06-depth-and-posture) records. No source files or
sensor traces are included.
