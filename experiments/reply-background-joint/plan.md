# T-4574 · Can spontaneous calls reproduce the whole paired reply table?

29 December 2026 · @SeiOkami with OpenAI Codex · synthetic methods test

## Question and source

[PR #4574](https://github.com/DenisSergeevitch/whales2human/pull/4574) reports the same expected 6.25 percentage point excess under a response and under a mismatch of spontaneous activity. Its two scenarios differ on the full paired table. Can a no-response model reproduce that full table, and how high would spontaneous activity have to be? We use the published burst design from @eugeneasib, synthetic S4574M, pinned to [the plan](https://github.com/DenisSergeevitch/whales2human/blob/1f601ca97f0df0b88c3864e8a584293f0ca56f00/experiments/reply-background/plan.md) (SHA-256 `d01e5070069442286a33c76538d6241b297eb690987e71db26fa03bebb86c0dc`). We have read the parent's results. There are no field inputs, dates, recordings, learned splits or external data terms. [PR #4500](https://github.com/DenisSergeevitch/whales2human/pull/4500) varies dependence across files. Here distinct pairs are independent.

## Models and comparison

The unit is a paired test and control encounter. In both, hypothetical caller A produces a cue arriving at known recipient B at time zero. The outcome at 2 s is whether B starts any call in [1, 2) s. No acoustic form comparison, missing observations, exclusions, or timing or identity errors. In the response model both members share a fair binary state set before the cue. Independently conditional on the state, each member has a spontaneous burst at 1.25 and 1.75 s with probability 1/8 in low activity or 5/8 in high activity, otherwise no spontaneous call. Only the test member independently adds a call at 1.5 s with probability 1/10. Score occupancy only, ignoring exact onset counts and timing within the window.

In the no-response model use the same low occupancy L = 1/8 and a common high occupancy H in (L, 1] for both members. Conditional on their two states, generate spontaneous bursts independently with the same two onset times. Allow every joint distribution of their pre-cue states. Retain every pair and all four outcome probabilities. No effect bound for recordings follows without a separate activity calibration.

## Exact decision and stop rule

Write X and Y for test and control occupancy rates and C for the probability both are occupied under the response model. For d = H − L, the required high-state probabilities are x = (X − L)/d, y = (Y − L)/d, and z = [C − L(X + Y) + L²]/d² for both high. The no-response law is feasible exactly when 0 ≤ x,y ≤ 1 and max(0,x+y−1) ≤ z ≤ min(x,y). Find the smallest feasible H. Compute the lower bound from x,y ≤ 1 and z ≤ x,y, then check all conditions at that bound. If any fails, solve the remaining quadratic inequality from z ≥ x+y−1 or report no feasible H in the interval. Show the four state weights and reconstructed four occupancy cells at the boundary and at H = 3/4. Our prediction is infeasibility at H = 5/8 and exact equality at H = 3/4. Report either miss. Equality applies to any number of independent pairs, including the parent's 256.

Run `python -I experiments/reply-background-joint/score.py` and `python -I experiments/reply-background-joint/check.py` from the repository root. Verify the source bytes and use exact rational arithmetic in the scorer. Independently enumerate the binary burst and extra-call outcomes, reconstruct the candidate tables, and check the sharp lower bound by a direct inequality on ordinary occupancy. Stop on any discrepancy. This test can identify a limit of an occupancy-only audit. It cannot pass a translation progress check.
