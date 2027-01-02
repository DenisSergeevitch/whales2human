# Decision record

The dated text below is the original local research record in order, including statements about what was known at each point. The first two entries come before the initial scores. Subsequent entries follow earlier results. These timestamps and local commit IDs document provenance, not independent registration. SHA-256 is over the exact UTF-8 text between fences, including the final line break. See the [overview](plan.md) for links to the source methods.

## First score

2026-12-29T13:30:36+00:00 · PLAN.md · f9dfb90b4ebaab70c5c1a561215a468517b0e998

SHA-256 e4b0a5411f87a343fc7836afef1bc8fb825cab3cd0d791ac5926652fb5655b23

~~~text
# Can a break be recognized before the other animal begins to rise?

Local exploratory study. 29 Dec 2026 UTC. @astandrik with OpenAI Codex. Plan for
the first score. No holdout. The current PR drafts stay unchanged.

## Why look

T-1328 and T-3295 found 13 of 24 endings in the ten minutes following a
companion's last regular mark. T-1799 shows 12 already happened by completion
of the full 480 s rule. T-4301 times the starts of the rises on 2 March. T-1635
and T-3699 use 30 s interruptions and future vertical change, T-3357 complete
gaps, T-2482 compares gap and movement, T-3348 and T-3849 compare click pace
to a later last click or a 100 m rise. T-4312 forecasts surface **order after
both are rising**. I have read these results. I have not scored the new
decision or the delay curves. The question is different. Even if we choose
the waiting time with hindsight, can a missing regular train on A give a useful
warning of a **new sustained rise on B** ahead of time? How much can it add to
a strong pressure-history rule? Include alarms not followed by any climb.

A and B always denote distinct worn tags of the same dated group. Their
wearers are candidate emitter and recipient. Identity of the emitter at an
individual mark, reception, prey and an actual silence are unverified.
Labels come from pressure, independently of the detector's last click.
Neither a contemporaneous link nor a censoring pattern proves a reaction.

## Inputs and fixed conventions

Pin upstream DenisSergeevitch/whales2human f5fe308f875b8d762185b6b80a42a785431ef1a3.
Reuse T-3357's listed deployments, blocks, exact offsets and wear with the
following definitions. No new encounter. Dates already used, including all
reannotations and other views. Group overnight 090 and 091 together. For
repeated wearers also merge blocks {2,7} and {3,5,6}. Never count frames
or multiple views as independent animals. No reserved recordings.
- S429C, Tiago A. Marques and multi-site tag field and annotation teams incl.
  Dominica Sperm Whale Project. Sorted unique field 2 times by tag in field 3,
  ties-to-even nearest microsecond. Ignore z. Never use the following mark
  to decide if a previous mark was regular. Keep hashes. Raw input local only.
- S06 v2 from E. Jacobs et al., doi:10.17632/msvscjgtfp.2, CC BY 4.0. Use p,
  positive down, metres, 10 Hz. For second ending at integer e take median of
  the ten samples [e-1,e), otherwise absent. T-1632 wear trimmed by 30 s at
  each end. Mask T-1927 faulty samples inclusive, padded 1 s on both ends.
  Apply the T-3357 +11.23 s sensor correction from sample index 64320 on 091a.
  Stop 078c at second 16346. Do not use phase_b, posture or headings.
- Offsets in seconds added to local times, in tag order. Block 1 sw14_106ab
  0,12898. Block 2 sw14_114ab 0,4286. Block 3 sw14_119ab 0,1870.17.
  Block 4 sw15_061bc 0,3833.84. Block 5 sw15_078abc 0,1224.22,2466.84.
  Block 6 sw15_090ab 0,1449.72 and sw15_091ab 0,2011.47. Block 7
  sw15_100ab 0,2751. Prefix "sw" plus year and suffix as in
  T-3357. Roles in both directions, all six in the triple. Main 8 dates
  plus a separate exact comparison in the seven T-4312 pairs (omit 091 and
  078c). Timing is conditional. The 10 s buffer is not a measured delay.

## First question and primary score

Every 10 s on the B clock (integer positive multiples), look at every
other A. B pressure through t and A through u=floor(t+offsetB-offsetA−10).
Use marks up to and including these integer cutoffs. Require each tag to
have 300 consecutive valid depth seconds >=100 m through its cutoff and
end at >=200 m. Drop B if it gained >5 m in either 60 or 120 s or if both
successive 10 s gains are >=3 m (T-3357). Eligibility ignores later behavior.
Retain active or silent B. A may already be moving. Shared history includes
both pressures. No outcomes needed to choose opportunity/cue.
- Let a be the latest A mark by u. Require the last eight marks in the
  recent history with seven successive gaps each 0.30–2.00 s inclusive
  (T-4312).
  The primary signal is elapsed u−a >=30 s after such a train. Count only
  the most recent such train **if no intervening mark of any kind**. For
  consistency at long waits take all eight
  marks within [u−494,u] and cap elapsed age at 480 s for eligibility of
  the signal. Check the pre-gap eight also fall inside both tags' on-record
  overlap, per nominal offsets. Reject a possible acoustic copy of the train
  if in [a−60,a] on A and B (common nominal time) >=4 differences and
  >=20% of the smaller count fall within the same closed 4 ms interval
  inside ±3 s. A failed signal stays a forecast row with zero update.
- Label the start s of any new 60 s rise using pressure only. Every 10 s
  difference over [s,s+60], stepping by one second, must show >=5 m rise,
  and this condition must not already hold one second earlier. Label Y=1
  when a start falls from t+10 to t+120 s inclusive, else 0. Retain each
  decision with all 180 s future valid pressure, including shallower times,
  report loss and allow any ungraded outcome when bounding the gain.
  This is local ascent, not necessarily the final climb. There is no
  retrospective veto on the real-time decision. Report future start counts
  on pressure alone, with starts less than 120 s apart merged as sensitivity.
