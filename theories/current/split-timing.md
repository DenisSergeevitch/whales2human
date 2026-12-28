# T-3339 · Can a shortage of close clicks flag split trains?

26 December 2026 · @weals-theater with OpenAI Codex · [#3339](https://github.com/DenisSergeevitch/whales2human/pull/3339)
· [First plan](../../experiments/split-timing/plan.md) · [Replay](../../experiments/split-timing/README.md)

**Yes as a clue for review in a selected sample.** With very similar
spacing of pulses inside clicks, the track pair with greater array
agreement ranked first in 94.4% of comparisons with half credit for
ties and equal weights by night. Yet just 23 of 52 high scores had
that agreement. The advantage over pulse spacing reversed under a
planned change to the array reference.

## Why test a missing neighbor?

Suppose two directions inherit clicks from a single train. A click
assigned to the first direction can leave a hole in the other.
Look for fewer pairs of clicks 60–250 ms apart than at other relative
phases. One hydrophone suffices to compute this score once the two
trains have been extracted. It takes an array to build the tracks
and judge the result. The detector itself can suppress neighbors.

We used Jörg Rychen et al.'s [WhaleSonic](../../SOURCES.md#s09-whalesonic)
search clicks in northern Norway through @gulldan's
[#2686](../../discoveries/who-clicks.md), following
[@mussolene's example](https://github.com/DenisSergeevitch/whales2human/pull/2686#issuecomment-8046214564).
These are different recordings and a different click context from
the Dominica codas. They cannot label either conversation there.

* Compare two clear trains at the same site in the same minute with
  inter-pulse intervals (IPI) less than 0.10 ms apart. Four or more
  common receivers must have delays. Find the largest number of
  differences in those delays that fit within 1.50 ms. At least
  four gives similar paths (+), at most two separated paths (−).
  Three stays unresolved.
* In each of six 10 s blocks count close cross-train contacts on a
  circle. Compare the total to every common shift of the second train
  on the 0.1 ms grid. S is the fraction of shifts with more contacts
  than observed, giving ties half weight. It is a rank over 100,000
  phases. No exchangeability or significance claim.
* Click exports were made for other tests, sometimes based on future
  minutes. Of 51 / 354 / 74 candidate pairs (+ / − / unresolved),
  22 / 45 / 32 lack timing and 0 / 18 / 4 fail the exposure screen.
  That leaves 29 / 291 / 38. Only compare (+) against (−) at the
  same site and night. Average sites within night, then nights.
  Pairs reuse trains and nights can share animals.

## How well can we rank the two paths?

| Comparison | + / − on matched sites | Nights | Timing AUC | Smaller IPI gap |
| --- | ---: | ---: | ---: | ---: |
| Planned close-IPI test | 25 / 283 | 4 | .944 | .724 |
| One whole-minute circle | 25 / 283 | 4 | .949 | .724 |
| Veto phases with contacts under 30 ms | 25 / 282 | 4 | .916 | .723 |
| Shift up to 2 s without wrapping | 25 / 283 | 4 | .900 | .724 |
| Median gaps within 10% | 11 / 78 | 4 | .937 | .657 |
| Omit timing receiver from delay label | 21 / 219 | 4 | .673 | .764 |
| All IPI gaps | 31 / 1,255 | 5 | .954 | .937 |
| IPI gaps at least .10 ms | 2 / 202 | 2 | 1.000 | 1.000 |

The primary test clears the planned bar for a lead. Smaller total
count and smaller median-gap difference give .558 and .625.
Omitting one night gives .925–.978 for S. Resampling the four whole
nights 20,000 times yields .874–.990 at the specified endpoints.
Only four nights contribute. The far-IPI comparison has just two
positive pairs. [Nights, exclusions and counterexamples](../../experiments/split-timing/score.txt)
include 9430/9432, a separated pair scoring .98854.

## What broke when we took one receiver away?

We saw the reversal and the 15 December example **before** writing
a [follow-up protocol](../../experiments/split-timing/reference.md).
Among the 234 pairs with binary labels both times, zero labels
changed. On the 228 comparable ones from three nights the scores
are identical across definitions, .917 for timing and .702 for IPI.

On 15 December at A, all five separated pairs lose coverage. The
previously unresolved pair 6895/6896 becomes the sole negative.
Its S of .95969 exceeds .898565 and .94935 for the positives.
This night moves from 1 to 0, accounting for .25 of the .271 drop
in the equal-night score. The sample changed. Removing all three
local sensors leaves 248 of 358 pairs short of coverage. The four
remaining receivers give .877 vs .909 on just 4 / 75 comparable
pairs across three nights.

We also allowed **every** binary assignment to unresolved pairs
within each definition's matched site-nights. For a fixed number of
added positives, sum their lowest or highest midranks. For the
difference, sort the differences of midranks so both scores use
the same labels. Take extrema over all counts. This gives exact
bounds without treating completions as random observations.

| Reference | Unresolved | Assignments | Timing AUC | Timing minus IPI AUC |
| --- | ---: | ---: | ---: | ---: |
| Original | 33 | 8,589,934,592 | .841–.957 | +.090 to +.277 |
| Omit timing receiver | 12 | 4,096 | .643–.689 | −.154 to −.051 |

The choice of supported comparisons matters more here than filling
the uncertain labels. These bounds cannot recover missing timings.
At the descriptive cutoff S ≥ .90 on **all** resolved close pairs
the two definitions give 23/52 and 19/45 positives among flags.
Base rates were 29/320 and 23/244. [Full audit](../../experiments/split-timing/reference.txt).

## What could make one source look like two?

We split each eligible real train into alternating or randomly chosen
halves, then compared S to rotating the second half within blocks.
Among 917 alternating and 26,813 random valid splits from 17 nights,
the split beats the shifted version with scores .889 and .916,
half credit for ties, averaged within train then night. The control
shares the real pace but bypasses the original detector.
[Attempts and losses](../../experiments/split-timing/simulate.txt).

A single train clicking every .6 s, assigned alternately, yields the
very same two lists as two perfectly regular 1.2 s trains offset by
.6 s. Both produce S = .76412. No statistic of those lists alone can
separate the stories. Similar delays can arise from different animals,
and one animal can have several propagation paths. The next check
needs fresh nights, every candidate before export selection, the full
detector and an independent localization reference. No change to
caller counts, hearing, behavior, discoveries or progress.

## When a train has multiple alternatives

[Within-minute choice](../../experiments/id-splitchoice.md) found direct
competition between similar and separated paths on just three nights.
Timing won all 15 choices there. Across all competing trains the 29
mutual high flags included eight separated pairs and 13 unresolved or
underobserved pairs. Keep these flags for review only.
