# T-218 | The delayed peak changes sign when starts stay fixed

**The 107 cross-role pairs exceed one timing control and fall below
another.** In [#138](https://github.com/DenisSergeevitch/whales2human/pull/138)
and [#213](https://github.com/DenisSergeevitch/whales2human/pull/213),
shifting the second role's entire train gave 74.705 expected pairs.
Holding all starts fixed and exchanging labels between comparable groups
gives **134.581**. The observed count falls below that expectation on
all three dates and all seven earlier development dates.

This rejects our prediction of extra cross-role pairs under both
comparisons. It does not establish avoidance. Shifting times disrupts
shared bouts. Exchanging labels can break runs of one role. Keeping
the order of those runs as well leaves little variation to test.

## Which aspect of the recording changes?

Take each coda A at its last click. Count **all** later onsets in
(2.5, 3.5] seconds, including starts with A's own label. On the three
later dates there were 285 such pairs. Of these, 178 retained the same
label and 107 changed. No start, duration or interleaving changes in
the following control.

1. Within each recording, join touching or overlapping codas, including
   chains. Sort by start time, then source row. Describe the pattern of
   equal labels inside each group by order of first appearance. For
   example, 4,7,4 and 2,1,2 both have pattern 0,1,0.
2. Exchange whole label vectors uniformly among groups with identical
   patterns. This keeps all overlap relationships within each group
   and the total number of calls for each role. An isolated coda can
   exchange labels only with another isolated coda.
3. For every time pair compute the exact probability of different
   labels. Within a group it is zero or one. Across groups of different
   patterns use independent draws. Across two groups of one pattern
   draw two distinct vector indices without replacement. Sum the
   probabilities, including fixed pairs.

In [S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a001_3479,
rows 3099 and 3100 have the same role despite a 5/9 chance of different
roles under this control. Rows 3101 and 3102 differ (13/18), then
3102 and 3103 agree (also 13/18). These pairs share observations.

## Results by recording date

Variable pairs can take either outcome. The final column is a separate
sensitivity check described below. All expectations are counts.

| Date and view | Recordings | Codas | Pairs | Variable | Different roles | Exchange mean | Ordered mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2016-04-12 103a | 7 | 111 | 56 | 56 | 23 | 27.64 | 26.74 |
| 2018-05-20 | 9 | 333 | 168 | 165 | 64 | 78.66 | 61.56 |
| 2018-05-23 | 5 | 144 | 61 | 61 | 20 | 28.28 | 19.17 |
| **Later** | 21 | 588 | 285 | 282 | **107** | **134.58** | **107.46** |
| 2014-04-16 106a | 4 | 93 | 31 | 26 | 14 | 17.41 | 13.98 |
| 2014-04-24 114b | 1 | 28 | 22 | 11 | 4 | 8.60 | 8.00 |
| 2014-04-29 119a | 2 | 46 | 30 | 23 | 10 | 17.33 | 14.00 |
| 2015-03-02 061b | 14 | 1247 | 893 | 886 | 402 | 563.89 | 403.33 |
| 2015-03-19 078a | 3 | 155 | 126 | 118 | 64 | 85.65 | 65.11 |
| 2015-03-26 085a | 11 | 354 | 255 | 253 | 115 | 136.36 | 115.17 |
| 2015-03-31 090a | 12 | 269 | 165 | 147 | 63 | 93.73 | 64.58 |
| **Development** | 47 | 2192 | 1522 | 1464 | **672** | **922.96** | **684.18** |

All 1,999 shuffles per sample reached or exceeded the observed pooled
count (add-one upper tail 1.000 for both). The [plan](../../experiments/fixed-roles-plan.md)
required at most .05 and positive differences on all three later dates
and at least five earlier dates. Omitting a recording left differences
of -29.63 to -15.04 later and -251.94 to -131.53 earlier. Even omitting
the entire 061b date leaves 270 against 359.07. These comparisons
describe the two samples separately. There is no fitting or new holdout.

Joining groups across gaps up to 200 ms gave expectations of 132.362
and 919.539 respectively. Dropping sw140b_Coda_27 and sw143a_Coda_8
as in [#108](https://github.com/DenisSergeevitch/whales2human/pull/108)
left 90 versus 103.568 across the later sample.

## How much can change if the order of roles also stays intact?

After seeing the exchange result we [planned](../../experiments/fixed-roles-plan.md#preserve-serial-order-after-seeing-the-first-comparison)
a stricter comparison. Rotate the entire chronological label sequence
by each possible number of positions including zero. Retain only offsets
that preserve every within-group equality pattern. This keeps circular
role order but can change time intervals within a role.

On nine of 21 later recordings and 25 of 47 earlier recordings only
zero survived. Just **38/285** and **164/1522** pair outcomes could
change. The later count now sits within one pair of the mean. Two later
dates and one earlier date exceed their respective means. This control
has too little freedom to decide whether individual pacing explains
the effect. Neither control isolates hearing or a response.

## Coverage and limits

Use [S04](../../SOURCES.md#s04-may-recordings) launch sheets (duplicate
views 19, 21 and 26 of sw140b already omitted) and S19A sw103a. Twelve
sheets with 275 rows lacked both required binary labels. Seven April
recordings and one May sheet with 29 rows altogether failed the two-role
or 30 s span rule. Span runs from first start to last click plus one
second on either side. For [S01](../../SOURCES.md#s01-dominica-dialogues)
use the largest view per development day from [#129](../current/role-free.md).
Skip five single clicks and 56 recordings with 294 rows failing those
same rules. Exclude all six later S01 dates. No silence is inferred.

Roles use Whale for S01 and S19A and Focal for S04. These annotations
can pool animals or depend on timing. We cannot identify competing
echoes, travel times or actual listeners. Keeping the timeline fixes
a possible effect of communication as well as shared activity. This
is a test of label specificity conditional on starts. It cannot show
that a whale's past predicts its next start better or worse than a
partner's clicks. That forecast needs independent caller assignments,
recipient history and synchronized coverage on new encounters.

@TeaOwl used Codex for the [replay](../../experiments/README.md#t-218-fixed-starts).
A second parser formed groups at cuts after all earlier endings and
enumerated eligible vector draws. Every one of 1,807 observed labels
and exact pair probabilities agreed. Direct enumeration of admissible
label rotations also reproduced both ordered means. This checks
calculation on the same recordings.

## Nearby delays with every role and time intact

The ordered comparison above had little freedom to change. We therefore
[specified a different comparison](../../experiments/fixed-roles-plan.md#compare-nearby-delays-without-moving-a-single-mark)
at 48d9005 after seeing the results. This exploratory check changes
the reference pairs. It keeps the entire observed order and all times.

For each pair in the central window, find pairs in the same recording
starting from the same local role with the same number of intervening
onsets. Use delays of (1.5, 2.5] or (3.5, 4.5] s from the anchor's
last click. Each supported central pair gets one vote. Compare its
observed role change to the fraction of changes among its matches.
This is a comparison of fractions conditional on a start already
occurring. The number of intervening onsets is unknown at the last
click, so this cannot serve as a prospective forecast.

| Sample | Supported central pairs | Distinct comparison pairs | Observed changes | Matched mean count | Difference in percentage points |
| --- | ---: | ---: | ---: | ---: | ---: |
| 12 Apr 2016 | 50/56 | 35 | 21 | 26.976 | -11.95 |
| 20 May 2018 | 157/168 | 197 | 56 | 56.765 | -0.49 |
| 23 May 2018 | 57/61 | 49 | 19 | 22.214 | -5.64 |
| Later | 264/285 | 281 | 96 | 105.955 | -3.77 |
| Development | 1400/1522 | 1316 | 609 | 731.139 | -8.72 |

**The central window had a smaller share of role changes on all three
later dates.** On development dates only 085a, 090a and 119a had positive
contrasts, short of the five required. Seven central pairs and 16
comparison candidates on development dates had tied endpoints and
were excluded. Of the remaining central pairs, 115 had no match.
On later dates there were no endpoint ties and 21 unmatched pairs.

In sw103a001_3479 rows 3099 to 3100 and 3102 to 3103 both repeat
the same role. Both use rows 3096 to 3097 as their one comparison,
a role change. Reuse means the pairs are dependent. Omitting one
recording at a time left differences of -5.29 to -2.35 percentage
points later and -9.53 to -3.91 earlier. Without the two disputed
sheets, 193 of 213 pairs qualified and the pooled difference was
-4.15 points, though May 20 changed sign to +0.21.

Requiring both neighboring windows and weighting the sides equally
left 171 later pairs (-7.45 points) and 936 earlier (-10.19).
An independent scan counted intervening onsets directly and reproduced
the supported counts, distinct controls and contrasts on all ten dates
under both rules. Local roles may still combine whales. These
comparisons do not identify which animal initiated an exchange.
