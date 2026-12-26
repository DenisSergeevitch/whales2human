# Decision record · 2026-12-23

The [plan](plan.md) is the first commit. These notes describe the
decisions recorded with the scorer. The commit order alone cannot
establish whether the outcome had already been seen. There were 430 and
67 signed arrivals. The simulated k=0.5 gate detected 677/1000, below
800. The data cannot exclude this effect with the planned sensitivity.
Proceed to report the predictive errors without changing any threshold.

* Use weighted regression with sd below 1e-12 treated as constant.
  The two stage-specific fits keep dates equal also within each fold.
  For sensitivity refit the strict subset, grouping by original chains.
  Omit both FORK dates in a single deletion. Omit a later date from
  evaluation only. Jackknife SE is sqrt(G−1) times the population SD
  of the G grouped deletion gains. Report decoy gain on both panels.
  The shifted outcome uses the sign as an impossible predictor, never as
  a forecast. Rank individual help by unweighted squared error saved.
* The simulation models chain-level shared noise but not unobserved
  synchronous acceleration. Also run a deliberately confounded example
  with the same design and noise, seed 64204. Let a shared unobserved
  state set the observed sign, adding one times that state to BOTH
  pre- and post-window outcomes with separate noises. Count hits for
  each, then hits on both. This tests a rival, not empirical power.
* The H3 screen found increases and decreases on three primary dates.
  Extend the acoustic inventory separately to every tag in S19A,
  including the two 2016 dates with published calf records (115,133).
  Report at most one vote per date with both signs on one tag. Alternate
  views do not enlarge the H1 panel. A coda sequence is eight calls,
  regardless of click count. Never score a departure without roles.
* The different arms have different estimands. We will not combine
  p-values or promote the strongest observed trend as a discovery.

The extended H3 inventory stopped before H1 scoring on a blank Focal
field. All 157 blank records belong to 133b. They cannot establish an
external call. Retain the tag in the inventory and exclude these rows,
as the original Focal=0 rule requires. No H1 tag has a blank.

## After seeing the scores · 2026-12-23

Both panels lost to history and predicting zero. No threshold changes.
Two concentration checks follow, with no vote on the verdict.

1. Refit H1 keeping only the earliest retained return in each original
   chain. Separately refit on the strict rows that also had a far pulse
   flag on the return. Report survivors and both signs. The pulse screen
   can select unusually easy or late-in-deployment calls. It does not
   identify a source.
2. Count the largest possible number of non-overlapping H3 blocks with a
   nonzero change within each voice (earliest finish first, no shared
   calls within a voice). Report primary tags only. This measures repeat
   use of rows, not independent animals. For H4 construct two synthetic
   event histories with identical per-minute stroke counts but opposite
   before/after differences. No new biological endpoint.

Keeping only the first retained return in a chain improved on ridge
history in both panels (+5.32%, +7.01%) but still lost to zero. This
was found after scoring. Challenge it with the unchanged pre-band,
pre-cue and decoy comparisons. To isolate whether the rich baseline
itself was weak, also predict Y = s times the training weighted mean
of sY (no intercept or other feature), versus zero, using the same
folds, on first returns only. No replacement of the primary test.

The post hoc single-coefficient model on first returns beat zero in
both panels (MSE 35.95 and 32.94). Check the same rule by date, before
the cue, with the original decoy and under the grouped omissions. Report
all. These follow-ups reuse the outcomes that suggested them.


## Review checks · 25 December 2026

The original five-millisecond test checks only the starts of the three
patterns against every available click from other rows. The primary
decoy borrows from the next chain within date. For unequal lengths
target index j takes donor index floor(j × donor size / target size),
zero-based. The first-return sign-only decoy used the previous chain.
[review.py](review.py) checks the alternative reading of the centres
and both opposite donor directions, keeping the original comparisons.
These checks followed review. No original plan or score was replaced.
