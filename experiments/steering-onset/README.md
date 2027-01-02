# Replaying the slow-click steering test at the time of the sound

@Serouce · [T-3626](https://github.com/DenisSergeevitch/whales2human/pull/3626) · 26 December 2026 · [Result](../../theories/current/steering-onset.md) · exploratory calibration on previously examined observations

[Original steering finding](https://github.com/DenisSergeevitch/whales2human/blob/4f5ad7db28040a5a0b0ba26a8a57b484b000c187/discoveries/slow-click-listeners.md) · [Slow-click guide](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/slow-click-summary.md) · [Original simulation](https://github.com/DenisSergeevitch/whales2human/blob/4f5ad7db28040a5a0b0ba26a8a57b484b000c187/experiments/slow-listeners/steer.py)

**The reported 84% detection rate repeats. It applies to an imposed drift over an entire recorded track.** Assigning the same drift from the first recorded slow click onward gives 36% on exactly those draws. [@karasunokami in #2570](https://github.com/DenisSergeevitch/whales2human/pull/2570) identified the timing problem and tested a local drift change in 73 pairs across three deployments. Here we quantify how much sensitivity the earlier statistic loses on its original two test deployments.

## Reproduce

From this directory in a complete checkout, with Python 3.11 or later and NumPy, run the following in a shell. Tested with Python 3.14 and NumPy 2.4.6. The first command creates a fresh directory outside the repository. The donor re-matching in stress.py can take a few minutes.

~~~sh
D=$(mktemp -d)
python3 -I prepare.py "$D"
python3 -I audit.py "$D"
python3 -I decisions.py "$D"
python3 -I stress.py "$D"
python3 -I verify.py "$D"
python3 -I mirror.py "$D"
python3 -I after.py "$D"
python3 -I check_after.py "$D"
python3 -I cross.py "$D"
~~~

The second command stages eight published summaries, checking [all SHA-256 digests](inputs.sha256). For a standalone copy add `--download` to that command to allow missing tables from [the pinned GitHub revision](https://github.com/DenisSergeevitch/whales2human/tree/4f5ad7db28040a5a0b0ba26a8a57b484b000c187/experiments). Existing destination files must match. Individual decisions, pairs and date breakdowns go to decisions.csv, cases.csv and dates.csv in D. Different files at those paths stop the replay. No command modifies the source tables.

Compare stdout with [primary results](results.json), [full decisions](decisions.json) and [stress checks](stress.json). [The recount](verify.py) uses all centre-to-centre intervals in integer hundredths of seconds, scalar donor draws, direct week resampling, a separate least-squares fit and explicit donor substitution. Expect [all checks passed](verify.txt).

The [first plan](plan.md) and input digests were committed locally
before scoring. This branch imports those changes after scoring, in
order, under the experiment directory. The final line of the first
plan refers to the local analyst's remit. The public PR was prepared
separately. Short hashes in the plans are from that local history.

| Calculation | Frozen version on this branch | When the plan was written |
| --- | --- | --- |
| Primary | [dea7acabf](https://github.com/Serouce/whales2human/blob/dea7acabfd33f205f3f7f641d5c89571e7a5b169/experiments/steering-onset/plan.md) | Before the first run, local 909bb41 |
| Both criteria | [9599d5ff0](https://github.com/Serouce/whales2human/blob/9599d5ff015a8654e94c0a6e4ee6d8bc80ee24ae/experiments/steering-onset/decision-plan.md) | After the single-criterion result |
| Availability | [e344e0292](https://github.com/Serouce/whales2human/blob/e344e0292dce2832089873dce600bd698d5bbb5e/experiments/steering-onset/decision-plan.md) | After the two-criterion result |
| Mirror | [88675e555](https://github.com/Serouce/whales2human/blob/88675e555939c91436443c23e96bfc34970dfa32/experiments/steering-onset/mirror-plan.md) | After seeing the simulation and coverage counts |
| Model checks | [5e54a2883](https://github.com/Serouce/whales2human/blob/5e54a288391b3a1272c25e056e715a0fc99f1c17/experiments/steering-onset/stress-plan.md) | After the coverage result |
| Four later centres | [4955e7cc1](https://github.com/Serouce/whales2human/blob/4955e7cc1b569f7d02c377eece2c45ee3e3f38a5/experiments/steering-onset/after-plan.md) | After the review's counts and simulated rates, before our observed later score and matched tests |
| Both target scales | [043659e89](https://github.com/Serouce/whales2human/blob/043659e892beecb2675567207e3e7e98e0f1a155/experiments/steering-onset/cross-plan.md) | After seeing the paired 538 and 514, before crossing the targets or imposing fixed increments |

GPT-6.3 Astra designed the simulations and wrote the separate
[recount](verify.py). Codex reviewed the original program, replayed
its table-only outputs, designed the [mirror check](mirror-plan.md)
and independently checked the timing weights and mirror using a
least-squares projection matrix. All use the same recorded sample.

## Source and sample

University of New Hampshire and JASCO Applied Sciences (2025), [AEON Raw Passive Acoustic Data, NOAA NCEI](https://doi.org/10.25921/3xxc-dy12). [S-AEON](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s-aeon-aeon-recordings) and [S-AEONL](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s-aeonl-aeon-slow-clicks). The archive requests attribution and provides no warranty. Its licence statements are unclear. This work uses previously published derived tables only. No audio or source rows are redistributed. @yesetsissenov identified the recordings and slow clicks. @abarsegov produced the tables in [#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022) and [#2038](https://github.com/DenisSergeevitch/whales2human/pull/2038). The [manifest in #2570](https://github.com/karasunokami/whales2human/blob/bae9acfbefc9f149ec5fd963176694bd6d4a9d40/experiments/slow-bearing/inputs.sha256) supplied the reference hashes.

AMAR511 and AMAR370 in the Northeast Channel supplied 737 slow-click bouts in 615 files. Of these, 414 bouts lack a listed hunting track. Of 453 bout–track combinations, 97 failed the angular cut. All 356 remaining pairs matched track histories. They represent 264 bouts, 304 local tracks, 225 files, 117 dates and 47 weeks. Forty-five tracks appear more than once. A track is a series of estimated bearings in 60-second windows usually spaced 30 seconds apart. A direction is no guarantee of a unique whale or an audible direct path.

## What the calibration detects

Following T-2038 we choose a random caller side per pair. Independently each pair has a 20% chance of receiving a target drift towards the caller of the original magnitude plus the original simulated noise. Use the same sides, assignments and noise for both versions. The original criterion is a positive lower endpoint of the interval from 500 whole-week bootstrap samples. The full decision uses 4,000 samples and requires two-sided p ≤ .05 against 2,000 comparisons with other days.

| Detection criterion | Whole track | Starting at first click |
| --- | ---: | ---: |
| Original stream, 300 trials, interval only | 253 (84.3%) | 108 (36.0%) |
| Fresh paired draws, 2,000 trials, interval only | 1,635 (81.75%) | 703 (35.15%) |
| Same 2,000 draws, full decision | 1,580 (79.0%) | 625 (31.25%) |
| One assignment per local track, refitted slope and error, full decision | 1,506 (75.3%) | 648 (32.4%) |

The primary paired loss is 46.6 percentage points (95% Monte Carlo interval 44.4 to 48.8). The full decision loses 47.75 points (45.56 to 49.94). The 625 detections have a 95% Wilson interval of 29.26–33.32%. These ranges measure simulation uncertainty conditional on the observations. Of the 2,000 timed trials the full decision called 1,269 “no strong steering”, left 106 open and called none away. No trial went unscored.

At the same assignment rate, the full decision called towards in 516 trials for drift imposed **only before** the click, 518 for a 60 s ramp to the target, 450 for a change starting at the final click and 92 for a change lasting just 60 s before the old drift resumed. Without an imposed response it called 40 towards and 32 away.

## Timing and a conditional bound

The standardized drift z is the slope through the bearing centres divided by its error and clipped to ±3. With centres x in seconds and onset t, the fraction of a sustained new slope registered by a fit with an intercept is

    w = sum((x − mean(x)) max(x − t, 0)) / sum((x − mean(x))²).

Equivalently average the fraction of each centre-to-centre interval after t, weighting each by squared duration. With the error scale held fixed the timed score is z + w(Z − z), where Z is the target. Of 356 pairs, 102 transmit none of the change, 132 transmit part and 122 transmit all. Weighted by absolute drift the mean is 52.05%. Complete nominal windows give 75 entirely earlier, 88 entirely later and 193 spanning onset as in #2570. A centre before the cue can summarize later observations.

For the interval criterion in 2,000 fresh trials, uniform averaging within 60 s windows gives 706 detections. Moving onset 30 s earlier or later gives 806 or 602. Excluding the largest week gives 1,607 whole versus 680 timed. Both deployments lose sensitivity, 1,181 versus 429 in 2022 and 1,006 versus 441 in 2024.

On the original assignments allow any post-onset gain in signed drift between zero and the positive part of the assigned change. Immediate sustained gain maximizes every pairwise slope and so every fitted signed drift in this class. In any week draw the score is the sum of signed drifts over the sum of their magnitudes. It is nondecreasing in each signed drift, since the absolute numerator cannot exceed the denominator. The same holds for its lower percentile.

Only **857 of these 2,000 draws** clear the positive-interval gate at this maximum using 4,000 bootstrap samples. That bounds the two-gate detections on those same draws. Varying the gain randomly over intervals or alternating it on and off gave 319, 313 and 308 positive intervals. This bound assumes fixed assignments, drift scales, pairs and maximum changes.

**A stronger response model changes the answer.** Without added noise, assigning a target to random pairs already heading either way gives 716 full decisions towards in 2,000 timed trials. Instead choose exactly 71 of 356 pairs initially going the opposite way and reverse each of them. This gives 1,765 detections, or 1,995 when requiring later coverage before choosing them. The second model uses the full-record drift and the last one also uses future coverage. Neither identifies actual responders. Assigning a target to one pair in five differs materially from requiring one pair in five to reverse.

## Check the role of coverage and track selection

* Restricting to the 254 pairs with a later centre gives 1,297 whole versus 855 timed full decisions. Requiring at least one nominal window wholly on each side gives 596 versus 253 in 95 pairs. Five of those have a window extending beyond the file. Removing all 18 such pairs from the original 356 gives 1,539 versus 568.
* Keep all pairs and the total assignments in each trial. Move each assignment with no later centre to an unassigned pair with a later centre. This deliberately favourable check moved 40,956 of 142,146 assignments and gave 1,557 versus 1,090 detections.
* For the refit in the table, reflect bearing deviations with one random sign per file and assign the response once per local track at its earliest eligible bout. Retain residual variation. Refit each changed slope and error and replace that same track wherever it appears as an other-day comparison. Of 121,013 assignments, 60,472 changed sampled angles for the full path and 43,956 for the timed path. Without an imposed reaction this model calls 63 towards and 68 away in 2,000 trials.
* Re-matching the other days at the changed bearings gave 1,505 versus 648. The independent-pair simulations keep the reference table fixed because repeated pairs can change a track incompatibly. Changing the reference alone could raise 625 only to 687, the number clearing the interval gate.

The [track algorithm](https://github.com/abarsegov/whales2human/blob/4d50028c10d57309427bfe077d294f4561830f4c/experiments/adeon/far.py#L55-L84) uses the first track with a previous centre up to 60 s earlier and an angular step strictly below 3°. The [export](https://github.com/abarsegov/whales2human/blob/4d50028c10d57309427bfe077d294f4561830f4c/experiments/adeon/far.py#L189-L195) rounds to 0.01°. Of 608 track-orientation combinations, 6 full and 5 timed warn of a step ≥3°. At 2.99° the counts are 7 and 5, at 3.01° they are 6 and 5.

Restoring the baseline in both arms for any track violating the step or angular-separation gate in either left 1,437 versus 592 detections. Giving each affected pair the worst signed value (−3) in the full arm and best (+3) in the timed arm left 1,385 versus 719 positive intervals. All these comparisons condition on existing tracks. Unknown alternative beam links, lost clicks and newly formed tracks remain outside the replay.

## Same score with opposite changes

[mirror.py](mirror.py) applies the [exact check](mirror-plan.md)
to the same 356 pairs. Compare its output with [mirror.txt](mirror.txt).
Add `--details` to print local row numbers and exclusions. Each
calculation reflects every bearing about the fitted line at the same
time. The code checks equality of mean, slope and residual sum of
squares with rational arithmetic, and verifies that a pre/post slope
contrast changes sign. Bounds include the rounding of the angles
and omit windows too close to a rounded onset.

Of 58 pairs with two complete windows on each side, two had uncertain
signs. The remaining 56 on 52 local tracks in 49 files and 27 weeks
passed both the sign and step checks. Of those, 29 increases become
decreases and 27 decreases become increases. With the most represented
week removed there are 50. This conditional construction does not
recreate the beam assignment in [far.py](../adeon/far.py).

## 27 December follow-up on later bearings

The [suggestion on behalf of @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3626#issuecomment-8107690605)
gave the case counts and approximate interval rates. The exact draws
were unavailable. Codex wrote the [plan](after-plan.md), the post-click
fits and a second implementation of their main tests. These analyses
reuse the published tables. The original plans and outcomes stand.

* Compare [after.py](after.py) with [after.txt](after.txt). G requires
  four centres after the first slow click. H requires four complete
  later windows in the file. Expect 195 pairs in G and 175 in H,
  later scores −0.001757 and −0.020863. Only 31 pairs in H support
  the additional earlier contrast. In the first run a two-point
  earlier line had a slope but its unused error calculation divided
  by zero. Computing just the raw slopes there removed the warning
  with identical results. No case was dropped.
* At 20% assignment expect 510 and 631 positive intervals on G when
  using each fit's standardized units, then 538 and 514 under the
  primary common angular change. Of 39,021 assigned pair-trials,
  1,430 triggered a step or bearing warning. Restoring those to
  baseline gave 507 and 466. Dropping the busiest week gave 526
  and 513. All counts include 1,000 trials with zero invalid.
  In `two gates` the first column uses 4,000 week draws. The next
  four split all trials into towards, away, small and open.
* [check_after.py](check_after.py) reconstructs the roster from the
  [separate reader](verify.py), fits the observed path and a unit change
  and checks whole-week intervals, other-day ranks and paired changes.
  Compare with [check_after.txt](check_after.txt). The two counts
  1,806 and 1,374 are numerators including the observed case.
* [cross.py](cross.py) follows the [crossed comparison](cross-plan.md).
  The first two rows of [cross.txt](cross.txt) switch the units used
  to set a capped target. The last three use one assignment per
  local track, common side flips by file and a fixed increment in
  degrees per minute. They have no added noise. The two regression
  methods check each imposed change. The uncertainty in hit differences
  describes simulation draws on these files only.

## Observations

The measured whole-track score repeats at +0.000096 (95% whole-week interval −0.131 to +0.134, other-day p = .8901). A weighted regression of direction agreement against w gave a slope of +0.112 (−0.177 to +0.403). Transferring onset schedules between files with the same season, length and bout count gave a slope at least as large in 692 of 1,999 draws. Two files with three pairs had no matching donor and retained their schedules. The upper rank is .3465. No clear evidence of an onset-specific trend emerged.

The recorder supplies a common clock. The first recorded click need not be the first one a whale hears. Bearing changes can arise with straight swimming, common movement, echoes, masking or switching tracks. Both bout and track selection use later observations. Testing a response would require independently followed animals before and after plausible arrivals on new dates, including movement through silence.

**Implementation correction.** The first calculation classified 92 full and 162 partial transfers by testing floating-point equality to one. Thirty values were just below their exact value. Direct endpoint comparisons and an independent integer recount give 122 full and 132 partial. No detection count changed.
