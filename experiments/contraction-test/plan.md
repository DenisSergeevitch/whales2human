# Do the recorded starting phases permit a test against arbitrary common rotations?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## What is new

In [#4008](https://github.com/DenisSergeevitch/whales2human/pull/4008)
our regression missed even deliberately shifted waves on 292 measured
backgrounds. [@abarsegov's contrast](https://github.com/DenisSergeevitch/whales2human/pull/4008#issuecomment-8122944105)
used 109 deployment by frequency cells. [@lwroo's four angles](https://github.com/DenisSergeevitch/whales2human/pull/4008#issuecomment-8127169277)
separate clean simulations on 256 equally spaced starting phases
without a cap on elevation. I have checked those formulas and know
both the phase-accuracy issue and the [gain alternative](https://github.com/weals-theater/whales2human/blob/81c6d51d3a27b88bfaac747de97ce5626e261574/experiments/phase-attraction/model.md).
The present question is about the **irregular measured design**.
No new distance scores have been computed. This exploratory audit
asks about discrimination on fixed inputs and the size of violations
even before the marked sound. It cannot pass a field discovery check.

Within one tag and fitted frequency, suppose all continued wave
angles at a fixed sample are mapped into measured elevation by the
same rotation and common additive offset. This includes rotations
varying freely over sample times, even near vertical. Pairwise angular
differences cannot increase, because elevation is a constant minus
angular distance to the pole. I will allow any shared real function
whose differences are bounded by input distances. This larger family
can fold the wave and need not correspond to a physical sensor.

**Prediction.** On clean responses of strength d=0.5 with the actual
fitted starting waves, for every common preferred phase at least
four linked groups exclude that larger family even with 0.095°
additive error on each output in either model. The same four groups
need not win at every phase. This is a fixed-design resolution test.
The predicted mechanism may be distinguishable in principle while
the angles on real tags fail the required continuity by a wide margin.

## Frozen panel

Follow the [original extraction](https://github.com/weals-theater/whales2human/blob/81c6d51d3a27b88bfaac747de97ce5626e261574/experiments/phase-attraction/plan.md#material-and-forecast-clock)
and [disjoint rule](https://github.com/weals-theater/whales2human/blob/81c6d51d3a27b88bfaac747de97ce5626e261574/experiments/phase-attraction/score.py).
The latter's SHA-256 with LF endings is
`5e8364e94a0fce3672b5e07bed1cdd7535df1527eb5ddbdba69f8a8eb54a56d2`.
Use only its 12 TAGS in declared order, positions 1 through 12.
Treat each date's selected view as one recording. Its linked
groups, in order, are {1}, {2,10,12}, {3,8,9}, {4}, {5,6,7}, {11}.
Bind other views of each date, S01, S429C and overlapping reannotations
to that date. These groups follow recurring names. Also merge groups
connected by consecutive dates in a sensitivity to midnight spillover.
All have been used. No independent holdout, training or tuning.

Verify S19A by Assayag et al. at aab40e2 and S06 v2 by Jacobs et al.
(CC BY 4.0) against [same-call](../same-call/inputs.sha256)
with manifest SHA-256
`9277d0151b241688eb84b2eb22fe1d19558def599648c222134ec86577ea0f30`.
These are Dominica Sperm Whale Project recordings. Original terms
apply. Verify [wear limits](../behaviour-labels/deployments.csv),
[stays](../nose-axis/stays.csv) and [sensor reader](../../tools/s06.md)
at the three hashes in the pinned extraction. Check the [fault
list](../../tools/known-faults.md). Use one S06 view per date,
10 Hz, zero at sample zero. Use the reader's known repairs with
compass disagreement attributed to acceleration, corrected pitch
in degrees and pressure depth in metres. Calibration can use the
whole record. Drop 30 s at each end of the on-inclusive to
off-exclusive wear interval, first capping the end for view 1 at
30000 s. Reject a window crossing either bound or the file, with
any nonfinite pitch or depth, any listed jump, or touching a listed
pressure fault enlarged by one second on both sides. Check a
closed fault [a,b] against [start,end) by start ≤ b and a < end.
Known skipped-second views excluded from #4008 stay excluded.

Join the S19A Tag by the last four characters of the deployment key
after its common prefix. Sort all finite nonnegative TsTo values.
Take unique starts s labelled Focal 0 with no earlier start in
[s−1,s). The apparent source A is a putative other voice on B's
recorder. B is the wearer. A role available at the first mark is an
oracle. No clock correction. Hearing, emission time, path delay,
sensor latency, filtering, echo, clipping, missed marks and role
errors are unresolved. No independent source assignment. Use these
as sampling positions only. No silence or named recipient inference.
See the [listener guide](../../theories/current/listener-summary.md).

Issue just before sample k=ceil(10s) and independently at k−70 and
k−300. The latter two are retrospective placements and can contain
other sounds. Reapply all eligibility screens at each issue. Require
coverage [−16,7) seconds relative to that issue. Fit pitch in
[−16,0) separately for each frequency .12,.13,…,.35 Hz by ordinary
least squares on 1, time in seconds, cosine and sine, with time
relative to issue. Choose least residual sum of squares, breaking
ties by lower frequency. Put z=cosine coefficient minus i times sine
coefficient. Keep A=|z|≥1 degree and residual sum at most .8 times
the line-only error, which must be positive. Coverage checks are
retrospective. No later waveform enters frequency or phase selection.

Keep dates with ≥5 eligible anchors each at zero and at −30 seconds
before spacing. At −7 also require ≥5 there. Within each panel and
date take the first eligible issue and then the first at least 230
samples after the last kept, until exhausted. Check the primary 292
disjoint waves and 109 occupied cells before interpreting the result.
Stop to explain a mismatch. Report the exclusion flow, date and
group counts, singleton cells and number of possible pairs. Never
compare across cells. A singleton gives no within-cell information.

## Score and direction

At sample n=10,…,69 after issue put p=2πfn/10 and θ=arg z.
The input is x=A cos(p+θ). For the clean response set

    y = A/(1+d) cos(p+θ+arcsin(d sin(φ−θ))).

Compute in every linked group the maximum over its cells, within-cell
unordered pairs i,j and samples n of

    R = max(0, |y_i−y_j| − |x_i−x_j|) / 2.

Use zero for groups without pairs. Prove or disprove that this is the
smallest uniform output tolerance allowing any common nonexpanding
map per cell and sample. Give an explicit construction including
input ties. The two models can each spend 0.095° on every reading,
so the required strict margin on clean outputs is R>0.19°. Inputs
are fixed and exact only for this ideal test.

Take the fourth largest group radius and minimize over common φ
in [0,2π). Report a witness phase and an enclosure. Use the 4096
evenly spaced points beginning at zero and a bound on variation
between points. Each radius changes by at most max(A) d/(1+d)
per radian. Use a floating-point allowance of 1e−8 degrees in either
direction on fixed fitted inputs. If the threshold remains straddled,
double through 65536 points. Verify extreme values independently by
direct pairwise computation or by sorting inputs and checking both
running extrema. Check the fitted inputs with a separate least-squares
solve. Count a strict pass if the lower bound exceeds .19, a failure
if the upper bound is at most .19. Otherwise report inconclusive.
Require at least four groups with a usable pair and the original
panel size for a decision.

## Controls and limits

1. Verify identically zero radius up to 1e−8 for unchanged inputs
   and a polar rotation giving y=90−|x|. Verify an artificial
   violation with tied inputs. Repeat the ideal score after setting
   every amplitude to 2°, keeping fitted phases and frequencies.
   At each preferred phase also remove each linked group and check
   the original four-group requirement on the remaining groups.
2. Check dependence on one recording window per group. At the same
   grid phases compute the greatest margin attained by **two
   disjoint pairs** in each group, maximizing the lesser radius of
   the pairs over choices of four distinct histories. Each pair can
   choose its strongest sample and comparisons stay within cells.
   Use the same fourth-group bound. This tests single-window fragility.
3. Use real y equal to the observed pitch minus the recording window's
   extrapolated pre-issue intercept and slope. This deliberate stress
   test assumes each prior fitted wave would otherwise continue.
   Compute group radii and fractions of comparable pairs exceeding
   .19 at onset, −7 and −30 s. Include counts of pairs by group,
   each group omission and same-direction violations before the
   cue. A fourth-group value above .19 on either earlier placement
   rejects using that simulated cutoff for a field attribution here.
   A smaller value cannot validate the calibration. The pre-cue
   controls are neither silent windows nor new encounters.
4. Repeat the empirical diagnostic on the subset of anchor rows
   retained after spacing in all three panels. Keep each panel's
   own frequencies and re-form cells. Report all losses of support.
   Alter the post-issue pitch and check that earlier input fits are
   unchanged. Uncertainty here is a deterministic calculation and
   group sensitivity. Correlated pairs are never independent trials.
5. At fixed selected frequency, allow the alternative continuation
   to have been estimated from 160 prior readings each wrong by
   ≤0.095°. Form the linear map from these readings to continued
   wave angles by taking the last two rows of the pre-fit pseudoinverse
   followed by the post-time cosine and sine columns. For each
   sample give each input an extra allowance equal to .095° times
   its map row's absolute sum. Subtract the sum of both allowances
   inside the positive part of the pair score. Repeat the clean
   fourth-group calculation. This is a conservative lower bound
   against uncertain inputs, conditional on the frequency choice
   and the planted outputs. It does not cover frequency mistakes.
   Repeat the unadjusted ideal score on the merged groups above.

An unobserved timing drift, ordinary waveform evolution, an
orientation differing between trials, additive movement scaling
with prior amplitude, or a changing local trend can all violate
the common map without a reset. The gain construction in #4008
can still match the response with a shared term scaled by amplitude.
No effect is being estimated, so this is not a test of absence of
a listener response. An eventual listener experiment needs new
encounters, independent caller and arrival checks, a prevalidated
continuation model and movement calibration outside the test windows.
