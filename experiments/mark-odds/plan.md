# Can a common time change explain the next mark in a chronological replay?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

## Question and prior knowledge

A gap between an expectation and one observed total is not a
calibrated test. Could **one pass in time order**, scoring each
next start only once, earn predictive evidence against the
relative mark probabilities? A common activity factor may vary
arbitrarily, including with the past. In a simple process it cancels
when conditioning on the next event time. This poses a different
question from imposing marginal probabilities of two sides in a
finite interval, where a second mark may follow within the interval.

We know the less frequent other-side starts after joining in
[@venglov’s T-1806](../../theories/current/after-overlap.md),
[#2049](https://github.com/DenisSergeevitch/whales2human/pull/2049),
[#3462](https://github.com/DenisSergeevitch/whales2human/pull/3462),
[#3476](https://github.com/DenisSergeevitch/whales2human/pull/3476)
and [#3493](https://github.com/DenisSergeevitch/whales2human/pull/3493).
We know the date influences, zero rates and the joint conditional
mean tests in those studies. We have not computed the one-pass
outcomes, fitted these earlier-only clocks or scored this betting
rule. [#2611](https://github.com/DenisSergeevitch/whales2human/pull/2611)
motivates a direct check of what is known at each step. No fresh
data, confirmatory p-value or inference of a listener response.
A replay of finished annotations cannot certify a real-time
detector. The formal null concerns the **recorded process**.

## Data and chronology

Use the [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV
from Assayag et al. at aab40e2, DSWP recordings, unchanged as
retagged.csv. Link only. Use T-1806 including Note 6 and the
T-3462 independent reader. Require these SHA-256 values.

~~~text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  retagged.csv
fd3d285f5c71c84e951797786c40df54595b5f83b3fb886c01f75354d6808333  score.py
ec6594f13b2d6b3a4b1e33322280d6ef9c60e5cf1fe85e92c904e2a9b9522f7b  check.py
~~~

* The first three T-1806 views in April 2014 (sw106a, 114b, 119a)
  are for training only. Score in order 061b, 078a, 085a, 090a,
  091b, 097a, 100b (March and April 2015), 103a, 115b, 134a
  (April and May 2016). These dates and overlapping S01 and S06
  are spent. Each recording is a separate sequence, ordered by
  printed TsTo and file line. Order recordings within a date by
  REC string for the evidence path. This is an annotation order,
  without a physical timing claim across REC boundaries.
* Keep the validity screen (at least three clicks and positive
  printed gaps as in T-1806). Treat valid onset, tag, REC, role
  and voice as given at onset. These retrospective marks depend
  on later annotation. Do not access their later clicks when
  screening for copies. Require known roles on all retained rows.
* For each scoring date fit the two clocks using only the preceding
  dates. Use precisely T-1806 training with clean, pace, separate
  C voices, disputed credits screened in training, corrected right
  censoring and the plain-case newcomer rate. Refit at every date.
  No use of later dates in rates or training screens.
* On the scoring date do **not** screen disputed credits, since the
  cross-tag rule sees the whole date. Keep every other T-1806 opening
  rule. An anchor at wearer W time s needs another voice C in
  [s−15,s−.010], no near tie closer than .010, and a non-copy C in
  [s+.010,s+1] to count as joined. Check copies using clicks up to
  s+1 only. Exclude copy-only joins. With no incoming C it is plain.
  Decide at s+1. Consider only the next mark in (s+1,s+16], same
  REC. Ties at the next time use the first file line. Keep at most
  **one** forecast per next mark, from the latest eligible decision,
  breaking ties by largest anchor line, before learning which role
  arrived. Never turn missing records into silence. Report losses.

## Evidence from marks

For that first time t evaluate instantaneous fitted rates from the
age curves including the C newcomer. Use active voices at decision,
last own gap, ages advanced by t−s−1, bins [j/4,(j+1)/4) and zero
after 30 s. Use printed decimal ages for bin membership. Add .01/s
to both total rates for empty cells. Call the resulting W and C rates
A and B. Given all revealed history and that an eligible next mark
occurs at t, test the lower envelope

    P(Y=1 | history, t) ≥ p = B/(B+K A),     Y=1 for C.

The primary K=1. A simple event process with these two conditional
intensities times the same positive predictable process gives
equality. The null also allows any increase in C probability. It
requires conditional calibration, stronger than matching averages.
Timestamp ties need the stated discrete mark convention. Do not
impose an arrival density, independence, or a fixed number of marks.
Condition on the next time and REC before its role. No eligible
decision means a unit factor. A recording ending contributes no bet.

Starting at one for each arm separately, multiply on selected marks by

    (1−Y/2)/(1−p/2).

This compares the boundary forecast with an alternative halving
the odds for C, near the known effect scale. Explain why the product
is a nonnegative supermartingale under the stated conditional null,
and why even its running maximum would be testable for a rule fixed
on new sequences. Report natural logs, terminal and peak values, who
contributes, step counts and raw and predicted C totals. Pooled
credits and hindsight here prevent treating a threshold as a new
statistical discovery.

**Prediction.** Joined terminal product above 20, plain below 20,
and positive joined log product in at least six of the ten scored
dates. Empty dates count as zero. Require all three or report failure.
The threshold is illustrative (one twentieth for a fixed rule under
its own null). Do not choose the strongest row as a new primary.

## Adversaries and verification

1. Widen the W/C odds allowance to K=1.25, 1.5 and 2, keeping the
   same bet. Report the supremum K≥1 at which the terminal product
   reaches 20, or none. Use bisection to 1e−6 or report >1024.
   Allow the C conditional probability to fall separately by .02,
   .05 and .1 absolute, truncated at zero. Repeat K=1 with total
   additions 0, .001 and .1 per second instead of .01. Abstain on
   no predicted activity, counting those events. Also count
   impossible observations with one side assigned zero.
2. Minimize p over every rate piece within ±.010 and ±.125 s of t,
   intersecting the forecast window. Advance all ages together, keep
   eligibility and ordering fixed. Include both endpoint limits
   inside the allowed interval. This stress covers rate-bin ambiguity
   only. Repeat with at least three clicks visible by decision on
   the W opening and first real C if joined, applied to the selected
   opportunity only. As a retrospective diagnostic also drop disputed
   W openings on the current date after selection. This last filter
   cannot supply a live evidence guarantee.
3. Delete each scored date, including from future training, and
   separately freeze training after 2014. Report per-date results
   and 2015 versus 2016. Compare with a baseline using the same
   predictive p but betting on **more** C (doubling C odds) as a
   descriptive rival under equality. Include reverse scores even
   when the original null is one-sided.
4. Rebuild the roster and primary products with a second reader and
   independent rate construction. Check all selected mark times,
   classes, decisions, probabilities to 1e−8 and log sums to 1e−6.
   Test prefix-only selection before revealing the current role
   against retrospective selection. Check all one-step inequalities
   on a probability grid and at least 100 short exact binary trees
   including adaptive rates, shifting arrival opportunities and
   optional stopping. Preserve unresolved discrepancies. No
   inferential extrapolation to whales, hearing or language.
