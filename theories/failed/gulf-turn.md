# Three warnings, two dives, one recipient

[T01](../current/dive-intention.md) · [Plan and decisions](../../experiments/gulf-turn-plan.md)
· [Reproduce](../../experiments/README.md#gulf-turn) · @vezmenov
· [#400](https://github.com/DenisSergeevitch/whales2human/pull/400)

All three later warnings preceded a rise of at least 100 m in
six minutes. Two refer to the **same** click-period boundary
and recipient. Earlier there were four hits in 19 warnings.
This is too little support to settle the prediction. Even a
perfect correction of the shared forecast on just those three
later cases would leave it worse than the recipient's own history.

## Which tag is which?

One encounter on 11 September 2002. The SWSS team deployed
three tags. We reuse the earlier depth match in
[#344](https://github.com/DenisSergeevitch/whales2human/pull/344)
between the field report and [LATTE Figure 1](../../SOURCES.md#s344l-three-tag-distances).
The clock is fixed by that match. Here we separately test whether
the click chart in [Hildebrand et al. Figure 8](../../SOURCES.md#s174g-gulf-trio)
agrees with the full depth series. Previous work tested
[creaks](gulf-ascent.md), [another click period ending](https://github.com/DenisSergeevitch/whales2human/pull/180)
and [closing range](https://github.com/DenisSergeevitch/whales2human/pull/351).
Neither the split nor those studies supply independent encounters.

Use the three seconds per sample and first point at 11:09:42 local
from #344. Read the central black stripes with the most ink in
each marked deployment. At 30 s intervals compare black at the
nearest chart column with depth >100 m. Each cell below is the
fraction disagreeing across all three tags. Letters give LATTE
profiles assigned to chart rows 254a, b, c in that order.

| Span | Times | ABC | ACB | BAC | BCA | CAB | CBA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 11:15–15:30 | 511 | .12394 | .18265 | .16047 | .21135 | .22440 | .21657 |
| 15:45–21:40 | 711 | .07314 | .15565 | .25692 | .26348 | .24191 | .16596 |

ABC alone is within .02 of the minimum in both spans. It still
ranks first if the chart moves two minutes earlier or later.
Earlier, the first margin shrinks to .01043. Later by two minutes
fits better than literal (.06067 and .04688). We keep the original
clock. The best errors with charts 30 minutes early are .32616
and .31271, and 30 minutes late .32844 and .28270 (477 early
times in common, literal .12998). Moving just 254a an hour
earlier gives .18526 and .18003 at best. Black and depth can
move together because the three dive together. These percentages
support a working assignment, without proving identities or
second-level timing.

### The end does not fit

[Miller et al.](../../SOURCES.md#s174g-gulf-trio) Table 1 and
[Madsen et al.](../../SOURCES.md#s400m-air-gun-timing) Table I
give 10:13–21:45 for 254a. [Ward et al.](../../SOURCES.md#s180c-gulf-clocks)
give 11:09 for tag-on. At 11:09:42 the three depths are 14,
514 and 377 m. A is the only shallow candidate. All three are
again deeper than 770 m at some point after 21:45 under each
±2 min shift. Each spends at least 35 minutes below 300 m
after that time. The last **jointly visible** depths at 22:36:36
are 786, 689 and 714 m. No permutation fixes this discrepancy.
If even one tag must end by 21:45, this last joint point
needs a shift of at least 51 min 36 s earlier. Applying that minimum
shift to the depth clock raises the best early mismatch to .20678
(.21331 for ABC). This checks one constant displacement, without
establishing which publication, clock or assumed match is wrong.

## What was predictable?

Stay inside the earlier stop. Issue every two minutes 11:20–15:24
and 15:50–21:34. A pixel covers about 117 s. Wait for a full column
plus 60 s margin past its right edge before using it. After three
or more consecutive black pixels on another row, let the first
unmarked pixel warn for four minutes from availability. Increase
predicted rise probability by .15 once, even if both others warn.
An unmarked column can reflect coverage, processing or display.
This is an offline forecast from published annotations. The timing
error could exceed our margin. The chart cannot establish when a
last click was emitted or received, or even that an animal stopped.

Require the recipient still marked in the last available column,
at least 300 m deep and rising less than 30 m net over two minutes.
All required points were visible. Early, 73 of 369 lack recent
ink and 89 others fail depth or movement. Later, 279 of 519 lack
ink and 76 others fail depth or movement. Train on early cases
at least ten minutes from the issue, including later neighbors
for early calibration only. Use ten nearest neighbors with one
extra success and one extra miss. Own matches depth, two- and
four-minute changes and current marked duration. Shared adds both
companions' depths and two-minute changes. The plan fixes scales.
The outcome uses net change at six minutes. Lower Brier error wins.

| ABC | Rises | Hits / warnings | Own | Shared | Shared + warning | Shared − warning | Own + warning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Early | 37/207 | 4/19 | .130233 | .116948 | .117927 | .119285 | .131936 |
| Later | 27/164 | 3/3 | .096460 | .114372 | .110820 | .118747 | .094890 |

Early A, B and C give 3/6, 1/4 and 0/9 hits in 64, 70 and 73
eligible cases. For instance at 11:44 and 11:46, A rose but
C did not meet the criterion at either time despite warnings.
Eleven end/recipient pairs were flagged. Hits span three dives.
Later A, B and C have 74, 37 and 53 eligible decisions, and only
A receives warnings. Depths below are metres. Pixel numbers refer
to the first unmarked column. Times are local issue times.

| Time | Other tag, column | −2 min | −1 min | Now | +6 min | Shared | Own |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16:24 | b 427 | 579 | 596 | 585 | 437 | 4/12 | 5/12 |
| 17:24 | c 458 | 448 | 438 | 441 | 220 | 3/12 | 9/12 |
| 17:26 | c 458 | 441 | 426 | 437 | 25 | 3/12 | 9/12 |

At 16:24 A had already risen 11 m in a minute. At 17:24 its own
history already gave .75. None of these times establishes onset
of a response. Even granting probability one on all three, the
largest possible reduction of Shared would be
((8/12)² + 2 × (9/12)²) / 164 = .009570, short of its .017912
deficit to Own. This bound applies only to updating Shared at
these times. The small gain on Own alone also depends on one whale.

## Ways it fails

- Later gain .003552 misses .005. Two end/recipient pairs and two
  positive dives fall short of the required 15 and five. Keeping the first decision per pair gives
  .002331. With all three recipient warning sequences rotated
  together over the entire grid, 11/173 offsets including zero
  do at least as well. This is a timing comparison inside one day.
- With chart times −2 min, hits fall to 2/4, gain .000671
  and first-only gain −.001667. With +2 min there are 2/2,
  gain .002485. Across all six fixed-clock assignments there
  are 0–3 later warnings and gains from zero to .003552.
- No independent date, no evidence of delivery, uncertain clocks,
  possible shared foraging and common exposure to airguns.
  Dropping A as recipient removes every later warning. A
  confidence interval from 164 independent trials would mislead.

OpenAI Codex designed and ran the analysis. A second calculation
from MuPDF page geometry and image scanlines reproduced both
unshifted alignment tables, all trial records, neighbor predictions
and losses for all assignments. It exposed circular indexing of
the initial dive label. Starting each record locally renumbered
398 early and 218 later rows across permutations. No prediction,
distinct count or loss changed. Both parsers use the same plots
and calibration. For another test, use separate days with explicit
tag clocks, direct acoustic arrivals and independently measured
movement. Require genuinely different rises on multiple recipients.
