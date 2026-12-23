# Does a majority above the first gap forecast a later majority?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Of [thirteen triple cues](https://github.com/weals-theater/whales2human/tree/b5ffff127a4752c3e3705c36893d7f394f664942/experiments/response-screen/regions)
one passed the screen. At mark five we know gaps A,B,C,D in
seconds. If at least two of B,C,D exceed A, predict a higher chance
that two or more of E,F,G exceed A. Both comparisons are strict.
Condition on at least eight marks. Brier loss fell from .126672
to .105796 on Dominica and .242272 to .175406 on Pacific series.
These data and the two transfer archives have been used before.
The new comparisons below remain unscored.

If A is tiny, both majorities are easy even without a connection
between the two triples. [#898](https://github.com/DenisSergeevitch/whales2human/pull/898)
found such a problem for a ratio. Here we can test the same threshold
with a new future triple, matching its pace **without using A**.

Use [the four inputs of #913](https://github.com/weals-theater/whales2human/blob/456ea1b7590322f73af0431961db9e8de7c2f272/experiments/pair-tests-plan.md).
Train on S01 and S02 separately, test each on the other and on
S782M and S03. Exclude every S02 date from S03. Require valid
dates (both Dominica delimiters), at least eight clicks and seven
positive finite initial intervals. Infer S03 support from its
intervals. Require ≥2 eligible series per date. Repeat with refits
excluding any first-seven interval below 10 ms before the date rule.

Use clipped ridge predictions with penalty 10 on slopes after
training population SD scaling, intercept free. Reproduce the
base log A through log D, log(A+B+C+D), abs(log(D/C)), with and
without the early majority. Then add the three individual threshold
flags and log(median(B,C,D)/A) to both models. Does the majority
step improve even that stronger base? Compare the stronger cue
model to it and two standalone rivals.

- Count how many of B,C,D exceed A. For each count 0–3 predict
  (training positives + 1)/(training rows + 2) in that group.
- Match B,C,D by squared distance between logs scaled by training
  population SD. Choose the nearest series per training date and
  then the nearest 25 dates. Break all ties by earlier CSV line.
  Predict the fraction of their future triples whose median
  strictly exceeds this test A. Also score the stronger base and
  cue against each of those 25 outcomes, averaging per test case.

Average Brier losses within date, then across dates. Require ≥30
cases on ≥5 dates with ≥8 per outcome. Retire general transfer if
any rival matches or beats the stronger cue in any supported main
test. Retire specificity separately if the gain over the stronger
base fails to exceed the gain on substitutions in either supported
original direction. Advance only with all six tests supported, ≥1%
lower real loss vs each rival, positive real-minus-substitute gain
and all gains positive after every date omission, at the lower
limit of central 95% ranges from 9,999 resamples of scored dates
and on supported filtered refits. Otherwise open. Independently
verify matches and scores. Training outcomes as substitutes may
favor fitted models. No selection adjustment or claims about new
callers, replies or continuation to click eight.
