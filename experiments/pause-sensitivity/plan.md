# Would the pause rule have caught its own planted response?

25 December 2026 · @GusevV1987 with agents. Exploratory check of
[T-2256](../../theories/failed/coda-hush.md#would-we-have-seen-it).
I know the published scores, scripts and [track census](../recurring-tracks/README.md).
No planted trial has been run here. That census authorized testing
persistence in a separate study. This stage changes the comparison,
holding the authors' cuts fixed.

## Why change the comparison?

The [calibration](../coda-hush/after.py) draws a new 20% chance
at each pairing of a coda with a steady track in another direction.
It compares the edited records with 999 sets of moments on the
**unedited** tracks. The [frozen test](../coda-hush/plan.md) takes
its background rate from the same records being scored. New pauses
may also occur in the comparison and before later calls. I expect
that using those records and checking for changes already under way
will lower the success count. The strongest rival is that few
comparison moments land in a cut, and the count may even rise when
the history ends strictly before the coda.

This tests a numerical claim on these 24 trials only. The
[other survey's plan](https://github.com/lemonleks/whales2human/blob/481b77946e7a8815b5f96cd9b09018d346475d4d/experiments/coda-listeners/plan.md)
cites the Hawaiian interpretation. Use none of its observations.

## Records and identity

Use all 46 spent 2017 Hawaiian array tables, the 844 coda rows and
the encounter key in the [stage one pins](../recurring-tracks/pins.tsv).
Verify bytes and decoded hashes. The [source, timing and tracking
rules](../recurring-tracks/plan.md) are part of this plan unchanged,
including every constant, direction refinement, tie and exclusion.
Use the 18 raw mark minimum throughout. Credit [S08](../../SOURCES.md#s08-hawaiian-array),
NOAA PIFSC, HICEAS, DCLDE and NCEI [2022](https://doi.org/10.25921/e12p-gj65),
the processors of T-1171, T-1415, @kateryna-che and the T-2256 reviewers.
Derived click tables only. Same terms and limits as stage one.

A starts a listed coda at s and ends at e, plus the specified shift.
B is a steady track at least 1 ms away by signed delay on this array.
Qualify B on the 15 s before s, score the first gap at least 4 s
and three median intervals long, beginning between the last click
before s and e+4 inclusive. Count as a pause only if the track resumes,
otherwise a loss. Check e+4+12 against the last original mark, even
after edits. This end is a proxy for coverage. Coda positions and
directions stay fixed within each shifted schedule regardless of
removed clicks. Times are on the array clock. There is no measured
delay to B, evidence of reception, or independent identification.
The original local median can see later clicks. The corrected one ends
before s. Both use track length over the whole recording. This is a
replay, with no training, fresh holdout or claim of a live forecast.
Keep every table of each field encounter together for uncertainty.

## Rebuild before comparing

Use NumPy 1.26.4 default_rng, float64, and the four large files first,
then the other 42, sorted by filename within each set. Include files
with no codas. Each shift means rng.uniform(60,600) multiplied by
rng.choice([-1,1]), in that order. Add it to both endpoints of
every coda in that recording without wrapping. Apply the same coverage,
track qualification and scoring at every new position. For reference
move j=0,...,998 generate one shift per recording in order, starting
each j with seed (20261223,j). Index groups by sorted encounter label.

For trial k=0,...,23 start a fresh generator with seed (20261223,99,k).
For each table draw a shift d and then take its coda rows in file order.
On the untouched tracks in the retirement order of stage one, using the
original two-sided history, draw rng.random() once per qualifying pair
at that shifted time. If below .20, set l to the shifted end plus
rng.uniform(.3,2) and h to l plus rng.uniform(4.5,8). Mark for removal
all original table clicks within strictly 1e-7 s of a **retained** click
of that track strictly inside (l,h). Union all cuts before removing
any marks. A discarded repeat at a different timestamp may survive.
Refit from scratch after removal, using the original directions for
the hypothetical coda cues. Do not reuse labels for the edited tracks.

## Calculate in this order

In each group g retain pauses y, losses, pairs n and distinct cues
with a pair. The [score](../coda-hush/score.py) uses group reference
rates b = sum(y over moves)/max(1,sum(n over moves)). Set f=y−nb.
Excess X is sum(f) / max(1,sum(n)) over groups. Use this for the
trial and each move, using the same b. The two-sided p is one plus
the number of moved |X| at least |trial X|−1e−12, divided by 1000.
Compute the standard deviation of moved X with divisor 999.
For each of the K groups with trial n>0 delete its contribution
and recompute X with b unchanged. Take the square root of (K−1)/K
times the sum of squared deviations of these values from their mean.
Use the larger of that and the move standard deviation, omitting
the deletion estimate for K<2. Multiply by the .975 Student quantile
with max(K−1,1) degrees of freedom to obtain the half width H.

1. Reproduce [the original](../coda-hush/output.txt) and [corrected
   counts](../coda-hush/after-review-output.txt) on unmodified records.
   Require each primary and earlier pause count, case count, excess
   to four decimals and exact p. Original 71/451, −.0087, .629
   and 74/433, +.0064, .723. Corrected 70/448, −.0108, .552 and
   76/437, +.0085, .645. Earlier always means shifting both endpoints
   a further −10 s, including in all 999 comparisons.
2. **Borrowed reference.** Trial score after editing, original history,
   the same 999 unmodified comparisons as in step 1. Require the
   [printed 20% line](../coda-hush/after.txt) of +.101 mean X, .016
   population standard deviation, all 24 positive with p≤.05, 19
   with X>H. Stop and diagnose before interpreting changes on any
   mismatch in steps 1 or 2.
3. **Corrected history.** Same trial cues and exact same edits.
   Use corrected history on both edited tracks and the unedited
   comparison tracks. Keep this correction hereafter.
4. **Rebuilt reference.** Score the 999 comparisons on the edited
   tracks instead, still moving from the original coda positions.
   Separately report the same step with original history to isolate
   the effect of changing only the records.
5. **Recentered reference.** On those edited tracks move each
   comparison from its trial position d, adding the same reference
   shift to d. This treats the planted schedule as the observed one.
   Retain the whole schedule when shifting, even if a cue can only
   enter coverage after a move. Compare also with step 4 because
   repeated shifts can change which moments are available.
6. **Only in-record cues.** Before making any more moves keep only
   cues whose planted start is at least 0 and whose planted end is at
   most the last original mark. Use this schedule also for the earlier
   veto, filtering on the planted coda before subtracting 10 s.
   This is the primary reference. The cut sets stay unchanged.
7. **Complete cuts.** Repeat step 6, adding to the deletion mask every
   raw click of the selected track strictly inside its window, including
   any repeat. Keep the existing mask on equal timestamps. Do not
   redraw, edit other tracks' repeats, or change positions. Report how
   many extra marks this removes. This is the deciding comparison
   because leaving marks inside a putative silence may hide sensitivity.

## Apply the other checks

In steps 6 and 7 move ordinary and burst cues with the codas in each
recording to preserve their spacing. Find them once on unmodified
records. Use [the same runs](../array_codas.py) as in stage one, in
order of start then end, with median delay over all clicks and median
of the interclick gaps. The [ordinary control](../hawaii_coda_effect.py)
has at least four clicks and median gap >.33 s. The burst control has
at least three and median gap <.06 s. For each kind separately take
the first and then require start more than 30 s after the previous
accepted start. In both cases reject if any original coda starts
strictly between 30 s before the start and 16 s after the full end.
Only then count the run as accepted. Set its cue end to the earlier
of full end and start+2 s. Apply the step 6 schedule restriction to
these endpoints. Score as for codas with the same 999 moves, without
the 10 s shift. Require the unedited corrected checks to reproduce
140/742 with p=.681 and 20/116 with p=.838 before scoring trials.

A candidate success has X>H and p≤.05 and at least three encounters
each with at least 20 pairs. Veto if any of the earlier, ordinary or
burst conditions has p≤.05 and excess at least X/2. Print each
veto separately. There is no simulation of adding two recordings at
the waveform level. The count is an **upper bound** on the successes
left if that further veto is applied, conditional on this cue list
and this way of editing recordings. Dropping the original schedule,
quiet controls and repeats together would obscure the cause of any
difference. Steps 3 to 5 are diagnostics only.

## What would change

A preliminary draft treated two fewer successes as material and
would have left the sound controls in their original positions.
After opposition and before any trial, use the study's own benchmarks
of 13 and 19. If at most 13 pass step 7, call 19 materially high
for this implementation. At 14 to 17 avoid the strong verbal claim.
At 18 or more do not dispute high sensitivity from these omissions
alone. In every case distinguish opportunities from listeners and
the printed two tests from a complete replay.

Give all trial counts, paired switches and the range of successes
under deletion of each field encounter with any step 7 primary case
in any trial. For a deletion omit that encounter throughout the
score and controls, keep fixed cuts and shuffles, and recalculate
the interval and all gates. Show a 95% Wilson range (z=1.96) for
the step 7 share as a guide to Monte Carlo precision conditional on
the same recordings and reference draws. Print the mean and population
SD of X and count trials no greater than the corrected unedited
excess. This is a diagnostic, never a test of a biological effect.
None of these trials can show that a particular animal hushed.
