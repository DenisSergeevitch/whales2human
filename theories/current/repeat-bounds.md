# T-225 · Can changing the matches resolve the overlap question?

[Original analysis](overlap-repeat.md) · [Local plan](../../experiments/repeat-bounds-plan.md) · [Replay](../../experiments/README.md#checking-the-matching-rule) · [PR #225](https://github.com/DenisSergeevitch/whales2human/pull/225)

**No matching within the original eligibility rules can reach the planned
one-sided 0.05 threshold on these seven S01 dates.** Four dates have even one
eligible pair favouring repetition after overlap. This forces the whole-date
sign-flip tail to be at least 1/16. The original observation was 20/64.
Whether overlap predicts repetition on new encounters remains open.
The [release check](#after-the-release-check) below also shows that
the positive lower bound depends on which recording we use.

## Question and scope

When another local voice starts during role 1's coda A, does that
role more often repeat A's click count in its next marked coda C?
At A's annotated end the forecast is an increase. C must start in the
same recording excerpt (full REC) within ten seconds after A ends. Each
comparison pairs a transition with overlap and one without marked overlap,
matching tag, initial count, history, recent activity and duration ratio
at most 1.25. We reuse the [original screening and exclusions](overlap-repeat.md#what-counted)
unchanged. This is retrospective. Common five-click codas, shared activity,
missing marks and uncertain caller assignments can produce apparent matches.
These data do not establish hearing, individual identity or message content.

The [plan](../../experiments/repeat-bounds-plan.md) was fixed locally in
`3dad68f61a27b2fda6d0c70f5b9657bfd66dcd23` before optimization and transfer
scoring. We already knew the original S01 results. This is exploratory.
The extension to all possible subsets and the fixed-172 calculation below
were added **after** the planned analysis. No threshold was changed.

## Why the test cannot pass on this sample

We enumerated 2,188 eligible choices across 172 exposed transitions and
254 potential controls. These are alternatives, often sharing observations.
We allow control reuse and even the 34 candidates that share a focal mark
inside a pair. This superset includes the actual 172 matches in T-225.

A positive pair means only the exposed side repeated. A negative pair means
only the control repeated. A tie means both or neither did.

| Date | Positive | Tie | Negative | Maximum row-disjoint pairs |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1 | 2 | 0 | 2 |
| 2014-04-24 | 0 | 30 | 0 | 4 |
| 2014-04-29 | 0 | 0 | 0 | 0 |
| 2015-03-02 | 156 | 1,065 | 130 | 53 |
| 2015-03-19 | 0 | 20 | 5 | 6 |
| 2015-03-26 | 34 | 494 | 2 | 27 |
| 2015-03-31 | 5 | 244 | 0 | 14 |
| Total | 196 | 1,855 | 137 | 106 |

**Proof.** Fix any selection of eligible pairs. Compute the exposed minus
control repeat rate for each day, then average the days. The test assigns
one independent sign per included day and counts all sign patterns whose
sum is at least the observed sum, including ties. Let k be the number of
positive days. Leave those k signs unchanged. Flipping any combination of
the remaining nonpositive days can only increase the sum or leave it
unchanged. This accounts for a fraction 2^(-k) of all patterns. A positive
day needs a positive pair, so k is at most four. The bound also holds when
dropping pairs or dates, and with fixed nonnegative weights. It depends
on this endpoint, these marks, the original filters, an inclusive one-sided
tail and keeping pairs and weights fixed during each sign flip.

The bound is attainable. Hold all 172 exposed transitions fixed and allow
repeated controls. Choosing each best outcome yields daily signed counts of
1/2, 0/9, 47/79, −1/9, 32/50 and 5/23, giving 4/64. This is a deliberately
outcome-selected limit. It would be invalid to report it as a new inferential
p-value. The original analysis used an outcome-blind rule and yielded 20/64.
Sign symmetry and independence across dates remain unverified.

## How much can the estimate move?

In the planned audit every A or C row can be used once in total. The
original greedy rule gave 93 pairs and +7.01 percentage points averaged
over dates. Binary optimization found a maximum of 106. This can change
both the exposed sample and the controls. Histories and recording windows
can still overlap. The original 172-pair estimate with reuse was +8.03
by date, +2.91 pooled.

For each date a binary variable selects each eligible four-row pair.
Every row has capacity one. First maximize size, then minimize and maximize
the sum of pair differences at that size. The quality rule first minimizes
cross-REC pairs and then total absolute A-duration mismatch, rounding each
difference to the nearest microsecond, halves up. The relaxed rule retains
the minimum cross-REC count and allows 10% more total mismatch per date.
The last design forbids cross-REC pairs and remaximizes size.

All contrasts are in percentage points. The original primary measure gives
each represented date equal weight. The pooled description gives each pair
equal weight. Endpoints show how much results can change with selection.
They use the outcomes deliberately and have no confidence-interval interpretation.

| Choice | Pairs | Equal dates | Pooled | Equal dates without 2014-04-16 | Smallest flip tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Maximum size | 106 | +4.30 to +12.95 | −3.77 to +9.43 | −4.84 to +5.54 | 4/64 |
| Best quality | 106 | +7.42 | +3.77 | −1.10 | 20/64 |
| Within 10% | 106 | +4.93 to +9.24 | −1.89 to +6.60 | −4.09 to +1.09 | 16/64 |
| Within REC only | 62 | −1.01 to +14.96 | −3.23 to +12.90 | −11.21 to +7.95 | 4/64 |

**Before release exclusions the primary direction survives all maximum-size solutions.**
Its lower bound is below +5 points. All best-quality ties give the same
score. The sign of the pooled description can change even within the
10% allowance. With same-REC matching alone, both signs become possible
also for the equal-date statistic. For fixed 172 exposures and reusable
controls the exploratory ranges are +4.25 to +30.69 by date and −5.81 to
+48.84 pooled.

On 16 April 2014, one of two pairs favours overlap and the other is tied.
That +50 point date contributes +8.33 points to the six-date mean. At best
quality, removing this date turns +7.42 into −1.10. No other single-date
deletion reverses the best-quality result. For 2 March 2015 alone the
maximum-size signed sum ranges from −4 to +5 across 53 pairs.

The replay writes all deletion bounds, costs and per-date extrema. Because
different days share no candidate rows, daily extrema are attainable together.
For a subset of days, changing their signs reaches or beats the original
sum exactly when the subset sum is nonpositive. Raising any daily contrast
can only reduce that tail or leave it unchanged. The simultaneous daily
maxima therefore give the exact smallest attainable tail in each design.

## After the release check

The [flagged example](overlap-repeat.md#suspected-tag-release) is also
one of the original 2,188 candidate pairings and one of 2,154 with
four distinct focal rows. It is the only affected pairing in each set.
We repeated optimization after applying both time boundaries. Each
policy gives the same results with and without the extra 30 s margin.

- **Original recorders held fixed.** There are 2,187 candidates, 2,153
  with four distinct focal rows. Only three dates allow a positive pair.
  The smallest possible upper tail rises to 8/64. At maximum size
  (105 pairs), equal-date limits are **−4.04 to +4.61** points. At
  best quality the estimate is −0.91, within 10% the limits are
  −3.41 to +0.91. Both signs are possible at maximum size.
- **Reselect after filtering.** With sw106b on 16 April, there are
  2,191 candidates, 2,158 with four distinct focal rows. The minimum
  tail is 4/64. The maximum is 107 pairs giving **+1.52 to +10.17**
  points, best quality +4.64 and within 10% +2.15 to +6.46.

These are post-review sensitivity checks. The sign-stability claim
only holds for some choices of sample. Even the most favourable result
under either rule misses the 0.05 threshold. The [replay](../../experiments/README.md#suspected-tag-release)
also reports within-REC limits, pooled differences and date omissions.

## Separate check on 12 April 2016

We applied the original T-225 rule to sw103a in [S19A](../../SOURCES.md#s19a-retagged-deployment)
alone. This date had not contributed to T-225. It was used elsewhere,
including [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) and
[#151](https://github.com/DenisSergeevitch/whales2human/pull/151).
We did not pool it with [S01](../../SOURCES.md#s01-dominica-dialogues).

There were 134 marks in 14 excerpts, 47 labelled focal and 87 other,
with no invalid gaps or ambiguous focal labels. We used Focal=1 as the
local focal role. No release flag is listed for sw103a. Its eight
comparisons cannot verify tag attachment. We reconstructed duration from the first nClicks−1 intervals, ignoring
supplied pairings. Ten focal starts had a call already in progress.
No qualifying C was marked for 1/15 exposed and 10/22 controls. This
imbalance makes selection a serious concern. It cannot establish silence.

Before matching, 12/14 exposed and 6/12 controls repeated. Only **eight**
exposed transitions matched, all starting with five clicks. There were
two distinct controls. Repeats were 8/8 versus 8/8. Unique controls gave
2/2 versus 2/2, same REC gave 2/2 versus 2/2 with one control. The three
exposed excerpts and one additional control excerpt contributed four in
all. Removing each in turn and rematching left 5, 5, 1 or 7 comparisons,
all ties. Every one of the nine maximum row-disjoint solutions has two
pairs and zero difference. Just one disjoint pair is possible within REC.

The 40-pair transfer minimum was missed. The result is **inconclusive**.
The raw difference and the matched tie describe different subsets.
This single date provides no way to separate the two accounts.

## What another team can use

For a one-sided whole-date threshold of 0.05, at least five positive dates
are necessary. Five recorded dates alone guarantee nothing. Plan a fixed
sample of independent encounters before seeing signs, allow for ties,
record continuously through C, validate caller identity against audio and
predefine disjoint windows and matching. Do not collect until a threshold
is crossed. The function `sign_capacity` can audit other additive matched
contrasts when their permissible pair differences are available.

@eugeneasib with OpenAI Codex. Codex designed, implemented and wrote this
follow-up. Another Codex agent rebuilt the S01 transitions with integer
times and SQLite, checked the full 2,188 choices and solved a transition
selection model with assignment reconstruction. It agreed on all counts,
costs and extrema. Both models use HiGHS. The second model also passed
240 small exhaustive comparisons. A separate rational-arithmetic replay
enumerated all sw103a solutions. These checks verify computation on the same
marks. No field data were collected. Credit goes to Sharma et al., Project
CETI and the Dominica Sperm Whale Project for S01 and to Assayag et al.
and the Dominica Sperm Whale Project for S19A. See the linked source ledger
for versions and terms. Neither input is redistributed.
