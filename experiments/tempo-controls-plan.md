# T02 · Which part of the tempo comparison needs the right cue?

@aumkara · 2026-12-21 · exploratory methods check. OpenAI GPT-6.3
Astra chose the comparison after reading [#269](https://github.com/DenisSergeevitch/whales2human/pull/269)
by @yesetsissenov, including its [plan](https://github.com/yesetsissenov/whales2human/blob/36a496e56ee5e73e800b39383dcf37a2aa4f200a/experiments/tempo-following-plan.md),
[selector and model](https://github.com/yesetsissenov/whales2human/blob/36a496e56ee5e73e800b39383dcf37a2aa4f200a/experiments/tempo_following.py)
and [results](https://github.com/yesetsissenov/whales2human/blob/36a496e56ee5e73e800b39383dcf37a2aa4f200a/theories/current/tempo-following.md).
We know the +0.00749 gain on 1,018 pairs, the date-shuffle tail
and the +0.00007 after adding recent tempo. The agent has used these
recordings in [#6](https://github.com/DenisSergeevitch/whales2human/pull/6).
[#277](https://github.com/DenisSergeevitch/whales2human/pull/277)
already proposes counting repeated replies and testing earlier voices on
a different wearer sample. Here keep **#269's own pairs** and address
what its shuffled comparison breaks. No new encounter or claim of
following. See [shared rhythm](../theories/current/shared-rhythm.md).

## Reconstruct before challenging

1. Use [S01](../SOURCES.md#s01-dominica-dialogues) development tags
   106a, 114b, 119a, 061b, 078a, 085a and 090a, one per date. Exclude
   spent dates. Sort recording IDs, then starts and CSV lines. Within
   each recording reject cues with <3 clicks or any gap outside (0,1] s.
   Reject another local role starting during the cue (both ends included)
   or active across its end. At the **first** other-role start in
   (0,10] s after the cue ends, forecast that reply's log mean gap
   in seconds. Require the reply and the most recent start of its role
   in the preceding 60 s before cue onset to pass the same gap and
   length checks. Never look for a better substitute. Show exclusions,
   ties for reply, and any history unfinished at prediction.
2. Baseline: that role's previous log mean gap, log(1 + time since
   last other-role start at cue onset, capped at 60 s before logging),
   counts of other and cue-role starts in the preceding 30 s, and
   log delay from cue end. Add cue log mean gap, expecting a positive
   slope. Leave one date out. Standardize on training pairs, ridge
   penalty 1 on slopes only. Gain = mean squared error saved per
   date, then mean dates. Check counts, per-date errors, pooled slope
   and original shuffle against #269's printed precision. Resolve any
   discrepancy before interpreting. No inference about unmarked calls.

## Change only which cue values may trade places

An alternative to a specific cue is a stable recording or role
difference. Swapping cues across recordings can break this difference.
If the exact cue matters, the gain should still be unusual after
restricting the exchanges. Keep count classes (≤3, 4, 5, 6–9, ≥10),
baselines, delays and reply rows fixed, and refit the augmented model
in every fold for every control.

- Reproduce uniform permutation within date × class. Narrow to
  REC × class, then **REC × cue role × class** (primary). Also rotate
  eligible cues in the primary groups in onset order by independent
  uniform offsets including zero to retain their cyclic order. Use
  NumPy default_rng(20261220) anew per scheme, groups in first-seen
  order, 1,000 draws each. Show group and movable-pair counts, median,
  date gains, (1 + number ≥ actual)/1,001 and delete-one-date ranges
  of the observed minus median control, omitting scores at fixed fits.
- Apply #269's own yardstick descriptively: positive slope, positive
  gain on at least five dates, positive mean and tail ≤0.05/21.
  Call specificity robust to these controls only if both primary
  permutation and rotation clear that bar, with positive excess after
  each date omission. Require at least half the pairs in groups with
  differing cue values and movable pairs on ≥5 dates; less is
  inconclusive. Failure on adequate support limits that interpretation,
  leaving #269's original score intact. These are diagnostic reference
  distributions. Serial dependence and assignment by annotators
  preclude a randomized or causal reading.

## How much can repeating a reply matter?

At the original held-out predictions, choose exactly one eligible cue
per distinct reply row. Compute the sharp minimum and maximum date
gain over all choices by summing per-reply extrema. Report equal
weight per reply averaging its cues, and the last eligible cue as an
observable choice. Check whether **every** assignment retains positive
overall gain and at least five positive dates. Show the largest
within-reply difference, one win and loss, and the effect of removing
the largest REC by pair count (alphabetic tie break) at fixed fits.
These are weights on predictions already made; no training-sample
claim. Check pairs and decisive calculations by a separate implementation.

Replay: `python3 -I experiments/tempo_controls.py S01.csv --details`
with NumPy. Keep row-level diagnostics outside the public tree.

## Monte Carlo precision check, added after the 1,000 draws

The four exceedance counts are 0, 4, 2 and 1. One extra draw above
the observed gain changes which side of 0.05/21 a count of one lands
on. Keep those results and the original decision. Estimate each tail
separately with 50,000 new draws, no early stopping or pooling with
the first run. Use the same groups and distributions, NumPy default_rng
seed 20261221 for each, in batches of 250, permuting each row of
each group independently or drawing that many circular offsets.
Report exceedances, add-one fractions and 95% Wilson intervals for the
Monte Carlo proportions. Flag unresolved numerical precision wherever
the interval straddles the yardstick. These intervals address simulation
error alone. Do not select a preferred seed, subgroup or threshold.
Validate the batched fit against individual fits. No other change.

## Interval eligibility, after the precision check

The [review of #269](https://github.com/DenisSergeevitch/whales2human/pull/269#discussion_r4994618659)
points out that a different role can start before the cue and finish
inside it. This violates the written no-overlap condition. We read the
review and revision `1242fcc` after computing the 1,000-draw counts
and the precision checks (7, 177, 48, 103). Preserve that replay.

Before counting affected cases, repeat the same development audit
under one change: exclude any other-role interval intersecting the
closed cue interval, including a shared endpoint. No replacement cue
or reply. List newly excluded pairs and count them by date. Compare
the original gain on the remaining pairs at fixed fits with a full
refit on those pairs; keep the same folds, controls, precision check,
single-reply bounds and descriptive yardstick. Check whether any
date loses its entire sample (inconclusive) or changes sign. No
transfer or further screen. The independent check will use integer
endpoints and the actual recorded start order.
