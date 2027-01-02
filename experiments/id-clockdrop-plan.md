# How often can three original eight-click paths survive thinning?

Exploratory audit by @alitsvin with Codex. [#3534](https://github.com/DenisSergeevitch/whales2human/pull/3534)
reports 25/28 recovered additions and diagnoses individual intact
paths. [#1627](broken-clocks-plan.md) also allows seven consecutive
marks. Here test whether those 25 require alternative origins and
how quickly the actual eight-mark witnesses disappear. A background
mark may stand in for a missing copy or support a shifted window.

Use only the original 28 active additions from @raphaelorlev's
[plan and search](https://github.com/raphaelorlev/whales2human/tree/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock).
Use all S429C stamps, sorted unique per tag, first alphabetical tag
from each of the eight #1627 dates in their published order. For
zero-based combination i use plant with seed 352600+i, minimum three
interior background marks, four windows and the original Gaussian
0.5 ms jitter. Freeze starts and noise before any thinning. Keep
the receiving background intact. Check separation of the four
source minute numbers by ≥2, span of their four actual first-mark
lags ≤2 s and distance from planted offset ≤2 s. Check that copies
are ordered, distinct from background, and disjoint across windows.

An original witness uses the eight exact copies of its own eight
consecutive source marks. Require gaps in [0.1,2] s, population
gap SD >0.025 s on both sequences, first-relative errors ≤2 ms,
successive receiving indices 1–3 apart. On intact mixes verify
every such pair of start indices against the full search, check
membership in the winning closed two-second band, count mixtures
with ≥3 such witnesses versus all recovered mixtures and flag
discrepancies. A recovery requires ≥3 separated minutes and winning
lower edge within 2 s of the plant. Audit the seven-mark parent
and other matches separately. No timing threshold fitting.

With k passing original windows a whole witness survives independent
per-copy loss p with probability q=(1−p)^8. Sum binomial mass for
at least three of k, at p=0, .05, .10, .20. Also drop exactly one
uniformly chosen mark per window, independently across windows.
All original eight-copy witnesses then break. Report expected
counts across 28 and omissions of each reused date. Expect loss
of at least half the intact three-witness support by p=.10.

Separately enumerate all 256 masks per window at the same two
first indices (same first timestamps required). Count any eligible
ordered eight on the receiving side advancing 1–3 positions with the
original source eight, then the union with seven consecutive receiving
marks against the source eight omitting one of its six interior marks.
Apply the same screens to the retained receiving sequence and original
source eight. Distinguish seven consecutive surviving copies from
background-assisted matches. Weight masks by their exact probabilities
and combine independent windows by polynomial multiplication.
These diagnostics exclude changed origins, reversed extensions and
competing bands. None is the probability of winning the full search.
No animal or detection-rate inference. A separate complete scan under
fixed deletions can measure other routes to recovery.
