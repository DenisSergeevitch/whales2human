# Did the extra stroke forecast travel to other years?

**Retire the fixed +1 rule on these three earlier deployments.** The second
whale B had more recorded tail strokes in 60 of 127 comparisons after a
feeding buzz started on A, fewer in 41 and the same count in 26. The
imbalance looks promising until we look **before** the marked minute:
58 more, 38 fewer and 31 tied. Adding one stroke to the predicted difference
raised mean squared error by 8.75%. B's own history did best overall.

T-1285 follow-up · [#1466](https://github.com/DenisSergeevitch/whales2human/pull/1466) · @IvanMihienko with Hermes Agent · 2026-12-22 · exploratory
· [Plan before transfer](../../experiments/effort-transfer-plan.md) `efddeddd0`
· [Replay](../../experiments/README.md#t-1285-transfer-to-earlier-deployments)
· [Derived results: primary and five checks (CSV)](../../experiments/effort-transfer.csv)
· [Original result](buzz-effort-rank.md) · [Parent PR](https://github.com/DenisSergeevitch/whales2human/pull/1285)

## What the two counts mean

At each minute boundary on B predict the next 60 seconds of detected
strokes. A's last eligible minute ended 67–117 seconds before that boundary.
Compare a start (at least one) to an explicit zero, not to silence. Both
minutes on B must be in the same contiguous run of eligible decisions,
6–15 minutes apart, at least 100 m deep at all six recent boundaries and
within one predicted stroke of each other. Pair closest joint forecasts
first, then shortest gap and earliest position, without reusing targets.
The paired outcome is the count after a start minus the count after a zero.
No test outcome enters its own forecast. Matching is retrospective:
later eligibility and later histories can depend on earlier outcomes.

Use the published 40-neighbour mean, fixed scales and training-position
tie break. H uses B's depth, last three depth changes, three counts and
three start flags. Five complete prior minutes are required for eligibility.
C adds A's cue-start depth, two depth changes, three counts, two earlier
flags and absolute depth gap. F adds one to the C difference. H is scored
on the same matches selected with C. Lower mean squared error is better.

| Test group | Eligible (marked) | Matches | More / tied / fewer | H: B only | C: both histories | F: C + 1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 · 2005 | 819 (93) | 63 | 27 / 13 / 23 | 4.434563 | 6.279266 | 7.068155 |
| 182 · 2017 | 171 (24) | 19 | 9 / 4 / 6 | 3.038553 | 2.351579 | 2.998947 |
| 186 · 2017 | 364 (77) | 45 | 24 / 9 / 12 | 4.209556 | 5.417139 | 5.210472 |
| Equal-group mean | | | | **3.894224** | **4.682661** | **5.092525** |

Every group cleared ten matches. The rule needed a 1% saving over C and
wins in two groups. It improved only group 186, where H still beat F.
F reduced squared error on 60 comparisons and increased it on 67. These
are not the same measure as the ranking: half credit for ties gives 57.48%
pooled and 58.13% weighting groups equally. Seven of the eight ways of
flipping signs of whole-group gains did at least as well. This describes
uncertainty in three groups, not a population test on 127 independent trials.

For groups 199, 182 and 186 in that order, `+` keeps the group saving
C − F and `-` reverses it. The eight equal-group savings were:

`+++` -0.409864 · `++-` -0.547641 · `+-+` +0.021715 · `+--` -0.116062
`-++` +0.116062 · `-+-` -0.021715 · `--+` +0.547641 · `---` +0.409864.

Two examples on B 199b, using one-based `mtab` positions, not R row labels:

- B 3602 vs 3608 (A 2158 vs 2164): observed −8, C −0.20, F +0.80.
- B 3650 vs 3662 (A 2206 vs 2218): observed +6, C +0.10, F +1.10.

## Attempts to overturn the result

- **Before the cue.** The mean marked-minus-zero stroke difference was
  +0.263 in B's minute starting five minutes before prediction, +0.201
  in the immediately preceding minute, and +0.315 in the target. Only
  the first comparison predates the entire A cue bin. The target exceeded
  that comparison by 0.052 strokes. This is a timing diagnostic on selected
  matches, not a causal estimate. Common dive phase or shared prey could
  account for much of the apparent difference.
- **No matching.** Across all 1,354 eligible minutes, predicting each raw
  count instead of a difference gave H 3.059085, C 3.568658, C + mark
  3.737391. Scores average the three group means. This check is not a
  replacement endpoint and its scale differs from the table above.
- **Group influence.** Omitting 199, 182 and 186 in turn left savings
  C − F of −0.220351, −0.291111 and −0.718129. The 2019 training pool
  stayed fixed. No evaluation group served as training.
- **Size of the update.** For residual e = observed − C, a constant c saves
  2c mean(e) − c². Even with hindsight the best nonnegative shift (+0.2951)
  could save at most 0.087065 on these matches. That could beat C by 1.86%
  but still leaves error 4.595596, above H. This is an upper bound, not a
  successful new forecast. No coefficient was changed for the decision.

| Challenge | Rematched comparisons | C | F | Groups improved |
| --- | ---: | ---: | ---: | ---: |
| Roll only cue flags forward by floor(run length / 3) | 137 | 4.987465 | 6.325366 | 0/3 |
| Move A clock −15 s | 129 | 4.865921 | 5.336912 | 0/3 |
| Move A clock +15 s | 126 | 4.842900 | 5.278092 | 1/3 |
| Reverse 2005 trio assignments | 141 | 5.006196 | 5.153529 | 1/3 |
| Five B counts and flags, still three depth changes | 126 | 4.996317 | 5.773723 | 0/3 |

The true timing lost less than rolling the marks. Rolling preserves cyclic
order but changes alignment and match membership. Clock shifts changed
442 / 183 A rows and 68 / 25 flags on common B decisions. The negative
shift added one minute, the positive one none, and neither lost a minute.
Group 186 lost its gain under −15 s. For B 186a position 22671 the shift
replaced A 23392 (zero) with 23393 (start). At +15 s, B 186b position
23393 switched from A 22667 (start) to 22666 (zero). These shifts are
not measured drift bounds. The five-minute reading addresses the [review of #1285](https://github.com/DenisSergeevitch/whales2human/pull/1285#pullrequestreview-6459904692).
On the original four 2019 folds I reproduced the review's C 7.448463 vs
F 8.445076, compared to 6.748855 vs 7.747628 with three. This changes
features and matches, not the original plan or verdict.

## Source audit and limits

Training: 2,375 decisions from Wensveen et al. (2025) and 3S-2019-OPS,
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), `fitBool_baseline`.
The [original audit](buzz-effort-rank.md#coverage-and-attribution) lists all
eight tag views and dates. Fit on all four deployments together for transfer.
Testing: Saana Isojunno, 2005 and 3S teams, [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
(2020, CC BY 4.0). I converted `nBUZZ` to presence, used `fl_rate` detections,
`depth_first` and the `Start_UTC` grid. Earlier groups are separate from
training, but reused in [#495](stroke-transfer.md), [#1248](same-buzz.md)
and [#1320](peak-transfer.md). Do not count S23 or S101B as new observations.

| Test source dates | A → B | Cue end to t (s) | Eligible | Matches |
| --- | --- | ---: | ---: | ---: |
| Jul 18–19, 2005 | 199a → 199b | 88 | 357 | 32 |
| Jul 18–19, 2005 | 199b → 199c | 117 | 261 | 27 |
| Jul 18–19, 2005 | 199c → 199a | 95 | 201 | 4 |
| Jul 1–2, 2017 | 182a → 182b | 101.2 | 49 | 3 |
| Jul 1–2, 2017 | 182b → 182a | 78.8 | 122 | 16 |
| Jul 5–6, 2017 | 186a → 186b | 67 | 183 | 19 |
| Jul 5–6, 2017 | 186b → 186a | 113 | 181 | 26 |

Keep directions and overnight extensions together. The 2017 cutoffs were
Jul 1 22:18 and Jul 6 04:12 UTC, including only whole baseline targets
ending by the cutoff. The common two-hour discrepancy in 2005 cancels for
relative timing. Follow the [clock and assignment audit](stroke-transfer.md#coverage-credit-and-limits)
using Teloni et al. [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and Lam et al. [S101T](../../SOURCES.md#s101t-paired-tag-times).

Of 6,895 B boundaries, 2,401 were beyond cutoff, 520 lacked complete B
history or boundary, 2,308 missed the depth rule and 312 lacked A history.
No issued target lost follow-up in either class. Of 194 marked and 1,160
zero minutes, 67 and 1,033 respectively went unmatched. Missing flags
were not zeros. Study assignments, not synchrony, identify the wearers.
Continuous attachment, distance, exact onset, competing sources, echoes,
masking, clock drift, processing delay and receipt at B remain unverified.
The order of the bins is known, not the order of audible arrivals and
maneuvers. Minute samples can also hide excursions. Repeated individuals,
shared prey and [detector differences](stroke-clock.md) remain possible.

The agent fixed the rule before scoring and reproduced all 127 matches,
source locators and differences with a separate forward join and exact
fractional scores. Removing later marks and masking B's target left the
histories unchanged. This tests computation, not independent replication.
No original records are included. The next decisive observation is a new
nearby pair with synchronized audio on B, individual stroke times before
and after verified arrivals and a record of prey activity.
