# Which dates change the early count comparison?

T-4977 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**The 41 early wins cannot be matched in expectation by the fitted
family on the full list. They can if we omit either 1 April 2015 or
12 April 2016 and refit.** Both omitted dates have zero early C wins.
A different comparison, giving each date the same weight, allows
a match already on the full list. Neither comparison passes the
[planned stability check](date-plan.md).

[Method for one window](middle.md) · [Code](dates.py) · [All intervals](dates.txt)
· [Source versions and replay](replay.md)

## One window or one date?

Use 266 resolved joined windows on 13 [reused dates](../../tools/encounters.csv).
At TV zero a side's delay distribution among returns must stay the
same whether the other side also returns or stays out. Joint start
probability is fixed at wc. The two ranks can still be paired differently
in every window. The result concerns only **one** expectation at a time.

| Give equal weight to | Observed early C | Minimum at TV zero | Independent delays | Minimum with S01 onsets |
|---|---:|---:|---:|---:|
| Windows | 15.414% | 15.859% | 28.504% | 15.833% |
| Dates | 15.034% | 12.492% | 26.688% | 12.453% |

These percentages are among all resolved joined cases. On a date with
only two such cases, each one gets 1/26 of the total weight under the
second comparison. A case from 2 March 2015 gets 1/1,352. A different
question can therefore give a different answer on exactly the same rows.

## Which removals matter?

Drop one entire date from the score and from **every** training fit.
Each retained target is still scored with its own date held out too.
This distinction follows the caution in [T-2824](../../theories/current/one-date-out.md)
by @NikitaZhidkov. We use the same @venglov [T-1806](../after-overlap/score.py)
censoring correction and [T-3462](../race-ranks/plan.md) clocks as in
the main calculation.

The gap below means minimum expected minus observed, at TV zero with
accumulated onsets. The middle two columns compare removing a date
with [training fixed](middle_check.txt) or with refitting. The right
column refits too and measures the mean of within-date gaps as a
percentage of each date's cases.

| Date removed | Early / cases removed | Fixed clocks, count | Refit, count | Refit, equal dates, pp |
|---|---:|---:|---:|---:|
| None | — | +1.186 | +1.186 | −2.542 |
| 061 · 2 Mar 2015 | 29/104 | +3.490 | +2.060 | −5.568 |
| 085 · 26 Mar 2015 | 1/60 | −1.238 | +2.326 | −2.349 |
| 091 · 1 Apr 2015 | 0/16 | −0.658 | −0.740 | −3.620 |
| 103 · 12 Apr 2016 | 0/13 | +0.103 | −0.587 | −3.517 |
| 119 · 29 Apr 2014 | 2/2 | +2.736 | +2.611 | +3.643 |

* After refitting, only removals 091 and 103 lose the count exclusion.
  Their gaps with S01 onsets are −0.819 and −0.657 respectively.
  On 085 and 103 the answer changes if we reuse the old training fits.
* Without the largest date 061, **12** early wins remain in 162 cases.
  The minimum is **14.060**. Even at TV one, allowing unrestricted
  timing differences between solo and joint starters while keeping
  their probabilities, it is **13.278**. The corresponding S01 minima
  are 14.027 and 13.249. All of 061, 078, 085, 100 and 119 individually
  leave the count excluded at TV one.
* With equal date weights, only removing 119 excludes the target,
  even at TV one. This date contributes only two cases and both are
  early C wins. After removing it the observed mean of date fractions
  falls from 15.034% to 7.953%. S01 gives the same removal signs.

Neither weighting ranks the reliability of individual dates. This check
cannot say whether date effects reflect biology, labeling, coverage
or clock fitting. Counts are dependent on the selected marks and
repeated windows. These are algebraic limits under the refits, with
no sampling confidence or prediction claim.

## How to check the signs

Run the [replay command](replay.md) with `dates.py` in place of
`reproduce.py`. The program fits each of the two readers on each
repair. The date code is the three-digit day of year in the first-view
tag. Different years in this panel have disjoint codes. It verifies
all retained case outcomes against the other reader. It computes
[integer bounds](middle.py) and checks them against separate
[stationary-point extrema](middle_check.py). The lines in
[dates.txt](dates.txt) give the outer interval across readers, rounded
out to millionths. The first pair of gaps uses TV zero, the second
TV one and the last independent delays.

For the independent calculation, consider one time segment with
constant rates u and v for W and C. The probability neither has
returned is the exponential of minus the sum of their integrated
rates. Multiply its decline across the segment by v/(u+v), or zero
when both rates vanish. Sum through three seconds and divide by the
window's probability d of any return. The program encloses these
probabilities with the [same integer exponential bounds](enclose.py).

Both independent gaps are strictly positive in every row. Wherever
a minimum gap is negative, mixing the minimizing law and independence
can match that **single** target. At each window both laws retain d
and the prescribed starter probabilities. This result does not supply
one law fitting every date or both weighting choices at once. It also
does not establish a fit to both 15-second totals on reduced panels.
