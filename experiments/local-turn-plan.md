# Will the tag wearer take the next turn after a local rhythm?

@Waland2 with OpenAI Codex · exploratory · before scoring

[T02](../theories/current/shared-rhythm.md) and [T-117](../theories/failed/azores-turn.md)
motivate predicting the next recorded speaker. Unlike [#189](https://github.com/DenisSergeevitch/whales2human/pull/189)
(latency), [#204](https://github.com/DenisSergeevitch/whales2human/pull/204)
(copying) or [#358](https://github.com/DenisSergeevitch/whales2human/pull/358)
(depth), the **same** opening should shift the odds in opposite directions
in two Eastern Caribbean vocal clans. Shared activity or recording bias
could instead favor the same rhythm everywhere.

## Forecast

Use the first three gaps of an incoming coda, g1 to g3. At click four,
put x = (g1 − g3)/(g1 + g3). Long then short, as in the start of
1+1+3, gives positive x. Short then long, as in 2+1+1+1, gives negative
x. Even spacing gives zero. These are proxies for full coda types.
See [Vachon et al. 2022](https://doi.org/10.1098/rsos.211737).
Check the contrast first in the 2005–12 [S01](../SOURCES.md#s01-dominica-dialogues)
catalogue, averaging eligible x within date within unit, then equally
over dates and units. Require EC1 > EC2 after every single unit deletion.
Do not estimate the cue on any dialogue.

Predict that B, the wearer, starts the **immediate next marked coda**
rather than any nonwearer, conditional on a start in (0.1, 6] s after
click four. Add x bits to B's log odds for EC1 and subtract x for EC2,
a factor of two at the extreme. Compare no change and the opposite
update. Keeping the EC1 sign on EC2 tests an acoustic preference
independent of dialect. Only one EC2 date, so a pass cannot replicate
a clan effect. The catalogue label describes the recording context.
No real-time clan recognition, identified addressee or proof of hearing.

## Records and guards

Use [S19A](../SOURCES.md#s19a-retagged-deployment), one
[T-37](../theories/current/entry-motion.md) view per date, and
[S06](../SOURCES.md#s06-depth-and-posture) v2 at 10 Hz. Development
106a, 114b, 119b, 061b, 078a, 085a, 090b, held out by whole date.
Reserve 103a (12 April 2016) until after development and a rule freeze.
Keep all six [spent dates](README.md#which-recordings-count) out.
I have seen related aggregate results, file schemas, tag and unit
counts and the catalogue key join, including 134/134 EC2 keys for
103a. Check date, unit, gap agreement and label consistency. The
two clans are in the same region. No Pacific recipient data enter.

- Sort starts within REC, ties ambiguous. A = Focal 0, B = 1.
  Require valid roles agreeing with Whale, fully stored positive gaps,
  and ≥15 ms for each cue gap. Block any B credited to two tags
  that day (equal count ≥4, all gaps within 2 ms), including in
  histories and targets, before choosing the view. Audit against
  S01 dialogue roles on development. Never skip a rejected target.
- Exclude any other start from A onset through click four, other
  clicks within 2 ms of a cue mark through that decision, and likely
  copies (prior four marks with start within 1 s and all three gaps
  within 2 ms). Block target onsets within 2 ms of a competing mark.
  Require [T-37](entry_motion.py) sensor coverage and release buffer
  through the target. Retrospective quality checks can use whole
  rows. Missing or late marks are unknown. Log all abstentions.
- History is starts in the same REC in the 12 s before A. No prior
  mark is a distinct recorded state. Use counts, time since most
  recent start and last start interval (12 s if unavailable) per
  role, previous role, time since most recent B click by decision
  (cap 12 s), and A's three sorted gaps and span. Include B depth,
  pitch and their two-second changes at the last sample through
  click four. The sorted gaps hide only order. Standardize on
  training rows, fit ridge logistic with unpenalized intercept and
  penalty 5 times sum of squared slopes on summed natural log loss.

## Decision

Score mean log loss in bits per turn, averaging dates equally. Count
B next / scored, wins, misses, and list source rows and both probabilities
with `python3 -I experiments/local_turn.py "$D" --details` and separately
`--transfer` after freezing. Require ≥100 cases on ≥5 dates with ≥20 of
each outcome in development, ≥10 and both outcomes for transfer.
Nonpositive saving with support in either set retires the fixed rule.
A candidate needs ≥.005 bits saved on each set, improvement on most
development dates, positive savings after omitting each development
date and refitting, and superiority to the reversed sign and to
rotating x within REC (999 draws, add-one upper tail ≤.05 per set).
Insufficient coverage or mixed evidence otherwise leaves it inconclusive.

Report an optimistic bound by letting a common nonnegative strength
replace one on the same predictions. Challenge timing with a 0.5 s
minimum lead and remove overlaps with B's earlier call. Check whether
conditioning on B's prior rhythm or grouping by wearer changes the
answer. Independently reconstruct the decisive rows and arithmetic.
No optimizing on held-out cases or promotion without fresh observations.

## Before development scoring · [#366](https://github.com/DenisSergeevitch/whales2human/pull/366)

The historical means cleared the ordering check. Both EC2 unit means
were near zero. Reversing the effect remains a prediction to test.
Twelve selected S19A rows have short or zero-filled vectors. Block
them as anchors, targets and histories. Use stored marks through the
first invalid interval for collision checks. Apply the dual-credit
screen to both S19A and S01 and block S19A wearer starts within 0.1 ms
of a disputed S01 wearer onset on that tag. Use the catalogue at tag
level, since some keys are absent or have revised boundaries. No
catalogue gaps or full types enter the forecast.

Use two indicators for previous role, zero for both with no history.
Include earlier B clicks during A in the B clock. A click used from
an older row also requires a clean source. Use the T-37 release stop
minus 30 s where known, finite depth and pitch through the next start.
For the rhythm control add the latest B contrast from a history start
with four marks already available and a presence flag. Hold out all
dates with the same wearer name together in a separate refit. Rotate
within each recording on the scored slots, including zero shifts.
Use the derivative of loss on fixed baseline predictions to bound
the gain from any positive strength. This is a diagnostic ceiling
on the observed data, never a new forecast.

## After development, before transfer

[d414386](https://github.com/Waland2/whales2human/commit/d414386)
gave 0.55110248 → 0.53960115 bits on 870 turns. Only three of seven
dates improved. Rotating the cue within REC did at least as well
488/999 times. The 19 cases on 114b saved .08457 each on average.
Deleting that date and refitting left +.00146 overall. These results
cannot qualify as a candidate. Keep the original rule and tests.

One extra comparison on these same predictions can distinguish a
recording-wide adjustment from the specific cue. Carry the first
scored contrast in each REC forward unchanged. On the first turn the
forecasts coincide. Count the later turns separately. As a diagnostic
interpolate on the log-odds scale from that first value to the actual
one, using the same ceiling calculation. Also compute the exact mean
over cyclic placements in each REC. No refitting, new cutoffs or
replacement decision rule. Check on development then freeze for 103a.
This addition is exploratory.

## Freeze for EC2

At [6e8293c](https://github.com/Waland2/whales2human/commit/6e8293c)
the first-cue comparison cost .54692874 bits in development. Actual
placement saved .00732759 versus first, but just .00009174 versus the
exact rotation mean. Independent decimal timing and a separate fit
agreed on all 870 turns. Freeze this implementation for the one
103a evaluation, including the unchanged EC1 sign as a rival.

## After the one transfer evaluation

[b461e5b](https://github.com/Waland2/whales2human/commit/b461e5b)
gave 0.59673391 → 0.59679391 bits on 51, a supported loss. Retire
the fixed rule. The prior-rhythm control changed the sign to +.000031.
An independent reconstruction matched all 921 decisions. Looking at
pooled turns instead of dates flipped the development sign, and
leaving out one REC could flip transfer. Checking the range of cyclic
shifts suggested that even the worst placement would save .08373
on 114b and the best would lose .02108 on 090b.

A stronger **post hoc** challenge, before computing these new limits,
is to allow *any* permutation of the offsets within each REC. Keep
all histories and predictions fixed. Check the extremes by assigning
the largest offsets first to B hits then to misses, in order of
increasing baseline probability within each outcome, and vice versa.
Also inspect the same consecutive onset pairs in S01 (within 0.1 ms,
same roles and first three cue gaps within 2 ms) where available.
No refit or change to the transfer decision.

## Recording correction after the audit

[cd9bad6](https://github.com/Waland2/whales2human/commit/cd9bad6)
found only 120/468 matches on 061b when requiring identical REC
strings. S19A's `sw061b00` covers 838 starts, uniquely matched
to S01 **recording IDs** at ±0.1 ms even at four tied rows.
The two gaps between S01 sections exceed 600 s. The original
forecast cannot span those breaks, but the rotation and first-cue
controls can. Restore these three IDs and repeat only as a correction
on already used data. Keep the first pass reproducible. The other
dates, including the 114b and 090b permutation bounds and 103a,
do not have this truncation.