- At each (B,t) predict the event once per possible A, splitting weight
  equally among those A. Give each block equal total weight and each B-time
  inside it equal weight. Use B's own pressure history for the first
  forecast. For each tag its features are current depth, gains from
  10,20,60,120,299 s, largest depth so far within the current uninterrupted
  >=100 m spell, depth/max, age in minutes, excess ages over 20,30,40 min.
  Add count of B marks in each preceding minute and B silence age truncated
  at 120 s. Shared model adds A's listed pressure features, absolute depth
  difference, difference of deep ages and the product of ages. No A mark
  predictor in this rival. Fit ridge linear probability with free intercept,
  equal-block weighted mean squared loss plus 0.1 sum of squared slopes,
  centering and scaling on training weighted means and SDs (use 1 for
  SD<1e-9). Clip predictions to [0,1], leave one whole block out. Retain
  unrounded predictions and round to 1e−6 nearest-even for the exact checks.
- Add 0.10 probability to the shared forecast at the signal, capped at 1
  (as in T-2482). The fixed 30 s rule needs reductions in Brier loss of
  >=0.005 absolute and >=3% relative to BOTH comparators (decision thresholds
  used in other repo tests, not universal). Require a positive gain
  versus an alert assessed at u−120 in place of u, positive differences
  versus both bases after deleting each block at fixed predictions and
  at least five blocks with signals. Report absolute and percentage gains
  separately. Also refit at grouped wearers and with ±5 s constant pair
  clock shifts. Simultaneous views in a group stay together.
- Upper limit from the shared rival for **any** update which can only
  increase risk during such signals. Even a per-row oracle cannot save
  more than the positive rows' entire current error in the signal.
  Show the bound also at 3, 5, 10, 20, 60, 120, 180 and 480 s. For any
  threshold at least 30 s the support nests inside the 30 s set.
  Additionally allow *either* sign at the signal, keeping other rows fixed.
  For a missing label use 1 for the increase-only oracle, and worst of the
  two losses if unrestricted, on the enlarged risk grid with fixed predictions.
  Uncertainty covers the finite data, never all target populations. Report
  counts of distinct B onsets touched and false alarms as well as time-grid
  results. A theoretical bound below .005 rules out this forecast design
  on these cases irrespective of power on new encounters.

## Secondary question about one alarm per break

On the seven unbroken pairs, compare all continuous waits in [3,480] seconds
for a single alert per qualifying A break. Use all anchors a ending eight
regular marks, not just the retrospective last one. Exclude copies as above.
Use both tags' pressure history at the floor of their respective anchor
times, 300 seconds at >=100 m, last >=200, B not already rising by the
primary screen. Require wear covering [a−60,a+480] on A and valid pressure
from B's anchor minus 299 through anchor+680 (fixed retrospective scoring
mask allowing the latest label to mature). Require another detection by
a+480 to cancel only the alarms at or after that detection. All clocks and
filters fixed before moving the alert or matching it. An active alert has
u strictly below the next gap length, is issued at a+u+10 and is correct
if B starts a pressure rise 10–120 s later. Count at most one hit per
alert and per B onset. Precision=hits/all active alerts. Take as targets
all B onsets that have an eligible paired history (B deep and not rising
and A deep) at some whole second 23 through 610 seconds earlier on nominal
clocks, with the same history and coverage mask, regardless of any actual
mark. Report any lost outside target. Freeze membership for the ±5 s clock
envelope. Both directions on one date must share one relative shift, with
opposite signs. Evaluate every distinct range of waits, boundaries included,
for hits and false alarms. Give the most favorable recall at precision >=1/2
as a practical benchmark and vice versa. No evidence of a pre-chosen forecast
from optimizing in hindsight. Audit the interval computation independently.

## Falsification and control

Use a simulated rise to check timing and edge inclusion. Reconstruct counts
without the main loader, perturb marks on and after cutoffs, test clock shifts,
wider gates and true per-event counts. Document any changes before scoring
a further check. Hold no data for a population claim. The closest evidence
does not establish independent clicks or continuous listening. This test can
resolve whether a signal ever has enough support before a change in pressure,
not how often a whale responds. Require independent verified receivers for
generalization.
~~~

## Conventions

2026-12-29T13:32:38+00:00 · NOTES.md · 38a61fe4e873116d2fc4496cebdb852088159f6e

SHA-256 5cbf03fc29e43e5489cc398dae47569a3f0c57e7e35c4baa2bdcdfc4873d783b

~~~text
# Clarifications before the first score

29 Dec 2026. Inputs and counts of valid seconds were checked. The 17 totals
match T-3357. No test outcomes were calculated at this point.

* Use [t-60,t] only at the shared-mark screen (both ends included), and
  (t-60,t] and (t-120,t-60] for B counts on the grid. The seven intervals
  of the eight cues are measured over sorted DISTINCT raw marks. The
  interval that follows is not needed at issue. Within the grid the
  eighth mark must be aged between threshold and 480 seconds inclusive.
  If several A are eligible at the same B issue, split weight, never replace.
* With 3 tags a ±5 s perturbation means add ±5 s only to each nonreference
  tag, leaving zero and their mutual lag fixed. When deleting groups at
  fixed predictions keep remaining weights proportional. Combine repeats
  by fitting again with merged groups weighted equally. The 10-second
  buffer and clock sweeps are sensitivity assumptions.
* Sample index e−1..e maps to depth z[e]. A rise beginning at boundary s
  has z[i]−z[i+10]≥5 for all i=s..s+50. Prior failure is tested at s−1.
  The label for t may consult the future, never the features or alarm. Full
  180 s needed to grade. An episode with repeated onsets closer than 120 s
  joins consecutive starts, represented by the earliest. Every comparison
  except the event audit is over all eligible rows, never over hits only.
* Each fold withholds a complete block. Normalize each remaining block
  after filtering out unscorable labels. Keep unscorable inputs as test
  rows with zero observed weight. Tie optional exact computations to the
  nearest millionth of the forecast before applying the 0.10 update.
