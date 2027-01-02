# Can two recordings locate a missing click when its neighbours have merged into one gap?

28 December 2026 UTC · Performed by: @weals-theater with OpenAI Codex

## What is known

[@hey-dmitri's #4533](https://github.com/DenisSergeevitch/whales2human/pull/4533)
withholds one interval in duplicate annotations of a coda. I have
read the [plan and report](https://github.com/hey-dmitri/whales2human/tree/bee95c67fa85f6522018d7f7a5363cc2c09f13b0/experiments/dual-view-timing).
The reported mean absolute errors in milliseconds are .25468 without
correction, .34012 with an additive change, .35824 with a scale
change and .24463 using the adjacent differences. A missing internal
click erases **both** adjacent intervals and leaves their sum.
The comparison here asks where that click belonged. The competing
explanations are timing error, a mistaken pairing and an extra
annotation in the longer list.

The same selected dates occur in [#4516](https://github.com/DenisSergeevitch/whales2human/pull/4516),
which gives a minimum number of missing counterparts under motion.
I know that 59 of 433 equal-length links need additional losses in
its panel at 0.5 ms. This study instead tests **location after masking**
in #4533's panel. I have not counted those outcomes. I expect that
a minimum gap can guarantee uniqueness under a constant shift.
A second question is how often timing identifies even the correct
pair when a partner is not supplied.

Exploratory, spent encounters. No training or held-out dates.
Both recordings are complete at scoring time. There is no assigned
caller or recipient, behavioral forecast, response horizon or
assumption of hearing. This checks whether annotation discrepancies
can be located, without testing a new biological discovery.

## Reproduction and sample

Read two UTF-8 CSV files, allowing an initial BOM.

* [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag,
  Gero, Paradise and Diamant, Dominica Sperm Whale Project.
  [Retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
  SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Link only. Separate data terms unclear.
* [@lemonleks's T-3074 register](https://github.com/DenisSergeevitch/whales2human/blob/3d504be2f13b69b07c61b47a4449ed53aa590d03/tools/coda-pairs.csv),
  SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.

Use the S19A edges. Check line numbers against the source (header
line 1), tag labels and counts on each side. Discard edges with
either endpoint in multiple edges, counted before any filter, then
part other than 0 or nonempty click_twice. Require different tags
and equal valid dates. Parse day-month-year, replacing the Hebrew
month tokens for March and May with 03 and 05 as in #4533.
Require equal nClicks from 4 to 10 and finite ICI1 through ICI(n−1)
of at least .015 s. No Focal or type filter. Require together = n
and at least 10 such pairs on a date for the main analysis. Report
all count losses. Reproduce the four #4533 errors. In each direction
write gap arrays a,b and d=b−a. For gap i, use aᵢ, aᵢ plus the
mean of the other differences, aᵢ times Σab/Σa² over the other
gaps, and aᵢ minus half the sum of the differences on the immediate
neighbours that exist. Average absolute error equally over gaps
and directions, then pairs on a date, then dates. A discrepancy
above .00001 ms with a printed mean must be resolved before use.

## Blind localization within a given pair

Form cumulative millisecond positions starting at zero, using all
written decimals. For each pair in both directions with X complete
and Y the other list, delete each **internal** mark of Y in turn.
Give the solver only X and the remaining ordered Y values. This
retains the sum of the intervals either side of the deletion. Assume
the two ends match, with one interior omission in Y. For each
internal index k of X remove that position and match by rank.
Use no other features. A candidate passes if **all** retained
pairs i<j with separations u on X and w on Y satisfy the chosen
test. Boundaries are included. Let σ be error per recorded arrival
in ms, κ=2cv/(c²+v²), c=1500 m/s and v=4.5 m/s following #4516.

1. Constant shift. |w−u| ≤ 4σ.
2. One affine rate across this list. A single b in
   [(1−κ)/(1+κ),(1+κ)/(1−κ)] must satisfy
   |w−bu| ≤ 2σ(1+b) for every pair. Intersect the resulting
   half lines. This is a rate model on the matched times.
3. Bounded motion as in [#4516](https://github.com/DenisSergeevitch/whales2human/pull/4516).
   |w−u| ≤ κ(w+u)+4σ. Rates may vary within the list.

Count unique correct, unique wrong, multiple containing truth,
multiple excluding truth and none. Only a singleton makes a call.
A failure to return the true singleton costs one even under
abstention. Truth here is the registered position before masking.
An original link can be wrong. The motion rule concerns matched
positions. The experiment does not require fitting the withheld
timestamp itself. Prove nesting and seek a sharp minimum-gap
condition for unique localization at constant shift, including
an example at the boundary. Give two histories that disagree on
whether a click was missing or added.

**Prediction.** In the main panel under rule 3 at σ=.5 ms the
equal-date fraction uniquely correct exceeds .90, is above .80
on every date and still exceeds .90 after dropping any date.
Average positions and directions within pair, then pairs within
date and dates equally. Require ≥100 pairs on ≥4 dates passing
the floor. Otherwise report insufficient support. Missing any
performance gate defeats the prediction. Compare rules 1 and 2
and a uniform guess among n−2 slots. Report per-date fractions
and the range after deleting a date, including the largest date.
These are sensitivity measures with very few reused dates.

## Stress checks

* Use all three rules at σ=0, .5, 1.25 and 2.5 ms. At 1.25 the
  constant-shift width is 5 ms, the span used to select T-3074
  alignments. Separate what is forced by selection. At .5 also
  include full links below the date floor, then remove the full
  alignment requirement while keeping the count and gap screens
  and reapplying the floor. In the latter case this checks rank,
  not correspondence. Separately drop the two clock-skip dates
  in [known faults](../../tools/known-faults.md), days 78 and 91 of
  2015, and both roles from 30,625 s on the tag in
  [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
  (50 positive flags with 25 from the limit on). Drop a link if
  either row fails. Report the combined exclusion as well. No
  absolute clocks enter the localization.
* **Wrong partner.** At .5 ms under rule 3, for each primary
  masked Y offer every other primary X from the same calendar
  date with the same count n. To define X consistently, keep the
  current direction in the register (line versus other_line).
  Disallow the original edge. Count how often one or more such
  rivals admit an internal slot and how often both the original
  edge and the correct slot are unique among all offers. Report
  separately when there is no rival. This is deliberately a test
  of timing alone. It ignores absolute times, deployment identity
  and the clock screen used to nominate the links.
* **Natural differences.** Return to the screen before equal
  counts. Use edges differing by exactly one mark with longer
  count 4 through 10 and all available gaps ≥.015 s and finite.
  No date floor or alignment requirement. Orient the longer as X.
  Compare internal slots with all slots, including endpoints.
  Use the same rules and allowances. Count none, one and many.
  There is no known missing index or ground truth cause.

Independent checks will use small exact examples, a separate
implementation of the headline classification and alterations of
the hidden time with the visible times fixed. All summaries by date
use chronological ranks. Report aggregate counts only. Use Python
3.12 from this directory, with arguments for the original S19A
table and T-3074 CSV in that order. The original data stay local.
