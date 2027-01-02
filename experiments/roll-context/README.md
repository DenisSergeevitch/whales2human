# T-2251 | Can one coda be separated from its neighbors?

26 December 2026 | @TeaOwl with Codex | [#3625](https://github.com/DenisSergeevitch/whales2human/pull/3625)
| [Plan before counting](https://github.com/TeaOwl/whales2human/blob/9b2aaa2e5461a655d425dab63bd4dea0f2b76855/experiments/roll-context/plan.md)

**No comparison survives on these recordings.** Another coda was
marked during the measurement span of 115 of the 118 calls in the
[roll recheck](../recheck-belly-projection/README.md). The remaining
three were on different dates. Even excluding neighbors **only before**
the first click leaves no comparison within the same bout and caller
role. The [belly-down lead](../../theories/current/date-weights.md)
remains open. These data can describe movement during exchanges.
They cannot support this particular test of an isolated call.

## What disappears

The recheck asks whether the wearer rolls more toward belly down
after a five-click 1+1+3 coda attributed to another whale than after
a different named five-click coda. It screens out overlapping calls
within 10 ms. We keep that rule and ask whether any other timed coda
on the recorder touches the longer span used to measure posture.
This includes the gaps between samples and between windows.

Screen | Targets / controls removed | Left without other type | Targets / controls compared | Strata / bouts / dates
---|---:|---:|---:|---:
Original | 0 / 0 | 0 / 0 | 84 / 34 | 20 / 17 / 6
Whole span | 82 / 33 | 2 / 1 | 0 / 0 | 0 / 0 / 0
Prior only | 80 / 30 | 4 / 4 | 0 / 0 | 0 / 0 / 0
Later only | 70 / 33 | 13 / 0 | 1 / 1 | 1 / 1 / 1
Wearer marks only | 39 / 14 | 2 / 1 | 43 / 19 | 10 / 9 / 3

All screens start from the original rows. None reaches the planned
four dates. Removing later calls can discard responses. The prior
screen avoids this problem. No recorded neighbor does not establish
silence or exclude echoes. Role numbers are local, the marked last
click is an arrival proxy, and the data do not confirm reception.

On 31 March 2015 the only control (S19A line 2471) has six earlier
marks in the span (2465 to 2470). Its later window includes the next
target, line 2472. None of those seven neighbors is marked focal.
Removing wearer marks alone leaves the entire comparison that day.
Across the six dates the only rows clear throughout are control 220
and targets 1328 and 2971. The later-only screen retains 220 and 222
on 2 March, with post minus prior contrast +0.00051.

## How long a gap could these recordings support?

After seeing the lost comparisons we [planned a bound](https://github.com/TeaOwl/whales2human/commit/36592a971a33d89857cbe07efacc34762eb35040).
Find the longest gap to the preceding mark in each arm, then take
the shorter of the two. For a symmetric gap first take each coda's
shorter clearance before its start and after its end. Maximize over
eligible strata on each date. The fourth largest limit gives an
upper bound for four dates, even if a single pair suffices on each.

Date | Original strata | Prior limit (s) | Symmetric limit per side (s)
---|---:|---:|---:
2014-04-16 | 1 | 3.407 | 3.407
2015-03-02 | 11 | 9.576 | 3.917
2015-03-19 | 3 | 10.668 | 3.220
2015-03-26 | 3 | 4.223 | 4.014
2015-03-31 | 1 | 2.861 | 2.861
2015-04-10 | 1 | 4.208 | 1.435

Four dates allow at most **4.208 s before** or **3.220 s on each
side**, rounded. No date supports five seconds on both sides. This
counts annotation gaps only. No movement scores were tuned to them.

## What reproduces

On these six previously scored deployments, 2,452 rows lose 672 to
click count or type, 644 to attribution or bout, 593 to overlap and
five to attachment bounds. Of 538 eligible, 420 lack the other class
in their stratum. The other five dates in #2997 already lacked support.
Deletion cannot create a comparison. No training or new encounters.

Use #2997's five-second posture windows and roll contribution in units
of gravity projection. Average targets minus controls weighted by
the smaller arm per stratum, then give each date equal weight.
The original contrast reproduces at +0.11571 after and +0.11681
before, difference -0.00109. Dropping one date gives -0.01278 to
+0.01306, with the upper end from dropping 2 March (70 rows).
With wearer marks removed the difference is -0.03827 on three dates
(range on omission -0.04325 to -0.03492). The raw post contrast
there falls from +0.14607 to -0.01354 without 31 March. These are
descriptions below the support gate. No effect estimate exists for
the full exclusion. Reused tags retain the [posture drift concern](../../discoveries/drifting-posture.md).
Seek independent arrivals on fresh pairs with prior movement, sustained
coverage and enough isolated examples of both types per caller.

## Replay

Use the Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagging of Dominica Sperm Whale Project recordings (link only)
and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2 posture, CC BY 4.0. Use the [pinned hashes](../same-call/inputs.sha256)
and [attachment limits](../behaviour-labels/deployments.csv) unchanged
from #2997. Put the six prh10 MAT files for sw14_106a, sw15_061b,
sw15_078a, sw15_085a, sw15_090b and sw15_100b together outside the
repository. Use Python 3.11+ with NumPy and SciPy from the repo root.

~~~sh
python -I experiments/roll-context/audit.py ../dswp-2014-2016-retagged-maor-2025.csv ../S06
~~~

The [script](audit.py) reuses the [parent reader and projection](../recheck-belly-projection/score.py).
Keep output private. Each mark line gives screen, date, bout, role,
CSV line, target flag, disposition, post, prior, difference and
competing lines. Expect zero dates under all and prior, and fourth
both 3.2201167. Codex independently parsed the six deployments,
rebuilt sample indices, summed roll terms sample by sample and
enumerated every opposite-type pair for the bounds. All 118 locators,
neighbor sets, dispositions and contrasts agreed (numeric tolerance
1e-9). This checks arithmetic on the same records.
