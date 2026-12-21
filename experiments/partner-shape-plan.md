# Does a change in one voice's rhythm help forecast another's next rhythm?

Local exploratory plan, 20 December 2026. @eugeneasib with OpenAI Codex.
Parent [T02](../theories/current/shared-rhythm.md). Prior work including
PRs #61, #65, #73, #135, #151, #158, #204 and #225 was known. S01 was
already used for other questions. Before this plan a support screen found
99 eligible sequences before checking double credits, 90 with two earlier
wearer marks. The extra sw103a day yielded none. No shape scores computed.
No use of the six spent S01 dates. This is a new forecast on reused data.

## Forecast

For the first four inter-click intervals of any coda define r as
ln((g3+g4)/(g1+g2)). Multiplying every interval by the same factor does
not change r. A more positive change means the second half took longer
relative to the first. Predict the change y = r(B) - r(B0) from a second
voice's history. Does adding x = r(A) - r(A0) improve error? The prediction
is lower absolute error. Shared tempo, generic five-click contours,
regression toward typical patterns and shared activity are strong rivals.
This is a test of additional predictive information, not of imitation.

## Fixed sample and timing

Use the S01 dialogue file at 7228c8eed2cc27ddd23b74c51aeccec9d762389e and
one view per development date, sw106a sw114b sw119a sw061b sw078a sw085a
sw090a. As in T-225, flag any local role 1 credit that matches a different
tag's role 1 on that day in click count and every interval within strictly
2 ms. Never use a flagged wearer mark as target or history. Use all onsets
for local activity and interruptions. Only compare within the full REC.
Order by TsTo then original row, header = 1. Reject malformed times or
intervals. Each nonwearer role A is a local label. B is the putative tag
wearer (role 1). Neither is an independently verified individual.

At A's fifth click, require a unique A onset, no other onset from A's
start through its fifth click, and at least five clicks of A. In the 30 s
before A's onset require the latest A0 (same label as A) and latest B0,
both with unique onsets and fifth click no later than A starts. Include
exactly 30 s. Do not skip short, disputed or ambiguous calls. B1 is the
second latest B in that window if it also qualifies, otherwise unavailable.
The very next marked onset after A must be uniquely B, strictly after
A's fifth click and within ten seconds of it. B must reach click five and
be undisputed. No exclusion on number of clicks beyond five. Log failed
opportunities. No marked next call cannot establish silence. The forecast
is conditional on a scorable next turn and never uses B or the future of A
for features. The response could be underway away from the recorder.
Exclude no rows by eventual forecast error.

## Models and evaluation

Leave a whole date out, including every view from that date. On remaining
dates give each date equal weight and each row within date equal weight.
Weights sum to one. For each column subtract its training mean and divide
by training population SD, using scale 1 for SD below 1e-12. Predict y by
weighted least squares with an unpenalized intercept and 0.1 times sum
of squared standardized-feature coefficients added to mean squared error.
No tuning. Evaluate these forecasts on identical rows.

- Repeat B0, i.e. predict zero change.
- H uses r(B0), log duration of B0's first four gaps, r(B0)-r(B1) or
  zero, B1 available (0/1), time from B0 onset to A onset, time from A0
  onset to A onset, count of all earlier starts in the same 30 s window.
- C adds r(A) and log duration of A's first four gaps to H.
- F adds x to C. As a sensitivity, H plus x alone. Adding x conditional
  on current shape can encode A0. No causal inference about change.

Primary contrast is mean across dates of MAE(C) minus MAE(F), positive
favours F. Also report relative gain divided by mean date MAE(C), daily
scores, wins/ties/losses (tolerance 1e-12), largest individual gain and
loss, pooled means and deleting each date from the evaluation of fixed
predictions. With all sign flips of whole held-out date contrasts report
one-sided tail including ties (1e-12 tolerance). Overlapping training sets
and related dates make this descriptive. Compare a true refit leaving
out the largest date entirely, ties by earliest date.

Controls on the same held-out predictions: require just two roles across
REC, require B at least 0.1 s after A5, require B after all of A and
A0 and B0 finished before A (strict). Separately take the earliest
eligible events in REC order that reuse none of A0, B0, A, B or used B1.
For a broken-link control, rotate x one event forward (use next x,
wrapping) within each (REC, A label), by A onset. Exclude singletons.
On that common subset refit C, F and rotated F with the same date folds.
This offline control can use later values, never as a prospective forecast.

Fewer than 40 scored rows or fewer than four dates with at least three
each is inconclusive. Otherwise a nonpositive primary contrast fails the
forecast on S01. A candidate needs at least 5% relative improvement,
whole-date tail at most 0.05, positive gain after every evaluation-date
deletion and largest-date refit, lower MAE than H and repeat, positive
within all four controls and a win over both C and rotated F on the
rotation subset with at least 20 eligible rows and three dates. Other
positive results are inconclusive. No reserve date available. No claim
of a language, a reaction, generalization or hearing.

Reproduce with Python 3.11+ and NumPy using
`python3 -IB experiments/partner_shape.py PATH_TO_S01 --out NEW_FOLDER`.
Preserve a private prediction file and independently reimplement key
checks. Link to the S01 source, do not redistribute inputs. The separate
coverage screen used only sw103a (2016-04-12) of Assayag et al. S19A,
aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93, with Whale=1 matching Focal=1.
