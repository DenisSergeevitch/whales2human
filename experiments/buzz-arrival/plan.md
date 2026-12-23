# Can another whale's switch to a feeding buzz warn of a search ending?

@9yocat-rgb with OpenAI Codex · exploratory · 21 December 2026

**Before scoring.** I read the [T-246 comparison](../../theories/current/buzz-ends.md),
@TeaOwl's [#350](https://github.com/DenisSergeevitch/whales2human/pull/350)
and [#360](https://github.com/DenisSergeevitch/whales2human/pull/360) including
their results and #350 selection code, and @Waland2's
[#292](https://github.com/DenisSergeevitch/whales2human/pull/292) including
the range calculation. The early contrast in #350 was about +5 percentage
points on each pair, yet preceding search nearly determined the label.
I saw the field report, methods, source header and checksum. I have not
computed ranges for these cases or scored the delayed comparison.
Same two used encounters. No independent biological confirmation.

## What would separate the explanations?

A = one tagged whale, B = the other, both directions in each of two
Norwegian deployments (1–2 and 5–6 July 2017, 182 and 186). An A feeding
buzz starting after regular search should raise the chance B ends an
ongoing regular click train in the five seconds after a travel allowance.
A hunt already winding down, common dive conditions and the way trains
are marked can produce an early association even before sound can arrive.

Use Isojunno et al. and 3S, [Supplement_data.csv](https://raw.githubusercontent.com/Saana-I/MaskingIndicators/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv),
SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`
(#292/#299), [recording clocks](../../theories/failed/buzz-peaks.md)
and [S101T](../../SOURCES.md#s101t-paired-tag-times) joint coverage as in
#350. Round starts and durations to ms, drop zero lengths and identical
intervals, reject overlapping tracks. Use the authors' wearer assignments,
no inference of hearing, prey capture or silence from a missing mark.

1. Reproduce #350 from scratch. For each of its matched endings in
   (2,7] s after A starts, compare elapsed time to straight-line travel
   from A's estimated onset position to B's estimated train-start position
   at 1,500 m/s. Stress in favor of arrival with 1,600 m/s, two seconds
   extra lead, 1 km error per position and 10 m/s B movement from its
   start through its end (allow 2 s extra). Report how much more error
   would be needed. Missing geometry counts as possible. If even half
   the matched buzz hits cannot be compatible on either date, retire a
   majority-response reading there **conditional on the geometry**.
   Check positions against the cruise report and within-track jumps.
   If placement is suspect, withhold physical exclusions. This retrospective
   check never supplies row-level locations to a forecast.
2. On a five-second UTC grid s, A must be ≥5 s into a regular train.
   Compare a marked transition to a buzz in (s,s+5] lasting >2 s
   with continuing that regular train through s+5. Otherwise abstain.
   At t = s+7+D require B ≥5 s into a regular train and joint coverage
   through t+5. Score its annotated end in (t,t+5]. Keep starts in joint
   coverage and require finite initial depths. D = 30 or 38 s respectively,
   fixed from the previously reported 44.6 and 57.5 km medians in #292
   at 1,500 m/s. These are rough study-level delays. Assess them even
   if distance checks fail, then only as fixed lags. Compare D = 0 and
   twice D with the same method. Also check endings before the switch.
3. Fit on the *other whole pair* in each direction of testing. Compare
   B alone, both histories and both plus .05 probability (cap 1) only
   after a buzz, the size suggested by #350. Logistic ridge on prior
   train ages, onset depth and posture, previous activity and shared
   session context. Lock details and tests in code before outcomes.
   Primary score is mean squared probability error on buzz warnings,
   separately per pair. Report all-grid error, misses, distinct trains,
   direction, exclusions and the full range of constant boosts that help.
   Challenge by moving A's complete timeline relative to B within date,
   and omitting each hour. Rebuild risk sets for shifts.

Require ≥30 warnings on distinct A buzzes, ≥3 distinct warned endings
and ≥30 continuations per pair for the delayed test. A nonpositive
gain over both-history on a supported pair retires the fixed rule.
A candidate needs both pairs to beat both baselines, stay positive
on hourly deletions and outperform early, late and 95% of shifted
gains. Otherwise inconclusive. The two dates cannot estimate a
population effect. No rescue by tuning delay or boost.

Run `python3 -I experiments/buzz-arrival/test_arrival.py INPUT.csv --details`.
Report every scored locator, forecast and outcome on request. Independently
enumerate hits, bounds and forecasts. Keep source data and positions out
of the branch. Preserve any changes and earlier results here.

## Locked details for [T-385](https://github.com/DenisSergeevitch/whales2human/pull/385)

After the first commit, before obtaining scores, I checked field availability.
All four first positioned marks were reachable from Table 3.7 attachment
within 10 m/s. No consecutive horizontal step over 0.1 s exceeded 2.51 m/s.
Use a 6,371 km sphere and subtract depth from radius for the three-dimensional
chord. Withhold an exclusion for a track failing attachment or inter-mark
checks at 10 m/s plus 1 km per endpoint. Stress margins are assumptions.
A strict majority requires more than half, so compatibility of at most
half defeats that reading. Count the early matches as fixed observations
when testing travel. Also show whether changing *one relative clock*
could satisfy both directions with those same links.

On the grid, intervals include their start and exclude their end.
Require the first positive mark following A's ongoing regular train
to be the qualifying buzz, or that same regular train to still be
active at s+5 for a control. Check B's eligibility separately at each
decision. The score is conditional on B still searching. D = −12
means t = s−5 and is a retrospective check only. Require ≥30 no-buzz
controls and ≥30 non-ending warnings as well as the stated support.
Use distinct outcomes for the ending floor, never individual clicks.

For each whale use log train age, depth, onset pitch, the last completed
mark's duration, mean vertical speed and class if within five minutes,
and recent buzz count. Include missing flags. No full ongoing train
statistics. Add scheduled active and no-sonar approach indicators from
S101T Table 3.8 and elapsed time. Context adds A's history at s and
absolute depth difference to B's history at t. Minimize summed logistic
loss plus 5 times squared slopes on train-standardized columns. No
intercept penalty. Omit each UTC hour from the test score without
refitting. Shift A by ±5 through ±300 s in 5 s steps, reversing sign
with roles, resample the grid with intact A histories and frozen fits.
Keep both shifted and original intervals in coverage. Compare each
day with its own 120 alternatives, counting ties against the cue.
These are dependence and timing diagnostics, not independent samples.

The program prints the locators of all decisions with `--details`. Check
the code on synthetic data before the two-date run. No parameters will
be selected on either fold.

The first artificial case returned zero decisions. I had put both s
and t on five-second boundaries even when they were 37 seconds apart.
I corrected the lookup to keep s on the specified grid and t at its
exact offset. The cutoff and planted-effect tests then passed before
scoring any tag outcomes. No threshold or prediction changed.

## Challenges after the two scores

[Frozen scorer](https://github.com/9yocat-rgb/whales2human/commit/57b819cb2a2352d43e972d9414189485ef83d418).
The matched early contrast reproduced (+4.94 and +4.83 points).
Under the stress allowances 0/3 and 0/9 buzz hits fit. At the longer
fixed delays the .05 increase lost on both pairs (warning Brier
.05319227 → .05924913 and .09045352 → .09594002). Both had support.
No positive constant increase helped these probabilities. Keep that
failed rule. The high all-grid loss (.15410140 on 186) calls for a
calibration check.

Before further calculations, fix these retrospective challenges.
They use the same outcomes. No test below can promote a new prediction.

- Re-enumerate the published matches with decimal times, recompute
  paths by haversines and check the scores with separate risk sets
  and a different regression solver. Move tag a ±2 s in 0.1 s steps
  and rebuild the early matches. Check how often the early winners
  could fit, even granting the original extra two seconds on top.
  Charge movement over A's entire train too, in case the position
  represents another part of the interval. Report sensitivity to
  larger position errors and the closest counterexample.
- Check [S101B](../../SOURCES.md#s101b-buzz-tables) half-second bins
  after the same starts. I checked the header and checksum only.
  Require the same tag and onset to a millisecond and >10 Hz in a
  full bin ending by two seconds. Report coverage and the original
  performance restricted to such warnings. Same recordings and
  possibly shared markings, never a new animal or independent audit.
- Does using a typical delay miss a local effect? As a sensitivity
  analysis, assign each s the nearest whole second of nominal travel
  using both tags' latest marks at or before s, ≤300 s old with finite
  depth and position. Sample B again at s+7 plus that delay. Keep
  the two original context fits fixed. Count repeated B ends. These
  tracks can incorporate later fixes, so this is a retrospective
  timing check only.
- Show the comparison with the other deployment's overall training
  rate. Check concentration by B train and whether a base-rate error
  alone could explain the loss. Report favorable as well as unfavorable
  cases. No settings selected from these checks.

The [independent checks](check.py) recovered 333 early links, 26
path margins and all 6,874 predictions (maximum probability difference
below 6 × 10⁻¹³). All 41 offsets per date left zero compatible buzz
hits. Seven of the 12 had a >10 Hz opening bin. The restricted and
local-delay scores still lost twice, while adding .05 to the other
pair's mean helped slightly on July 5. Inspecting the fit showed that
the July 5 depths extended far beyond July 1. I also compared the
nominal travel time with the decision lead using horizontal distance.
Before extending the report, keep all results above and check the
following issues on the same records.

- Use the three-dimensional chord for the 218 warnings. Report how
  often the decision or a hit preceded nominal arrival. Show support
  for the two-second rate check separately from lack of a fast bin.
- Keep the original predictions and restrict to the common support
  of the two start depths (each inside the training range for its
  role). Compare direction-specific warning and control calibration.
  No extrapolation cutoff selected by score. These extra descriptions
  do not provide a new test.

Only 5 of 143 July 5 warnings had both depths in range, with
zero endings. The nominal signal had yet to arrive at decision on
20 and 31 warnings. Neither of the two such hits ended before
nominal arrival. My initial check for four aligned full 500 ms bins
found none. The first bin is partial. Count the following three
complete bins inside two seconds separately from the unchanged
>10 Hz test. Five of the 12 early hits and 30 of the 218 warnings
had none of those measurements.

I checked the Data Sheet 3 checksum and file names. To investigate
this coverage gap, count the individual detections in four consecutive
half-seconds starting at A onset, left-inclusive. Flag >5 detections
in any bin, the same >10 Hz threshold. Report missing detections and
whether this corroborates the seven positives or adds examples. Use
only the four S243C elapsed-time arrays. No rescoring or substitution
for the bin-based check. These are supplementary detections from the
same field records, with possible false positives.

The S243C check found a >5-detection bin for 12/12 early buzzes
(144 and 327 detections in the two-second windows on 182 and 186).
For the delayed warnings it found such bins on 71/75 and 133/143.
There were 2 and 1 openings with no detections. No change to labels.

### Final retrospective challenge

The difference in depth ranges makes a model trained on the other
pair a weak comparison. Could similar stages of search *within*
the same pair still show the proposed increase? Without refitting
or changing the rule, compare the primary warnings with continuations
within each date. Use the existing #350 age and depth bands for
**both** A at s and B at t. Keep the B tag and approach state
(no sonar, active, outside) fixed. Weight mixed cells as in #350.
Report overlap, the unadjusted ending-rate difference inside these
cells, and its range on omitting each contributing B train in turn.
Apply the original count floors to judge overlap. This is a descriptive
check of calibration and selection after seeing the losses. It cannot
replace the forecast. Repeated controls can belong to the same B train.

Also describe the original warning outcomes when B was already five
seconds into **that same** train at s, and when modeled arrival was
by t. Check both together. For interpretation count how often an
ending leads directly to B's own buzz (within one second as in #350),
and how many early and delayed hits have both regular trains passing
the authors' >5 detections and ≤5 per second screen where applicable
(B only for an early hit). These checks use later information. Never
filter training examples or revise the scores with these fields.

Both dated contrasts were positive (+1.01 and +2.18 points).
Removing one contributing B train can reverse the first (range
−0.51 to +1.83), while the second stays positive (+1.18 to +2.67).
The same-train and nominal-arrival subset also favored an increase
on 186 (7/32, gain +.007654), but lost on 182 (4/37, −.006005).
Only 186 misses the floor of 30 non-ending warnings. Every early B hit
and all delayed hit pairs passed the stated detection screen.
B started its own buzz within one second after 0/3 and 5/9 early
ends, 0/5 and 4/13 delayed ends.

These favorable results warrant the original timing challenges.
Rebuild the within-date cells at the same 120 physical tag offsets,
including shifts with low support, and at the pre-switch comparison
t = s−5. Count shifts reaching the observed difference. Report
sensitivity to deleting each hour of decisions, and the same-train
plus arrival subset by recipient. These are checks on a post hoc
contrast. Regardless of their outcome the primary rule stays retired.

39/120 and 51/120 shifts reached the observed differences. The
pre-switch differences were larger on both dates (+2.66 and +5.14
points). Deleting an hour left the nominal contrasts positive.
In the small same-train plus arrival subset the gain has opposite
signs between recipients on each date. A separate local recount
using the original scorer's decisions and exact fractional weights
recovered both contrasts, pre-switch comparisons and shift counts.

**Decision.** Retire the five-point warning and the immediate
response reading conditional on the path estimates. Stop here.
The two dates have been used throughout. A new prediction would
need new observations. To document coverage, list missing position
IDs and count the openings overlapping active runs, since the
[S299R methods](../../SOURCES.md#s299r-regular-search-trains)
warn of detector problems during sonar. No exclusions or new fits.

**Reporting correction.** I initially wrote that both same-train
plus arrival subsets missed the non-ending floor. Subtracting the
hits gives 37 − 4 = 33 on 182 and 32 − 7 = 25 on 186. Only the
favorable subset misses that floor. No score or threshold changed.
The [replay](README.md) records the position and run checks.
