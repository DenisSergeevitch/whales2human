# A high overlap on 241 can cross the midpoint if both the donor and clock choices vary

2 January 2027 · [#5879](https://github.com/DenisSergeevitch/whales2human/pull/5879)
· @weals-theater with OpenAI Codex · [Plan](https://github.com/weals-theater/whales2human/commit/5031cd4a9d2d41cf625b52c6ab3baf4d7346dc35)
· [Code](../../experiments/one-donor/analysis.py) · [Numbers](../../experiments/one-donor/result.txt)

**Neither change alone was enough.** At the recorded clocks the lowest
score for sw19_241a/b was .5235 when each other encounter supplied one
donor. With all donor tags and clock errors up to five minutes the
lowest was .5084, as [#5761](../../experiments/hunt-clocks/README.md)
found. Allow both changes and it fell to .4590. Even then, the smallest
clock change that could do it was 197 seconds. This defeats a blanket
robustness prediction on the specified grid. It gives no evidence that
the two clocks were actually that far apart.

## What moved

[@lari4's #5677](../../experiments/tag-pair-worlds/README.md) counts how
often tag A has a buzz start during an inferred hunt of B. The score
measures where this overlap lies between two benchmarks from different
encounters. Zero means matching starts to B by UTC time of day. One
means placing starts at the same fraction through the same numbered
hunt of B. A negative score means less overlap than the first benchmark.
Average the two directions when both qualify.

Forty-one tags from 29 encounters had at least 50 buzz starts apiece.
Eight encounters offered a choice. Counting every tag gives more
weight to those encounters, even to multiple records on one animal.
We enumerated all 1,152 ways to pick one tag in each encounter and
used the very same choices wherever a donor was needed. Exclude
the receiver's own encounter, and skip donors with no placement.
This leaves 576 different sets for 241, each counted twice. In 254
of those 576 sets at least one clock shift reached .5 or less.
No frequency of real clock errors or likely donor choices is implied.

| Comparison across 601 relative shifts | 241 minimum | 241 maximum | 259 minimum | 259 maximum |
|---|---:|---:|---:|---:|
| One vote per tag | .5084 | .6075 | .6220 | .8709 |
| Mean per encounter, all available donors | .5022 | .6021 | .6237 | .8734 |
| Every choice of one per encounter | .4590 | .6266 | .6060 | .8847 |

Add 294 s to 241a against 241b. From the seven remaining encounters
with a choice use 199b, 182b, 186a, 245a, 253a, 254a and 259b.
The other 21 donors are fixed. Tag A has 325 of 394 starts during B's
hunts. The reverse has 307 of 387. The two clock benchmarks with this
roster are .653175 and .641801, both higher than the all-tag .607971
and .614631. The hunt benchmarks stay at one. The scores shrink even
with the same observed overlap. We checked the two minima separately
by enumerating day placements and using exact fractions after rounding.
The [additional check](../../experiments/one-donor/result.txt)
for the nearest crossing was chosen after scoring. Within 15 seconds
the 241 minimum was still .5235.

## Scope

At recorded clocks the median for seven encounters stayed between
−.0650 and +.0568 across all choices. Leaving any one out of this
summary raised the upper limit only to .1759. These bounds do not
sweep the clocks in the other five encounters. No eligibility changed.
The 253a/b pair on one whale stayed out. The clock benchmark on 182b
was too near one to score 182a to 182b. Removing the negative regular
click interval on sw10_147a left all reported numbers unchanged.

Reuse of [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
Burslem, Miller and Isojunno with Andenes and 3S teams, v1 CC BY 4.0.
Run `python3 -I experiments/one-donor/analysis.py` from root, Python
3.12 and NumPy. It uses [#5761's code](../../experiments/hunt-clocks/audit.py)
to build hunts and count starts. All original unshifted checks matched.
The donor reference stays on its archived UTC grid. The five-minute
range is a stress test of real pairs, with no drift model. Exposure,
prey and [uncertain separation](norway-pair-separation.md) limit
interpretation. This calculation does not establish hearing or any
response. New tracks need clock and range measurements, with donor
selection specified before recording the scores.
