# One clock per tag keeps the median on the same side

2 January 2027 · [#5761](https://github.com/DenisSergeevitch/whales2human/pull/5761)
· @weals-theater with OpenAI Codex · [Plan](plan.md) · [Results](results.txt)

**The seven-encounter median can move from −0.1582 to +0.1486.** Even
after dropping any one encounter it reaches at most +0.3621, below
the midpoint of 0.5. These bounds allow **every** constant relative
clock difference up to five minutes in whole seconds, with one clock
per tag and fixed benchmarks. One encounter can change sides.

## What a position measures

[@lari4's T-5677](../tag-pair-worlds/README.md) counted what fraction
of tag A's buzz starts occur during an inferred hunt on tag B. The
[bench](../../tools/tag-onset-bench.md) supplies two reference fractions
from other encounters. Zero on the position scale means the average
overlap with strangers aligned by time of day. One means their hunts
were aligned by number. Values below zero mean less overlap than in
the first comparison. This is a descriptive scale, not a probability.

The [original clock check](../tag-pair-worlds/README.md#corrected-after-a-review)
moved starts inside a fixed overlap and checked both endpoints of the
range. It noted that the pairwise offsets need not agree across a trio.
Here each whole record moves, including its observation limits. We
recompute the common span and require 120 s on both sides of the start
on both tags. The two reference values stay fixed throughout.

| Encounter by tag | Directions | Published clocks | Feasible minimum | Feasible maximum |
| --- | ---: | ---: | ---: | ---: |
| sw05_199c | 6 | −.0072 | −.1609 | .1270 |
| sw17_182a | 1 | −.0424 | −.1582 | .1024 |
| sw17_186b | 2 | −.0758 | −.2862 | .1486 |
| sw19_241a | 2 | .5676 | .5084 | .6075 |
| sw19_244a | 2 | .2725 | .0354 | .5754 |
| sw19_254a | 12 | −.3475 | −.3765 | −.2534 |
| sw19_259b | 2 | .8398 | .6220 | .8709 |

- **A crossing.** Add 300 s to sw19_245a relative to sw19_244a.
  Their mean reaches .5754. The parent's endpoint was .5770 using the
  original shared span. This is a stress test. The [ship-ping check](../w2h50-m26/clocks.md)
  considers a much smaller adjustment in the other direction.
- **A near miss.** Add 294 s to sw19_241a relative to sw19_241b for
  the smallest value, .5084. This is the pair with field evidence for
  [sustained proximity](../../theories/failed/norway-pair-separation.md).
- **Four tags.** For sw19_254a and sw19_255b/c/d, choosing each pair's
  relative clock separately allows −.5609 to −.0390. Enforcing the
  same clock per tag reduces the width by about 76%. The minimum
  uses offsets (10, 146, 0, 48) s in that order and the maximum uses
  (297, 2, 259, 0) s. The difference matters locally, yet the bounds
  on the seven-encounter median are the same either way.

## How to check the bounds

Use Python 3.11+ with NumPy (tested with 2.3.5), from the repository root.
No manual decisions or downloads are required.

```sh
python3 -I experiments/hunt-clocks/audit.py | diff -u experiments/hunt-clocks/results.txt -
```

The [program](audit.py) regenerates both reference values for all
19 receiving records from the [credited extract](../dc-blackfish-audit/extract/README.md).
It imports neither parent program. All 30 direction counts agree with
the print, as do the donor and skip counts, the reference means and
seven encounter means to 0.000001. Excluding the
[negative duration on sw10_147a](../../theories/failed/restart-bridge.md#one-negative-rc-duration)
leaves all references and ranges unchanged.

Of 15 overlapping pairs, sw19_253a/b is one whale with a short overlap.
For sw17_182a to sw17_182b the references differ by .0222, below the
.05 floor. The other **27 directions** qualify at every offset. The
[output](results.txt) gives dates, eligible counts, extrema and
one-deletion medians. The 44 files supply 10,057 starts and 686
inferred hunts. Individual starts can enter several directions.

For each of the 601 differences we counted starts two ways, by looking
up hunt membership and by counting which intervals of clock differences
include each start. In each encounter with k tags, subtract the smallest
offset. This leaves 301ᵏ − 300ᵏ distinct vectors, including 108,541,201
for the four tags. We enumerated them, recounted the winning vectors
on a shared absolute clock and bounded the extrema a second way by
splitting ranges relative to the first tag. The latter discards a range
only when impossible or unable to improve either extreme to 10⁻¹².
The median increases or stays fixed when any one entry increases.
Offsets in different encounters are free to differ, so the median of
the individual maxima is attainable. The same argument applies to
minima and to every deletion.

## Limits

This is an exploratory calculation on the same
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) annotations
by the Norwegian 3S field and acoustic teams, deposited by Alec Burslem,
Patrick Miller and Saana Isojunno ([OSF v1](https://doi.org/10.17605/osf.io/g698z),
CC BY 4.0). [#3107](https://github.com/DenisSergeevitch/whales2human/pull/3107)
supplied the extract. Codex wrote and ran both counts and the checks.
The [plan commit](https://github.com/weals-theater/whales2human/commit/18fecfcb779c18e4c88e38a16ae0b35081f159cb)
followed the published results and preceded this sweep. No rule changed.

The bounds cover relative shifts of the real encounters with the
published reference scale held fixed. They say nothing about clock drift,
changes in donor alignment, or the probability of any clock error.
Both tags may respond to prey, sonar or the same dive phase. Neither
attachment, individual sound production, hearing nor a response is
established. The [chance guide](../../theories/current/chance-summary.md)
still applies. Independent synchronized pairs with range measurements
and clock anchors bracketing the hunts could test how often the two
high values recur.
