# Does an intervening coda help forecast which opening interval changes?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory T02

[Initial plan](https://github.com/weals-theater/whales2human/tree/cde0b4382d7695c8b778d13a7824195451250794/experiments/sequence-tests/turns).
Selected two comparisons from 50. Using 81 returns on 12 spent
[S19A dates](../SOURCES.md#s19a-retagged-deployment), adding A
reduced absolute error .149310 to .131582 for displacement contrast
and Brier .160033 to .155181 for joint compression. Rotated
predictors gave .138762 and .178885. Just six and seven dates won.
We know other [S04](../SOURCES.md#s04-may-recordings) May analyses
including T-789. These two recipient scores on S04 and the stronger
placebos below are unseen. No fitted rule uses May data.

## Conditional target

Three consecutive starts on one receiver, wearer P, other A, wearer
B. P must finish before A starts. At A's marked end forecast the first
two intervals of B conditional on an annotated return with three or
more marks, starting ≥50 ms after A ends. Require all three with
≥3 marks, each start separation ≤30 seconds, same recording.
Do not assume hearing, complete coverage or independent voices.
The prediction concerns a possible response after the cue. It cannot
exclude an ongoing preparation to call. Unlike #506, compare the
two positions separately. Unlike #314 do not use a longer partner
history as the added feature.

Let x,y be log first and second intervals. For both A and B
subtract the corresponding P. First forecast abs(change in x)
minus abs(change in y) for B using the same contrast for A.
Second forecast both B intervals shorter than P using the smaller
of the two log decreases from P to A. The common reference P can
make unrelated calls appear informative. A rotation of the final
scalar does not retain this coupling.

## Stronger baseline and control

Repeat the frozen screen eligibility and fits. Select one recorder
per day by the number of valid credited wearer calls, earliest name
on ties. Exclude invalid REC, duplicate times, known cross-tag
credit conflicts, unknown wearers and non-wearer roles other than 2.
Order by date, REC and time. Keep days with at least two examples.
The shared baseline contains P's x, y, log final gap, log duration
and log count, log duration and log count of A, log time between
P and A starts and log time from P end to A end. Fit centered ridge
on training-standardized features, population SD, unit scale for
constants, slope penalty 10, intercept free. Clip probabilities.

For the new control augment the baseline with x², xy, y², abs(x−y)
for P. Compare the extra cue to this baseline and to drawing **each
other opening from that day** as A while keeping actual P, timing,
counts and duration fixed. Recompute the feature against P and
average losses over all donors. This retrospective placebo can
include future openings. Also compare to predicting zero contrast
and the training event frequency respectively. Leave out entire
dates for S19A. Average within dates, then equally over dates.
As a sensitivity drop a triple sharing a call with an earlier
retained triple, refit, and remove newly singleton dates.

For independent recording transfer train on all 81 and evaluate
the two May dates separately using the 27 pinned sheets, Focal 1/0/1,
60 kHz sample times, sorted by first mark within excerpt. Exclude
disputed sw140b_Coda_27 and sw143a_Coda_8, nonbinary flags and
same-length different-tag copies matching all intervals within 2 ms.
No imputation or dropping rows before checking adjacency. Require
≥10 opportunities per May date, including ≥2 of each class for Brier.
A supported score no better than the stronger baseline, donor loss
or constant in S19A or on either supported May day retires that rule.
Otherwise require ≥1% lower loss than the stronger baseline in each
sample, both May dates supported, a positive slope and improvement
in every S19A date omission from fixed predictions, and improvement
in the disjoint sensitivity. Anything else stays open. Show all
scores, exclusions and counterexamples. Verify by separate arithmetic.
