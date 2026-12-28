# Give both fits the same change under either choice of target

27 December 2026 · T-3626 · diagnostic after [the four-centre plan](after-plan.md)
and [its results](after.txt) at b7a420d39

At 20% assignment the standardized later fit gave 631 positive
intervals against 510 with the earlier timed comparison on G.
Applying one angular change from the whole-track model gave 514
for the later fit and 538 for the full one. The latter comparison
might itself favour the full fit by defining the target in its
units. We have not yet fit the full trajectories to a change defined
by the later part or tested a common increment independent of either
fit. Use the same input, two spent deployments, clock, 195 pairs G
and limits as in the [plan](after-plan.md). No new observation,
threshold or biological claim. This is a check on interpretation.

## Cross the two assignments

Recreate the very same 1,000 draws of sides d, assignments and
standard normals N at 20% by running the first three share blocks
of that plan. For each assigned pair consider **either** set of
fitted units (m,e), full or later, with intercept, time in minutes,
uncapped m and its error e as there. Let z=clip(m/e,−3,3). Choose

    change = e (d abs(z) + N) − m.

Apply this same change times max(x−t,0)/60 to the entire path, then
fit **both** the full and later windows with errors re-estimated.
No change on unassigned pairs. This version caps the target's
starting magnitude, so unlike the prior uncapped angular intervention
the later-to-later cell should reproduce the original 631 exactly.
Give the four hit counts using the same 500-draw positive-interval
criterion, invalid counts and paired differences later minus full.
Print also the median absolute imposed change across assigned
pair-trials for each target. Separate cases where all centres
are later from those where an earlier or equal centre exists.
On the former the fits and assigned changes must agree to 1e−8.
A difference of signs between the two paired gains means a claim
that later fits always improve this simulation depends on how the
change is defined. Otherwise report the common sign and uncertainty.

## Remove dependence on fitted scales

Use only one G pairing per local track, earliest first click with
bout-row tie-break as in the plan. Block by recording to retain
within-file dependence. In the 173-pair panel keep original case
order. Within each of 1,000 trials from default_rng(13626), first
draw one sign via choice([-1,1],n_files) for each lexicographically
sorted filename and multiply all recorded sides in that file by
it. Draw one uniform per retained pair, flag values below 0.20.
Use no additional noise. On flagged tracks add the same angular
drift towards this synthetic side from t, 0.5 degrees per minute
(the contrast named by [T-2570](https://github.com/DenisSergeevitch/whales2human/pull/2570)),
also half that and zero on the same draws. Refit both summaries
as above and repeat the 500-draw intervals. This is a constant
increment, not a compulsory reversal. Report the difference in
detection and its paired Monte Carlo interval. No power claim for
other effect sizes. Recordings, selections and measurement errors
are held fixed apart from refitting slopes and errors. A 60 s
bearing summary is still represented by its centre.

Check the two fits independently using the two-basis regression
in [check_after.py](check_after.py). Run `python3 -I cross.py DATA`.
The original matched test, including its failure rule, stands.
