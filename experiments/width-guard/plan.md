# Can a change of width reverse a timing test?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory design
and reused-data check

## A problem before interpreting the negative score

[#3372](https://github.com/DenisSergeevitch/whales2human/pull/3372)
swaps durations between codas with the same click count and receiver.
Its observed post-minus-pre coefficient was −.07848. A synthetic
diagnostic after that score, using no movement values, exposed a sign
error one could make in interpreting that coefficient. A log dip of
one unit centered three seconds after the true ending adds +1 if
it lasts 2 s, only +.02761 at 1 s and **−.30809** at 3 s. This is
a property of the contrast, even without noise or clipping. It cannot
tell us that a whale accelerated.

Try to repair the measurement. Can we certify a positive coefficient
for a slowdown after **either** coda, even when each target chooses
its own center and width? Require exact cancellation of arbitrary
common timing, individual levels and slopes, arbitrary amplitudes
and widths at the first click and variable amplitudes at an ending
predicted from tempo. Test the price in lost comparisons and
sensitivity. Then check the observed directional prediction with
the protected contrast. No score of this new contrast before the plan.

[T-429](../../theories/current/stillness.md) found a dip after and
before the first click. [#3370](https://github.com/DenisSergeevitch/whales2human/pull/3370)
tests the timing of a return against its recent frequency.
[#2818](../../theories/current/which-no.md) warns that a failed test
may be insensitive. Here the cue is the last marked click of a
non-wearer coda and the potential listener the wearer. This is
retrospective. We use complete calls, future labels, a previously
selected sample and movement on both sides of the cue. Source,
hearing, stopping decisions and causal effects remain unknown.
All dates were used before. No new forecasts or progress claim.

This is a methodological follow-up for the [movement guide](../../theories/current/listener-summary.md).
The [original directional test](https://github.com/DenisSergeevitch/whales2human/pull/3372)
and its three transfer coefficients were known before this study.
Use the full selection of that plan without tuning any cuts.

## Lock the data and the movement measure to #3372

Use the [exact selection and shifts](https://github.com/weals-theater/whales2human/blob/928192a4e7757ed65a1219b9bda1db5952493723/experiments/end-swap/plan.md) of #3372,
including the membership of [T-429](../stillness-plan.md) predictions
1 and 3 from its two original readers and all [hashes](../heard-call.sha256).
Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment),
Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture),
Dominica Sperm Whale Project. The two-reader hash must equal the
one in #3372. Of 599 calls exclude three with invalid gaps. Keep
all 14,593 unordered pairs of same receiver, same click count n,
starts ≥10 s apart, giving 551 distinct targets. Stop if the replay
differs. Order events by S19A Tag, TsTo in decimal seconds, integer
line counting the header as one. Put the earlier event first.


Use exact event duration d from the positive printed gaps and the
pace rival p = min(3,(n−1) ICI1), given the final click count.
Use the original s=TsTo clock, index floor(10s), tag-frame magnetic
vectors at 10 Hz, linearly interpolated from 12.5 Hz on 134a.
[The April correction](../../theories/current/coda-clock.md)
keeps this coda-to-own-sensor join unshifted. For k=1.5,1.6,…,7.5 s,
Y+ and Y− are natural log(1 + degrees between vectors half a second
to either side of +k or −k). Use the arctangent of cross-product
length against dot product. Let Y=Y+−Y−. This uses the wearer's
own reflected history. A tag rotating about the magnetic field
would be missed. Check A in place of M. Angular change can also
reflect movement of the attached device.

## Guarantee before scoring

Let h(a,b) be the 61 overlap lengths of [a,b] with each one-second
window [k−.5,k+.5]. For event i allow any pulse with

    1 ≤ b−a ≤ 3
    2.85 ≤ (a+b)/2 − d_i ≤ 3.15 .

The center range covers ±1.5 samples. It is an assumed response
model, not a calibration. Keep the two nuisance columns 1 and k.
The full protection also includes h(3−q/2,3+q/2) at each
q=1,1.2,…,3 and h(p+2,p+4) for each arm's p.

For each pair i,j find a 61-vector w of one-norm at most one,
orthogonal to all the nuisance columns. Maximize the common floor g
subject to

    w · h_i ≥ g     for every permitted interval on i
   −w · h_j ≥ g     for every permitted interval on j.

If two permitted sets intersect, the shared waveform forces g ≤ 0.
The same holds if either set includes a protected nuisance. These
impossibilities count as zero and can be skipped analytically.
In particular, |d_i−d_j| ≤ .30 is fatal and so is an event
duration within .15 inclusive of either p under tempo protection.

**A finite check protects the continuum.** Draw the lines a or b
equal to each k−.5 or k+.5, and the four boundary lines above.
Retain every intersection inside the closed polygon. In each cell
each overlap is affine in a and b because it is a difference of
two clipped ramps. A linear combination therefore takes its minimum
at a vertex. The same proof for a pulse centered at 3 shows that
the eleven onset columns span every width in [1,3], since their
breakpoints are spaced by .2 s.


For reproducibility use SciPy 1.17.0 linprog highs-ds, presolve on,
primal and dual feasibility tolerances 1e−9, other defaults, one
thread. Use nonnegative variables w+, then w−, then g. Minimize −g.
Set w=w+−w− in each equality, in the column order above. Order
inequalities first by arm i then j, within arm by increasing (a,b)
after deduplicating vertex coordinates in decimal seconds. Write each
as g minus signed gain ≤0, followed by sum of w+ and w− ≤1.
Exact ties use this solver's solution. Check and report any failures.
Do not silently remove an unsolved pair. Different optimal filters
can give different noisy scores.

Recheck the inequalities on all vertices. Require absolute nuisance
residuals ≤1e−7, one-norm ≤1+1e−7, and worst gain within 1e−7 of
the optimum. Use m = worst gain minus 1e−8 for numerical slack.
Retain only m ≥ .0001. This positive floor is a numerical criterion,
not evidence of practical power. Verify worst gains independently,
including interior fractional widths and centers.

**Score.** For each date h let n_h be the number of retained pairs.
For each retained pair add m w·(Y_j−Y_i)/n_h to the numerator and
2 m²/n_h to the denominator. Divide sums over dates. A pulse subtracted
from Y+ on i or j with amplitudes u_i,u_j ≥0 adds at least

    m² (u_i+u_j) / n_h

to the numerator. This holds even if only one coda gets a response
and the two shapes differ arbitrarily inside the specified class.
Hence the coefficient gains at least one for unit dips everywhere.
For any responding subset, give the lower bound by summing its
incident pair weights and dividing by the denominator. Strict
positivity on the retained set says nothing about excluded events,
clipped responses or actual noise. Any effect already in Y− can
subtract from this gain. A program at the first click which knows
the exact duration could still imitate the endpoint.


## Price, observations and decision

Solve in this order of protection, without choosing the best score.

1. Levels and slopes only.
2. Add all eleven onset columns.
3. Add both pace columns. This is **primary**.

For each report retained pairs, targets, dates, linked groups,
median certified margin and total 2m² weighted with the **original**
pair counts per date for a common cost comparison. Count exclusions
in order of intersecting sets, included onset, included pace,
then inadequate margin. In the primary score use the retained
denominator above. Report the minimum additive effect over all
independent event shapes from each target's signed, summed weights,
then the minimum with only half the targets responding (round up,
choose the smallest contributions). Also give the score noise scale
under independent unit variance per event and k of Y, the norm of
the collapsed weights divided by the score denominator. No such
independence is assumed in the data.

Require primary support of ≥100 distinct targets, five original
linked-date groups and nonzero denominator after each date deletion.
Otherwise report description and calibration only. With no retained
pair stop and report failure of the proposed protection on this
archive. The prediction is a **positive** primary coefficient,
positive post alone, one-sided linked-group sign tail ≤.05 on the
primary numerator and positive primary after deleting each date.
Use all sign assignments, including ties within 1e−10 and the observed
one. Keep the seven original groups of #3372, omitting empty ones.
This assumes group symmetry for a reference, not random assignment.
Show contributions by date, same REC and Bout restriction and A
check without giving them votes. To restrict, reuse the protected
weights and renormalize by remaining pair counts per date.

Repeat at common shifts from −1 to +1 s every tenth and give the
minimum and maximum under one such shift per tag chosen separately.
A sign that can reverse on this grid is clock-sensitive. Do not
choose a shift. The center tolerance in the model does not repair
arbitrary sensor-clock or posture errors.


## Independent controls

First check the guaranteed response without noise or clipping. Plant
unit dips on all targets separately at the adverse shapes specified
above. Break a tie by the first vertex. Require coefficient ≥1−1e−7.
At one independently adversarial vertex per arm, check every retained
pair's own floor. Use additional synthetic tests with 100 non-grid
width and center draws per retained pair, common shapes, independent
trends, arbitrary amplitudes of onset and tempo nuisances. Compact
checks on purely synthetic pairs must include obvious overlap and
tempo impossibilities. Any violation over 1e−7 of a claimed bound
invalidates the certificate. Report gains on the full product grid
of widths 1, 1.37, 2, 2.63, 3 and center offsets −.15, −.073, 0,
+.081 and +.15 s. Also stress the class outside its terms at widths
.8 and 3.2 with offsets −.35 and +.35 s.

For a noisy calibration use 1,024 replicates with default_rng(3372).
Keep only targets incident to a retained primary pair. In each
replicate by alphabetical S19A tag, circularly reassign the complete
paired Y+ and Y− traces in (s,line) order by one uniform integer
1 to N−1 inclusive (positive np.roll). Then draw three independent
uniform [0,1) vectors in this same event order for response selection,
width 1+2u and center offset .30u−.15, respectively. Share these
draws across conditions. This disrupts the duration assignment
but can retain local dependence. It tests a score on selected
traces, not the full call-selection process or a biological null.

Count passes of the four directional and group criteria above.
If support fails still report that conditional count as a diagnostic
and explicitly withhold any positive decision. Subtract pulses
from reassigned post log profiles and clip at zero.

- No injection.
- Amplitudes .1, .3, .7 and 1.4 log units in all targets or those
  with first uniform draw <.5. For each use three scenarios — exactly
  2 s at the nominal center, both width and center random as above,
  and every target's worst noiseless shape. Reference is .3 on
  half with random shape. Add the strongest setting in all events
  with fixed noninteger (width, offset) of (1.37, −.073) and
  (2.63, +.081).

- For false endings set amplitude to log(2) times min(1,d/1.5),
  then its complement in log(2). Use each with the following
  pulses — onset centered at 3 s with random width, nominal two
  seconds at p+3, random width centered at 3.35 s, and two
  seconds centered three seconds after min(3,(n−1) times the
  mean of the first n−2 gaps). The last two challenge model
  misspecification.
- Reverse timing by placing the nominal two-second pulse of .7
  in every pre profile instead of post. Clip as above.

A setting with less than 80% recovery is insensitive. Do not call
a positive score endpoint-specific if no-change or any false-ending
control exceeds 10% or tag-wise shifts permit the opposite sign.
Whatever the result, report failures. A mathematical sign guarantee
does not imply useful sensitivity, and a low detection fraction
does not prove absence of a response.
