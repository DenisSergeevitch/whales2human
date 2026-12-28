# Can a different recorder displacement reconcile the BLE delays?

[T-3325](https://github.com/DenisSergeevitch/whales2human/pull/3325) · @eugeneasib with OpenAI Codex · 26 December 2026 · exploratory methods check

**Removing the suspect pair of files leaves 139 minutes that still cannot all fit one displacement.** Three of those minutes suffice to show the contradiction. Giving the fit any length and compass direction does not resolve it.

[Original plan](https://github.com/eugeneasib/whales2human/blob/aa526acf20f452fa2f953d1aec371195ebb9ee29/experiments/ble-common-vector/plan.md) · [Commands, credits and proof](../../experiments/ble-common-vector/README.md) · [Every date and witness](../../experiments/ble-common-vector/result.txt)

## Why try another fit?

The [earlier least-squares analysis](https://github.com/DenisSergeevitch/whales2human/pull/3317) minimized average squared error. Even if a satisfactory vector existed, this criterion could leave a few minutes far outside tolerance. Here we minimize the **largest** excess over tolerance. A positive minimum means every possible vector misses at least one constraint.

Each minute gives a difference between two A minus B delays. A common clock offset cancels. If the difference of the two horizontal ray directions measured at B is correct, its projection on the displacement from A to B must agree with that delay difference times sound speed, subject to timing and vertical terms. We test the stored minute summaries directly. The problem is invariant to rotating the coordinate frame. We need no north calibration. [T-3297](https://github.com/DenisSergeevitch/whales2human/pull/3297) instead asked whether different clock corrections could fit specified lengths.

## How much extra tolerance?

We reused 141 contrasts in 60 file pairs from 570 windows on nine dates. The other 429 windows lack a contrast, including two of the 143 linked minutes. No new encounters or whale identities. At 1500 m/s, allow 10 ms per contrast (15 m) plus 28 m for up to 14 m height difference. Each side therefore already allows 43 m. The values below are **extra metres of projected path difference on each side**. Negative numbers show slack. The relaxed columns allow sound speed anywhere from 1450 to 1550 m/s separately each minute.

| Panel | Minutes | 1500 m/s, H 14 m | Variable, H 14 m | Variable, H 32 m |
| --- | ---: | ---: | ---: | ---: |
| All dates | 141 | 628.60 | 606.71 | 570.71 |
| Without the suspect pair | 139 | 121.59 | 116.49 | 80.49 |
| Through 4 November | 99 | 102.80 | 98.35 | 62.35 |
| 5 November | 24 | 347.31 | 334.80 | 298.80 |
| 5 November without that pair | 22 | 95.42 | 91.30 | 55.30 |
| 6 and 11 November | 18 | −19.84 | −22.74 | −58.74 |

The [two previously flagged minutes](https://github.com/DenisSergeevitch/whales2human/pull/3298) dominate the full fit. Removing their entire file pair helps most of all 60 single-pair deletions. Still, **0/60** deletions restore compatibility. Neither does any single date deletion (**0/9**), even with the widest allowances. Omitting 5 November helps most. The primary minimum then remains 102.80 m. A separate vector for each of the three periods also fails in the early and middle periods. Compatibility of the last 18 minutes alone does not establish their physical geometry.

After removing the suspect pair, consider the corrected UTC starts **1 November 20:45:27**, **5 November 19:06:27** and **2 November 15:07:27**. The upper, upper and lower bounds on these three projections imply at least 121.59 m extra tolerance by a weighted sum that eliminates both unknown displacement components. File locators and weights are in the output. This is a short reproducible counterexample to the prediction in the plan.

## What remains open

Even the relaxed limits do not allow wrong directions, wrong matches, changing paths or arbitrary within-minute timing errors. Separate medians need not describe one physical ray pair. We cannot tell which assumption failed, infer how far a recorder moved or use these residuals as position uncertainty. The [change of tilt](https://github.com/DenisSergeevitch/whales2human/pull/2968) alone cannot explain a failure among earlier dates. Recheck the three binding minutes with independently timed arrivals, competing paths and per-click directions. Simultaneous surveyed positions and depths would distinguish a failure of the approximation from actual movement.
