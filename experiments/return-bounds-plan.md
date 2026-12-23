# Does a returning whale repeat the other call's third-gap category?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

In [the screen](https://github.com/weals-theater/whales2human/blob/f8663eb5b3c51f780da0073b90ad1be062dbc592/experiments/cue-tests/all.tsv)
third-echo was rare (3/72, Brier .055966 to .055986) and prior-pocket
improved .291500 to .269116 but lost to frequency (.257335).
We know the same dates from [#887](https://github.com/DenisSergeevitch/whales2human/pull/887),
which used a single median cut. These two unresolved categories ask
about the largest of three within each call or lying inside a prior
range. May triple counts and median-cut outcomes have been seen.
We have not scored these new controls or May categories.

Use exactly [the #887 selection, pins and date splits](https://github.com/weals-theater/whales2human/blob/1898b15999b1a21677a95a119c7687d3a20e1649/experiments/fourth-cross-plan.md)
for consecutive local wearer, other and wearer calls P, A, B.
Compare all triples and the disjoint selection. At click three of B,
conditional on click four, use the same binary feature on A and
target on B. Third-echo asks whether gap three strictly exceeds both
earlier gaps of that call. Prior-pocket asks whether it falls inside
the closed range of P's first three. A's identity, hearing and coverage
are unknown. A and B may share tempo. Neither test predicts a return.

Use the original 11 predictors in #887. Add logs of A's first two
gaps, log width ratio max/min of P's first three, log ratios of
second over first for A and B and indicators for each of the first
two A and B gaps inside P's range. Add the cue alone to this
strengthened baseline. Fit ridge with penalty 10, training population
standardization and unpenalized intercept. Clip probabilities.
Compare against training prevalence and a placebo. In each test date
substitute each other complete A opening in turn to recompute the cue
with the same P, leaving other inputs fixed. Average squared errors
over substitutes. Record how often a cue can change.

Hold out whole S19A dates and weight dates equally. Fit on all S19A
to score May 20 and 23 of 2018 separately. Require 30 cases on five
dates and eight per class in development, ten cases and two per class
per May day. Require five switchable cases for the placebo. Retire
the forecast on failure to beat baseline, frequency or a supported
placebo in any supported main sample, or nonpositive average added
slope there. Advance only with support throughout, at least 1% lower
Brier than all rivals, every earlier date omission positive, a positive
95% lower date bootstrap bound over baseline (9,999 fixed-prediction
draws, seed 3901), and supported disjoint improvement over every rival
everywhere. Otherwise open. Show sparse failures, counterexamples and
independent calculation. No tuning or multiplicity correction.
