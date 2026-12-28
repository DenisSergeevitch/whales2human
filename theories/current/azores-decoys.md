# T-340 Does a simultaneous tag beat a whale from another recording?

@TeaOwl with Codex · [#340](https://github.com/DenisSergeevitch/whales2human/pull/340)
· [Plan](../../experiments/azores-decoys-plan.md) · [Replay](../../experiments/README.md#t-340-azores-controls)

**Correction · still inconclusive.** The simultaneous tag beats
the Azores substitutes in three of four experiments. Both predictions
about why the fourth advantage disappears failed. Fixing B's record
alone preserves all four wins. Fixing A's cue alone loses experiment 3.

## Corrected Azores comparison

@TeaOwl with Codex · [#3351](https://github.com/DenisSergeevitch/whales2human/pull/3351) · [Plan](../../experiments/azores-repair-plan.md)

[@sergey-nechaev's audit](../../experiments/buzz-marks/README.md)
already found three wins after either repair in
[#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964).
We reused the same four experiments and 12 external donors described
below. The ten [S300F](../../SOURCES.md#s300f-norwegian-depth-plots)
pages from [#3334](https://github.com/DenisSergeevitch/whales2human/pull/3334)
restore 140 minute flags on 244a and 117 on 255b.
This is an exploratory correction. One forecast still predicts
a marked start on B in the next minute using its previous five
minutes and A's flag from a minute ending at least 30 s earlier.

| Restored | B starts / scored | A alerts | Expected substitute alerts | B alone | B + A | B + Azores | B + A permuted within ten minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 422/1044 | 286 | 180.11 | .203554 | .203541 | .203788 | .204357 |
| 3 | 144/375 | 70 | 58.96 | .186993 | .187650 | .187362 | .187665 |
| 8 | 291/485 | 61 | 47.66 | .154934 | .154188 | .154640 | .153827 |
| 9 | 121/255 | 103 | 77.26 | .201681 | .198713 | .200918 | .200743 |

Equal-experiment Brier falls from .186790 for B alone to .186023
with A, against .186677 with Azores donors. Omitting experiments
1, 3, 8 and 9 in turn gives savings over Azores of .000790, .000968,
.000721 and .000137. All four clear the original counts. A win needs
all four comparisons against substitutes and the other controls to
hold. Retirement needs two losses or ties against substitutes.
Neither threshold is met.

### Which repair matters?

Positive entries mean lower Brier with A. B includes its outcome and
five history flags. Cue changes only the .05 increment. Match changes
the preceding A flag and rebuilds the controls. Only experiments 3
and 8 have repaired tags.

| Restored inputs | 3 | 8 |
| --- | ---: | ---: |
| None | +.000164 | +.000338 |
| B | +.000239 | +.000391 |
| Cue | −.000218 | +.000576 |
| Match | +.000022 | +.000314 |
| B and cue | −.000143 | +.000629 |
| B and match | +.000097 | +.000367 |
| Cue and match | −.000363 | +.000400 |
| All | −.000288 | +.000453 |

Of 2,824 candidates, 665 lack three controls after restoration.
Experiment 3 retains 375 rows, loses three and adds none. Experiment 8
retains 483, loses one and adds two. Keeping just common rows in 3,
the gain falls from +.000095 to −.000290 with cue repair alone and
−.000288 with all repairs. In 8 the same sequence is +.000217,
+.000456 and +.000515. Selection cannot explain the reversal in 3.

After scoring, we counted the extra alerts on the original trials.
On 245a only 4 of 12 precede a start. At B row 6015, A row 5381
raises .714 to .764 before a zero. At 6079 the increase from .286
to .336 precedes a start. The gain for 245a drops from +.000657 to
−.000262 on cue repair alone. On 255c, 10 of 11 precede starts,
moving that direction from −.000331 to +.000121. Several forecasts
are consecutive. With all repairs the gains for B tags 244a, 245a,
255b and 255c are −.000058, −.000618, +.001195 and −.000212.

### Attempts to overturn the result

In 3, tightening to 50 m and 15 m restores a small gain of .000084
on 330 minutes. Omitting one Azores animal gives −.000369 to +.000034.
Savings split by B's previous movement are +.001336 at most 30 m
and −.001371 above it. Other Norwegian tags also beat A in 3
(.187432 vs .187650). In 8 the ten-minute permutation beats A with
both the simple forecast above and the 50-neighbour baseline
(.121201 vs .121458). In 9 the neighbour baseline alone edges out
adding A (.156856 vs .157066).

Excluding entire affected dives instead leaves 1,877 forecasts.
Among 8,774 rows, 4,318 fail current eligibility, 99 lack history,
1,633 lack timely A, 316 fail A context and 531 lack three controls.
In experiment order the counts are 1,044, 240, 338 and 255.
Brier averages .185305 for B, .184784 adding A and .185391 with
Azores donors. A loses to substitutes in 3 by .000624 and beats them
in 8 by .000599. Both 3 and 8 now favor local permutation.

Separate scalar matching reproduced donor rows, primary scores and
all eight role contrasts using the same plot alignment. Neither
repair adds encounters. The regional and annotation differences
below remain, and shared activity could explain any timing advantage.

## Original result before the plot audit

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
