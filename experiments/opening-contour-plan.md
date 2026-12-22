# Frozen plan: does the other voice's opening contour improve a reply forecast?

## Question and prior exposure

At A's third marked click, does the order of its first two intervals
predict the order of the first two intervals of the tagged whale B's
next marked coda? Hypothesis: B tends toward A's contour (second gap
lengthening vs shortening), beyond its own history, shared cadence and
the magnitude of A's asymmetry. This is conditional on a subsequent
eligible marked opening, not a prediction of whether B replies or moves
physically. The rival is shared activity or repetition of a repertoire;
A and B may sound alike without either responding to the other.

Inspected repository summaries, published scripts, source metadata and
the open PR list, not outcomes for this endpoint. Nearest precedents:
T02 latest-gap predicts B's *first interval*, T-152 forecasts cumulative
counts after B starts, T-135 predicts switches of whole-coda type.
Seven S01 development days and S19A sw103a have been used for other
questions; all results here are exploratory, not biological replication.

## Frozen sample and clock

Use the seven T02 development recorders 106a, 114b, 119b, 061b, 078a,
085a and 090b, one per day; repeat swapping 106b, 119a, 078c, 090a.
Do not use the six spent S01 evaluation dates. Separately use the
previously studied 12 April 2016 sw103a in S19A as a one-date stress
test, with coefficients frozen on primary S01. Do not pool it in S01.
Use start, interval, recording, and local role columns only. On S19A
require explicit focal flag consistent with role 1 for B; A must
be explicit non-focal with local role above 1. No use of absolute names
or retrospective pairing fields to construct features.

Within one REC consider consecutive marked starts P(B), A, B. At A3
require P(B)'s third click past, P(B) within 30 s, and one complete
earlier same-local-role A opening within 30 s before A1. At A3 require
no other ongoing marked coda that began before A1 and no conflict
within 2 ms of A's first three marks. Require B1 0.10–5.0 s after A3
and not before the annotated end of A; A's end is an eligibility
check only, not known to the forecast. Repeat excluding the <0.50 s
returns and repeat *allowing* late A overlap (same 0.10 s buffer).
Reject tied starts, unavailable third marks, opening intervals outside
20–1500 ms, conflicting click marks within 2 ms of B's first three,
and B/P(B) credited as focal on another same-date tag with the
same full gap vector (equal count, within 2 ms at every gap).
On S19A sw103a no independent second tag is supplied by this selection;
label that limitation. Report candidate denominators and exclusions.
A same-tag recording of A is not proof of reception or unique identity.
No absence of a marked return counts as silence.

## Score and falsification

Contour = (gap 2 − gap 1)/(gap 1 + gap 2). Score mean absolute error
for continuous B contour, equal weight per date. Baseline features:
P(B) contour and log mean gap; previous same-role A contour and log
mean gap; current A log mean gap and absolute contour; log of two
prior onset lags; number of marked starts in previous 10 s at A3.
Full model adds only current A signed contour. Standardize using
training rows only, ridge with fixed penalty equivalent to 0.1 times
sample count, unpenalized intercept. Fit out of date; report also the
simple P(B) repeat. A positive standardized coefficient is the predicted
direction. No tuning on errors. Report rows incl. misses with
--details, each date, zero-gain check, date bootstrap 95% descriptive
interval (5,000, seed 121), and leave-one-date deletion sensitivity
including largest group, with *refitting* after deletion.

Falsification: flip only the current A contour sign at prediction
(always retain mean and absolute contour) and report comparative
error. Also rotate cue signs within recording and local A role in
onset order, preserving feature magnitude and all baseline inputs,
499 seeded draws on the held-out predictions with fitted coefficients
fixed. This is a diagnostic conditional on selected rows, not random
assignment or a test of hearing. Report movable rows. Check key rows
and fit via a second implementation.

No useful gain if the primary gain is non-positive. A positive gain
is a candidate only if >= .01 contour units, positive on at least
five S01 dates, against sign-flipped and rotated cues (upper tail <=
.05), remains positive deleting any date and under both timing
challenges and alternative views, and beats P(B) repeat. A positive
primary that fails any guard is inconclusive/does not support the
proposed robust benefit. S19A below 20 scored returns is descriptive
only. No new evidence of reception, causal response or meaning.
