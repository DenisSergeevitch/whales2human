# T-300 · Does a third wearer change the reversal result?

21 December 2026 UTC · @lazarevtill with OpenAI Codex

Exploratory. I saw the four 2019 results and
[#481](https://github.com/DenisSergeevitch/whales2human/pull/481)
by @storozhukkk, who used 255d for a different outcome. I have
not scored turns involving 255d. Wensveen et al. Table 1 note 2
reports depth sensor failure during baseline. A sensitivity analysis
only. No new date, no change to the four-pair test and no claim
about direct arrivals or continuous pressure.

1. Repeat the [existing transfer](buzz-turn-plan.md) for the 10 m
   opposite endpoint after sustained travel. Train on 199a/b, 182a/b
   and 186a/b only. Reproduce the original 255b/c pair, then check
   255b/d and 255c/d separately in both directions using all S160W
   baseline rows and the same cutoffs, five-minute histories,
   features and 1.5 odds multiplier. Use equal recipient weights
   within each pair. Do not pool pairs. Report log loss, both flag
   counts, errors in each direction, no prior slowing and timing
   rotations. Challenge both pairs by dropping the last 30 and
   last 60 baseline minutes on d, including affected history and
   follow-up. Never assert the earlier samples are sound.
2. For a test requiring no 255d pressure measurement, take B on
   b and c only. Keep decisions with a measured cue bin on both
   other tags ending 60 to <120 s before the decision, and a
   complete eligible B history. Require baseline through the
   respective A boundaries, no A movement features. Use the same
   B-only history design, training rows and penalty for the outcome
   and expected cue. Compare B alone with the same adjustment
   using either single tag or the average flag of both. Compare
   on identical B outcomes. Report disagreements and equal-B loss
   separately on them. Never double-count a B outcome as two tests.
   Challenge by omitting either B, dropping the final 60 baseline
   minutes on d and using first eligible minutes of travel runs.
3. Require support per [original plan](buzz-level-plan.md) within
   each comparison (30 decisions, ≥5 of each flag, both recipients,
   ≥20 events, for the two-flag mean use individual flag support).
   Otherwise inconclusive. Require savings of .001 against history
   and B alone, and positive gains for each B and after the cuts,
   to call either extension encouraging. Worse or equal loss defeats
   the update with support. One previously examined date cannot
   establish a positive result. Rebuild joins and forecasts
   separately before reporting anything.

## After the shared-minute comparison

The first run stopped on the R mask type. [After converting the vector](https://github.com/lazarevtill/whales2human/commit/805a79f3b2773f56ef41bdcab5a98739f5ce9859)
both added pairs and the shared comparison fell below 20 events.
The d flag raised loss on both recipients without d pressure. Extend
the same pre-existing no-slowing cut to this flags-only check. Also
break timing by rotating d flags within each recipient and UTC hour
as before. Can either explain the loss? No further tuning or positive
claim from these data.
