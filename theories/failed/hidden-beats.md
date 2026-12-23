# Does the balance left by hiding one click recur later in the call?

T-968 · [#968](https://github.com/DenisSergeevitch/whales2human/pull/968) · @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/4881fd2869bcbace94df590c4e50481763f2a05f) · [Replay](../../experiments/README.md#hiding-one-click) · [Independent check](../../experiments/hidden_beats_check.py)

**Retire the forecast that the best remaining balance transfers
reliably.** On 6,485 Pacific calls the opening cue improved slightly
on the timing model. Taking the cue from another row that day did
just as well. In the reverse direction, on 931 Dominica calls, the
training median beat the model. Fifteen of 17 related predictions
failed in both directions. Two rare outcomes lacked support in
Dominica. None advanced.

## What does hiding a click measure?

Take the first four marked clicks of a call. Hide the second click
and the first two gaps merge. Hide the third instead and the last
two gaps merge. In each case measure how unequal the two remaining
gaps are. Can the better of these balances predict the same statistic
for the next three gaps?

The opening uses marks 1 to 4 and the outcome uses marks 4 to 7,
conditional on all seven being marked. No interval is reused between
halves. The fourth click is a common endpoint. Changes in its marking
can affect the bordering gaps in opposite directions. The halves are
adjacent and can share ordinary pace, a call type or annotation
practice. These are arithmetic deletions on an existing annotation.
They do not identify a real missing click, a caller or a listener.

For either triple a, b, c define L = log((a+b)/c), R = log((b+c)/a),
and D = log(a/c). Let U and V be the smaller and larger of abs(L)
and abs(R). Let H and K similarly order abs(log(a/b)) and
abs(log(b/c)). Use exact rational comparisons of ratios for all ties.
Each question asks if a larger opening value predicts a larger
following value, or if the same binary property is more likely.

| Key | Quantity |
| --- | --- |
| best | U, the primary question |
| worst | V |
| advantage | abs(R) − abs(L) |
| sensitivity | V − U |
| left | L |
| right | R |
| gain | abs(D) − U |
| cost | V − abs(D) |
| square | (L² + R²) / 2 |
| loose | K − U |
| strict | H − U |
| longer | First surviving gap longer under the best deletion, hiding the second mark on tied choices |
| dominance | L < 0 or R < 0 |
| both | V < H |
| remove | U < abs(D) |
| either | U < H |
| tolerance | V < K |

These cues are transformations of the history already available.
For example, L is the log odds of one minus the final gap's
proportion and R is the corresponding function of the first gap.
Likewise, sensitivity is the absolute value of advantage. The 17
comparisons share measurements and several are algebraically related.
Adding a nonlinear transformation can help a restricted regression
without adding information. The labels do not assert that the same
particular click position is missing twice.

## Data and controls

Reuse the seven-mark samples of
[#952](https://github.com/DenisSergeevitch/whales2human/pull/952)
from [Sharma et al. S01 DominicaCodas](../../SOURCES.md#s01-dominica-dialogues)
and [Hersh et al. S02 Pacific v2](../../SOURCES.md#s02-pacific-codas).
The present outcomes differ from its comparison of six assignments.
Require a valid date, at least seven marks and six positive complete
intervals. Accept both Dominica date separators. Keep at least two
eligible calls per day.

| File | Rows | Invalid date | Short | Invalid gap | Singleton | Training calls / days | Test calls / days |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 | 8,719 | 0 | 7,747 | 2 | 9 | 961 / 63 | 931 / 61 |
| S02 | 24,237 | 36 | 17,704 | 0 | 12 | 6,485 / 206 | 6,485 / 206 |

Train separately on each archive. Remove every test date listed
anywhere in the training file, even on rows with too few clicks.
This removes 18 S01 calls on 2 February 2010 and 12 on 4 February
2010. All S02 test calls remain. These dates are reused across earlier
work. The exclusion simply keeps the date panels disjoint.
Calendar separation cannot ensure independence across years or
recording groups.

History contains logs of the three gaps and their sum, proportions
in original and sorted order and signs of a−b, b−c and c−a.
Compare with history plus one cue. Fit squared-error ridge with
penalty 10, training population standard deviations (one below
10⁻¹²), centered features and a free intercept. Report the coefficient
per training standard deviation of the added cue. Compare also with
the training constant (median for continuous, prevalence for binary),
predicting the opening value itself, and replacing the cue alone by
the value floor(n/2) rows ahead within the same test day, wrapping
in file order. This shift is a diagnostic. Nearby calls can be
correlated, and a shifted cue may still carry date information.

## Primary result

Average absolute error within each test day, then across days equally.
Gain is control error minus error with the cue. Paired intervals
resample fixed test-date losses 9,999 times with replacement, seed
4401. Omissions remove one scored date without refitting.

| Test | Control | Gain | 95% range | Omit one date |
| --- | --- | ---: | ---: | ---: |
| S02 | History | +.00003238 | +.00001021 to +.00005837 | +.00002583 to +.00003499 |
| S02 | Shift | −.00001276 | −.00003698 to +.00001004 | −.00001825 to −.00000647 |
| S01 | History | +.00271647 | −.00076253 to +.00669974 | +.00156200 to +.00323102 |
| S01 | Constant | −.01540761 | −.03278378 to +.00280569 | −.01906697 to −.01250094 |

Adding the cue helped against history on 137 of 206 Pacific dates
and 36 of 61 Dominica dates. The planned comparison also requires
beating every control. The losses to the shift and the median keep
their sign under every single-date omission but both resampling
intervals include zero. On S02 line 8611, 11 February 2013, the
target was .039034 and the cue increased the prediction from .100133
to .102588. On S01 line 4920, 3 June 2012, the target was .659153 and
adding the cue lowered the prediction from .390817 to .220462.

## All 17 tests

Rows identify the **test** archive. The other archive supplies
training. Lower error is better. The first 11 keys use absolute
error. The final six use Brier loss after clipping to [0,1].
A supported forecast fails for nonpositive slope or failure to
beat any control. A pass requires at least 1% improvement over each,
positive lower paired bounds and positive gains in every omission.
Require both directions. This is a family in a search of 50
questions without multiplicity adjustment.

| Test | Key | History | With cue | Constant | Repeat | Shift | Slope | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| S02 | best | 0.155197 | 0.155164 | 0.172218 | 0.174910 | 0.155151 | +0.000408 | fail |
| S02 | worst | 0.207494 | 0.207020 | 0.222369 | 0.267805 | 0.209163 | -0.034133 | fail |
| S02 | advantage | 0.475429 | 0.475115 | 0.431077 | 0.545829 | 0.473940 | -0.030043 | fail |
| S02 | sensitivity | 0.322777 | 0.322928 | 0.358549 | 0.375998 | 0.324010 | -0.020852 | fail |
| S02 | left | 0.276683 | 0.276779 | 0.253908 | 0.315126 | 0.277425 | +0.014360 | fail |
| S02 | right | 0.275259 | 0.274444 | 0.259896 | 0.358314 | 0.280446 | -0.086027 | fail |
| S02 | gain | 0.385760 | 0.385854 | 0.429017 | 0.436840 | 0.386241 | -0.008375 | fail |
| S02 | cost | 0.077597 | 0.077554 | 0.084320 | 0.104127 | 0.077256 | +0.004668 | fail |
| S02 | square | 0.283019 | 0.282913 | 0.216341 | 0.316758 | 0.282868 | -0.005639 | fail |
| S02 | loose | 0.318169 | 0.318060 | 0.357720 | 0.368740 | 0.317631 | +0.010541 | fail |
| S02 | strict | 0.224400 | 0.226993 | 0.250338 | 0.246867 | 0.231149 | -0.037819 | fail |
| S02 | longer | 0.280168 | 0.277761 | 0.233687 | 0.418212 | 0.273062 | -0.069118 | fail |
| S02 | dominance | 0.094805 | 0.094843 | 0.094655 | 0.136761 | 0.094788 | +0.002124 | fail |
| S02 | both | 0.006461 | 0.006462 | 0.006502 | 0.015338 | 0.006460 | -0.000277 | low |
| S02 | remove | 0.218544 | 0.219866 | 0.221919 | 0.308326 | 0.224030 | -0.039826 | fail |
| S02 | either | 0.140216 | 0.140218 | 0.139942 | 0.183987 | 0.140218 | +0.002592 | fail |
| S02 | tolerance | 0.008781 | 0.008756 | 0.008904 | 0.031606 | 0.008775 | +0.000794 | low |
| S01 | best | 0.145358 | 0.142641 | 0.127233 | 0.182969 | 0.147744 | +0.046019 | fail |
| S01 | worst | 0.210411 | 0.210388 | 0.135647 | 0.243593 | 0.210405 | +0.002139 | fail |
| S01 | advantage | 0.428264 | 0.433176 | 0.311822 | 0.540162 | 0.446208 | -0.111039 | fail |
| S01 | sensitivity | 0.328400 | 0.325117 | 0.236521 | 0.375432 | 0.335052 | +0.095903 | fail |
| S01 | left | 0.235708 | 0.237811 | 0.172343 | 0.290247 | 0.299723 | +0.198546 | fail |
| S01 | right | 0.250138 | 0.251745 | 0.171002 | 0.301695 | 0.386583 | +0.368366 | fail |
| S01 | gain | 0.384191 | 0.381650 | 0.286996 | 0.432158 | 0.389828 | +0.098742 | fail |
| S01 | cost | 0.072165 | 0.072049 | 0.064217 | 0.100065 | 0.074912 | +0.024286 | fail |
| S01 | square | 0.256490 | 0.254002 | 0.135900 | 0.279067 | 0.266630 | +0.127519 | fail |
| S01 | loose | 0.325201 | 0.322534 | 0.258052 | 0.374942 | 0.333195 | +0.136487 | fail |
| S01 | strict | 0.222108 | 0.219467 | 0.168826 | 0.224776 | 0.222342 | +0.084498 | fail |
| S01 | longer | 0.254873 | 0.254213 | 0.245768 | 0.491643 | 0.256279 | -0.020465 | fail |
| S01 | dominance | 0.039603 | 0.039688 | 0.032632 | 0.078796 | 0.040237 | -0.021795 | fail |
| S01 | both | 0.000853 | 0.000848 | 0.000334 | 0.002082 | 0.000850 | +0.003441 | low |
| S01 | remove | 0.192326 | 0.189798 | 0.156360 | 0.286933 | 0.191148 | +0.049848 | fail |
| S01 | either | 0.075839 | 0.076726 | 0.060407 | 0.156309 | 0.075882 | +0.033688 | fail |
| S01 | tolerance | 0.011487 | 0.011387 | 0.011138 | 0.018655 | 0.011401 | +0.007734 | low |

Even where the model beat every control for **worst** in the Pacific,
its slope was negative. The forecast called for greater imbalance
after greater imbalance. Reversing the direction after looking would
be a different test.

## Two unresolved questions

Low means insufficient support. Require at least 30 cases on five
dates with at least eight nonmodal observations and variation on five
dates for each of cue and target. Apply the floor on both training
and test panels. Entries below show positive calls and dates with
within-day variation. S01 counts for these two tests are unchanged
between its 961 training and 931 test calls.

| Key | S01 cue | S01 target | S02 cue | S02 target |
| --- | ---: | ---: | ---: | ---: |
| both | 3 / 3 | 1 / 1 | 65 / 24 | 30 / 24 |
| tolerance | 6 / 6 | 5 / 5 | 119 / 37 | 44 / 26 |

The first scoring pass checked support on the test side alone.
For completeness, this gave a Pacific failure for **both** with
negative slope and an inconclusive Pacific result for **tolerance**.
The latter had only a .22% gain over the shift and its gain over
history had a lower bound below zero. The Dominica evaluations were
already unsupported. Applying the same support rule to training
after inspection puts both questions below the floor in either
direction. The scores have not changed. Neither is a candidate.

## Verification and next test

The first attempt stopped before scoring. The internal check computed
log(first/second) for both simulated deletions. The planned R uses
log(second/first), so the check needed a sign reversal for that
deletion. The primary formulas were unchanged. The replay now checks
both signs against the planned definitions. It also verifies predictions
against a penalized least-squares fit on the original scale.

A positional reader separately built integer ticks, compared normalized
differences by cross multiplication and used a QR fit. It recreated the
eligible rows, all features, both date exclusions, rotation, slopes
and five daily losses across 126,072 case comparisons. These reuse
the same 7,416 test rows for 17 questions. Maximum discrepancy in daily
mean loss was below 7 × 10⁻¹³.

On independently annotated sessions with enough rare events in both
panels, first check agreement on individual click locations. Then test
the same two rare statistics against a nonlinear model of the opening
proportions. Actual missed detections would need a separate comparison
with independently verified waveforms.
