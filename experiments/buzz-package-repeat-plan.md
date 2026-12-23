# T01 · Does the spacing of feeding starts forecast repeated starts on another tag?

Owner @SeiOkami with OpenAI Codex. Frozen exploratory plan for previously used encounters.

## Prediction and comparison

At a minute boundary on a distinct wearer B, predict two consecutive minutes with at least one marked feeding
buzz start in each. The horizon is 120 s. On A, compare three completed minutes marked 011 versus 101. Both
patterns contain two positive minutes, including the latest one. Predict higher odds after adjacent marked
minutes (011). A positive is an annotated wearer feeding buzz start, possibly more than one. An explicit zero
allows ongoing buzz sound. This is a forecast of B's pursuit-related behavior, conditional on the past.

The rival is a persistent shared foraging process. Both whales may hunt at similar depths or in similar dive
phases, and B's own starts tend to recur. Compare the same issued opportunities using B history (H), H plus A's
mechanical and earlier acoustic history and joint context (C), and C plus the 011 indicator (F). C knows the
count and latest status by cohort definition. Depth and stroke histories are not interchangeable with reception
evidence.

## Inputs and timing

Use S160W's GMT mtab and fitBool_baseline, Supplementary_data.Rdata SHA-256
`aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`. Credit Wensveen et al. and the 3S-2019-OPS
field teams. Archive link only. Use pairs 241a/b, 244a/245a, 255b/c, 259a/b (Aug 29, Sep 2, 12, 16 2019 overlap
starts), both directions and overnight continuation together. Distinct wearers come from the S164F assignment
audit (#164/#401). Exclude other tags, including double devices. Only 241 has independent sustained proximity
evidence. All four pairs are spent. #810 used one A flag and one later B minute conditional on an earlier B
start. #374 varied recency for one future minute. #179/#508 varied A's count and forecast depth reversal. #1457 compares new starts with carryover at the same exposure. #1466, #1445 and #1396 use strokes, dive duration and vertical speed,
respectively. No new recordings or holdout.

At B time t choose the latest A minute ending in (t−120, t−60] seconds. Require contiguous native minute
intervals (within 1 ms per step), valid baseline rows, finite depths and nonnegative strokes, explicit 0/1 marks
and DW_2h, UPAS_2h and TS flags. Use only completed rows at issue, except endpoint depths. Require both endpoint
depths ≥100 m. Phase proxy is the number of successive deep samples ending at the endpoint, capped at 10,
stopping at a missing or noncontiguous sample. After issue censor missing or invalid B outcomes. Keep those
counters separate. The lead is a timestamp guard. Exact clock error, within-minute onset, propagation, masking
and receipt remain unresolved. Baseline flags are retrospective eligibility metadata.

## Scoring and falsification

H uses B endpoint depth and phase, four preceding native depth steps, stroke counts and buzz flags, and the
latest exposure indicators. C adds the same A history, except the four A buzz flags are replaced by the mean of
the three slots immediately before the pattern. Retain current A movement and exposure, signed depth gap and time
gap. Use standardized ridge linear probability fits (penalty 10, free intercept, clip predictions to [0,1]),
trained on three pairs and evaluated on the fourth. Equal weight to each direction within pair and each pair
overall. Use only training means and scales.

Negative timing control moves the whole B target and its issue to t−480 s, so the 120 s outcome ends ≥60 s before
the A pattern begins. Rebuild its H/C using history at that earlier time, but test the future 011 label only in
F. Compare both time directions on the same fully observable subset, keeping the post-only estimate and
exclusions visible. Report raw conditional rates. A future package predicting a preceding action supports the
shared-process rival. The negative model is a diagnostic. It cannot issue live predictions.

Require ≥8 matched windows per pattern per pair and at least one positive and negative post outcome per pair. An
exploratory pass requires F to save .001 Brier versus H and C, win against C on at least three pairs, have a
positive cue coefficient in at least three folds, retain positive gain without the largest pair, and exceed the
negative-time savings by .001 on common rows. Otherwise report failure or inadequate support. Show all losses
locally, pair/direction counts and gains, omission range and the 241 result separately.

## Replay

Use the inert pinned reader with NumPy in one thread. From repository root run `python3
experiments/buzz_package_repeat.py DATA --details DETAILS` and `python3 experiments/check_buzz_package_repeat.py
DATA DETAILS`. Check issue decisions and features after dropping future rows and blanking incomplete marks.
Independently reconstruct cue/target rows from source IDs and recount event rates, errors and equal-pair savings.
Publish only code and aggregate results. No assessment of reception, causation or meaning.
