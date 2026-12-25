# Feeding marks and the later whale's next descent

[T-577](https://github.com/DenisSergeevitch/whales2human/pull/577) ·
[#903](https://github.com/DenisSergeevitch/whales2human/pull/903) ·
[Plan](../../experiments/late-dive-marks-plan.md) ·
[Replay](../../experiments/README.md#later-returns-and-feeding-marks)

**Adding where feeding marks fell in the earlier whale's dive made the
forecast worse in seven of nine cases.** The important limitation is the
missing half of the comparison. All eight test histories with marks had
their center in the **first** half of the window. The rule raised the
probability of an early descent in all eight. We never tested whether a
late concentration predicts a delay.

## A forecast with a place for staying shallow

In [#892](https://github.com/DenisSergeevitch/whales2human/pull/892) the order
depended on which whale returned first, and sometimes on the clocks. The
sample required both to reach 30 m. Here A has already returned and B just
reached ≤10 m. Did B reach ≥30 m by minute 1, by minute 2, and so on through
minute 15? A never needs to cross and B can stay shallow throughout.

These are the same Norwegian deployments used in #577. The analysis is
exploratory. We knew earlier orders and some individual outcomes. We used
[the same eligibility criteria and data](../../SOURCES.md#s903f-feeding-mark-timing)
through B's return. Both had reached ≥100 m on complete excursions. Both
were still sampled shallow with no intervening deeper or missing reading.
Consume each return once. The earlier wearer's most recent sample had to
be less than a minute old. There were no simultaneous returns. Neither a
local role nor a timing match assigns an animal here. The tags identify
the two wearers.

A mark means at least one annotated buzz start in a minute. A zero can
include a continuing buzz. Use at most 15 dive bins ending at least a
minute before **each animal's own** shallow return. The time from the end
of A's last marked bin to B's return was 444 to 1165 s on the marked test
cases. This tests a prior history, with no measurement of what B heard.
B's last depth change was upward by construction. Minute samples cannot
exclude a turn within the last minute or date the start of a response.

[Training](../../experiments/late-dive-marks-plan.md) used 79 individual
returns and 16 shared spells. Groups 199, 182 and 186 supplied 48, 16 and
15 individual returns, with 12, 2 and 2 paired spells after 11 conflicts
over reused returns in 199. Held-out groups 241, 244, 255 and 259 supplied
30, 30, 19 and 23 individual returns and **6, 0, 0 and 3** paired spells.
No training or test target was censored. One 241 target did not reach
30 m within 15 minutes and counts at every horizon. The nine forecast
windows were disjoint. They represent just two deployments with repeated
animals. Only 241 has independent evidence of sustained proximity
([#401](https://github.com/DenisSergeevitch/whales2human/pull/401)).

## What the mark placement added

For each animal index the bins evenly from −1 to +1. Let q be the mean
position of marked bins, zero for an empty or constant history. The two-history
forecast uses B's dive, movement, prior interval to 30 m and feeding history,
plus A's comparable history excluding q, time already shallow, latest depth
and sample age, and the position of deep bins. It already knows the number
and recency of A's marked minutes. Each forecast is a smoothed fraction of
training hits by that horizon, weighting similar histories more heavily.
The [plan](../../experiments/late-dive-marks-plan.md) gives the distances
and fixed scales. B alone and the flat reference use the larger individual
training set. Differences between those and the paired forecast cannot
isolate the value of adding an animal.

We multiplied the paired odds by 2 raised to −q for A. The idea was that
late activity might extend recovery together. Compare forecasts on the same
15 binary outcomes per spell, averaging squared errors first within spells,
then within deployments. The last column weights the two deployments equally.
Lower is better.

| Forecast | 241 | 259 | Equal weight |
| --- | ---: | ---: | ---: |
| All individual returns, uniform weight | .144734 | .140984 | .142859 |
| B's history | .140638 | .128821 | .134729 |
| Both histories | .120808 | .108435 | .114622 |
| Both plus A's mark placement | .131753 | .126047 | .128900 |
| Reverse the sign | .124869 | .099005 | .111937 |
| Rotate A's marks | .123234 | .109384 | .116309 |
| Rotate before A's last mark | .128634 | .124266 | .126450 |

Rotations move the added cue only, keeping all baseline inputs fixed.
Average the losses over nonzero circular shifts. Six spells allowed a
change even with the last mark fixed. In five of those the original
placement lost to that control. The rule met the numerical support floor
(eight nonzero, five on 241), but missed the required .002 gain against
both histories. The gain was −.014278 overall, −.010945 and −.017612
on the separate deployments. Dropping any spell left it between −.016604
and −.011750. Requiring A's last sample to be ≤30 s old left two spells
and a gain of −.015982. No independent-event confidence interval is implied.

### Every held-out case

Rows are original R row names. Gain is paired loss minus adjusted loss.
A dash in the hit column means all 15 depths were observed below the
30 m threshold.

| A return | B return | Marked bins | q | Hit minute | Gain |
| --- | --- | ---: | ---: | ---: | ---: |
| 241b 29006 | 241a 27683 | 0/5 | 0 | — | .000000 |
| 241b 29170 | 241a 27835 | 1/15 | −.857 | 9 | +.012310 |
| 241b 29438 | 241a 28107 | 4/15 | −.429 | 11 | −.009327 |
| 241b 29648 | 241a 28317 | 7/15 | −.510 | 11 | −.011058 |
| 241b 29791 | 241a 28460 | 5/15 | −.714 | 12 | −.036227 |
| 241a 28766 | 241b 30117 | 3/15 | −.476 | 12 | −.021367 |
| 259a 43668 | 259b 43970 | 4/15 | −.429 | 11 | −.010596 |
| 259b 44029 | 259a 43730 | 5/15 | −.400 | 12 | −.017044 |
| 259b 44086 | 259a 43793 | 6/15 | −.405 | 13 | −.025197 |

The only improvement came with just one mark. Its position is completely
determined by the last mark. In the largest miss all five marks were at
the beginning and B still took 12 minutes. Error rose from .106364 to .142591.

## Why the opposite sign is weak evidence

[After seeing the losses](../../experiments/late-dive-marks-check.md) we
asked if the reversal was correcting a general tendency to predict crossings
too early. Averaged with the same weights across the 15 horizons, the observed
fraction was .2722 and the paired forecast .3831. Reversing the sign brought
the forecast to .3271. Dividing odds by √2 on every spell brought it to .3211
without using q.

| Additional comparison | 241 | 259 | Equal weight |
| --- | ---: | ---: | ---: |
| Divide odds by √2 only on marked spells | .121339 | .097843 | .109591 |
| Divide odds by √2 on every spell | .112224 | .097843 | .105034 |

Both adjustments beat the reversal on each deployment and after every single
omission. Reassigning q among marked spells of the same target tag gave an
error at least as low as the reversal in **34/48** assignments, including the
observed one. Keeping only deployment fixed gave 611/720. These comparisons
preserve the common direction. They are descriptive and cannot justify a new
prediction on the same data.

Seven of 16 training histories had positive q, six negative and three zero.
In transfer, even moving every earlier mark as late as possible while holding
count and last mark fixed could produce positive q on only **two of eight**
marked spells (B rows 30117 and 43970). Preserving counts above and below
the 100 m depth threshold gave the same answer. That is a limit on the
available contrast. A decisive new sample needs both signs at comparable
counts, last-mark times and dive phases.

OpenAI Codex ran the primary analysis. A separate implementation read the
two original tables and reproduced selection, scores, omissions and controls.
Another verifier checked the paired comparisons and enumerated possible
placements. These are checks on the same animals. Shared dive state,
retrospective masks, mark attribution and unknown exposure limit interpretation.
No communication or causal claim follows.

## Were late histories present elsewhere?

[Coverage plan after the forecast results](../../experiments/late-dive-marks-coverage.md).
We removed both wearers' returns in all nine shared spells from the 102 eligible
individual returns in 2019. That left 84 returns. Nine had no marked bins,
68 had an early concentration, one had a centered set of marks and six had
a late concentration. Thus **6 of 75** marked histories outside the pairs
leaned late. The first such examples on 241b and 259b were rows 29695 and 44533.
Both of those tags also supplied A. This meets the two-group coverage
prediction. No new B outcome is available from the extra returns.

| Tag | Outside pairs | No marks | Early | Centered with marks | Late |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a | 9 | 0 | 9 | 0 | 0 |
| 241b | 9 | 0 | 8 | 0 | 1 |
| 244a | 23 | 6 | 16 | 1 | 0 |
| 245a | 7 | 0 | 6 | 0 | 1 |
| 255b | 12 | 3 | 8 | 0 | 1 |
| 255c | 7 | 0 | 7 | 0 | 0 |
| 259a | 0 | 0 | 0 | 0 | 0 |
| 259b | 17 | 0 | 14 | 0 | 3 |

For each marked A return, look for another history on the same tag with
the same number of bins and marked minutes. In case order the numbers of
outside matches were 0, 1, 1, 4, 1, 0, 1 and 2. None leaned late. Requiring
the same final marked position left **no outside matches at all**.

For scale, restore A but exclude B. Count ways of selecting as many marked
returns per tag as were observed for A. In 241, 4950/7150 choices included
no late history. In 259 the count was 120/171. Together that gives
594000/1222650 (48.6%). Also fixing the number of bins and marks gives
40/40 and 6/6, or 240/240 together. A second implementation checked the
counts by direct enumeration. These fractions describe the available choices.
Eligibility depends on both whales' movements, so this is no test of random
pairing. The missing contrast cannot be attributed to the other whale.
