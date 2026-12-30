# How much of the timing gain survives caller errors after the row repairs?

T-4910 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**On each full screened S19A table, the lower bound stays positive if
each caller label keeps its count for each type on each date.** The
smallest bound after repair is +0.000375122 in natural log units,
about 0.51% of that table's gain with the listed labels. Only the
sign is guaranteed at this scale. This tests [T-4410](../caller-permutations/README.md)
after [T-4592](https://github.com/DenisSergeevitch/whales2human/pull/4592).
I knew the old bounds and examples before the [plan](plan.md).

| S19A version | Screened | Scored | Listed gain | Lower bound | One slope envelope |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 1,294 | 455 | +.073754676 | +.000435088 | −.007910187 |
| Click repair only | 1,303 | 458 | +.073815522 | +.000375122 | −.008017394 |
| Clicks and splits | 1,318 | 466 | +.071019697 | +.000506487 | −.008577318 |
| Same with S01 times | 1,318 | 466 | +.071019697 | +.000506487 | −.008577318 |
| Original excluding 77 affected lines | 1,292 | 455 | +.073754955 | +.000434149 | −.007910099 |
| Clicks and splits, sw106a cut | 1,294 | 466 | +.070989984 | +.001438921 | −.006825136 |

## What is held fixed

Reapply the [screen and timing comparison](../caller-permutations/plan.md)
to each version. Require Focal = 1, positive integer IDN, valid date
and type, 4–10 clicks and all m gaps ≥15 ms. The screen already loses
2,510 of 3,933 original rows on IDN alone. Rebuild [cross-tag links](../../tools/coda-pairs.md)
before screening, dropping the double-click entry or else the later
line only when both rows qualify. The original 461 links and
double-click choices match the published list. The split tables give
the same 462 links under either clock. All six screens drop 51 rows.

The two repairs remove repeated click marks under 1 ms and split 24
compound rows, appending 27 parts. New parts inherit their source's
caller information. T-4592 imputes changed types from five nearby gap
vectors when available, using information about the ending itself.
Excluding the 76 flagged lines and line 3608 with a stray gap before
checking the original links removes just two screened rows. That
control avoids new imputations but keeps the old type definitions.
The [attachment check](../tag-off/late-codas.md) excludes sw106a at
and after 30,625 s before testing endpoint eligibility in the split map.

For each held date, use other dates to fit one slope after centering
within label and type. Predict the log last gap from the log mean of
the first m−2 gaps. Compare absolute errors with and without the slope,
using the training mean as baseline. Require two training rows for the
label and type. Average the improvement within date, then equally over
the ten scored dates of thirteen. On 26 March 2015 alone the full
repair scores 197 of 466 calls. On 12 May 2016 even the listed labels
give a loss of .002663. A positive average need not hold for each date.

## Why separate training intervals matter

[All 13 training intervals and contributions](repair.txt) answer
[@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/4410#pullrequestreview-6531300175).
The [T-4410 proof](../caller-permutations/hull-proof.md) encloses
each training slope separately, bounds the possible training means
for each label and minimizes the held gain subject to exact quotas.
Replacing all slope intervals with one envelope lets a date take
a slope it may never attain. For example, on the original table the
upper limit for 2 March 2015 is .745056 with **zero** targets, against
.677011 for 26 March with 189. The pooled envelope gives an inconclusive
bound. None of its negative entries is an example of a reversal.

The bounds are conservative, calculated in fractions on log values
rounded to 12 places. Slopes round outward to millionths, contributions
down to billionths. Averaging the ten original displayed contributions
gives 435087.8 billionths. Averaging before the final rounding gives a
lower bound of 435088 billionths. [Pair differences](paircheck.py)
recover every row gain obtained by direct residual fits. As an extra
check after scoring, [a second assignment algorithm](quota.py) uses
the same training vertices but scores in fractions and fills the
remaining quotas one row at a time. It agrees exactly for each day,
both choices of interval and all six screens.

## Retrospective check allowing names to move across types

The reviewer's counterexample motivated these **outcome-chosen**
swaps on the original tables, first calculated locally on 28 December.
We reused no reviewer assignments. Keep daily name counts, allowing
counts within type to change. Refit on all training rows, then score
the intersection of eligible targets before and after. No refitting
on the intersection. It depends on the chosen swaps.

| Table and minimum retention | Common targets | Renamed | New full gain | Old common | New common |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 90% | 1,782/1,979 | 1,056/2,732 | −.012840 | +.037333 | −.012823 |
| S01 100% | 1,979/1,979 | 607/2,732 | +.013099 | +.043422 | +.014809 |
| S19A 90% | 410/455 | 139/1,294 | +.022558 | +.054022 | +.032563 |
| S19A 70% | 334/455 | 282/1,294 | −.021675 | +.005175 | −.051633 |
| S19A 100% | 455/455 | 51/1,294 | +.071381 | +.073755 | +.071795 |

The two old searches from the listed names stopped at −.001 before
pruning. They changed 790 and 215 names and stayed positive on common
rows. The new examples reverse both scores while keeping all 49 and
10 original scored dates on the intersections. Removing the largest
original scored date and refitting with the same swaps leaves both
reversals, with 48 and 8 shared dates. Neither optimization found
a reversal retaining 100% of original targets. That remains open.

[Search and checks](witnesses.py) start at listed labels. Shuffle all
within-date pairs with Python seed 4410 and try unequal-label swaps.
Minimize the larger of full and common gains plus a quarter of the
smaller, retaining all scored dates on the intersection. Accept decreases
over 1e−10. Stop after three passes, one without improvement or 80,000
proposals. Try 90%, 70% if needed and 100%, rounding required counts up.
[Anonymous date summaries](witnesses.txt) show chronological rank,
sample size, sum of absolute changes to per-label counts, target counts
and gains rounded down in billionths. A dot means no score. Replay is
needed to check assignments. These are examples, with no claim about
optimality, error frequency or which animal called.

## Replay

From this directory, with CPython 3.12.14 and NumPy 2.3.5 for the
optional search only. Use the original [S19A and S01 files and checksums](../caller-permutations/plan.md)
for `S19A` and `DOMINICA`, plus [S01](../../SOURCES.md#s01-dominica-dialogues)
`sperm-whale-dialogues.csv` for `DIALOGUES` (SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`).
Set `FIX` to the [T-4592 directory at 63d1ada](https://github.com/sergey-nechaev/whales2human/tree/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows)
by @sergey-nechaev. Verify SHA-256 for `mend.py` and `rows.csv`
with LF line endings, respectively
`ef3cc9354ed76bdcd763c9cb080787f31c097dda4bcdad508271ac068c2aac17`
and `cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494`.
Use an empty private directory `OUT` outside the repository.

~~~sh
python -BI -S -X utf8 "$FIX/mend.py" "$S19A" "$OUT/clicks.csv" --clicks
python -BI -S -X utf8 "$FIX/mend.py" "$S19A" "$OUT/split.csv"
python -BI -S -X utf8 "$FIX/mend.py" "$S19A" "$OUT/s01.csv" --s01 "$DIALOGUES"
python -BI -S -X utf8 repair.py "$S19A" "$OUT/clicks.csv" "$OUT/split.csv" "$OUT/s01.csv" "$FIX/rows.csv"
python -BI -X utf8 witnesses.py "$DOMINICA" "$S19A"
~~~

Compare to [repair.txt](repair.txt) and [witnesses.txt](witnesses.txt).
Floating-point proposal paths can vary with the numerical library.
Both catalogues [reuse recordings](../../SOURCES.md#which-recordings-overlap).
Type and completed length condition these results on the ending.
See the [ending guide](../../theories/current/ending-guide.md) for
the separate problem of forecasting online. No listener test here.
