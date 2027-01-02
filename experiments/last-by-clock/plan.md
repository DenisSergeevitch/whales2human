# Can the order of tied Pacific calls decide whether their last gaps resemble each other?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

[@kviz781’s #4162](../../theories/current/cross-ocean-seq-ici-last-lag1-perm.md)
reports +.2639 excess rank correlation on 226 dates ordered by
catalogue identifiers. [#4716](../s01-clock-neighbors/README.md)
found a smaller score by the clock off Dominica. In the Pacific
[@crimeacs’ #4403](../pacific-clock/README.md) recovered many times,
with up to five calls sharing a usable second. It tested repeated
types. Here ask about *last gaps* while holding the local type sequence
fixed and ranging over **all** within-second orders. Prior results,
gate counts in #4403, spacing issues and maximum stamp size are known.
The recordings are spent. No biological onset, complete order,
individual caller, recipient, response or progress claim.

## Inputs and reconstruction

Use [S02](../../SOURCES.md#s02-pacific-codas) Hersh, Gero, Rendell,
Cantor, Weilgart and the Pacific field and archive teams,
[OSF v2](https://osf.io/download/9hwmj/?version=2), SHA-256
96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf.
Reuse [times.csv](../pacific-clock/times.csv) derived from
[S20](../../SOURCES.md#s20-final-interval-pretraining) by Bermant,
Bronstein, Wood, Gero and Gruber, Supplement S7. Use its times only.
No new source rows distributed. Separate S02 terms unclear.

Reproduce the S02 point estimate under the [#4162 rule](../cross-ocean-seq-ici-last-lag1-perm/score.py)
as a separate check. Group by literal date including 1992. Use final
positive ICI of 1 to 30 when at least two positive, numeric coda_number
or zero-based input index, stable increasing order. On ≥8 calls
compute Spearman of adjacent lists (ties averaged). Subtract mean of
200 permutations from NumPy default_rng(202612405 plus zero-based
index of date in sorted roster before the eight-call gate). Omit
undefined scores, average dates equally.

## Clock analysis

Use only matched one-second times with gaps=same, empty note and
calendar date agreeing with full date and year. No nine-second or
doubled readings. Link by one-based data row and verify identifiers.
At each stamp require every matched row to have a known type and
at least three clicks, each used gap ≥15 ms. Otherwise treat that
whole stamp as a barrier. Ignore padded gaps. Exclude any #3399
coarse row (June 1992 through April 1993, every used interval strictly
within .051 ms of a multiple of 5 ms) in the same way. Within each
usable stamp in S02 file order keep a call unless a retained call of
the same length has every interval within 1 ms inclusive in decimal
units. Do not treat catalogue order as acoustic order.

Compare consecutive distinct stamps 1 to 10 seconds apart on the
same day with no barrier. One step joins the last row at the earlier
stamp to the first row at the next. Count each date with ≥20 steps
and nonconstant last gaps equally. Ignore within-stamp pair scores
because the temporal separation is unknown. Use all retained calls
on the day to assign each last gap its average rank, subtract the
day mean rank, divide by the population standard deviation of ranks.
This keeps the rank scale fixed across orderings, changing the metric
from #4162. A date score is mean product of the two standardized ranks
over steps, minus its expected value under a specified shuffle.

Primary shuffle last gaps **within date, two-minute clock bin floored
from midnight, type and click count**. Preserve all labels, times and
step eligibility in each candidate order. Each cell is shuffled
independently without replacement. For different cells multiply their
mean ranks after standardization. For the same cell average products
over distinct ordered pairs. Singleton cells stay fixed. Also use
a date-wide shuffle, and a date, type and count shuffle. Rerun without
any tied stamps as endpoints, leaving them as barriers and keeping
the original daily ranks and shuffle pools. Reapply the 20-step gate.

Compute exact possible minimum and maximum contrasts by dynamic
programming. The first and last calls at a multi-call stamp must
differ. Report the uniform-order mean too. Check the bounds by
a second search and exhaustive small examples. At least ten dates,
positive lower extreme overall and after each single-date omission,
and a positive lower bootstrap endpoint for the lower extreme are
required for robust positive local resemblance. Resample sorted
dates with replacement 10,000 times at original count using NumPy
PCG64 seed 4162, linear 2.5 and 97.5 percentiles. A nonpositive
upper extreme would oppose the prediction. Otherwise unresolved.
Each shuffle is descriptive. Barriers cannot recover unmarked calls.

Run `python3 -I experiments/last-by-clock/analysis.py pacific_coda_data.csv`.
