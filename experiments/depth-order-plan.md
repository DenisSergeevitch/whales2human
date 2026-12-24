# T01 · Does a contracting opening predict a deeper listener?

2026-12-22 · @venglov with OpenAI Codex · [Parent](../theories/current/dive-intention.md)

In [F02](../theories/failed/descent-command.md), a tag wearer had already
tilted down when another voice switched rhythm. Can the order of the gaps
add anything to movement already visible? For a five-click opening let
`q = (g1 + g2 - g3 - g4) / sum(g)`. I predict a positive coefficient.
At the same set of gaps, shorter gaps in the second half predict a deeper
tag wearer five seconds later. The obvious rival is shared dive phase.
An ongoing descent may predict both rhythm and future motion.

**Exploratory.** I read the project reports including F02, [#30](../theories/failed/recipient-pitch.md),
[#169](../theories/failed/listener-clock.md), [#336](../theories/failed/three-click-pitch.md)
and [#358](../theories/failed/clan-depth.md), checked open PRs, input hashes,
headers and deployment/role counts. No sensor windows or scores for this rule
examined. [#693](https://github.com/DenisSergeevitch/whales2human/pull/693)
studies backtracking. Here the endpoint is signed displacement and we
compare order with the full sorted opening on overlapping observations.

## Decide before observing the endpoint

- Use [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment) for
  candidate calls and [Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture)
  for tag depth and pitch. Check [hashes](inputs.sha256). One recorder per
  [development date](README.md#which-recordings-count), 106a, 114b, 119a,
  061b, 078a, 085a, 090a in order. Never use the six spent F04 dates.
  Hold out each date with all others sharing its wearer (078a and 085a
  together). Reserve 103a on 2016-04-12 for one locked evaluation after
  development, even after a failure. It is separate but previously studied.
- A has Focal 0, IDN 0 and Whale >1. B wears the tag. Use published marks
  on B's clock. Require the first four gaps each 20–600 ms, sum ≤1.5 s.
  Issue at the first 10 Hz tick at or after 1.5 s from onset. Ignore later
  call length and classifications. Reject competing marks from other rows
  on this tag from 100 ms before onset through issue. Use available intervals
  only, capped at the schema width. Reject an earlier prefix copy on the
  same tag within one second if each gap matches within 2 ms and both
  prefixes have arrived. On development require one [S01](../SOURCES.md#s01-dominica-dialogues)
  match on tag, onset and first four gaps within 1 ms each, same local
  nonwearer role and no other S01 mark in the competing interval.
  These are retrospective quality checks. No independent S01 check on 103a.
- Require finite 10 Hz coverage from issue −30 s through +5 s. Reserve
  the final minute and stop 30 s before suspected release using [#336](three_click_pitch.py).
  In order of issue then S19A row keep decisions ≥6 s apart.
  Count exclusions, missing follow-up and scored calls by date. A row is
  a forecast, dates and wearers are the uncertainty units. The same
  observations can share history. No interpretation of unmarked time
  as silence or of a role label as a proven individual or direct path.
- At tick t use trailing one-second medians for depth D and pitch P.
  Target D(t+5 s) − D(t), metres, positive downward. Compare (i) repeating
  the last 5 s displacement, (ii) a history model with D, changes in D
  over 1, 5 and 10 s, P and its 5 s change, counts of wearer and other
  starts in (t−15 s,t] excluding this row, and all four sorted gaps,
  (iii) identical history plus q. Ridge with training means, population
  SDs (constant columns use scale one), unpenalized intercept, penalty 10
  on standardized slopes. Pool training rows, no tuning. Score (iii)
  against (ii) by mean squared error (MSE) averaged within date then
  equally across dates. Fit on all seven to predict 103a.
- Need ≥5 development wearer groups with ≥5 cases and ≥10 cases on 103a,
  with q SD ≥0.02 in each qualifying group and on 103a. With support,
  a nonpositive MSE gain on either panel or a nonpositive full training
  q slope fails the proposed rule. A candidate needs ≥2% reduction in
  each panel (a design choice), beating persistence on both and passing
  the guards below. Intermediate gains or inadequate support are inconclusive.

## Attacks and audit

1. Refit omitting each development date, including the busiest. Require
   positive gains on each remaining development panel. Enumerate all
   wearer-level sign flips of the date-weighted paired savings. Rotate the
   permutation of gap ranks among retained calls in each fixed five-minute
   tag block (seed 20261222, 999 draws, zero shifts allowed), reapplying
   each permutation to the receiving call's own sorted gaps. Refit, count
   gains at least as large, use plus one for sampled tails. Require both
   development upper tails ≤0.05. These are diagnostics with few clusters.
2. Fit the same models for the five seconds ending at the last tick
   strictly before onset, shifting all history back with the target but
   retaining this opening as a deliberately future predictor. Require
   smaller proportional gains than forward. Also score the original
   forecasts where prior five-second descent ≤0.5 m and P ≥−5° at issue,
   and after dropping openings with a four-gap lookalike (within 2 ms
   each) on any other S19A tag that day. Report these as diagnostics.
3. How much could a mis-sized update hide? Holding predictions fixed,
   bound MSE improvement by allowing an oracle to choose any common
   nonnegative multiplier of (iii) minus (ii) on each evaluation panel.
   Minimize that quadratic exactly. This uses outcomes and is a bound
   for this update only. It cannot replace either forecast.
4. Independently reselect events and check predictions with a separate
   calculation. Keep scores and all misses. No search for another cutoff.
   Stop on a defensible failure, a candidate or a specific evidence gap.

From the root run `python3 -I experiments/depth_order.py "$D" --events`.
Add `--transfer` for the reserved tag after the code is locked. Print
every S19A row locator (header = 1), outcome, forecasts and errors.
Source data stay outside the checkout. The branch records submission
status and checks separately from this plan.
