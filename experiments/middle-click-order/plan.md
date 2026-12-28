# Which of two similar codas puts click three later?

26 December 2026 · @Serouce with OpenAI Codex · exploratory measurement study

On the same two Dominica encounters as [#3207](../../theories/current/interior-gap-covariance.md),
agreement between tags on **which of two similar codas has the later
middle click**, after hiding that click throughout clock calibration,
would distinguish measurable local timing from an ordering obtainable
by extrapolating the pace at the edges.

A coda is a short social click sequence. The earlier study reported
positive covariance of adjacent gaps across devices and a small negative
covariance in the differences between devices. Those averages need not
imply reliable ordering of individual close comparisons. [#88](../../theories/failed/third-click.md)
tried forecasting a third click in another voice. Here each device
observes the same two complete annotated calls. This is an offline
comparison, with no prediction before the call, caller identity,
recipient, behavioral horizon or evidence of hearing. It tests
repeatability of the annotations, not their physical accuracy.

## One spent source

Use only [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero,
Payne, Gruber, Rus, Torralba and Andreas with Project CETI and the
Dominica Sperm Whale Project. Use the [dialogue CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
at revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
The [identical Zenodo release](https://doi.org/10.5281/zenodo.10817697)
lists CC BY 4.0. Separate GitHub table terms are unclear. Keep the CSV
and case locators outside the repository. Publish only aggregate results.

| UTC date and tag pair | Sections covered | Group | Known #3207 matches |
| --- | --- | --- | ---: |
| 2014-04-29 sw119a and sw119b | all annotated REC sections | 2014 | 60 |
| 2015-03-31 sw090a and sw090b | all annotated REC sections | 2015 | 137 |
| 2015-04-01 sw091a and sw091b | all annotated REC sections | 2015 | 46 |

Hold both tags, overlapping excerpts, adjacent dates of one encounter
and any reannotations such as S19A together. Use no other or undated
records, training, new split or reserved examples. We know the earlier
counts, controls, covariance and three influential cases from the reports.
The new ordering scores have not been examined.

## Match without seeing the answer

Use [#3207's clocks and exclusions](../recheck-interior-gap-covariance/plan.md)
with **one masking change**.

1. Header is row 1. On the six tags take the first six characters of
   trimmed REC as tag, the entire trimmed REC as section, TsTo as start
   in seconds and ICI1 onward as consecutive gaps. Require finite start,
   integer nClicks from 5 through 29 and all nClicks minus one gaps
   finite and positive. Count exclusions. Five-click calls are targets.
2. For **all** five-click records, including potential references, replace
   gaps 2 and 3 by two copies of their mean. This leaves the first,
   second, fourth and fifth times unchanged. Only undo the substitution
   after calls have been linked and comparisons chosen. Use exact decimal
   values. In a separate implementation use exact scaled integers.
3. Work by date with tag a as A, b as B. Propose each A/B target pair
   whose first gaps agree within 2 ms and last gaps within 2 ms. For each
   proposal exclude both rows from calibration. Use remaining equal-count
   reference pairs agreeing within 2 ms on every gap after masking.
   Exclude reference spans (start through final click) touching
   [1019.2, 1023.2] s on sw119b or 6432 s on sw091a.
4. Round reference start offsets B minus A to whole seconds, ties to even.
   Require a unique modal bin with at least five proposals. In that bin
   keep only links unique at both ends. Take the nearest strictly preceding
   and following starts on A within 180 s, breaking ties by lower A row.
   Require both to bracket the B start strictly and within 180 s as well.
   Both brackets must stay in the respective target sections and avoid
   the stated clock exclusions, endpoints included. The two offsets must
   differ by at most 0.15 s. Require the target offset within 0.25 s of
   their mean. Retain only links unique at each end among the passing
   proposals. Exclude any retained link touching a clock exclusion on
   either full target span. Repeat with −30 and +30 seconds added to
   the projected start before the 0.25 s check. Count shifted links.
5. Reproduce #3207 without masking as a check only. Record changed link
   counts and overlap. Also exchange the two inner gaps on every target
   and verify identical masked selections.

## Two calls per comparison

Within each date and exact pair of A and B sections consider all unordered
pairs of retained links. Order by A start. Require the earlier call to
finish strictly before the later one begins on **both** tags. From each
view take the first gap, the mean of the two hidden gaps and the final
gap. Distance between calls is the largest of the six absolute differences
of corresponding features across the two calls (three per tag). Keep
distance ≤10 ms, five times the 2 ms matching tolerance, to restrict
the comparison to similar rhythms. Also display the subset within
the original 2 ms scale without rematching.

Within each section pair sort edges by distance, then A row of earlier
and later calls ascending. Take an edge if neither call has been used.
Keep unmatched calls in the funnel. This makes a comparison two distinct
events with no call reused. No role or type labels enter.

## Reveal the third click

For each call define its middle displacement d = (gap 2 − gap 3)/2,
the time of click 3 relative to the midpoint of clicks 2 and 4.
A positive value means late. Subtract d of the earlier call from d of
the later. Compare the **sign** of this contrast on A with that on B.
A correct sign is one point, an opposite sign zero, a tie on either
device half a point. Report all three counts. The baseline predicts
the B sign from the same two A calls using (gap 1 − gap 4)/6 in place
of d. This is d if successive gaps change linearly. Also reverse the
devices for the baseline. Compare on the identical pairs.

Report scores per date. Average dates equally within encounter, then
encounters equally. Give both encounter deletions and omit each section
pair in turn, marking a date with no support as missing. Show counts
and agreement for |A contrast| ≤2 ms versus larger contrasts, and for
the subset within 2 ms in context distance. These are descriptive
precision checks. Also remove comparisons containing a link with all
four original gaps identical across tags, without rematching.

As a broken-link control, in sections with at least two comparisons,
sort comparisons by earlier A start then its A row. Rotate the sequence
of B contrast signs by every nonzero cyclic offset within that section.
Average over offsets per comparison. Compare to the intact sign score
on exactly that support. This preserves local sign imbalance and the
chosen comparison set. It is a specificity check, not a randomization
test of behavior.

**Decision.** Require at least ten disjoint comparisons from at least
two section pairs per encounter and some comparisons on each date.
Require fewer unique links for either clock shift than for the true
clock in each encounter. Insufficient support or clock separation is
inconclusive. Predict at least 75% agreement in **each encounter**,
halfway from a coin flip to perfection, and at least ten percentage
points over the A-to-B pace baseline in each, one extra point per ten
comparisons. Retire the prediction if either condition fails with
adequate coverage. Secondary diagnostics cannot rescue it. A pass is
limited to these reused annotations. Shared picking decisions, missing
clicks, shared rhythm, source mixing, propagation and time alignment can
still explain agreement. No independent waveform or response claim.

## Check and stop

From the Git root use Python 3.10+ and the local pinned CSV.

```sh
python3 -IB experiments/middle-click-order/study.py /path/to/sperm-whale-dialogues.csv
python3 -IB experiments/middle-click-order/verify.py /path/to/sperm-whale-dialogues.csv
```

Rebuild links by the parent integer algorithm, select comparisons
independently and verify every ordering, tie and control. Keep local
per-case evidence, including disagreements. Stop after the specified
tests. A stronger test needs independently picked waveforms of the
same calls on additional synchronized tag pairs.
