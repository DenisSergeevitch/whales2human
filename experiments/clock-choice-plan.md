# Can a displaced first interval tell us which clock wins?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [13-rule screen](https://github.com/weals-theater/whales2human/tree/0a60fe4186c559dd75ee6099f740aa239633e627/experiments/forecast-probes/latitude)
had one candidate. At mark four, A,B,C are known intervals.
Does |log A − (log B + log C)/2| predict that placing D,E at
A,B beats A,A for summed absolute errors of the next two mark
times? Brier fell .219595 to .182045 on S01 and .225275 to
.211125 on S02. These collections and [two more archives](https://github.com/DenisSergeevitch/whales2human/pull/915)
are already studied. The tests below have not been scored.

The forecasts agree on click five. Comparing errors on six reduces
exactly to (B−A) × (2(D+E)−3A−B) > 0. Verify this for every case.
The cue might simply say where the cut lies. As a check use the
empirical training distribution of (D+E)/(B+C) without any matching.
For each opening use the fraction on the winning side of the
cut (3A+B)/(2(B+C)), counting strict comparisons via exact fractions.
This predicts the winner with no need for specific continuity
between the opening and its ending.

Apply T-915 date and input rules at six marks with positive first
five gaps. Omit A=B. Require two eligible cases per date. Exclude
S02 dates from S03. Train on S01 and S02 separately, test each on
the other and on S782M and S03. Repeat excluding any gap under
10 ms. Reproduce the original history and cue forecasts. Add the
sign of B−A, log cut and their product to history. Compare this
stronger baseline with and without the original cue, including a
rotation of just the cue (test row i takes i+floor(n/2) on its date
in CSV order, wrapping). Keep ridge 10 with training scaling, free
intercept and clipping. Also compare to the empirical prediction
above. Weight dates equally on Brier. Require 30 calls and five
dates, with at least eight per class. Retire a general incremental
advantage if the cue fails to beat any of these three rivals in
any supported transfer. Advance only on six supported wins of ≥1%
with positive omissions and lower 95% limits against each and
positive gains on floor repeats. Otherwise open. Use 9,999 scored
date resamples, seed 41924. Report misses, ties and an independent
check. These are conditional timing targets within calls. No
listener attribution or evidence of perception.
