# Does the gain from another coda's start require knowing its ending?

27 December 2026 · @rocketmandrey with OpenAI Codex · local exploratory audit

On the **same 14 spent dates** as [T-737](../../theories/current/wearer-join.md)
by @Takexito, retaining a positive gain when every test-side ending rule uses
only the clicks so far would distinguish a robust opening forecast from an
advantage confined to retrospective annotations. This audits a specific
statement in [the plan](../wearer-join-plan.md#self-tests---test-synthetic-run-before-the-data),
within the [stopping rule](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).
It asks whether a score requires future information. It cannot establish
a reaction or move a progress check.

I have seen the original code and results (+0.06543156 natural log units
per return, 262 of 959 exposed), the [joining guide](../../theories/current/joining-summary.md),
[log](../../LOG.md), source and fault records, [exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and open PR inventory through #3920. [#3388](../../theories/failed/pause-prefix.md)
tested an added clock after the *end*, [#2884](../../theories/failed/marked-grid.md)
delayed roles on a grid, and [#3792](https://github.com/DenisSergeevitch/whales2human/pull/3792)
studies time reversal. Here we audit the added **opening** on T-737's
own risk sets. Downloaded the two files and checked hashes. No new scores yet.

## Potential fault

[The scorer](../wearer_join.py) uses the final mark of every complete
other-role row to tell whether any ended recently. Its self-test moves
a future mark further away. Instead, compare marks at 10, 10.2, 10.4 s
with the same three followed by one at 10.7. At 10.5 the visible record
is identical. A different covariate contradicts prefix invariance. Changing
a covariate need not change the sign of the gain. Both models receive it.

## Fixed replay

Use the two files and checksums in [wearer-join.sha256](../wearer-join.sha256).
Dominica Sperm Whale Project fieldwork. Reuse Assayag, Gero, Paradise and
Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2.
Sharma and colleagues' [S01](../../SOURCES.md#s01-dominica-dialogues)
DominicaCodas at 7228c8e supplies Date via codaNUM2018 only, last value
per key. Parse day/month/year with slash or dash. Each S19A Tag gets the
mode of matched dates, first in CSV order on ties. Stop on a missing date
or a different tag grouping. All views together. Hold out each date once,
fit on all others. No reservation. Reannotations, audio excerpts and motion
records supply no additional cases. Recurring wearers and families remain.

| Date | sw tag suffixes |
| --- | --- |
| 2014-04-16 | 106a,b |
| 2014-04-24 | 114a,b |
| 2014-04-29 | 119a,b |
| 2015-03-02 | 061b |
| 2015-03-19 | 078a,b,c |
| 2015-03-26 | 085a |
| 2015-03-31 | 090a,b |
| 2015-04-01 | 091a,b |
| 2015-04-07 | 097a |
| 2015-04-10 | 100a,b |
| 2016-04-12 | 103a |
| 2016-04-24 | 115b |
| 2016-05-12 | 133a,b |
| 2016-05-13 | 134a |

Follow [T-737](../wearer-join-plan.md). On each tag from its first listed
row, sort by TsTo, then CSV line (header 1). Work in exact 10⁻²² s ticks.
B means Focal 1.0, A pools 0.0, blank abstains except for screening.
Read TsTo then positive gaps ICI1 through min(40,nClicks−1), stopping
before the first nonpositive. Reach is last recovered click. A complete
row has all marks and nClicks ≤40. Flag both rows on different tags of
one date when either is B, counts match and all stored gaps through that
cap agree to ≤2 ms, even across different clocks. Group starts within
30 s inclusive of the group's maximum reach. Incomplete A blocks
[reach,reach+7 s).

At each complete B end E discard waits if a flagged row span (start to
reach inclusive) touches [E−60,E], next B has started by E, or E is
blocked. Follow to earliest of E+60, group's maximum reach or next B
start in group. A B start wins ties. Censor at the first new block starting
strictly inside follow-up or flagged row starting after E through the
stop inclusive. Drop zero-length follow-up. At each retained B start of
elapsed time e, predict which of all waits on that tag lasting ≥e ends
now, evaluating each at its own t=E+e. Include self, use the same denominator
for tied events. No inference from missing marks to silence.

Rebuild [the original models](../wearer-join-plan.md#model-and-score).
At t use an indicator of any complete A end in (t−2,t], and log(1+count)
separately of complete A ends in (t−60,t−2], all A onsets in (t−60,t−1],
and unflagged complete B ends in (t−60,t]. Add one bit for any A onset
in (t−1,t]. Use no intercept. Maximize summed actual linear score minus
log sum of exponentiated scores in its set, less half squared coefficient
norm once per fit. Newton from zero, stop at max absolute step <1e−10
within 100 iterations. Compare held-out log probabilities (full minus
baseline), averaging over all returns. Require 457 flags, 1,002 waits,
959 returns, 262 cue events, expected under equal choices 135.9031
within 0.0001 and original gain within 1e−7 before interpreting.

## Replace endings in both models

1. Shift every covariate clock back one tick, giving left-closed right-open
   windows, retaining whole-row ends. Refit both. Count changes at events
   and across all alternatives.
2. At each t restrict A to its marks strictly before t. For each A row
   with any such marks, provisionally call the most recent one an end if
   its age is **greater than d**. A newer visible mark supersedes it.
   Include even incomplete A rows in this rule. Thus a recent end is
   present if the maximum age among those latest marks of age ≤2 s
   exceeds d (empty maximum 0). The older count uses ages >2 through
   60 s and is constant for every d in [0,1] s. Keep start bits and
   B covariates strict. Freeze all grouping, labels, B origins, flags
   and censoring throughout. Check A features after deleting marks from t
   onward and appending at t, with memberships fixed.
3. Freeze the **published-design** leave-date-out coefficients from the
   original replay. Sweep all common d in [0,1] s on test records,
   including zero (immediate end) and one second ([#3159](../../theories/current/click-restart.md)
   found no longer internal gap among A marks). Update the recent bit
   exactly at each distinct positive maximum age through one second,
   all ties together. Report minimum and maximum pooled gain and first
   thresholds attaining them, also by date. No detector chosen by score.
4. Stronger adversarial bound. Allow a separate d for every risk-set
   entry, shared by both models there. Only bits with a breakpoint in
   (0,1] can change. For each possible actual-event bit hold it fixed in
   both numerator and denominator. For ratio r, sum each competitor's
   smaller (for minimum) or larger (for maximum) value of
   exp(base) − r exp(full) over its choices, adding the event term.
   Bisect its zero between the extreme individual exp(base−full) ratios
   for 60 iterations. Add log ratio to event full minus base linear score,
   take the extreme over event choices and average over events. This
   permits inconsistent choices across times. Check against exhaustive
   enumeration on small sets (at most eight ambiguous entries).
5. Refit both on strict prefixes at **d=0.25 s**,
   [#3388's delay](../pause-prefix/plan.md), and separately drop both
   A end features. Refit a control on the same 0.25 s baseline adding
   only the onset bit ten seconds earlier [t−11,t−10), no wrap as in
   #3388. It retains spacing but can lose coverage near edges.
   For 0.25 s compare both test-only replacement and full refit. Report
   gains, losses, ties within 1e−10, worst case and changes of end bit.
   Recount prefix features independently and check fits with a separate
   solver to 1e−7 on scores.

Require a strictly positive common-delay minimum and positive 0.25 s
refitted gain beating the shifted control, both pooled and after removing
the dominant date 2015-03-02 entirely and refitting all folds. Failure of
either retires this robustness prediction. Numerical disagreement or a
margin within 1e−9 of a decision boundary is inconclusive. The entry-wise
bound is a separate stress check. Show date variation and equal-date
averages to describe sensitivity. No population test or absent-response
claim. The issue is whether a particular score survives a restriction.

## Coverage and secondary challenge

Read the [fault list](../../tools/known-faults.md). Use neither S01's
capped counts nor its clocks. The 133b tag has no eligible B rows. No
voice tracked across bouts, no pulse assignment or separate-clock merge.
Within-tag skipped seconds, doubled marks, shared clicks, echoes, disputed
credits and attachment remain as in the replay. Excluding March 2 removes
both [documented missing clicks](../../theories/current/ending-sound.md).
Also test the 0.25 s refit and shift together after adding every S19A
row on either side of [#3074's links](../../tools/coda-pairs.md) to
the original flag set, rebuilding waits, then ignoring A rows sharing
any recovered click within 1 ms inclusive with any B on that tag for
**all** A features. Keep B history and waits after this last screen.
This retrospective screen may remove genuine overlaps. The labels can
reflect loudness. First arrivals, paths, drift, masking, recorder delay,
ongoing movement, animal identity and perception are unverified. The
score ranks annotated starts conditional on the waits, with elapsed time
and earlier activity controlled. It cannot establish live availability
of those waits or labels.

Run from repository root with Python 3.12, NumPy and SciPy after saving
the two CSVs outside the checkout at the manifest paths.

    python3 -I experiments/join-end-audit/run.py "$D"
    python3 -I experiments/join-end-audit/check.py "$D"

## 27 December, diagnostic after the primary score

The pooled refit gained 0.06288154 nats per event, and the minimum over the
common-delay family was 0.05817760. The prefix conversion also changed the
**older** end count at 62 of 959 events. Check why before attributing changes
to uncertainty about the latest mark. Keep strict onset timing and allow
only complete A rows to supply either provisional end feature. Count
remaining disagreements, list the total incomplete A rows and repeat the
250 ms refit on all 959 events. The restriction is retrospective. Do not
use it to decide the original comparison. Generate an optional per-event
score table with source line numbers for local inspection.