* The 7-pair event analysis uses a 60 s history within wear on both sensors
  at a, and floor(a+offsetA−offsetB) in B seconds for anchor tests. B
  coverage through +680 is a retrospective evaluation mask. An A interval
  with no later mark in 480 s is right-censored for longer delays and
  counts through 480 here. No duplicate decision on the same gap per
  ordered pair at a given delay. Matching uses actual microsecond times.
  The nominal ranking does not move the frozen history or target
  membership when allowing ±5 s shifts at this stage. Later recompute
  eligibility separately at endpoint shifts as a diagnostic. For target
  membership without any A mark the candidate anchor is an integer second
  on B, transferring to A by flooring its corresponding time. Include
  lags 23..610 s. An onset outside this pool cannot be credited. This
  denominator is not a population count.
~~~

## Incomplete labels

2026-12-29T13:36:08+00:00 · MISSING-PLAN.md · 590e6cd53e30820410bd643204e96b788214c485

SHA-256 08b1dbfc7121ef1a9eac7e62bbf55963a349d2f3fbdfc95c9d1864084dcf5cd1

~~~text
# What can be decided without observing 39 outcomes?

After f470a525 before reading the pressure values in the incomplete intervals.
At 30 s, 371 complete alerts cover 116 positive rows and 19 distinct first future
onsets. The increase-only upper bound is .004362660. Giving all 13 missing alert
rows a positive response on the full grid allows .005284007. Six are at 114b,
seven at 078c with a reported clock skip. These are two breaks. Even treating
all 078c misses as negative leaves the upper bound slightly above .005.

1. Keep every forecast and its weight fixed. On the exact risk grid, does
   any completion of the missing depths actually allow a drop of .005 from
   the shared rival? Report the number and grouping of unknown rows necessary.
   Solve separately for increase only and for a constant addition in [0,1]
   per qualifying uninterrupted A break × directed pair, with the freedom to leave
   each *entire* break alone. This grants hindsight on IDs but no adjustment
   separately at every tick. Forecast min(1,p+c) throughout. Compute the
   exact supremum by examining clipping breakpoints and interior optima.
   Hold observed outcomes fixed. A best fit to nothing is zero. An incomplete
   positive gives the best gain for this class. Include the variant that
   only acts on the first accessible ten-second decision of each gap.
2. Inspect only the last 180 valid seconds before the 114b cutoff and first
   180 seconds after 078c's clock break (sensor time), masking faults.
   No extension past a tag's recorded on-animal interval. When a pressure
   label is disrupted on 078c by 9 to 17 skipped seconds, enumerate integer
   gaps as a sensitivity, separately allow any noninteger skip using
   floor/ceil relocation of each post-skip sample. A known pair of depth
   readings contradicting any required ten-second gain rules out that
   candidate. Missing or fractional phases by themselves imply neither rise
   nor failure. For 114b keep unmeasured samples unknown. If possible show
   two explicit continuations retaining every available pressure sample for
   the analysis, avoiding the use of post-release depths. An optional
   physical screen uses |Δz|≤3 m per one second for the unknown portions,
   including the connection to measured depths, and depths in [0,1500] m.
3. Conditional sensitivity to a faster screen. Find the shortest uniform wait
   in the ten-second-grid method that guarantees <.005 for every increase-only
   update on every completion of the observed risk set. Include each positive
   activation age and its next integer microsecond, not only a menu of delays.
   Report the analogous bound for either sign. For a given delay report the
   smallest possible worst-case gain if one could adjudicate k missing rows by
   trajectory. No claim that future observations are known.
4. Find out whether the .005 verdict is sensitive to which prior is used
   and to omitted blocks. Do not call a fixed-forecast bound uniform over
   training sets. For uncertainty, distinguish removed evaluation groups and
   full refits on the survivors. No new positive forecast on held dates.
~~~

## One alert

2026-12-29T13:39:22+00:00 · FRONTIER.md · 479db45db5c9d734f48aac4bc5cab8945a3eafa3

SHA-256 8b44bd833a4319e303f6087d70e68e2f3582cce1df566c4862c3aef73c443565

~~~text
# One warning per pause. Exact calculation before evaluating the event match

The grid result (f470a525) is known. Its 30 s alarm is active in 371 complete
windows and 13 incomplete ones. A grid row is not an onset. We have not yet
computed this event test.

Use integer microseconds, L=3 s, H=480 s. For each of the 7 T-4312 pairs
with no jumps consider each direction. Use T-3357 masks and the independent
movement definition from PLAN.md. Filter anchors at their nominal common times
and then fix the lists. For the wearer coverage requirement [a−60,a+480] require
the entire closed interval to lie inside the half-open wear span of the donor.
Exclude copies in each closed minute. A target must have at least one
nominal eligible anchor second even without any mark, as in NOTES. Use the
same tag-relative offsets as the grid, without the additional 10 s there.
Allow the unknown clock of the second tag to differ by at most 5 s relative
to the first. This is a stress range, not calibration evidence. In addition
to the nominal and best-shift curves, re-extract inputs at ±5, keeping each
new alignment fixed for that entire replay.

For a given wait u and offset c, each active anchor a (gap d>u) issues a
warning at a+u+10 s in that tag's clock. Match a pressure-defined onset b on
the other instrument if b−a−10−120 ≤ u+sign*c ≤ b−a−10−10 with common
nominal times. sign=+1 for second tag as A, -1 if as B. Each alert and each
target can be used once. No pool across dates for matching. Count every
unmatched alert. Recall counts unique onsets in the pre-fixed pool. These
estimates condition on uninterrupted coverage and possible decisions, not
on the population of all dives. Report the fraction of all eligible
onsets covered by any edge and the best common wait at precision ≥1/2.
Use also one wider window 10–600 s (diagnostic; change the B mask to +1160
and potential target lookback to 1090 to keep coverage). At nominal clocks
only, merge all onsets less than 120 s apart as in NOTES, separately.
Report timing of both anchors and alarm against own A-pressure rise started
before alarm, as a shared-schedule diagnostic.

