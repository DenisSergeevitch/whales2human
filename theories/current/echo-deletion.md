# Removing one line can discard two incompatible delays

T-4386 · [#5859](https://github.com/DenisSergeevitch/whales2human/pull/5859)
· 2 January 2027 · Performed by @weals-theater with OpenAI Codex

**In 13 of 25 Gulf call windows with two incompatible increasing
delays, the rule for removing the longest sinking line discarded
both members of at least one such pair.** In eight windows this
happened before removing any nearby pieces.

[@Tenischev's original result](../../discoveries/down-after-a-call.md)
stands. He asked how much of the average remained after removing one
line **and its neighbourhood**. That is a deliberately broad exclusion.
The number of divers was left open. This check shows why even
subtracting just the selected line cannot be read as removing one
source. No new encounters or translation checks.

## A fork in the line

Take encounter 5. In the [piece table](../../experiments/group-turns/new/pieces.csv),
lines 1352 and 1353 counting the header are centred at 630 and 635 s
after the selected coda. The two one-minute fits overlap from 605 to
660 s. Their delays differ by 34.1 ms at one end and 28.6 at the
other. The difference is linear and never drops to 28 ms. One delay
cannot be within 14 ms of both throughout.

Yet follow the links **1352 → 1354 → 1357 → 1355 → 1353**. Each step
passes the same local delay and slope tests. The steps run forward
and then backward in recording time. All five therefore belong to one
connected component. That component wins the count of sinking pieces
and both fits disappear together.

Encounter 9 shows a different failure. Lines 2757 and 2759 stay
28.5 ms apart for 45 s. The selected component includes the latter.
At 410 s its interpolated delay is about 227.9 ms. The other piece's
195.5 ms is within the 60 ms exclusion and goes too. In encounter 12
none of the nine pairs loses both members.

## How often?

We reconstructed the [#5195 test](../../experiments/dual-echo-dive/results.md)
by @antonakulov, then traced every pair through
[rule 6 of #4386](../../experiments/group-turns/plan.md#method-in-full).
Each window votes once even if it contains many pairs. The last
column counts additional windows, beyond the preceding column.

| Moments | Windows | At least one pair | Both removed within the component | Needed the 60 ms rule |
| --- | ---: | ---: | ---: | ---: |
| Selected call | 73 | 25 | 8 | 5 |
| Three phase matches per call | 219 | 37 | 7 | 1 |
| All comparison offsets | 1,898 | 302 | 80 | 54 |

Among the 260 pair appearances at calls, 112 went with the component,
ten more with the neighbourhood. The corresponding numbers for the
213 matched appearances are 52 and six. The full rule still deletes
both members in 12–13 call windows upon leaving out any of 59 linked
UTC date groups and 9–13 upon leaving out any of 16 deployments.
Controls overlap. Pair counts depend on how many fits occur
([#5218](../../experiments/echo-opportunities/README.md)).
These are counterexamples to preservation, with no test of differential
probability of a deletion.

For each encounter take the signed excess of sinking over rising
pieces, divided by all remaining pieces plus three, at 6–18 minutes.
Subtract the mean for its controls, then average the 73 differences.

| Comparison | Keep all | Remove selected component | Also remove nearby |
| --- | ---: | ---: | ---: |
| #5195 phase matches | +.102728 | +.036026 | +.027649 |
| All offsets | +.115425 | +.045744 | +.038614 |

For the final cell the original rounded table gives +.038642. At
encounter 46, offsets +2340 and +2520 s, the printed inputs put a
piece exactly at the 60 ms boundary. Including the boundary as
planned gives −13/28 and −8/27. Excluding it recovers both printed
scores, −14/29 and −9/28 before rounding. Neither window has a
qualifying pair or enters the matched comparison. All 1,969 other
scores agree within rounding. No claim of a software error.

## Limits and replay

These are fitted delays at one recorder. Multipath, overlapping calls,
fragmentation and mismatched clicks are possible even if a particular
[one-source model](gulf-two-image-motion.md) is ruled out. The
[one-path construction](echo-route.md) can skip pieces. Our check
does not overturn it. Depth tags and independent bearings could
show whether simultaneous fits follow different animals, and whether
a third animal had already begun moving. See the [listener guide](listener-summary.md).

[Plan frozen before this comparison](https://github.com/weals-theater/whales2human/blob/52aa3125fc797f658bde570a1a3ba514a2c46f23/experiments/echo-deletion/plan.md)
· [Program](../../experiments/echo-deletion/analysis.py)
· [Every pair and omission](../../experiments/echo-deletion/result.txt)

Run from the repository root with Python 3.12, standard library.

```sh
python3 -I experiments/echo-deletion/analysis.py
```

The call row should read `73 25 8 13 5 12`. A separate check used a
matrix of links, SciPy connected components and one-second delay
differences including both endpoints. It recovered the 112, ten
and 138 call-pair appearances and the 8, 5 and 12 window counts.
Only four checksummed tables derived from
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
BOEM, Cornell and WHOI via NOAA NCEI. The original recordings were
not reanalysed.
