# Do overlapping five-click codas leave space between interior clicks?

20 December 2026. @eugeneasib with OpenAI Codex. Exploratory. The preceding
rhythm study suggested overlap could matter. We have seen other outcomes
on these same recordings. A blind onset, duration, count and coverage
screen indicates about 301 five-by-five overlaps, 282 locally rotatable,
and eight overlaps on the additional date. We have not scored this test.
See #11, #22, #91, #105, #129, #183, #225, #231, #242, #245 and #303.
We test the annotated times on one recorder. This cannot identify physical
interference, separate frequency bands, intent, audibility or causation.

## Pairs fixed before scoring

Use Sharma et al. Project CETI / DSWP S01 7228c8e, seven development dates
only, selected tags sw106a, sw114b, sw119a, sw061b, sw078a, sw085a,
sw090a. Keep other tags on those dates for credit screening only. Count
and score the familiar Assayag et al. / DSWP S19A aab40e2 sw103a only,
12 April 2016, separately. Verify both file hashes as in the previous
study. Respect local REC and decimal times, sum active ICI intervals,
check role 1 agrees with Focal on sw103a. Exclude a selected tag's role
1 mark if another tag's role 1 that day has the same count and differs
by strictly less than 2 ms on every gap.

For every new onset B in full REC take only the immediately preceding
onset A. Require unique onsets across roles at A and B. A and B have
different role numbers and exactly one is role 1, the presumed tag
wearer. Require no disputed focal credit. Require 0 < B−A < 10 s and
B strictly before A's end. At B onset A must be the only still sounding
earlier mark of any role (end strictly later than B onset). Exclude
any same-role predecessor of A still sounding when A starts. Do not
skip a failing mark. Both codas must have five clicks. Pool both
orientations but keep them distinct for controls. Count each B once.
A mark may recur in another pair. No inference of silence. This is a
retrospective timing comparison, conditional on lengths and both ends.

## Primary score

Flag a pair if any of the nine cross-role distances between clicks 2–4
of each coda is <=10 ms. Use raw times at this recorder. This is an
operational window, not a proposed biological threshold. Expect fewer
flagged pairs in actual alignments. Keep zero differences. Report the
closest distances, exact zeros, exclusions, both orientations and dates.

Within each full REC × ordered roles of A,B, sort by B onset. Remove
singleton blocks. Hold A and both codas' boundaries fixed. Rotate B's
whole normalized interior positions by offset k (donor i+k modulo n)
among later codas of this block. Restore each host B's own duration.
Use exact ratios or integer cross-products for threshold decisions.
The reference averages all shifts including zero per block. It retains
local shapes, counts, onset offsets, durations and overlap opportunities
but breaks the link between shape and duration, history or pace.
Primary effect = reference minus observed flagged proportion, first
within each date then averaging dates equally. Show pooled rates too.
One-sided inclusive lower tail for observed flags by exact convolution
of integer counts scaled for equal dates (or exact daywise enumeration).
Offsets are independent uniform across blocks for this reference.
This conditional rank does not make overlapping turns independent.
No models, training, or parameter search.

## Falsification and diagnostics

Rebuild blocks after each omission of a date, of the largest included
REC (lexical first if tied), after restricting to each orientation and
to A ending >0.2 s after B starts. Score <=2, <=5 and <=20 ms as nested
descriptive windows on the main set. Repeat the main count comparing
*all* five clicks of A with all five of B. Avoid changing the main rule.

Second control: on the main set where B starts >60 ms after A starts and
>60 ms before A ends, move B intact by −60, −40, −20, +20, +40 and
+60 ms. Do not refilter by shifted clicks. Compare actual vs the mean
of the six shifts, with the same date weights, report each rate.
Also flag whether B's first click alone falls within 10 ms of an
interior A click for the same actual and shifted starts. This checks
entry timing, not a second independent response.

Counterfactual bound: on each main pair permute the four B gaps in
all 24 labelled orders, keeping A and B boundaries intact. Count pairs
flagged under none, some or all orders, the actual flags among flexible
pairs, and the mean under all orders. The minimum per pair assumes
perfect knowledge of A, not access to future signals. Gap orders are not
exchangeable biological patterns. Report an actual miss where a changed
order avoids the flag if present. Show how many unflagged episodes it
would take to erase any positive equal-day deficit by adding one flag at
a time, on the most influential dates first, holding the reference fixed.
This is a fragility bound, not an estimate of annotation errors.

## Decision

Require >=120 rotatable pairs across >=4 dates with >=10 each, and
>=10 expected flagged pairs pooled. If unsupported, inconclusive.
With support a nonpositive primary effect fails. A candidate needs
>=2 percentage points absolute reduction, rank <=.05, positive effects
on every contributing date deletion, without the largest REC, in each
orientation and on the long overlaps, at 5 and 20 ms, under intact
shifts, and on >=20 locally rotatable extra-date pairs. Otherwise
inconclusive. We expect too few independent extra pairs, so a signal
would need new data. No fresh holdout. Inspect row-level counterexamples
and repeat using a separate implementation. Preserve all outcomes.
