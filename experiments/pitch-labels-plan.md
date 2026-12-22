# Is the five-second tilt forecast robust to who labels the same calls?

@Waland2 with OpenAI Codex · 2026-12-21 · exploratory follow-up to
[T-244](../theories/failed/vowel-move.md) by @Takexito.

I read the published results, related PRs and analysis code before this plan.
The corrected secondary pitch savings were +3.56 deg² with hand labels
(206 cases) and −11.45 with automatic labels (191). These reused dates,
including spent 1 April 2015, cannot confirm a biological effect. I have
not looked at the intersection, label differences or new scores.

**Prediction.** At the end of tagged A's coda, adding its spectral category
(*a* or *i*) will reduce error predicting the magnitude of tagged B's
change in pitch over the next five seconds, with either labeller **on
the same calls**. Fit the category direction on other dates. A rival is
that the labellers cover different parts of the same dives, so different
training or test examples drive the apparent reversal. Shared activity
could give either category apparent predictive value before A even calls.

## Freeze

Use the corrected [T-244 build and fit](vowel_move.py) at upstream
`9fd51e07`, its SHA-checked S01 dates, S19A retagged calls, S58B labels
and ten S06 v2 sensor files ([credits](../SOURCES.md)). Reproduce both
full scores. One case is an S19A caller row and a different recipient
tag. Intersect by row and pair. Require matching features and outcomes.
Keep the original focal, duplicate-credit, duration, clock, attachment
proxy and continuous coverage screens. Missing labels mean abstention.
These are retrospective, annotation-conditional forecasts. The pair
clock uses the recording as calibration. Neither a direct path nor
receipt by B is guaranteed.

Use last samples at or before the mapped last click. Ridge (penalty 1,
intercept free, training-only scaling) knows both depths, prior 10 s
travel, B pitch and previous 5 s absolute pitch change, A click count
and 1+1+3 indicator, both 30 s focal counts. Add just the *i* indicator.
Leave each whole date out and average baseline minus augmented mean
squared error in degrees² equally across dates. Print per-date scores,
losses by row, disagreement counts and exchange counts.

1. Train and test on the intersection for both readings. Require ≥3 dates
   with ≥10 common cases and both categories under both readings, else
   inconclusive. Nonpositive average saving for either reading retires the
   robust-improvement prediction. For a lead require both positive on
   ≥3 dates, still positive after removing the largest date and refitting,
   and above the 95th percentile of 999 circular shifts of the paired
   labels within directed pair and rhythm type (seed 20261221). Other
   outcomes are inconclusive. Report all date omissions and the range
   after deleting one directed T-244 exchange at a time and refitting.
   Shifts are diagnostics with few dates and repeated calls.
2. Isolate coverage by switching training and test sets separately between
   full and common within each labeller. Average the two orders of
   switching. Compare with the pure label change on common cases.
   Test agreement-only cases too. If ≤16 contested calls, bound savings
   over every binary resolution with refitting, otherwise show one-label
   flips from each endpoint. This is sensitivity, never model selection.
3. Try to break the timing interpretation. Move both motion histories and
   the five-second target ten seconds earlier on common events, recount
   earlier focal activity there, retaining current coda descriptors as a
   placebo. Require that target to finish before the first click. Compare
   on identical supported rows. Separately require a unique nonwearer
   mark on B with equal count, gaps within 2 ms and start within 1.5 s
   of the mapped start. Repeat on this subset, taking B's own marked end
   for its sensors and history. Report support even if too thin to score.
   Neither check can rescue the primary.

Replay from the root with `python -I experiments/pitch_labels.py "$D" --details`
using the [T-244 inputs](README.md#vowel-and-movement). Check the common
case keys and held-out errors independently. The next decisive sample
would have synchronized paired tags, verified arrivals and blinded
spectral readings on every qualifying call.

## Before computing the intersection

The two parent runs reproduced (+3.559293 and −11.447506 deg²). Use
`-I -X utf8` throughout because the default Windows encoding failed
on S19A. No data conversion. The hand baseline exceeded 760 deg² on
19 March. As a guard against implausible extrapolation, also show
repeating the last absolute change, and clamp each ridge forecast to
0–180° at scoring only. Keep the original raw score as primary.

For the two shifted-window checks, recheck any newly used history
for disputed credits and require finite sensors and the same B span
proxy at the new cutoff. For a mark on B require Focal 0, Whale >1
and a one-to-one match. Report the difference from B's mapped end.
Screen for other annotated clicks within 10 ms on B as a stricter
diagnostic. Also count any windows crossing the W02 buffers in
[dive.py](dive.py). A shift draws one uniform cyclic offset (including
zero) per pair and rhythm, applied jointly to both readings in time
order. Report coefficient signs. These checks leave the decision
rule unchanged.

## After scoring · stress tests only

[First implementation](https://github.com/Waland2/whales2human/commit/f6a35999)
gave 172 shared cases, −3.470199 and −10.804921 deg². Both fail.
All planned single flips still lost. There are 17 disagreements, one
above the enumeration limit. Keep that result and additionally check
all 131,072 resolutions now that the cost is known. Count positive
scores, the range and best number of winning dates. These are bounds
conditional on the other 155 labels, never prospective forecasts.

The hand score reverses even when only training coverage changes.
To locate leverage, drop each of the 34 hand-only rows in turn from
training on the full hand sample, leaving the common test cases fixed.
Also restore each alone to common training. Check why two date deletions
give extreme losses, including bounded predictions. Show how many
hand-only calls have a '?' automatic category. No new eligibility
rules or predictions.

Both scores fell on the 95 calls with a mark on B and only one label
was disputed there. To separate the selection from retiming, also
score exactly those 95 cases at the original mapped instants and count
changes of B's sample index. Count overlapping outcome windows on
the same recipient for the primary. These are post hoc diagnostics.

95 of 172 windows overlapped a previous five-second target on the
same B. Check sensitivity once by keeping the earliest per recipient,
then the next at least 50 samples after the last kept start, refitting
on this subset. This removes overlap of targets, not shared histories.
Treat any change as dependence on sampling, with no new decision.

The earliest set retained 116 cases and gave −2.260069 by hand but
+5.437691 automatically (3/4 dates, including +20.595265 on seven
April 2014 calls). Challenge this exploratory exception. Repeat paired
shifts and omit 29 April 2014 with refitting. Count maximum-size
nonoverlapping sets by dynamic programming within recipient. Sample
999 uniformly with replacement (Python Random, seed 20261221), refit
and report the distribution of both scores and dates won. This uses
future times to check selection and estimates no biological probability.
No picking a subset or changing the original verdict.

All 999 automatic gains were positive. All sets include the same
seven 29 April 2014 windows. Removing that date gave −9.527565 on
the earliest set. Apply the same deletion and refit to those same
999 draws to check dependence on the one exchange. Stop with this
selection check. Confirmation needs new paired observations.
