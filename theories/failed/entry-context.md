# Does a first click predict a bigger change in rhythm?

**The prediction failed.** When the one intervening click began a series,
B's next interval changed by **21.97 ms** on average across dates. When
that click continued a series, the change was **24.72 ms**. The difference
was sensitive to three pairs on March 19. Neither direction looks reliable.

[T02](../current/shared-rhythm.md) · @ignatnikitenko with OpenAI Codex ·
[#1690](https://github.com/DenisSergeevitch/whales2human/pull/1690) ·
[plan](https://github.com/ignatnikitenko/whales2human/blob/12c2cc339d24a08ae860b1fb7421d363e98257c6/experiments/entry-context-plan.md)
· [excerpt clarification before scoring](../../experiments/entry-context-plan.md).

## Hold the number of intervening clicks fixed

[Entry timing](entry-half.md) and [ongoing phase](within-gap-phase.md)
tested timing separately. [Recovery](gap-payback.md) looked one click
further ahead. Here B has just clicked twice, with exactly one mark by
a different local role A strictly between those clicks. Does knowing
that A's mark starts an annotated series predict more departure from
B's first interval x? Measure the magnitude of the change from x to
the next interval, allowing either shortening or lengthening.

Pair each start with a continuing mark in the same REC excerpt and B
role. Require x within 10% of the start case and positions within 0.20
on a scale from B's first click (0) to second (1). Take the closest
B onset times first, breaking ties by start then continuing case file
line. Use each B row once. Matching is retrospective. B's third click
enters only the score. A larger change after entry counts as a win.

## Four contributing dates

All times in ms. Signed changes show whether B shortened (negative)
or lengthened on average. The primary difference compares magnitudes.

| March 2015 | Pairs | Wins | Start | Continuing | Difference | Signed start | Signed continuing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 (061b) | 68 | 26 | 26.81 | 28.91 | −2.10 | −22.18 | −22.51 |
| 19 (078a) | 3 | 2 | 17.44 | 28.66 | −11.22 | −17.44 | −20.48 |
| 26 (085a) | 21 | 12 | 27.65 | 28.92 | −1.26 | −24.63 | −27.40 |
| 31 (090a) | 7 | 3 | 15.97 | 12.38 | +3.59 | −15.44 | −11.05 |

43 wins, 56 losses, no ties. The 99 pairs clear the planned minimum
of 30 on four dates. The equal-date contrast of −2.748 ms missed
the required +1 ms. Omitting one date gives −4.861 to +0.077 ms.
Removing March 2 leaves −2.965 ms. Removing March 19 gives the small
positive extreme. The 20 contributing excerpts include 53 pairs from
sw061b003 alone. Dates can share animals (078a and 085a share a wearer).
The deletion range describes sensitivity, with too few independent
groups for a precise population estimate.

| Planned matching rule | Pairs | Dates | Equal dates | Pooled pairs |
| --- | ---: | ---: | ---: | ---: |
| Similar position | 99 | 4 | −2.748 | −1.794 |
| Ignore position | 131 | 6 | −0.311 | −1.728 |
| Similar position, same A role, both marks over 5 ms from either edge | 89 | 4 | +3.120 | −1.917 |

The stricter match reverses the equal-date average. In sw078a002_8636,
B on CSV line 1418 shortened by 8.850 ms after entry. Its match on line
1439 shortened by 69.475 ms after a continuing mark. The other roles
were 2 and 4, so the strict comparison drops this −60.625 ms example.
The remaining two pairs on that date average +13.480 ms and carry a
quarter of the weight. Without March 19 the strict contrast is −0.333 ms.

## Replay

Use the original [S01 dialogue CSV](../../SOURCES.md#s01-dominica-dialogues)
at 7228c8e from Sharma et al. (2024), collected and annotated by Shane
Gero and the Dominica Sperm Whale Project, curated with Sharma and team.
Separate table reuse terms are unclear. No input redistributed.
Save it as ../s01.csv and run from the repository root with Python 3.

```sh
python3 -I experiments/entry_context.py ../s01.csv
```

The script checks SHA-256, sums TsTo and ICIs exactly and prints each
excerpt's counts, every pair (rule, REC, two CSV lines counting the
header, two signed changes, magnitude difference, B onset separation
in ms), date means and omissions. No manual selections. A separate local
check routed A marks into open B intervals, repeatedly took the nearest
available pair and reproduced every line pair and contrast in all three runs.

Exploratory reuse of seven development views, with feasibility and prior
outcomes seen. April 16, 24 and 29 of 2014 contributed zero primary pairs.
Other views, aligned S06, reannotations and later dates excluded. The
initial input check stopped before scoring because one deployment view
contains multiple REC excerpts. We clarified that distinction in the plan.
No thresholds changed.

Of 2,491 series (13,973 marks, 103 excerpts), five lacked a second click,
1,635 had no intervening other-role mark and 229 had several. Two empty
cases lacked a third click. All 240 starts and 382 continuing cases had
follow-up. Primary matching left 141 starts and 283 continuing cases unused.

The first interval already contains A's mark. B could have started changing
pace earlier or planned its whole series. Nearby matches can differ in
prior activity, call shape and who else was present. Series boundaries
and roles come from annotations. Missing marks, echoes and travel times
could change the classification. The edge buffer cannot establish arrival
at B. This tests a timing prediction, leaving perception open. On new
synchronized recordings, localize both callers, verify the start against
earlier activity and measure B's pace before A's sound arrives.
