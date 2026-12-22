# Does a tempo mismatch predict a larger spectral change?

Exploratory work by @ildarshidullin-png with OpenAI Codex.
Related work includes [T-58](../../theories/current/spectral-entry.md) and [T-215](../../theories/failed/spectral-change.md).

**Timing.** This is a public copy of the test specified locally
before scoring. The outcomes were already known when this branch
was created. This copy isolates one question and updates links
and attribution. No new holdout or public preregistration is claimed.

Before scoring we knew the categorical persistence results in
[#56](https://github.com/DenisSergeevitch/whales2human/pull/56) and
[#168](https://github.com/DenisSergeevitch/whales2human/pull/168), spectral
joins in #182 and #215, tag choices in #132, data schemas and related
negative rhythm tests. At that point no scores had been computed for this prediction.

## Opportunity

Use the seven reused S19A development dates, one primary view each
(106a, 114b, 119b, 061b, 078a, 085a, 090b). Exclude the six spent dates.
Within a recording (REC), identify consecutive marked wearer calls B.
Take the earliest nonwearer **third click** following the end of B's
previous call, with all three clicks after that end and within 30 s
of it. Make one forecast only, at that arrival. Require the previous B
to have finished at least 0.3 s before the decision. Abstain for a B
start at or before that decision. The first subsequent marked B must
start within 10 s. Count missing follow-up, including absence of a later
B, separately. A gap in annotations never establishes silence.

Require valid positive intervals, consistent focal and local role labels,
matching B wearers and durations (S58B within 1 ms), full spectral
index coverage (S182C), and no other tag claiming the same focal
series (same date, count and every gap within 2 ms). Exclude A prefixes
with a competing onset between their first and third clicks. Check
sensitivity to requiring at least 0.25 s before B returns and dropping
overlapping A and B outcomes. No inference of verified direct paths,
particular named partners or biological hearing from these annotations.

## Test

Measure f as the highest-power frequency bin in [1, 10) kHz. Forecast
the absolute log ratio of f on B's next first click over f on B's
previous last click. Do not select by B's future category or length
beyond measurement validity. Predictor is the absolute natural log ratio
of A's first-to-third span over previous B's first-to-third span. Larger
contrast should predict larger shifts. Movement, elapsed time, ordinary
within-animal variation and shared tempo are strong alternatives.

Use standardized ridge regression with intercept and fixed penalty 10,
fold-specific means and scales, nonnegative predictions. Leave out each
whole date. Compare B's prior peak, own spectral changes, timing and
activity plus prior S06 depth and pitch, then add recent shared
30 s activity, tempo and A's span, then add contrast. Also compare
predicting the training mean. Sham: cyclically replace A spans within
each recording by the previous eligible span and recompute contrast.
Report singleton groups and compare on movable cases too. Check a
time-reversal explanation by predicting B's preceding spectral
transition from the contrast when available.

Score squared errors equally by date and repeat omitting each whole
date including training. Require 30 cases across at least four dates
with at least three dates giving five cases each. Below that report
inconclusive. With support retire this rule on nonpositive gain over
history or context, or nonpositive mean contrast coefficient. Require
at least 1% less error than both, positive gain on every omission,
better performance than the mean and sham, and a weaker proportional
reverse effect for a tentative candidate. No independent replication.
Report errors and locators, input hashes and running commands. Check
peak extraction and predictive arithmetic independently.
