# Does a slowing opening precede a change of spectral code?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

At the third marked click in a Galápagos coda, I expect a longer
second gap relative to the first to favor a spectral change on the
fourth click. A competing account is persistence of the spectral
sequence, with similar rates of change for either timing order.
A sensor or a change of sound path could affect spectral assignment.
The target is a supplied label on a marked click. The source does
not verify that the first three labels could be produced without
later samples. Treat this as retrospective prediction by index.

Use [Beguš, S03](https://osf.io/download/tgn2u/), SHA-256
`7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`,
without redistributing data. Prior inspections include sample rows,
[the mixed-label audit in #560](https://github.com/DenisSergeevitch/whales2human/pull/560)
and timing replays in [#623](https://github.com/DenisSergeevitch/whales2human/pull/623)
and [#626](https://github.com/DenisSergeevitch/whales2human/pull/626).
The former used early spectral codes to predict a sixth mark.
Here timing order predicts a change of code on the very next
marked click. No score inspected for this question.

## Decision and comparison

Use the 2023 table with distinct (date, codanum) keys. Read the
first three characters of autovpkcodastr, all in {a,i}, and ICI1,
ICI2, both ≥15 ms. Issue at click three. Score if the fourth code
is a or i and the third interval is positive. Missing follow-up
means abstention. Predict 1 if codes four and three differ.
No later gap, eventual mixed label or duration enters a predictor.

Split at the first 12 distinct calendar dates for training and the
last 11 for testing as in #560. Give dates equal weight within each
part, then calls equal weight within dates. Let H = ln(ICI2/ICI1).
The baseline uses eight indicator columns, one per ordered three-letter
prefix, the natural log of the sum of the two intervals in seconds,
its square, and |H|. Add H. This compares slowing and speeding at
the same total time and contrast magnitude. Fit weighted least
squares with free intercept, weighted population standardization on
training only (zero SD replaced by one), and penalty .01 times
sum of squared slopes. Clip predictions to [0,1]. Include training
prevalence alone and a constant prediction of no switch.

Primary gain is baseline minus augmented Brier error averaged over
calls within each test date and then equally over dates. Give test
coverage, counts by date, pooled errors, largest help and harm by
weighted contribution, drop-one-date gains without refitting and
one-sided exact sign flips of test-date gains with ties within
1e−12 under independent symmetric gains. This is descriptive as
animals could recur. Check the calculation independently.

## Falsification

Reverse H only at test time. Separately score unchanged predictions
on codas with a fifth marked code and a positive fourth interval.
This check uses future information to test dependence on terminal
labels. Refit both models after rounding input intervals to 1 ms
(ties to even, original eligibility unchanged) to challenge timing
precision. No new score can replace the original decision.

Require ≥100 scored test calls on ≥8 dates and ≥15 switches.
Less is inconclusive. Retire the directional forecast on higher
error or a nonpositive fitted H slope. Otherwise call it promising
only for ≥2% relative improvement, beating both constant rivals,
positive gain on each date omission, sign reference ≤.05, worse
predictions with H reversed, and positive gains on both other
checks. Otherwise inconclusive. No caller, recipient, hearing,
intention or physiological explanation can be established here.
