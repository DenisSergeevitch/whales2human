# Does an outside onset predict movement and a later start together?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## What could the sound add?

Two models will make **exactly the same forecast of each outcome on
its own**, including information about a recent outside onset. I predict
that after that onset an increase in tag motion and a subsequent new
wearer coda go together more often than their usual association predicts.
Double their conditional odds ratio. Does this improve a prediction made
before either observation? A rival is that an active group makes both
events more frequent without changing their association. Another is
shared preparation that precedes even the outside mark.

Exploratory. See [movement](../../theories/current/listener-summary.md),
[joint starts](../../theories/current/joining-summary.md) and
[when to stop](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).
On these same Dominica records, [#1493](../../theories/current/woken.md)
saw motion especially among eventual callers,
[#1821](../../theories/current/before-answer.md) counted which event came
first and [#760](../../theories/failed/hydrotime.md) used prior motion to
locate a return. A gain in **joint** prediction with unchanged marginal
probabilities, beyond a control with both outcomes before the sound,
would distinguish the forecast here. This is neither a repeat of the
one-second joining test nor a test of a two-second pause.

I know these findings, the near-start excess in descent
[#2821](../../theories/current/joint-starts-by-stage.md), the warning
about assigned roles in [#4040](https://github.com/DenisSergeevitch/whales2human/pull/4040),
the failures of pace and independent-phase comparisons in
[#4037](https://github.com/DenisSergeevitch/whales2human/pull/4037)
and [#4035](https://github.com/DenisSergeevitch/whales2human/pull/4035),
and [#4053](https://github.com/DenisSergeevitch/whales2human/pull/4053).
In a local reanalysis, changing next click to new onset even changed
which pause forecasts travelled across exchanges. Prior outcomes,
sensor coverage and file availability are known. I have not scored
this joint prediction. There is no reserved sample or progress claim.

## Two measurements on the same recordings

Use the [S19A](../../SOURCES.md#s19a-retagged-deployment) table of
Assayag, Gero, Paradise and Diamant from the Dominica Sperm Whale Project
and [S06](../../SOURCES.md#s06-depth-and-posture) v2 by Jacobs and
colleagues. Use only these SHA-256 versions, normalising CRLF to LF for
text. See [#1632](../behaviour-labels/) for attachment and input order
and [#3074](../../tools/coda-pairs.md) for cross-tag links.

| Input | SHA-256 |
|---|---|
| S19A CSV | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| `experiments/behaviour-labels/inputs.sha256` | `81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f` |
| `experiments/behaviour-labels/deployments.csv` | `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee` |
| `tools/coda-pairs.csv` | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |

Use the 27 entries in that manifest except positions 7, 9, 16, 23
and 26 (one-based, unavailable locally). Verify each remaining digest.
Join the final four deployment characters to the S19A Tag suffix,
requiring unambiguous membership. Use the deployment year and day of
year, not free-text Date. Group all deployments on the same date and
merge consecutive dates transitively for possible overnight overlap.
Never split a date group. Other versions of the same exchanges are not
new evidence. Keep one view per date, the first available in manifest
order with at least one focal row, before scoring or checking support.
Report a repeat using the last such view per date. Hold out each whole
group once, train only on the rest. No data rows, individual labels,
locations or per-animal assignments will be published.

Use [known faults](../../tools/known-faults.md) and
[the S06 reader](../../tools/s06.md) with repairs `faults,end`.
Use sensor-frame A, Euclidean differences, p and actual fs only.
These differences are invariant to a fixed orthogonal change of axes.
No reliance on heading, posture, IPI or local voice numbers. Row i
of the trace, zero-based, is at i/fs seconds. No clock shift in the
primary analysis. Drop any opportunity spanning or following either
recorded sampling break in `s06-skipped-seconds`. Use the earlier
of trace end and off_whale_s and start at on_whale_s. If both bounds
are not finite, skip the deployment. Unknown sensor filtering delay,
tag movement and pressure interpolation preclude a physical onset
claim. One recorder clock gives no second acoustic localization.

## A forecast on the second, independent of future starts

Times are seconds. All windows include the left and exclude the right
endpoint. In each selected deployment pool all its excerpts on the tag
clock. B means Focal equal to one, A means zero. Ignore missing roles
as predictors and outcomes, count nearby unknowns separately. Each
TsTo is an onset. Form clicks by cumulative addition of the first
nClicks minus one ICI fields, stopping at the first missing or
nonpositive value. Keep the available prefix, flag the row. Round
each resulting time to the nearest microsecond, ties to even. Take
sets of distinct times per role. Drop an A click or onset if within
1 ms inclusive of a B click, as in the shared-mark concern of
[#2524](../../theories/current/second-voice.md). Keep B as the
measurement convention. Apply this test using only clicks before
the decision for predictors. Never infer identity from that choice.

Use every integer second t with [t−12,t+5) on the attached trace.
Require at least one B onset in [t−8,t−1.2). This past activity
condition precedes the cue. No later-mark requirement, no selection
on the next speaker, no acoustic bout ending used as a predictor.
Require valid history, with median depth at least 2 m in each of
the eight whole seconds preceding t. Do not select on future depth.
Use finite p and A throughout those eight seconds. Count future
missing motion separately as unscored. Predictions here presume
assigned roles and starts up to but excluding t. They are retrospective
even with perfect prefix arithmetic. No claim these labels could be
known live. Never consult a completed coda to declare current silence.

Relative to t, the cue C is at least one A onset in [−1.2,−0.2).
The buffer is an analysis choice from the timing audit [#740](../../theories/current/onset-direction.md),
not a reaction time. Define D on any interval as mean Euclidean
distance between consecutive three-axis accelerometer samples with
both samples inside it. Fewer than two samples or nonfinite input
means missing. Predict two outcomes.

* M equals one when D on [0,0.6) exceeds D on [−2,−1.4).
* Find the first B click in [0,2.4). R means it is a B onset at or
  after 0.8. N means no such click of any kind is listed in the
  window. E includes every earlier click and any first click that
  continues a series. A tie favours onset.

The 0.2 s gap keeps the movement window clear of the measured R
onset. E remains a scored outcome, including already active calls.
N is catalogue absence. The source does not establish continuous
annotation. No observation here verifies a direct path, reception by
an animal, two genuine callers or a response to sound.

## Forecasts with identical margins

Use the same features in four separate ridge logistic regressions.
Use C, indicator of any B click in [−0.8,0), and, for each role,
ages of last click and onset capped at eight (eight if missing)
and counts of clicks and starts in each of [−8,−3), [−3,−1.2),
[−1.2,−0.2), [−0.2,0). Add the four one-second median depths and
four D values immediately preceding zero, D on [−2,−1.4), and C
times the two B ages and the most recent D. Fit with the means and
population SDs of the relevant training rows, setting constant
columns to zero. Minimise summed natural-log loss plus twice the sum
of squared slopes, unpenalised intercept. If only one class is seen,
use the constant (positives+1)/(n+2), including empty fits. Clip
probabilities to [0.01,0.99].

Estimate P(E), P(M given E), and on non-E training rows p=P(R given
non-E) and q=P(M given non-E). At prediction use all four outputs
without knowing which event occurs. Give E its predicted mass, split
by its motion probability. In the rest set the R with M, R without M,
N with M and N without M proportions to
`x, p−x, q−x, 1−p−q+x`. Use the unique feasible x with odds ratio
`x(1−p−q+x)/((p−x)(q−x)) = K`. Multiply these four proportions by
1−P(E). All six cells therefore sum to one.

For the reference choose K from 2 raised to j/4, j from −12 through
12, minimising summed training log loss on fitted predictions **without**
the target cue, meaning rows with C=0, using all such rows equally.
Break exact ties by smaller absolute j then smaller j. For the proposed
rule use 2K when C=1, K otherwise. Also score K/2 when C=1 as the
opposite prediction. The cue already enters every marginal fit.
Changes to marginal forecasts alone cannot distinguish the rules.

## Scoring and challenges

Primary score is reference minus proposed six-cell log loss in nats,
averaged first over all opportunities per held group including E
and no cue, then equally over groups. Also report cue-only results,
counts by outcome and exposure, training support, effect of omitting
each group from the average, and central 95% resampling limits
from 10,000 draws of groups with replacement using NumPy default_rng
seed 4053 on held scores. These are descriptive on reused, potentially
related dates, with overlapping windows. Recalculate also with integer
times divisible by three, refitting on this subset.

* Does the same joint prediction work **before** the purported cue?
  Use the outside flag on [2.8,3.8) instead for the multiplier only.
  Both outcomes have finished before it. Also try the stale flag on
  [−5.2,−4.2). Keep windows, models and K fixed. These controls
  challenge direction and persistent activity. Report flag prevalence.
* Repeat the complete forecast, each change separately, with S06
  samples labelled 0.2 s earlier and 0.2 s later, and with an onset
  flag aged 1 to 2 s instead of 0.2 to 1.2 s. The last contrast
  changes C and its interactions only. It tests stale information,
  not a live detector. Report altered M, coverage and score.
* Refit on windows with another listed onset by either role in
  [2.4,12) and a single REC and Bout among all starts in [−8,12).
  This is a retrospective continuity screen, not proof of coverage.
  Separately refit after excluding windows with any unknown, incomplete
  or cross-tag linked row starting in [−8,4), or a shared A/B click
  there before cleaning. Do not fill missing times or silently turn
  lost rows into nonresponses.

Require at least six held groups with a cue, 100 cue windows and 20
R and 20 N with cues overall, else call it inconclusive. Require gain
at least 0.001 nat per opportunity (one nat per thousand forecasts),
positive after each group omission and larger than the reverse,
lead and stale updates for a candidate. Require positive gain also
under both sensor shifts, the continuity and source screens and
the spaced grid. No support on a required screen means unresolved.
Otherwise a miss retires **this forecast**, without bounding the
size or prevalence of biological responses. No power claim on
unused encounters. A genuine gain could still come from a changing
common state, varying marginal calibration or errors in attribution.

Before scoring the archive, calculate the expected gain on a synthetic
pilot. Use P(E)=0.3, P(M given E)=0.7, p=0.25, q=0.5 and K=1.
Set C on a quarter of opportunities. Keep the margins fixed and sum
over all outcomes under no change and a doubling on the C rows. Also
compute the expected gain if p alone doubles on those rows and both
models know that change. A positive expected gain from the odds update
under unchanged association signals a calculation error. This checks
the measurement scale and sign, without estimating detection power.

Run `python3 -IB experiments/paired-forecast/forecast.py S19A_CSV S06_DIRECTORY`
with NumPy and SciPy. Check all margins, verify the odds solution by
an independent method, perturb observations at and after the cutoff
and independently reconstruct eligible outcomes and the main score.
Keep failures and later changes visible. A new test would need
continuous, independently localized arrivals, raw motion with known
filter delays and unused dates with pre-encounter calibration.
