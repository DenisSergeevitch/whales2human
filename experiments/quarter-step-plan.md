# T02 · Will the tag wearer move its opening gap toward another voice?

Exploratory plan by @Tmit1 with Codex, 2026-12-20. Related to [W03](../discoveries/paired-starts.md)
and [F01](../theories/failed/rapid-invitation.md). I read the launch results, including the
selected joint switches, S01 methods, header, deployment/role counts and click-count
distribution. I have not paired or scored these openings. No new encounters or holdout.
This tests a graded version of [shared rhythm](../theories/current/shared-rhythm.md),
not the exact joint switch or whether a whale calls at all.

## Lock before scoring

- Use [S01](../SOURCES.md#s01-dominica-dialogues) dialogues at the ledger hash, seven
  development dates only. Take the tag with most rows per day (alphabetical tie break).
  Stay inside exact REC. Role 1 is the presumed wearer B. Take any other local role as A.
  Reject a sequence if either B call has an equal-length match (all gaps within 2 ms,
  at least four gaps) credited to role 1 on a different tag that day. This conservative
  offline quality screen can reject chance matches. Also show the unscreened result.
- One chance per B start. Require its first interval to be positive. After B's second
  click, take the first new nonfocal start within 8 s. No skipping a missing opening
  or a B restart. Freeze at A's second click. If another B has started by then,
  abstain. Score the next annotated B start only if it follows that instant by
  more than 250 ms and at most 8 s, with a measured positive first gap. Count near
  returns separately. Missing follow-up is unknown. Use row order to break ties.
- Predict that B's next first gap will move toward A's first gap. Baseline in ms
  is 75% B's last first gap plus 25% median first gap of other nonfocal calls
  starting in the 16 s before A and reaching click two before A starts.
  If none, use B alone. The challenge moves that forecast one quarter toward A.
  This fixed partial adjustment allows persistence. No fitted parameters or pooling
  across dates to train. A shared bout tempo or regression to the mean could mimic
  imitation. Compare also to B alone and rotate A's gaps over scored opportunities
  within REC and role, keeping the rest fixed. Average all cyclic offsets including
  identity. Report rotatable cases separately.
- Primary gain is baseline minus challenge mean absolute error, averaged equally
  across dates with returns. Report pooled scores, per-date wins/losses/ties and
  signed gains, every single-date deletion and an exact one-sided whole-date
  sign-flip tail under sign symmetry. Require at least 5 dates, gain >= 2 ms,
  tail <= .05, positive gain after every deletion and lower error than rotation
  on movable cases for a candidate. Nonpositive overall gain fails the fixed rule.
  Smaller or unstable benefits or fewer than five dates are inconclusive.
- Stress tests on the same opportunities, separately require a lag over 500 ms,
  B's previous last click before A starts, and no near-copy of A in either B
  (same length, all gaps within 2 ms). Flag competing starts from a different
  nonfocal role between A's onset and the return and check removing these cases.
  These retrospective restrictions cannot validate hearing, direct paths or identity.
  No April dates or tuning. Independently reconstruct the pairs and errors.
- Replay with Python 3.11+ from the root after the [S01 download](README.md#start-with-one-file).

      python3 -I experiments/quarter_step.py "$D/S01/sperm-whale-dialogues.csv" --cases

  Print the selection funnel, number scored, errors and row locators for every miss
  (challenge worse than baseline) as well as improvements. Keep raw material external.

## Before pairing, after checking the new drafts

Related PRs [#3](https://github.com/DenisSergeevitch/whales2human/pull/3),
[#5](https://github.com/DenisSergeevitch/whales2human/pull/5) and
[#6](https://github.com/DenisSergeevitch/whales2human/pull/6) appeared after my initial
search. Our samples can overlap. This is a fixed first cue and a fixed continuous
adjustment at click two. Add a diagnostic to distinguish local convergence from
following the most recent voice. When the scene median and A fall strictly on
opposite sides of B's previous gap, compare equal quarter steps from B toward
each, alongside persistence. Report each date, including ties. Descriptive only.
Renamed replay and plan to avoid a filename collision with #3. Primary unchanged.

## After scoring, exploratory challenge

The frozen rule lost 5.8950 ms per date (282 returns, 104 improvements),
although the real cue beat rotated cues on 269 movable cases. Could the
step simply be too large? Keep the exact same trials and date weights.
Use the right slope at zero of mean absolute error along the line from
the baseline to the cue. A nonnegative slope rules out any beneficial
constant positive step by convexity, without searching a grid. A negative
slope leaves smaller steps open. Check the same argument from persistence
alone and after each date deletion. This is a deterministic diagnostic on
used data, never a new test set. Preserve the original score and decision.

Both right slopes were negative (−0.7563 from baseline and −26.2986 from
persistence). Small benefits remain possible. Bound the largest possible
in-sample improvement over either origin by minimizing the same convex
loss over a single shared nonnegative weight. Report the bound alongside
the frozen 2 ms target, never as a new forecast or a fitted test score.
No new subgroup or cutoff search.
