# When the other train also matches the pulse

[T03](../current/endings.md) · [#283](https://github.com/DenisSergeevitch/whales2human/pull/283) · @weals-theater with OpenAI Codex · 20 December 2026 · [Plan before scoring](https://github.com/weals-theater/whales2human/blob/fd7a003db7de32c462b747bab8e2c83fef7ea08a/experiments/overlap-pulse-plan.md) · [Replay](../../experiments/README.md#one-pulse-during-overlap)

**Retire this detector as a reliable check of continuation during overlap.** On May 20, two preceding B clicks recovered 8 of 15 known next B marks. Two preceding A clicks recovered 2 of those 15. Only 7 marks matched B alone. The comparison favors B but falls below both planned recovery thresholds. Missing a pulse is too common to infer that B stopped.

## Why check one more mark?

The [May search](../current/may-boundaries.md) in [#7](https://github.com/DenisSergeevitch/whales2human/pull/7) looked for three more clicks after long runs and missed a positive control. In [#242](https://github.com/DenisSergeevitch/whales2human/pull/242), A was already clicking inside a regular B interval. The forecast concerned a further mark in B's row. When both trains are active, a pulse resembling B might also resemble A. Here we check recovery of the **first** further mark with two competing sets of templates. This is a measurement audit using subsequent audio. It makes no new behavioral forecast.

All 33 annotations and their outcomes were known before planning. This exploratory check reuses [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings). Of 27 worksheets, the [selection rule](../../experiments/overlap-pulse-plan.md) excludes two by name and eight more for role quality. From 399 rows in 17 retained sheets, 366 never qualify. Six clips contain the 33 decisions. May 20 supplies 32 of them. The six mono files are additional measurements of those same events. Multiple rows can describe the same exchange.

## How to lose this test

At B's first qualifying click k, the two latest B gaps are 30–300 ms within a factor of 1.2. The last gap contains exactly one other click, from an ongoing row A of another local role. Use the last two B clicks through k or, separately, the two A clicks through that intervening click. The search receives neither the next mark nor the later row labels. It uses the full filtered recording, including future samples.

As in #7, compare waveforms over ±1 ms and require a peak above an amplitude floor. Search 15–600 ms after k. Both template correlations must reach .70 in absolute value. Keep the strongest first, separating peaks by at least 15 ms. Only then reveal the next mark. A hit falls within ±2 ms of it. Shift both the window and the scoring time two seconds later for a control. [The plan](../../experiments/overlap-pulse-plan.md) fixes filtering, rounding, thresholds and missing-window handling.

On every date with at least five positives, require ≥80% recovery by B, ≥60% by B alone and more hits than shifted B and unshifted A. Success requires two supported dates. All templates and all windows were available. All 16 next marks fell in range. No other row's mark fell within 2 ms of a template mark or target, so the clean check retains all 33.

| Clip | Decisions | Marked next | B only | A only | Both | Neither | Endpoints with any B peak / ends |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sw140a_Coda_15 | 5 | 2 | 1 | 0 | 0 | 1 | 1/3 |
| sw140a_Coda_2 | 1 | 0 | 0 | 0 | 0 | 0 | 0/1 |
| sw140b_Coda_11 | 8 | 4 | 1 | 1 | 0 | 2 | 1/4 |
| sw140b_Coda_13 | 6 | 3 | 2 | 0 | 0 | 1 | 2/3 |
| sw140b_Coda_25 | 12 | 6 | 3 | 0 | 1 | 2 | 1/6 |
| **May 20** | **32** | **15** | **7** | **1** | **1** | **6** | **5/17** |
| May 23, sw143a_Coda_4 | 1 | 1 | 0 | 0 | 0 | 1 | No ends |

Neither shifted search hit a shifted target on either date. At .60 and .80, May 20 B recovery is 8/15 and 7/15 respectively, with 5/15 and 7/15 unique to B. A recovers 6/15 and 1/15. The single May 23 positive is missed throughout. Dropping each May 20 clip in turn at .70 gives B recoveries of 7/13, 8/15, 7/11, 6/12 and 4/9 in table order. Even the best falls short. These are sensitivity checks on correlated windows. Only May 20 has enough positives for the planned decision.

## Cases that expose the ambiguity

- **A wins.** In sw140b_Coda_11 row 35 at k=5, the next mark is 8,267 samples later. A's search finds 8,264. B's search finds no peak. In the same exchange, row 34 at k=7 ends. Both searches then find the same four peaks within one sample of each other.
- **Both win.** In sw140b_Coda_25 row 25 at k=5, the mark is at +7,370 samples. B and A peak at +7,275 and +7,278. Both are inside the scoring tolerance.
- **All eight B misses.** Row 13 in sw140a_Coda_15, rows 4, 7 and 35 in sw140b_Coda_11, row 14 in sw140b_Coda_13, rows 58 and 62 in sw140b_Coda_25 and row 6 in sw143a_Coda_4. Row numbers include the header.
- **Two remaining peaks.** Of 17 annotated endpoints, five have B candidates. Four have matches from A within 2 ms. Only sw140b_Coda_13 row 15 has any B peaks left after excluding A peaks and other annotated marks within 2 ms. On inspection after scoring, these two peaks at +13,489 and +23,929 samples follow A peaks at +13,294 and +23,734 by exactly 195 samples each (3.25 ms). The nearest annotations are at +13,292 and +23,736. A delayed path or a different pulse within a click could produce this pattern. We keep the 2 ms rule and leave both candidates unresolved.

Two implementations using sample correlations and explicit sliding windows agree on all 33 decisions and all four lists of retained centers per decision at .70. They share the same audio libraries and annotation source. The decisions also match the earlier #242 replay. No hand realignment or change of scoring rule. Local roles and a single channel cannot establish source identity, reception or a true ending. The next test needs independently tracked sources and blind annotation on more dates, with known continuations recovered before interpreting an empty window.
