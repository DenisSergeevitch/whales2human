# T-3903 · Could one have known that pitch before the first click?

27 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**On the first qualifying window of sw15_090a, keep the first 6,200
sensor samples identical, through the end of the outcome window.** Turn only the
later accelerometer and magnetometer readings by 20° around the tag's
y axis. Recalibrate as in [#2647](../../discoveries/drifting-posture.md)
with the same application mask. Estimated mean pitch over the 12 seconds
*before* the call goes from −25.18° to −11.69°. The fitted continuation
of the pitch cycle goes from −8.53° to +4.92°. The same measured past
now predicts a swing in the opposite direction by that harmonic alone.

This is a counterexample to availability at prediction time. A simulated
change of mounting tests dependence of the estimate on later data.
It does not show that the tag actually moved. Retrospective correction
remains useful for reconstructing the record. In particular,
[#3797](https://github.com/DenisSergeevitch/whales2human/pull/3797)
explicitly used retrospective calibration, and its failed forecasts
stand. We did not re-estimate those forecasts or attribute any gain
to leakage.

## Which future information matters?

The repair by @sergey-nechaev estimates a swimming direction from
pressure and gravity in each readable deep dive. It groups dives while
that direction stays similar. A [single turn](../../experiments/nose-axis/frame.py)
for that interval uses all its readable dives and calm blocks up to
180 seconds beyond it, within the deployment. Even withholding a dive
can leave later ones in the fit. Once this turn is applied, changing
future *pitch* samples as a control cannot test the use of future
*sensor* samples in calibration.

The [plan](../../experiments/prior-orientation/plan.md) fixed both
tests. We reconstructed the 1,789 #3797 windows on 13 Dominica dates
from the Dominica Sperm Whale Project records retagged by Assayag et al.
([S19A](../../SOURCES.md#s19a-retagged-deployment)) and the movement files of
Jacobs et al. ([S06](../../SOURCES.md#s06-depth-and-posture), v2).
At click three of a putative other call, P is the signed continuation
from a sinusoid fitted before click one. Y is the recorded pitch change
from two to four seconds after click three. Angles in degrees. These
labels identify neither a verified caller nor a listener.

For the paired test, set aside 22 windows on a mirrored tag, 1,246
outside the active repair and 469 too late to change **every** candidate
dive while keeping all samples through that window fixed. This leaves 24 windows on
sw15_061b, 26 on sw15_090a and two on sw16_134a. No event is dropped
on the basis of a score. Rotating the entire suffix before any deep
dive preserves the grouping of dive axes. It rotates the inferred nose
and changes which way the calm accelerations point. Recompute the
component medians, including unchanged calm blocks from the prefix.

For each window take the largest absolute change over the positive
and negative turns about each tag axis, separately for each quantity.
Count a reversal if either direction of a sign change occurs with both
magnitudes above 1°.

| Rotation | Median change in past mean / P / Y | Cases exceeding 5° / 1° / 1° | Reversals of P / Y |
| --- | --- | --- | --- |
| 20° | 16.61 / 5.56 / 2.95 | 52 / 52 / 42 | 26 / 11 |
| 5° | 4.15 / 1.38 / 0.69 | 0 / 32 / 20 | 7 / 0 |

All three dates exceed the planned 5° mean threshold at 20°. For the
zero intervention, rebuilding from sensor samples agrees with the saved
turns within 0.00022° on all three measures. Rebuilding all rotations
directly on the first case of every tag also agrees with rotating the
fitted dive directions. See [per-tag and per-axis results](../../experiments/prior-orientation/results.txt).

The largest paired P difference was 25.860°. **Any rule using just
the identical prefix must err by at least 12.93° on one of those two
retrospective P values**, by the triangle inequality (rounded). This
bounds worst-case reconstruction of that estimator under these
perturbations. It gives no anatomical error bound or probability
of an undetected slide.

### Post hoc · one later change per tag

We [specified a further check](../../experiments/prior-orientation/posthoc.md)
after seeing the reversals. Wait until *all* the retained outcomes on
a tag are over. A common +20° rotation about y still moves past mean
pitch by over 5° in 44 of 52 cases across all three dates. Taking the
union across directions, the frequency selected by the best fit changes
in 50 cases at 20° and 32 at 5°. Hold each original frequency fixed when
refitting the changed past. Reversal counts for P drop from 26 to 6
at 20° and from 7 to zero at 5°. Choosing the frequency anew accounts
for much of the sensitivity of P.

A [separate reconstruction](../../experiments/prior-orientation/README.md#independent-paired-reconstruction-and-sign-check)
refit the original #2647 dive model for the three tags. It reproduced
the 52 cases and both sets of sign counts. These are repaired intervals.
The #3797 sensitivity to gaps *between* repairs is a separate issue.

## What previous dives buy

[Prior](../../experiments/prior-orientation/prior.py) takes only the
published tag-frame acceleration, pressure and sampling rate. It
waits for the end of a deep dive **and** the last block needed to
estimate ascent speed. It admits the resulting direction only after
checks on fit and agreement between alternating sections. It averages
directions until a new one is at least 10° away, then resets. No
later assessment of the tag's position revises an earlier estimate.

On 15 tags (two extra views of the same dates), 93 readable dives
within attachment limits supplied an evaluation target. Fifteen had
no earlier direction. On the remaining 78, the prior mean misses the
next measured direction by 2.35° in the median and 15.22° at the 90th
percentile, against 2.63° and 14.99° using only the latest direction.
Both miss by at least 15° eight times. Dropping each date gives
5–8 such misses and prior-mean medians of 2.25–2.61°. The comparator
is another pressure estimate. Accuracy against a true body axis is
unknown. A slide after the last dive can defeat both rules.

Of the 1,789 marked windows **485 lack a completed readable dive**
at click one, including all 52 paired witnesses. Every other window has
enough earlier calm blocks to orient the up axis. Coverage is uneven.
One tag, sw15_061b, supplies 812 of the 1,304 available windows. For
comparison only, use #2647's 5.6° inclination learned retrospectively.
Among the 543 windows in an active repair, 412 have a prior estimate.
Against the retrospective version, median absolute differences in
past mean / P / Y are 1.40° / 0.12° / 0.13° there, with 100 / 101 / 95
above the same margins. With zero inclination they are 4.64° / 0.73° /
0.67°. These contrasts mix changes of calibration method, age of the
estimate, and access to later data. Only the paired test isolates
dependence on later data.

## When is even the sign secure?

In a [post hoc extension](../../experiments/prior-orientation/cone.md)
let the unknown forward axis be fixed throughout the outcome and
within 15° of the prefix estimate with the 5.6° convention. Of the
1,304 available windows, **706 retain a strict sign** (387 positive,
319 negative). In **558** we can exhibit two allowed axes giving
opposite signs on identical samples. The other 40 remain unresolved
by these tests. Even at 5°, 213 permit both signs. Dropping 061b
leaves 208 certified and 265 ambiguous among 492 at 15°.

These angles are hypothetical tolerances. The test does not establish
that any chosen tolerance actually holds. It bounds the interpretation
of the recorded samples, without attributing a response to a call.

## How to use this

For a prospective movement predictor, [test](../../experiments/prior-orientation/README.md)
the whole computation by truncating the **sensor input**, including
the steps that select calibration intervals. Report hours or events
with no calibration. For a retrospective posture study keep the
correction and state the information it used. Retain the distinction
in the [listener tests](listener-summary.md) between knowing movement
before the call and detecting a change after it.

A practical next check is an independently measured mounting
orientation at deployment and after suspected slips, available before
the call. The files here already contain processed samples. Neither
the archive's event selection nor upstream processing is certified
as available online. Reused dates, overlapping windows and selected
views preclude a biological replication or translation-progress claim.
