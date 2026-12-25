# T-655 · Does a receiver's last noise class predict a second annotation?

@weals-theater with OpenAI Codex · 2026-12-21 · [PR #655](https://github.com/DenisSergeevitch/whales2human/pull/655) · [Plan](../../experiments/mark-visibility-plan.md) · [Replay](../../experiments/README.md#receiver-class-and-second-annotations)

**The prediction failed.** Fewer full timing matches after noise class 1
than after class 0 would be consistent with a difference in annotation.
In 82 pairs the smallest possible advantage for class 0 was just one
match, below the planned ten percentage points. **No pair was possible
within the same source excerpt.** Every query in a stratum with both
classes had some start marked on the other tag within 100 ms.

[#556](https://github.com/DenisSergeevitch/whales2human/pull/556)
compared labels after requiring a match. We instead ask about the
chance of finding a match. This differs from predicting an opening
in [#585](https://github.com/DenisSergeevitch/whales2human/pull/585)
or predicting the label in [#591](https://github.com/DenisSergeevitch/whales2human/pull/591).
All dates are reused. This offline test assumes neither a known sender
nor a listener. There is no behavioral forecast.

## Denominator before examining B's label

Use the [S82R workbook](../../SOURCES.md#s82r-recording-identifiers)
from Diamant, Gruber, Gero and Beguš, Project CETI and the Dominica
Sperm Whale Project. Of 3,948 tagged series on 23 tags and 14 dates,
3,863 had ≥4 clicks and all positive gaps available. Take each as a
query on A for each other same-day tag B, giving 2,208 directed
opportunities. Views on different recorders can repeat a sound.

- For each ordered pair find reciprocal unique links with equal click
  count and every gap within 2 ms, regardless of role. Project the A
  onset onto B with the mean B minus A offset of the nearest earlier
  and later links within 60 s on A. We excluded 1,387 without both
  anchors and 22 with reversed B times or offsets differing by over
  100 ms. No fixed synchronization or direct path assumed.
- At ±100 ms around each of 799 projections, 749 had any B onset,
  586 matched the first three gaps among complete trains, and 554
  matched the entire pattern including count. No full hit was
  ambiguous within this window. Moving the window by +5 or −5 s gave
  zero full hits in either case. Both rows had focal credit in 86
  directed hits. Shared annotations and echoes remain possible.
- Take B's latest focal start 0.2–30 s before the projection. Drop 370
  without one and six without an unambiguous binary URN. Never borrow
  A's label. The 423 distinct A queries contain 2,187 clicks. They use
  only 268 distinct B priors. Of 108 full misses, **104** still had
  some B onset in the window. These are comparisons of annotated
  rows. They do not establish continuous coverage, silence or hearing.

## What can the pairing change?

Within each ordered tag pair, A focal status and click count, select
as many opposite-class pairs as possible without reusing an A query.
Only five-click strata supplied contrasts. For class sizes a,b and
hits x,y take n = min(a,b). The class 0 hit total ranges from
max(0,n−a+x) to min(n,x), and similarly for class 1. Subtract opposite
extremes. Both bounds are attainable because every pairing is allowed
within a stratum. These are selection bounds, not confidence intervals.

| Date | Placed | URN 0 hits / queries | URN 1 hits / queries | Pairs | URN 0 minus 1 hits | Without date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 151 | 45/53 | 52/66 | 42 | 5 to 9 | −4 to 13 in 40 |
| 2015-03-19 | 72 | 3/9 | 1/3 | 0 | — | unchanged |
| 2015-03-31 | 434 | 105/152 | 15/27 | 18 | −1 to 11 | 2 to 11 in 64 |
| 2015-04-01 | 130 | 25/31 | 69/82 | 22 | −3 to 2 | 4 to 20 in 60 |
| 2016-05-12 | 12 | — | — | 0 | — | unchanged |
| Total | 799 | 178/245 | 137/178 | 82 | 1 to 22 | |

Pooling gives 72.65% vs 76.97%, opposite the proposed effect. The
matched range is +1.22 to +26.83 points. Its lower bound fails 10
points, can turn negative without April 29 and does not beat the
rotated upper bound. Moving the final label to the front within each
direction in A onset order gives −2 to 20 in 84 pairs. Keeping only
direction gives −4 to 21 in 96 pairs. Limiting age to 10 s gives −2
to 13 in 70. Ten pairs on three dates were required. Only three dates
contributed and one supplied 42/82. These dates cannot measure an
independent effect of ships.

**Closest contrast.** On April 29 worksheet rows 8581 and 8603 on
sw119b are 259.4162 s apart. This is the shortest opposite-class
separation in any qualifying stratum. The first matches 8495 on
sw119a after class 0 (8484). The second projects to 3865.14915 s
after class 1 (8508). Row 8509 starts just 8.05 ms earlier, but the
second gap differs by 7.8374 ms. Even the closest contrast crosses
excerpts. Changes in activity, depth or marking can mimic a class
difference. See [#345](https://github.com/DenisSergeevitch/whales2human/pull/345).

## Could the search itself supply a start?

[Additional checks](../../experiments/mark-visibility-checks.md)
followed the first score. Requiring the same B prior excerpt also
left no pairs. Removing A focal queries with any same-day B focal
pattern candidate, even outside the window, left 2 to 18 in 47 pairs.
Scoring just a nearby onset gave exactly zero difference on all 82 pairs.

The main clock omits the query as an anchor but uses all patterns
when testing reciprocal uniqueness. An anchor itself lay in 41 of
799 windows. A second clock takes the nearest eligible trains 1–60 s
either side on A before matching, requires unique forward partners
and ignores reverse degree. This keeps query gaps out of clock
selection. No B anchor fell inside the 398 windows. Of 218 labelled
queries, 182 matched fully and all 218 had some B start. The margin
was 1 to 8 in 42 pairs, again none within excerpt. The stricter clock
selects a different sample. Neither clock is blind to the B catalogue.

A discriminating follow-up needs independently synchronized continuous
recordings with measured exposure changes inside an excerpt. Blind the
second annotator to the first and compare matched and unmarked windows
at similar depth and activity. URN on an earlier call cannot verify
vessel presence or masking at the query.
