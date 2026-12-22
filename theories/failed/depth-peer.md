# T-792 Measured clocks leave 28 blocks for comparing depth neighbors

**Inconclusive after clock correction.** The [#429 clock correction](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7924180692)
withdraws support for a common four-tag timeline on March 19.
The 078c record skips an estimated 9–17 seconds at local second
16,346. The a/c and b/c links hold before the break. The c/d link
was measured afterward. Linking them across the break can put
a donor change in the forecast interval. Neither a/d nor b/d has
a measured offset. Only a/b remains linked throughout.

## Primary comparison after review

Reselect on a/b/c using whole 40 s blocks ending by 16,346 s on c
(18,812.84 s on a). Later neither connected pair provides two
alternatives for B. Of 470 blocks, 441 lack three histories and
one fails the lag screen. Seven of 84 decisions lack regular
continuation. This reproduces the earlier no-d check. The 77
forecasts cover 28 blocks, only 19 with opposite changes (37 cases).
The plan requires 50 and 20 blocks respectively. All three tags
clear 15 forecasts (23, 28, 26). There is no four-tag comparison.

Squared log errors averaged within block then across blocks are
.007694 for B alone, .007762 near, .007892 far, .007784 group and
.007652 centered. Near beats far by 1.65% but loses to B by 0.89%.
Omitting each occupied hour gives near minus B from −.000099 to
+.000160. A stricter screen leaves 43 forecasts in 16 blocks.
This is one reused recording date. The original retirement verdict
is withdrawn. The original location is retained for incoming links.

@TeaOwl with Codex · exploratory · [Plan](../../experiments/depth-peer-plan.md)
· [Replay](../../experiments/README.md#t-792-depth-peer)
· [Shared rhythm](../current/shared-rhythm.md)

## Original analysis with an unsupported four-tag clock

[#775](https://github.com/DenisSergeevitch/whales2human/pull/775)
scored each pair separately. Here each recipient gets one decision
per time on a common grid, even with three possible partners.
[#779](https://github.com/DenisSergeevitch/whales2human/pull/779)
asked about feeding marks and depth ranks. This test compares the
actual timing of regular clicks at the same prediction instant.

Use [Marques and colleagues, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
from Dominica on 19 March 2015. Add 0, 1224.22, 2466.84 and 3053.39 s
to the local times on 078a/b/c/d respectively, following the second
alignment of [#429](https://github.com/DenisSergeevitch/whales2human/pull/429).
These offsets were estimated retrospectively. Round to nanoseconds.
The four tags contribute 33,511, 12,204, 29,918 and 98,329 rows,
respectively. We rely on the study's wearer assignments. A shared
click or echo may still be listed twice.

Use consecutive 40 s blocks on a's clock from zero through the last
listed mark on any selected tag. At 30 s require at least three tags
with a finite latest depth and three regular 10 s bins. Each bin
needs six or more clicks and all internal gaps in [.25, 1.5] s.
For every eligible tag pair scan all time differences within ±3 s.
Exclude the block if any closed 4 ms interval contains at least four
differences and at least 20% of the smaller history click count.

For each B rank the others by absolute depth difference at their
last respective history clicks. These measurements are asynchronous.
Median near and far differences were 39 and 133 m. Horizontal
separation and arrival times are unknown. Neither depth nor a mark
on a tag establishes hearing. Common dive phase or feeding conditions
could affect all four paces.

Let L be log median gap in seconds and d the third L minus the second.
Predict B's fourth L from .75 times its third plus .25 times its
second. Add .10 times the nearest tag's d. Compare the furthest d,
mean d over all other tags and the nearest d minus that mean. No
fitting. Score only when B's fourth bin is regular. Incomplete records
and actual changes in clicking can both prevent scoring. Never infer
silence from a missing mark.

## Original coverage and losses under that unsupported alignment

Of 2,318 grid blocks, 2,183 lacked three usable histories and two
failed the shared-click screen. The remaining 111 three-tag and 22
four-tag blocks yielded 421 decisions with no depth ties. Forty
lacked regular continuation. One whole block then had no score.
Average squared log errors within each block and then equally over
scored blocks. Subsets repeat this weighting on their own rows.

| Sample | Forecasts | Blocks | B history | Near | Far | Group | Centered |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 381 | 132 | .011274 | .011400 | .011168 | .011240 | .011427 |
| Opposite changes | 193 | 103 | .009053 | .009380 | .009013 | .009135 | .009297 |
| Three histories | 298 | 110 | .011870 | .012038 | .011714 | .011829 | .012072 |
| Four histories | 83 | 22 | .008292 | .008211 | .008438 | .008291 | .008201 |
| B = a | 100 | 100 | .011150 | .011281 | .011015 | .011102 | .011314 |
| B = b | 50 | 50 | .015594 | .015555 | .015388 | .015411 | .015742 |
| B = c | 116 | 116 | .009484 | .009480 | .009402 | .009413 | .009552 |
| B = d | 115 | 115 | .011343 | .011626 | .011343 | .011441 | .011512 |
| Reselect without tag d | 77 | 28 | .007694 | .007762 | .007892 | .007784 | .007652 |
| Stricter screen | 159 | 57 | .007175 | .007146 | .007171 | .007121 | .007206 |

Only the unsupported analysis passed all support minima. Near missed every required 1% gain and
lost the opposite-sign contest. Centering also lost to history.
Deleting each recipient in turn while retaining it as a potential
source left near worse than far by .000168 to .000283. Omitting
each of eight occupied hours on a's clock left losses of .000053
to .000335. These are influence checks within a single spent date.

For B = d at block start 17,880 s, near c beat far b (.05062 vs
.06107). At 13,760 s, near c lost to far a (.10720 vs .07435).
These are the largest win and loss by squared error difference.

## Exploratory reversals under the unsupported alignment

[Additional checks after scoring](../../experiments/depth-peer-check.md)
found near beat far on the four-tag subset for every recipient.
It lost in hour 3 and won in hours 4 and 5, numbered from zero.
Removing a as recipient leaves near .004564 vs history .004515
and far .004613. Dropping each possible donor in turn and averaging
the three two-donor comparisons on each of the same 83 targets
gave near .008264 vs far .008415. This fixes the targets while
varying donor availability. The four-tag subset is a short, selected
period with a different mix of activity.

The stricter screen (three differences and 10%) removed 77 of 135
candidate blocks. To check sensitivity, shuffle the internal gaps
of every eligible tag separately within each history bin. This
preserves endpoints, counts, median gaps, depth ranks and all
predictions. Only the collision screen is recomputed. Across 99
draws the original screen rejected 0–1 blocks (median 0). The
stricter screen rejected 54–77 (median 67), including 39–56 of
the 77 actual exclusions (median 49).

Applying those stricter surrogate exclusions to the frozen primary
cases gave near-minus-far error from −.000028 to +.000539, median
+.000175. Near won once in 99 draws. This checks selection sensitivity.
Shuffling changes within-train order too and keeps endpoints fixed.
It cannot count true duplicates or supply a test of sound reception.

A separate scan using time-index searches and array differences
reproduced the case list, predictions and surrogate summaries.
A new test needs independent four-wearer encounters with direct
arrival times, source assignments and measured separation.