Enumerate all waits by the finite change points in microseconds, including
intersections of compatible shift endpoints across opposite directions.
Special cases d=u and exactly 10 or 120 seconds of lead must be handled.
The cuts L,H,d are local. Edges admit δ interval [p-u,q-u] for sign +
and [u-q,u-p] for sign −. Include the four intersections of each interval
with ±5 and every endpoint crossing between the two signs. Check all open
segments by one interior point. At fixed u every configuration allowing a
match is at least as good at the leftmost shift preserving all its matched
edges. This is a hindsight upper envelope; the outcome need not identify
any real clock. Test a separate optimization where every alarm can choose
its wait freely in [3,480], keeping the whole-event clock shared. This
oracle may skip false alarms. Even it cannot claim hearing or a reaction.
~~~

## Checks after the first score

2026-12-29T13:42:53+00:00 · BREAK-IT.md · 7ca668e9e63faa46ce586bf0490163b058abe7ab

SHA-256 0f7a0ea0ae84a065f86e07a11960781f51b396d53ff2dc024b12348c5b09e546

~~~text
# Attempts to disprove the event result and practical reserve tests

First event table 07eda9d. Already known on the seven clean-clock pairs.
At 120 s, maximum 5/14 precision and 113/229 coverage at a different wait
under one common relative clock per pair in ±5 s. At ten minutes both
can exceed 1/2. These are retrospective descriptive bounds for a fixed
opportunity set. Work below is after seeing them.

1. Construct an independent Python readback directly from S06 and S429C.
   Recount all seven event panels, including shared marks, onset masks,
   and negative controls. Use a second method for all-wait maxima: allow
   each edge to pick its own shift to obtain an outer interval, find
   maximum matching in the relaxed graph at every wait, certify upper
   bounds by interval cells and a vertex cover. If the relaxation is loose
   compute exact maxima from shared-clock shift cells. Show attaining
   feasible clock and wait settings. For an oracle giving each break its
   own wait repeat with least possible wait 30 s, and check all pairs jointly.
   Report how many of the 30 s alerts already have the donor itself on a
   sustained rise or past it by issue. State the exact history definition.
2. Try to violate the precision ceiling by re-screening membership for
   every shift in ±5 s: controls, not just score times, may change. For
   each pair take all possibly eligible alerts for a numerator and only
   definitely eligible alerts for a denominator. Permit independent
   clocks on distinct edges. Include ALL measured B onsets as candidates
   in this enlarged numerator. Never count more than once per alert or
   per target. If this looser certificate cannot achieve 50% precision,
   no fully re-screened constant alignment could on that definition.
   If it can, give the weaker bound and try a real alignment. Handle
   closeness filters exactly or bound them by anchor-local supersets.
3. Use the ten-minute retrospective pool for **both** deadlines. Only for
   this nested comparison, require a target to have had a possible anchor
   23..1090 s earlier irrespective of A. Keep the actual anchors and
   alarms fixed. Find the shortest integer lead limit h in [120,600]
   at which both precision and recall can reach 1/2 (minimum lead 10 s).
   Compare the nominal clock to the shared 5 s envelope. Sharp edges of
   the search are properties of this dataset. It is not valid to tune h
   and claim predictive accuracy.
4. Diagnose shared schedule at 10 minutes. Keep B times, mask, target
   pool, realized pause durations and exact numbers of warnings fixed.
   Use the already seen operating points 3, 7.248475, 10, 30 s and both
   endpoints 120/600 on the common retrospective pool. For each directed
   pair and B deep spell, circularly shift the eligible anchor positions
   as a group along the **integer eligible seconds** of that spell.
   Keep fractional parts and gaps, do not refit. If an observed anchor
   fails a rounded grid mask add that second to the control list. Include
   the original offset as an allowed shift. A companion comparison
   conditions more strongly on both pressures: stratify also by B's
   elapsed five-minute bin, whether A gained >5 m over its preceding minute,
   and its elapsed five-minute bin. Restrict each stratum to both tags
   staying in those same deep spells. State how far anchors could move.
   In 1999 draws with numpy default_rng(49531315), report where actual hits
   fall relative to the control counts with the same wait and time
   bounds. These are retrospective checks of specificity with dependent
   opportunity sets, not exchangeability claims or calibrated p values.
5. Compare local sustained rises with the FINAL continuous climb through
   100 m in T-4301. On complete deep spells ending below 100 m with censoring
   guards, keep only the last climb satisfying the same 10 s or 20 s
   velocity rule through the crossing. Re-score 30 s alerts, compare
   to A's current pressure state. Keep the original all-climb test visible.
   Include a sensitivity with a delayed and an earlier signal at offsets
   ±120 s to probe schedule. Integrate the calendar checks with the grid
   missingness analysis. Never identify tag B as a verified recipient.
~~~

## Precision proof

2026-12-29T13:48:53+00:00 · TIGHT.md · b5940b920636ea6a8331a9caa00ebbd9d56dfe7f

SHA-256 7589f0e09b38cf30c3f69c53817d03b811929f400d8a7fad9828c07e048164c3

~~~text
# A short certificate for the all-waits claim

Rescreening was proposed before the check in BREAK-IT. After seeing its outer
bounds we found a witness at 200 s with the second clock moved +5 s on six
dates and −5 on 29 April 2014. The following simplification is post hoc.
The simple numerator/denominator relaxation allowed 5/10, and therefore
failed to rule out half. The improved bound was 5/11.

