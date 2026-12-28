# Which past clock locates the second entry?

2026-12-27 · @dKosarevsky with Codex · [T02](../../theories/current/shared-rhythm.md)
· exploratory audit, no reserved encounters.

[#1390](../../theories/failed/before-both.md) forecast switches
on these same S19A and May dates. Its separate clocks beat pooled
activity on later S19A overall and on time conditional on a switch,
but the overall gain failed in May. A switch has to fit a restricted
lag. Predicting just the first starter's rhythm could therefore
locate the second one. If the second starter's own projected beat
adds timing information, replacing its time forecast with one
using only the first starter's projected peaks should hurt, **even
holding all alarm and order probabilities exactly fixed**.
[#763](../../theories/current/paired-clocks.md) required two
returns. Here failures to switch count. [#3848](https://github.com/DenisSergeevitch/whales2human/pull/3848)
already observed very early entries among selected overlaps. We
ask how much of a timing forecast can precede both starts, without
using those pairs for selection. This cannot settle a hearing,
reaction, pause or translation question or advance a discovery.

## Fixed benchmark

Use [#1390's plan](../before-both-plan.md), [method](../README.md#before-either-voice-starts)
and [scorer](../before_both.py) at main 6c315d89b. Retain the
published sample and fit for numerical comparison. Read the
[S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table
(17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856)
and [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues
(1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2)
only for the section suffix of sw061b00. Use the unique S01 REC
characters 7–9 matching sw061b and TsTo within 0.0001 s inclusive.
Group by exact repaired REC. Every view of each date in the
[register](../../tools/encounters.csv) stays together. Train
2014 Apr 16/24/29 and 2015 Mar 2/19/26/31 (106/114/119/061/078/085/090).
Evaluate 2015 Apr 1/7/10, 2016 Apr 12/24, May 12/13
(091/097/100/103/115/133/134). Keep all excerpts, no other
annotations pooled. Repeated tags can hear the same pair.
Check adjacent dates jointly below. S01 is only a lookup.

Apply the same fit to [S04](../../SOURCES.md#s04-may-recordings)
May 20/23 2018 separately, potentially one encounter. Use only
the 27 launch XLS and FLAC pairs in [inputs](../inputs.sha256)
and [May audio](../may-audio.sha256), thus omit repeated views
sw140b 19,21,26 entirely. Check 60 kHz file lengths, first sheet
after header, Focal 0/1 as labels, blank unknown, click times from
column five over the count in column one. Order supplied. Keep
each sheet separate. Also omit 140b 27 and 143a 8 as a check.

All times are on each local recorder, seconds rounded to 0.1 µs
for starts and ends, measured precision unknown. For S19A use
Whale as supplied, TsTo and TsTo+Duration, first nClicks−1 ICI
fields. For May use first and last click and successive gaps.
From first onset through maximum marked end (May file end) issue
on whole seconds t if [t−15,t) contains only known labels, no
tied starts, exactly two labels with at least two starts each.
Call the latest X and the other Y. No look at a current click.
After issue, abstain from scoring without coverage proxy to
t+2.25, with unknown roles or invalid rows (no gap, any nonpositive
gap or duration error >0.5 ms) starting in [t−15,t+2.25), or
tied future starts there. Count all exclusions. A switch needs
the immediate next onset in [t+.25,t+1.25) and the very next
one 0.05 to under 1 s later in the other of X,Y. Both must be
from X,Y. Use second role X then Y as class blocks, four half
second bins per block starting t+.25 left inclusive. Everything
else including interveners, repeats and no marks is class zero.
No claim of silence. No simulation of absent listener responses.

## Remove one role's projected peaks at a time

Refit #1390's ridge multinomial logit with reference zero, summed
negative log likelihood plus sum of squared slopes, eight free
intercepts. Enumerate both prospective orders for every tick.
Activity has log1p age of latest, last pooled spacing and counts
at ages <1, <5 and <=15 s plus interactions with bin index 0–3
divided by three. Basic adds log1p ages, counts, median and last
periods by prospective first and second role (most recent four
starts each) and log1p indicator latest label repeated. These
are common across bins for the same order. First adds two
**first** role peaks, Second instead two **second** role peaks.
Both adds both sets. Full adds their median-period product.
For each role use exp(−2(age+candidate time−period)^2) for
median and last periods. Average each feature including product
within bin over candidate first times .30 to 1.20 and lags .10
to .90 by .10 s inclusive. Use #1390 floating grid and bins.
In zero-based design columns take 0–17 for Activity, 0–26 Basic,
also 27/30 First, 28/31 Second, all four Both and 0–31 Full.
Use #1390 solver, full fit started from Activity as published,
other restricted fits from Basic (itself from Activity).

For each model M replace **only** Full's distribution over time
within each prospective order with M's four probabilities divided
by their sum for that order. Multiply by Full's original order
mass. Keep class zero untouched. Include training class frequencies
and unmodified Activity as references. All orders predicted at t,
no true role or switch status needed. Use sum of squared probability
errors across all nine classes per tick then average within date
and equally over dates. Lower wins. Also decompose mean natural
log loss into switch, order given switch and time given order,
giving zero for inapplicable terms. For all swaps only time
can change log loss. Report four-bin squared error on real
switches given order, date weighted, as a diagnostic only.

Alarm if Full switch probability exceeds its training 90th
percentile (linear interpolation). Freeze the order of its largest
nonzero class and let each timing model choose the most probable
bin for that order. Break ties by first class. Report false,
wrong order, wrong time, exact, missed switches and paired changes
in hits. Show whether the second onset preceded the first series'
second click on real switches and exact alarms, strictly by
reconstructed unrounded click times. This last description uses
future marks only to interpret the #3848 motivation.

## Challenges and decision

Primary comparison Full vs First on later S19A. Require >=60
switches on >=5 dates, >=1% lower overall squared error than
the First swap, lower log loss, more exact hits, positive squared
gain on every single date deletion, half-second shifted evaluation
grid (same fit), strict evaluation screen, conservative refit and
both May dates. Otherwise retire this forecast as a transferable
timing gain or call it inconclusive if support fails. Report all
rivals and per-date sensitivity. Separate the contribution of
the product by comparing Both. No inference of planning by a whale.

Strict as in #1390 excludes any tick with missing Focal, possible
same-date different-tag role-1 double credit (valid series of
equal length with all gaps within 2 ms), or two overlapping
rows sharing a click within 2 ms among the rows starting in
[t−15,t+2.25). Use published 1e−12 s tolerance on comparisons
and allow second start through first end +2 ms. Also evaluate
one first lexicographic tag per scored date. Conservative refit
uses S19A 106a,114b,078a,085a only for training, then
097a,100a or 100b (use the first available tag),103a,115b,
133a,134a for evaluation, joining the final two days into one
group. If any training class missing report unsupported. This
removes 061b pooling, 078c/091a skipped clocks, 119/090/091
wearer conflicts, missing Focal 133b and the March/April boundary
from this check. See [known faults](../../tools/known-faults.md).
No cross-tag clock alignment or IPI. Retrospective local labels
may pool callers or reflect level. Even a temporal lead here
does not establish direct peaks, arrival at an animal, attachment
or individual identity. Surface and faint annotations can be lost.

As a within-record check exchange the Full minus First conditional
time probability vectors among ticks of the same REC and ordered
prior labels by cyclic shift (all offsets, including identity,
one common shift for both orders). To keep probabilities valid,
shift the log probability ratios instead and renormalize against
the local First probabilities. Compare observed squared loss to
the exact mean over offsets within block, report movable support.
This placebo can see future ticks. No randomization p-value.
Verify the selection, fit and swaps separately. Reproduce case
level predictions after removing future starts and inserting a
start at issue. Revisit only with new localized recordings.

## 2026-12-27 · After the primary comparison

The first run used a nine-class loss helper with a four-bin input
and stopped at the shape check. Corrected to a four-class indicator
without changing any rules. Full gained 0.715% and five exact
alarms in S19A, but lost 0.220% and one exact alarm in May.
Conditional timing loss on real switches went down in both.
An independent Newton fit matched the primary comparisons.
Describe that divergence without changing the decision above.

1. Decompose First minus Full squared error exactly. Average
   2(Full−First) on the true class (zero on non-switches), less
   Full minus First squared norms. Separate the contribution from
   switches and other ticks to the total using the original date
   weights. Also give tick-pooled loss, number of alarm bin changes
   and outcomes on those changes. Report the single largest gain
   and loss by tick and one corrected and one spoiled alarm.
2. Do the probabilities distinguish earlier from later entries in
   the same exchange context? Only for description, pair **real**
   switches from the same REC, ordered prior labels and same order
   of future roles, with different answer bins. For each unordered
   pair score whether the conditional expected bin index given
   that order ranks the earlier bin first (ties within 1e−12 give
   half). Give pairs, unique ticks, sections and dates, pooled
   scores and equal-date means among supported dates, as well as
   range dropping a supported date. Compare First, Second and Full.
   A constant timing distribution would score half. These pairs
   can reuse starts and need not be independent. No refit or new
   success gate, no inference about hearing.

## 2026-12-27 · After checking changed alarms

In sw100a002_10216 a corrected alarm at 10250 s preceded the
second start by 1.2463 s, 3.7 ms short of a boundary. Check
how large the timing differences actually are, without refitting
or redefining any successes. For each of First, Second and Full
take the mean of the four bin centres (0.50, 1, 1.50, 2 s),
weighted by its conditional probabilities in the prospective
order selected by Full. Compare to observed second onset minus
issue, using the original 0.1 µs grid. Report mean absolute
errors in ms, pooled and equally across represented dates, among
correct-order alarms and separately all true switches (for the
latter include wrong predicted orders and subthreshold calls).
Report the range dropping each represented date from the First
minus Full contrast. Neither comparison charges for absent events.
This is descriptive. Keep the primary decision unchanged.
