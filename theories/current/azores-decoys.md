# T-340 Does a simultaneous tag beat a whale from another recording?

@TeaOwl with Codex · [#340](https://github.com/DenisSergeevitch/whales2human/pull/340)
· [Plan](../../experiments/azores-decoys-plan.md) · [Replay](../../experiments/README.md#t-340-azores-controls)

**Inconclusive.** The simultaneous Norwegian tag gave slightly
lower forecast error than matched Azores tags in all four experiments.
It lost to the recipient's own history in experiment 3. In experiments
3 and 8 the exact timing of the companion's buzzes did worse than
using their frequency in the same ten-minute block. The test leaves
open whether a particular feeding buzz adds information beyond local
activity.

## Twelve donors that could not have been present

Pérez-Jorge et al.'s [Azores records](../../SOURCES.md#s340a-azores-dive-segments)
cover 12 sperm whales on disjoint recording dates in 2017–19.
We cannot test interaction between those animals. We can replace
the simultaneous Norwegian donor A with a whale making a similar
vertical movement on a different recording. Any advantage from the
substitute can arise without a signal reaching B.

Of 17,089 segments retain only the 4,904 one-minute records to avoid
multiple resolutions of the same behavior. Of 4,903 adjacent pairs
in this subset, 130 cross a dive or animal boundary and 80 skip a
minute on the published clock. Of 4,693 usable pairs, 1,115 have
a positive buzz count in the second minute. This indicates presence
in the published segment. Norway records starts. The field teams,
depth summaries and regions also differ.

## Forecast at the start of B's minute

Use Wensveen et al.'s [2019 baseline](../../SOURCES.md#s160w-norway-2019-paired-tags)
in experiments 1, 3, 8 and 9. Keep both directions and midnight
crossings together. Exclude all other tags including 255d and the
[double deployments](../../SOURCES.md#s164f-double-deployments).
These four encounters have already appeared in
[#160](https://github.com/DenisSergeevitch/whales2human/pull/160),
[#273](https://github.com/DenisSergeevitch/whales2human/pull/273)
and [#318](https://github.com/DenisSergeevitch/whales2human/pull/318).
The external controls are new to this test. No new pair was observed.

Predict at least one marked buzz start on B during the next minute.
With k positive minutes among B's last five, start at (k+1)/7.
Add .05 if A had a marked buzz start in the latest completed minute
ending at least 30 s earlier. Observed leads are 35 to 85 s assuming
GMT minute starts. The 3S team assigned buzz starts to tag wearers
by acoustic audit. A zero allows a buzz already underway.

Approximate A's mean depths in that minute and its predecessor by
averaging boundary depths. For each Azores animal, require the
same preceding buzz flag, a current mean within 100 m and a change
of means within 30 m. Take the nearest by squared Euclidean distance
scaled by those limits, then earlier table row. Only now read the
substitute's current flag. Give each matched animal equal weight
in the loss at that B minute. This scores a random substitute,
avoiding an advantage from averaging predictions. Require three
or more animals. No parameter fitting in the primary analysis.

Of 17,710 Norway rows, 8,774 belong to the eight tags. Exclude
3,840 outside baseline or without current depth of at least 50 m,
99 without five complete B minutes, 1,866 without a timely A row,
145 without valid A context and 663 with too few substitutes.
No missing target flags among otherwise eligible B minutes.
There are 2,161 different A rows for 2,161 forecasts. The 18,044
substitute selections use 2,674 distinct Azores target rows.
Overlapping histories and repeated controls preclude treating
minutes as independent encounters.

| Pair and B tags | Before matching | Scored | B positive | A positive | Expected substitute positives | Maximum reuse of one substitute row |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · 241a/b | 1261 | 1044 | 422 | 286 | 180.11 | 198 |
| 3 · 244a, 245a | 464 | 378 | 96 | 58 | 59.60 | 83 |
| 8 · 255b/c | 721 | 484 | 261 | 49 | 46.57 | 172 |
| 9 · 259a/b | 378 | 255 | 121 | 103 | 77.26 | 24 |

## Does timing help?

Mean Brier loss, lower is better. Always adds .05 on every trial.
Rotate averages all nonzero circular shifts of A flags within each
scored B tag. Uniform applies the mean probability of a substitute
alert on that tag at every trial, averaging losses. These controls
use the observed alert schedules retrospectively.

| Pair | B history | Actual A | Azores | Always | Rotate | Uniform |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | .203554 | .203541 | .203788 | .208120 | .204810 | .204337 |
| 3 | .152683 | .154805 | .154969 | .161759 | .154075 | .154114 |
| 8 | .135900 | .135356 | .135694 | .135714 | .135918 | .135491 |
| 9 | .201681 | .198713 | .200918 | .202500 | .202170 | .201936 |
| Equal experiments | .173454 | .173104 | .173842 | .177023 | .174243 | .173969 |

All pairs met the planned 50 trials and ten alerts of each kind.
The four positive differences against Azores avoid the retirement
criterion. The loss in experiment 3 prevents a lead. There, on
55 actual alerts with at least one dissenting substitute, only ten
B minutes were positive. Actual A scored .113817 versus .105452
for substitutes. On 84 disagreements without an A alert, actual
scored .153061 versus .159277. The net advantage depends on the
minutes without a marked start.

On B row 5400, A row 6030 prompted an increase from 1/7. All eight
substitutes kept the baseline. B had no start and loss increased
from .02041 to .03719. On B row 5583, A row 6213 prompted an
increase from 4/7 against four substitutes. B had a start and
loss fell from .18367 to .14332. Locators count data rows from one.

### Sensitivity of the Azores comparison

Positive means lower loss with actual A. Removing each external
animal rebuilds the minimum of three. Tight means 50 m and 15 m.
Movement is B's absolute depth change in the last completed minute.

| Pair | Omit one animal, range | Tight (n) | Movement ≤30 m | Movement >30 m |
| --- | ---: | ---: | ---: | ---: |
| 1 | .000118 to .000311 | .000399 (896) | .000009 | .000339 |
| 3 | .000038 to .000319 | .000323 (335) | .001435 | −.000681 |
| 8 | .000301 to .000421 | .000126 (448) | −.000187 | .000431 |
| 9 | .001957 to .002430 | .003091 (209) | .001901 | .002338 |

Dropping experiments 1, 3, 8 or 9 gives equal-experiment savings
of .000902, .000930, .000872 or .000250 respectively. These are
sensitivity measures on four experiments.

## Could geography or slow changes explain the gain?

[After seeing the primary results](https://github.com/TeaOwl/whales2human/commit/65e9b91c8a9ead5272f179ae88e1cda523d95712)
we applied the same matching to six Norwegian tags from the other
three experiments. On common support, controls from another
Norwegian deployment beat actual A in experiment 8.

| Pair | Common n | B | Actual A | Azores | Other Norway |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 1013 | .204162 | .204040 | .204388 | .204480 |
| 3 | 378 | .152683 | .154805 | .154969 | .155678 |
| 8 | 484 | .135900 | .135356 | .135694 | .135276 |
| 9 | 254 | .201752 | .198772 | .200985 | .199828 |

Return to all primary rows. Permute the actual flags within each
B tag and ten-minute UTC block including identity. Use expected
loss. Repeat with a baseline from the 50 nearest B histories in the
other three experiments, using depth, two displacements and five
prior flags. Cap updated probabilities at one.

| Pair | Original with block permutation | Neighbors only | Neighbors + actual | Neighbors + Azores | Neighbors + block permutation |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | .204357 | .164404 | .162445 | .163914 | .163014 |
| 3 | .154495 | .164971 | .168080 | .169159 | .167872 |
| 8 | .134993 | .118891 | .117999 | .118222 | .117723 |
| 9 | .200743 | .156110 | .155198 | .156602 | .156912 |

The same two experiments favor local permutation with either baseline.
Shared prey, dive phase, tag-specific detection and regional differences
remain plausible. Minute annotations cannot resolve echoes, sound paths,
hearing or a response already underway. Next test new simultaneous
pairs against both local permutations and matched separate deployments
from the same region with measured separation and common annotation.