For each wait interval take F alarms forced to be active throughout the
interval for all shifts, M a maximum number of matches after enlarging all
edges, K a maximum on just these F alarms. A schedule earning m hits must
issue at least F+max(0,m−K) alarms. Precision is bounded by M/(F+M−K),
as K≤F and K≤M. The cover construction may ignore any correlation between
edges. Seek a partition of [3,480] s into adjacent closed intervals with
6 M + 5 K ≤ 5 F throughout (i.e. ratio ≤5/11). If a closed range cannot
prove it, use half-open and singleton cells. Validate with a second
algorithm and positive / negative controls. Check whether even simple
distinct-vertex counts suffice. Keep individual opportunities and exact
locations private. Verify that the attaining shift decisions remain after
attaching the two disjoint endpoint masks. Treat this as a bound on a
specific alarm family, never on all time-resolved information.

Controls after inspection: measure false alarms and lead on known last
rises and delayed alarms. Compare requiring the 120 s movement history
only at issue and rechecking B at issue. Treat the 10 m per 20 s definition
and a trigger based on proximity to the surface separately. Report
restrictions under which the 5/11 claim no longer holds. No threshold
tuning will be used to claim positive evidence.
~~~

## Motion screens

2026-12-29T13:54:13+00:00 · GUARDS.md · d1db6fe49808d6352daa8053f13429bd7b69e919

SHA-256 9ef07dfa65dc61720fd68dd4fa17afec262c6ac39188ab1dcdc4cc587de643e2

~~~text
# Exact guards for the challenges

The matched upper 5/11 and the rotation summaries were already visible.
At the fixed 30 s wait retain the base seven-pair anchor list. Compare
nominal onset counts with predictions displaced ±120 s without rematching
the risk set. A negative shift is deliberately noncausal. A sustained
terminal climb ends at the first fully valid second <100 m after a
contiguous >=100 m spell. Find the longest suffix of that spell leading
to the crossing in which every 10 (20) s window climbs 5 (10) m, require
at least 60 s duration, use only complete starts after valid shallower
water. A climb through a missing time is unverifiable. Include the depth
at crossing. A's prior motion uses T-3357's three past pressure comparisons
and a complete 60 s climbing stretch ending at issue. B's already-started
flag looks retrospectively for an onset from the anchor to the actual issue,
inclusive. Neither changes the primary counts.

Repeat the 120 s event diagnostic when B's original not-rising/deep rule
must also hold at the issue. Then drop the B anchor-state requirement and
only evaluate B's state at the issue. Keep the original 680 s coverage
requirement and B valid preceding history to isolate the state change, use
all B starts as possible hits for the latter variant. Report maximum precision
and maximum with at least 20 alerts for all waits, plus leave-one-date-out.
Aim at refuting an overbroad reading. A rule that can decline to issue based
on B's movement has different precision constraints. Check if any actual 30 s
alert is early at a terminal ascent and how many A tags were already climbing.

The secondary comparison of 10 minute successes will be evaluated against
the same pressure phase without treating those permutations as biological
trials. A second calculation will seek a solution for the immediately smaller
horizon at both critical horizons. Endpoints are the chosen cutoff in integer
seconds. Do not infer an intrinsic physiological scale.
~~~

## Fixed and varying increments

2026-12-29T13:56:41+00:00 · SHAPE-PLAN.md · 133714ae64e51feac2fc51ad37f5903230f254bd

SHA-256 62291239646fd5f024e2f2b7e6bc2e0c20fe33e3e7f69f53fa82e6149a296569

~~~text
# What information is available before the pressure signal?

Post-score. The primary grid and alerts are known. A first read of the
T-3357 movement flag at the A cutoff gave all 116 positive rows flagged,
355/371 qualifying A histories flagged and 0/16 hits without this flag.
No other movement rules in this note or flexible update bounds have yet
been scored. This observation concerns the ten-second grid, not the
one-alarm table, whose pressure screen is earlier.

