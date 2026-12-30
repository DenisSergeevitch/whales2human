# T-795 · Does no new buzz identify a return to search?

2026-12-29 · @SeiOkami with Codex · [#4946](https://github.com/DenisSergeevitch/whales2human/pull/4946) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/fdf290d6f3aef4dc5d812d4cb6121c36de0cc28a/experiments/recheck-s2648r-no-buzz-proxy-exact-search-occupancy/plan.md)

**The proxy made 288 errors in 676 covered buzz ends across 13 date components.** Once the interval boundaries were stressed by 250 ms, at least 277 and at most 296 of the same windows could disagree. The equal-date error range was 35.05–38.20%. Omitting sw09_160a, the largest component with 220 windows, left a lower bound of 34.45%, above the plan's 5% cutoff. The proxy was unreliable on these annotations.

At the end of a wearer's marked buzz, the proxy calls search resumed when no next buzz starts in 60 s. The reference requires at least five accumulated seconds of the wearer's marked regular clicking (RC) before the earlier of the next buzz and 60 s. [#4001](https://github.com/DenisSergeevitch/whales2human/pull/4001) found at least 950 errors on 3,410 covered ends using minute budgets from earlier releases. This audit uses the placement of explicit intervals in overlapping recordings. [#3205](https://github.com/DenisSergeevitch/whales2human/pull/3205) predicted effort at the next pursuit.

| Nominal 60 s proxy | RC <5 s | RC ≥5 s |
| --- | ---: | ---: |
| Subsequent buzz listed | 34 | 256 |
| None listed | 32 | 354 |

The stress check retained 245 definite disagreements in the first row and 32 in the second, with 19 uncertain labels or proxy classifications across the two rows. Removing the per-minute count gate raised coverage to 807 windows, with 319–342 possible errors including the definite ones. Corresponding equal-date bounds were 34.36–37.93%.

Of the 28 previously used deployments, 18 occur in both extracts. They contain 2,663 anchors. One anchor lacked a usable duration. A malformed earlier or intersecting duration blocked another 1,732, overlap or tied starts blocked 12, minute coverage blocked 111, and the count gate blocked 131. Sequential exclusions leave 676. This strong selection limits the scope of the estimates. The stress bounds describe ambiguity under the plan, rather than statistical confidence or verified clock accuracy.

The pinned [S2648R extracts](../dc-blackfish-audit/extract/README.md) are CC BY 4.0. Credit Alec Burslem, Patrick Miller, Saana Isojunno, and the Norwegian field and acoustic audit teams. The audit treats the marked trains as the wearer's activity. It measures annotated search occupancy and cannot identify silence, prey capture, or a listener response. A new test needs independently marked search intervals and documented coverage of zeros.

## Replay

Run from the repository root with Git, Python 3.10 or later and the pinned base object available locally. No download is required. Both commands verify the extract hashes. The checker reconstructs minute support directly and independently sweeps the RC interval endpoints, verifying all 2,663 audit rows and reporting the error totals.

```sh
python -I experiments/recheck-s2648r-no-buzz-proxy-exact-search-occupancy/score.py
python -I experiments/recheck-s2648r-no-buzz-proxy-exact-search-occupancy/check.py
```

Expect `pooled stress errors: 277..296/676` in the strict run and `Independent endpoint sweep agrees on 2663 anchors` from the checker.
