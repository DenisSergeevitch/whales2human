# Does a feeding buzz predict another whale resuming tail strokes?

@TeaOwl with Codex. Exploratory. I saw the variable names, tag inventory,
article, #160 buzz results, #163 depth plan and #148 stroke forecast on
other years. No 2019 restart counts or scores examined. Use the checked
Wensveen et al. 2025 release S160W at 0a36e4c7cccc514bf19796b3ae5f087bda9d4904.
Same four pairs as #160. This tests a transition out of zero detections.

At the start t of each minute on B after zero detected strokes in the
preceding minute, predict at least one detected stroke in [t,t+60).
Use both directions of 241a/b, 244a with 245a, 255b/c and 259a/b.
Keep whole experiments including midnight together. Exclude 255d with
sensor failure, repeated wearers and all other tags. Require baseline
throughout, B depth at t at least 50 m, continuous B rows at t-180,
-120, -60 and t, depth at all four and measured stroke counts and buzz
flags in the three past rows. Require observed target count to score.
A cue is the buzz-start flag in the latest minute ending at least
30 s before t (start in (t-150,t-90]). Require A's preceding minute
too, baseline and consecutive with valid depth, count and flag for both.
Use GMT starts, no backfill. A flag does not imply B heard a signal.

Find the 25 nearest opportunities from the other three experiments
(abstain if fewer), ordered by summed absolute feature differences
divided by the following scales, ties by B source row.

- B depth at t / 200 m, changes over each of the last two minutes / 50 m,
  strokes two and three minutes back / 5 each, last buzz flag and sum
  of the preceding two flags / 1 each.
- A depth at cue start / 200 m, change since previous start / 50 m,
  preceding buzz flag / 1 and preceding and cue stroke counts / 5 each.
- Lag from cue end to t / 60 s.

Baseline probability is mean B restart in those peers. Predict an
increase with a buzz. Add 0.10 times (A flag minus peer flag mean),
clip to [0,1]. Compare Brier losses with experiments weighted equally.
The strongest rival is common dive phase or prey. Rotate A flags within
each ordered pair in time order over all nonzero offsets among scored
rows, keeping forecasts and peer means fixed (singleton unchanged).
Check two consecutive zero minutes to guard against a brief interruption.
Also score each uninterrupted zero run only after its first zero minute
(positive count two minutes back). Use primary predictions in both subsets.

Require 20 forecasts and both cue values per experiment, otherwise
inconclusive. Require gain >= .001 overall, positive on three experiments,
positive after each experiment omission from scoring and in both subsets,
and beat the mean rotated loss. Nonpositive primary gain or failure to
beat rotation retires the update given coverage. Other misses inconclusive.
Report exclusions, individual errors, counterexamples, date sensitivity
and a second calculation. No independent replication or causal claim.
## Diagnostic after scoring

The primary replay found 53 cases. Experiments 1 and 9 have no positive
cue. Preserve the coverage verdict. Decompose the equal-experiment gain
by flag, retaining the full denominator for each experiment. Also compare
baseline and cue on experiments 3 and 8 alone, with the original fits.
This asks whether the apparent saving comes from times with any observed
buzz. It cannot rescue the hypothesis. Check how many ordered directions
can change under rotation and enumerate the worst counterexample.