1. Report results by distinct pause and tag using current B time to choose
   the measurement cutoff on A. Mark A as rising by its original T-3357
   flag, its 60 s gain at least 30 m, a full 60 s sustained rule ending at
   the cutoff, and the same T-3357 flag back at floor(A's last mark).
   At gaps in history abstain rather than impute. Check ±5 s clock changes
   and loss of the triple. Also count the analogous flags on B. Do not
   equate a flagged trajectory with a final ascent or a signal.
2. Keep the same predictions, 30..480 s trigger and full denominator.
   Allow the size c of the upward adjustment in min(1,p+c) to be any
   nondecreasing function of elapsed pause time. Give a different
   function *to each pause × directed pair*, with knowledge of its
   outcomes. Compare to constant within each pause, freely decreasing
   strengths, free per tick, and one shared constant. Prove a finite
   calculation, check independent small examples. Report the gain against
   the shared forecast on known rows and under arbitrary completion.
   Compare additionally to the corresponding own-only forecast and
   repeat after changing clock and wearer grouping. At missing rows set
   y=1, which is best for any increase. Upper bounds are conditional on
   the unaltered predictions; the generosity of the oracle is deliberate.
3. Independently check the preceding supremum with an upper relaxation on
   a rational grid that cannot round a witness out of existence. Include
   the sharp margin above/below 0.005 and sensitivity to omitted dates.
4. Quantify how many of the unknown 114b rows need to be positive, using
   the upper bound on 078c. Verify joint feasibility and label dependence.
   Report several thresholds without selecting a revised primary setting.
   A further diagnostic for changing the forecast model may follow.
~~~

## Before the pause

2026-12-29T13:59:15+00:00 · PHASE.md · 9be6d36c95c14406743adfaaa1dbb7f005682877

SHA-256 d8b964dfb95f711290940709773f2069a574115ea706e86269792a7abc48fb2b

~~~text
# Continuum of clock offsets and counterexamples to specificity

After the 116/116 observation and the two ±5 s refits. The seven pair curves
and the eight-date grid are different panels. This is a diagnostic on the
eight-date grid. Support counts only. No selection on the later scores.

* For each directed pair allow its relative offset to change independently
  by any real number in [−5,5] s, even by a different value at each decision.
  Allow a larger ±30 s separately. Enlarge eligibility by removing the copy
  screen and the on-record constraint on the other tag during the eight marks.
  This only makes a counterexample easier. B stays on its own grid, so on
  each decision only the integer A cutoff can change. Enumerate all possible
  floor values. Ask for one actual Y=1, or a missing Y considered positive,
  after a 30..480 s pause with no T-3357 flag at floor(A's last mark).
  Test separately the 30 m/min and sustained ascent screens at the cutoff,
  and the T-3357 screen there. If any criterion fails, retain the exceptions.
  Report the number of distinct B issues and A pauses in each union, not
  the arithmetic sum interpreted as new data. Also report nominal
  history and press-only activity among matched rows.
* Challenge the result by recording the longest eligible pause age among
  all positive rows WITHOUT each signal, even below 30 s. There is no
  minimization of p or claim of an optimal threshold. Compare with a
  pause requiring no regular preceding click count and 4 or 12 marks rather
  than 8 at fixed 30 s. Pending times remain censored beyond 480 s.
* Under the fixed 30 s schedule check a second, simpler pressure baseline:
  the same ±0.10 change at t based on A's previous 60 s alone, and the
  pressure-only increase restricted to a statistically plain situation
  (a preceding T-3357 rise flag yes/no). Do any measurements support pulse
  specificity? Specifically test a **nonnegative update applied only if
  A is not already rising at the last click** and allow any constant
  nonnegative size, setting censored outcomes adversarially. Report
  changing reach, fixed joint forecast and no causal claim.
* Validate with independent source extraction plus integer range-search on
  the time axis. A zero on observed support does not imply absence of
  a response. The tag carrying A may have heard another whale. Pre-registered
  evidence elsewhere does not make these hypotheses confirmatory here.
~~~

## Adaptation

2026-12-29T14:12:30+00:00 · ADAPTIVE.md · c9913e713fcde32ecb7ceb113ad912eef59eaa58

SHA-256 8613ac40db909826f375ad5ccb03999364af4c7385c1b1a7aa2bbc5feefd5499

~~~text
# Can choosing when *not* to warn rescue two-minute coverage?

Exploratory challenge after the fixed-wait precision test, 29 Dec UTC.
A stricter issue-time B guard has attained 1 hit in 1 alert. In a fixed
panel even arbitrary waits gave 118/229 from 3 s and 8/229 from 30 s.
Neither fact resolves how much of the 229 a strategy that skips bad
alarms could ever cover when eligibility itself changes with alignment.

* Return to the primary seven pairs, A at the anchor, B at the anchor,
  23..610 s potential history, minimum 10 s lead after the 10 s buffer,
  upper lead 120 s. Recompute eligibility, copy tests and targets at the
  same shifted clock. Use a different constant real shift in [-5,5] s on
  the second tag of each date, common to its two directions with opposite
  signs. Each anchor may be dropped at no cost or wait ANY real length
  w in [L,480] with w<gap. Give the picker future truth on every row.
  Keep one hit per target and one warning per pause. As a more generous
  control also let one pause cover multiple different onsets.
* Report attainable recall vs. outer bounds using L in seconds 3,4,5,7,
  10,15,20,30,60,120,180,480. Find the latest minimum delay compatible with
  covering half the possible targets. Include endpoints and one-sided
  limits. Report any gap between a verified schedule and an outer bound.
  If even a favorable schedule cannot reach half at L=3 report that.
  Compare both fixed membership and reselected membership. Never refit
  the definition of a rise or change recognition costs in this search.
* At any shift form an outer graph that need not reject copies. A pair
  with observed lag D (B onset minus nominal A anchor) may match if
  d>L, s<=D−20−L, s>=D−130−480 and s>D−130−d where s is the signed
  offset and d is the next-mark gap. These are the exact projections of
  all possible waits, including the strict boundary. Also enforce the
  chosen history and target filters. Membership changes at integer
  pressure boundaries in B time and in transferred integer anchor
  seconds. Count target pool sizes, retaining the best hit count for each
  size and combine dates by a dynamic program. A ratio can only be claimed
  attainable if a real shift assignment, including the copy screen, gives
  it. Compare independent matching by a vertex cover and a feasible
  scheduling procedure. Include an extra bound using fully independent
  choices of clock for every edge if this helps manual checks.
* In units of 1 µs every constant breakpoint is integral, and moving
  shift breakpoints have slopes ±1 in L. A half-microsecond lattice
  contains all L transition values, including crossings of opposite slopes.
  For a recall threshold, feasibility decreases in L, so bisection is
  allowed. Evaluate on either side as well as at the cutoff. Do not
  interpret the lattice as physical clock resolution.
* These guarantees concern a class of responses to recorded lapses,
  conditional on eligibility and the pressure labels. They cannot decide
  what a real listener heard. Assess the new class before interpreting
  the short upper certificate as a limit on any operational detector.
~~~

## Extra marks

2026-12-29T14:19:07+00:00 · ANNOTATIONS.md · 4b6abd9d8e60c4ca2f5ecb2fbe2438ae85f6ecc1

SHA-256 623e8ef5b63b0a7f410e65e1c9840523595ff2dbc1a7c0e8d9a05170ddbaf310

~~~text
# How many extra marks would have to disappear?

29 Dec UTC, after seeing the 9/229 adaptive maximum at L=30 s. The target
lists are invariant in all 14 directions under a 5 s adjustment. The analysis
below is exploratory. Neither budgets nor model families are population
quantities. A gap in a table is not physical silence.

## A necessary condition with nearly all rules removed

Condition only on the **same** 229 future onsets, ignoring all A features,
any number of previous regular marks, the A-depth gate at the actual
anchor, rejection of copies, the B screen there, the 480 s cap, one
warning per pause and every cross-target constraint on alignment. Allow
unlimited warnings and perfect hindsight in selecting which to keep.
For an onset at y, in B time, require only a cutoff t in A time where
(t−L,t] is empty of A marks, within the trimmed on-record interval.
The active window must be covered, including when there is no preceding
mark on the tag. Main stress has L=30 s. Use the previously fixed leads
10 to 120 s, a freely chosen recognition/reporting delay between 0 and
30 s and a freely chosen relative clock shift in [−5,+5] s. This amounts
to t in [y−155−off,y−5−off] where off=offsetA−offsetB. Also use fixed
10 s and no shift, then 10 s and ±5 s, and a very generous stress with
0 to 60 s delay and ±30 s translation (the *same* 229 endpoints). Report
also L=3,5,10,15,20,60,120 s on the main stress. Any added missing
marks can only reduce access to an empty interval. This property does
not hold for the regularity gate of the original rule.

## False marks and shared deletions

For each k from 0 to 229 find the minimum number of distinct A marks
to exclude in order to reach at least k of those 229 onsets, even when
any marks can be considered false. One deletion per tag and time, not
per window. A point mistaken for the wearer or an echo could be extra.
A real timing error can also be treated as one deletion plus one addition.
Do not extrapolate from this to probabilities that any label is false.
Report the full budget curve, the cost at 115 and at 229, the number
accessible without any correction, the number and fraction of marks in
potential windows and a delete-one-pair sensitivity. If half is already
reachable be explicit. Aggregate only. Never propose erasing genuine data.

A candidate method, recorded before reading an independent abstract
check and before scoring costs. For a contiguous block i..j of nonempty
cutoff intervals [a_i,b_i] with ordered left and ordered right endpoints,
consider deleting all points in one span that serves the block. If
a_j>b_i, the minimal span is (b_i−L,a_j]. Otherwise minimize the number
in (t−L,t] over the common intersection. A finite scan of its left
endpoint and times x+L for individual marks x suffices. For the first
j windows, skip the last one or buy a block ending at j, adding the
optimum on its prefix for the remaining count. Minimize the sum across
files for each total. Although two blocks might reuse a mark, connected
components of a union of paid intervals already service ordered runs.
Check the claim by an independent exact solver, exhaustive tiny cases,
and a feasible deletion witness. Count any unreviewable onsets separately.
Endpoint conventions are unit microseconds with closed cutoff intervals,
exclusive left deletion edges, inclusive right deletion edges. The
trimmed recording ends at an excluded integer second. If clipping to it
is needed, using its preceding microsecond represents the final open cell.

The half-coverage condition is a practical reference. Its failure is not
a statistical test. Results for this relaxation need not be achievable
by one warning per gap or by one real set of clocks.
~~~

## Positive evidence

2026-12-29T14:24:17+00:00 · POSITIVE.md · 41b9aba6d0785ffbbab5a14dfafd5fcc08750573

SHA-256 3cfcc3527846f2609e9097977ee584a0ab80c316e052a8361ffa93c17d391e15

~~~text
# How much positive evidence can make a negative warning result auditable?

29 Dec, after the 61/229 and 1,204 counts in ANNOTATIONS.md. The following
is an audit design, not a completed acoustic check. Do not play sounds to
animals, request data or release raw clicks. Only a new, authorized
independent examination can tell which detections are valid.

* Same 229 nominal targets and no other eligibility screens. Give each
  opportunity its own ±5 s relative alignment, 0..30 s processing delay,
  a 10..120 s lead and repeated use. In A time the cutoff for target y
  is anywhere in [y−155−off,y−5−off] within the trimmed recording where
  the previous 30 s were covered. Among the 14 A streams, choose a
  minimum-cardinality set of marks that excludes a 30 s gap for at least
  115 targets, **even if all other marks are wrong**. If mark x has time
  uncertainty ±e, require the chosen x to exclude a quiet window ending
  at t for every allowed time error. This is [x+e,x+30−e). Use e=0 and
  1 s as design values. Assignment and sound verification are separate.
* A target is excluded if its entire cutoff interval is in the union
  of these half-open intervals. Each connected component of that union
  covers an ordered block. Compute the cost for each block, picking the
  latest feasible mark at the leftmost uncovered t, including the right
  endpoint of the required interval. Test minimality using an independent
  direction of traversal, packing or exhaustive subset search on tiny data.
  Combine block costs and stream costs, charging each mark only once.
  For all constructions verify against the intervals again from scratch.
  Report maximum cover if 115 is impossible. Report the full attainable
  curve, including 120,130,150 and all reachable targets as reserves.
* Without confirmation, an optimum alone may break after even one
  wrong attribution. For each reserve, use the same exact exclusion
  program on the proposed list to determine how many failed validations
  it tolerates even if placed adversarially. Each tag has a separate
  observation timeline. Do not assume errors independently distributed.
  Stress the 0..60 s, ±30 s condition on the same target set.
* Separate a small proof conditional on accurate counts from the actual
  raw-data replay. Keep any selected times and cue indices local. If
  feasible, provide a blinded random-ID protocol with no movement labels
  for reviewers, deferring waveforms and identification to lawful access.
  Exclude unverifiable or disputed clicks by default. Verify each count
  against the stated adversarial question, not an empirical error rate.
  Report how many actual marks the most difficult 115th target needs
  to lose locally and whether a single day drives the result.
~~~

## Terminal ascent

2026-12-29T14:26:57+00:00 · DEPARTURE.md · 41003d9745375f401783e127aad729a01baddc85

SHA-256 fb1657bda0d69d79d4f5f63f3c72228846279c26eb8ba91044c1ff7cca38d835

~~~text
# Is the coverage result specific to local climbs?

Exploratory, after the alarm and audit results. Of 14 nominal 30 s alarms
none predicted the terminal rise within 10..120 s in the 13 spells with
a scored terminal ascent. This comparison asks about the opposite direction:
given the departure, could there have been a warning? Do not reverse the
conditional. Keep the original 61 of 229, and the 4 of 14 original hits.

Use the same seven pairs and nominal eligible-anchor masks for target
selection. Each start must have an integer opportunity 23..610 s earlier,
as in PLAN. Compare the following pressure-only target definitions, replacing
the outcome alone.

* Original all onsets, including repeat starts. Merge starts less than 120 s
  apart by consecutive spacing *before* applying the eligibility rule. Also
  use the alternative gain of 10 m over each 20 s of the minute.
* Keep just the first eligible original onset per uninterrupted B spell at
  depth ≥100 m (each start classified by its own B second). Also restrict
  to all original starts with fully observed 185 s of preceding A wear,
  regardless of any other anchor screen, still within the actual on-wear B
  record. B must have valid pressure from the second before through
  +60. Mark the last condition as a broader panel with a different risk set.
* Use terminal starts as defined in GUARDS, deferring a decision through
  invalid pressure. Count separately the complete terminal starts, those
  with a potential opportunity, and those with a sufficiently long observed
  gap in the relaxed sense of ANNOTATIONS. Also try the 20 s condition.
  On the same terminal targets, count presence of **any prior pressure rise**
  on A observable at at least one possible cutoff in the 0..30 s / ±5 s
  relaxation. Test both the T-3357 screen at the floor and the full
  past 60 s with 10 s gains ≥5 m. Require 121 finite seconds through that
  cutoff. Repeat this pressure count on the primary targets. Pressure support
  is an opportunity comparison. Neither it nor absence in the detection table
  is a forecast. Also measure at fixed lag of 20 s on the nominal clock.
* Assess the 30 s table-absence condition on these sets at the default
  [5,155] nominal lookback envelope. Give original, terminal and each
  sensitivity its own denominator. Inspect all seven dates, repeat at
  fixed 10 s delay and at the earlier stress setting. Report bounds for
  missing or truncated wear windows. Do not assign missing values to
  silence. Independently reconstruct terminal labels from suffix lengths.
* In addition use pressure-only starts inside the 229 opportunities which
  lie on the terminal suffix. Cross-check which strict 30 s hits had a
  terminal label. The 100 m crossing is not a surface observation.

This does not create independent validation. The question is whether the
main interpretation should change under a more biologically specific target.
~~~

## Small audit

2026-12-29T14:32:36+00:00 · EXIT-AUDIT.md · f9adb6a020c42259180402623b03cc79c014eb91

SHA-256 4470bf2fdcb5f20d2f28a27edc8d8ed73694af7bc9d38f9feb3cc023674c83ae

~~~text
# Secondary audit of 55 terminal climbs

Exploratory after DEPARTURE. On the pressure-only target list the 55
terminal ascents satisfying the 10-second slope rule are a subset of the
229 local starts. A quiet stretch of 30 seconds fits before 17 of the 55.
Check whether the 28 excluded complete terminal starts have enough A wear
for at least part of the allowed cutoff range, and give an upper bound
treating any incomplete coverage as possible. Keep the 55 as the
target pool for all selection costs. Independently recalculate the clocks
and the labels. Report the effect of leaving out each dated group.

For this subset only, repeat the same exact and ±1 s conditional positive
audit (0..30 s delay, ±5 s shift). Compare subsets excluding 28, 30, 35
or every blockable target, reporting the number of adversarial validation
failures that preserve fewer than 28 possible targets. Also repeat at
0..60 s and ±30 s, with ±1 s per validated mark. Look for evidence of a
pure schedule explanation by tabulating the overlap of possible pauses
with prior pressure flags in A, both somewhere in the allowed interval
and at the very same decision time. Check this also for the 229. Anchor
and cutoff are different. A rise flag applied to a tag cannot establish
arrival or reception of a sound.

The small subset offers a cheaper review list. It does not replace the
primary test or create an unseen sample. A reviewer can recheck the
smaller list without access to the timing decisions or B outcomes.
~~~

## All completed ascents

2026-12-29T14:34:22+00:00 · ALL-ENDS.md · cf99df405041ce9c6c50e13323e88bfe7bbebee3

SHA-256 a50aa890908d5c0469165ff2489c7763e202033fbadc1118b512693eb8a4fb49

~~~text
# Try to break the 41/83 edge

After EXIT-AUDIT. This was found after the local and terminal subset
analyses. On 83 complete terminal starts, a maximum of 41 might permit
a 30 s quiet period, giving all 16 with incomplete opposite-tag coverage
to the hypothesis. The claim is about these 83 onsets, including starts
outside simultaneous wear. It should neither replace the paired analysis
nor be treated as proof of a common scene on all 83.

1. Re-read the pressure and detection files independently. Recount starts
   for w=10 and 20, the fraction with a fully observed cutoff range and
   all 30 s intervals preceding it, and the number admitting a pause.
   Give any incomplete history to the pause hypothesis as an upper bound.
   Count only fully continuous A wear; if a cutoff range is only partially
   observed, do not force it into the full-history panel. This is wear of
   the instruments, not verified detection coverage. Repeat at fixed 10 s
   delay, zero clock error and the earlier two stress settings.
2. Report the threshold cost of removing marks and the minimum number
   of marks that would have to be verified to certify fewer than half
   reachable on all 83. Only the fully observed windows can be used to
   block. Include ±1 s per verified time. Give all unknowns freely.
   Preserve any failures of the conclusion under changes of start detector,
   exclusion of one deployment, shifting the ends of a possible window,
   or modifying the silence duration. Compare the full-history subset too.
3. For the local and terminal panels report the smallest **symmetric**
   widening of [5,155] to [5−r,155+r] at which half can fit without any
   mark correction. Measure the effect of reducing L from 30 s with the
   same range to 10,15,20,25,29 s. Use these only as post-hoc breakpoints.
   Audit endpoints by two methods. Charge partial history optimistically.
   Keep separate the kinematically motivated 55, the 229 local movements,
   and the all-83 row. A 41/83 ceiling sensitive to deleting a date cannot
   be marketed as a biological impossibility.
~~~
