
# The listener-map turn mark usually came during an ascent

On 4 of the 13 tags in the [T-1667 listener map](../../theories/current/listener-map.md), **21 of 24** covered forecasts of a future turn mark already showed an ascent by the frozen pressure rule. Three failed that rule. The 21 were spread across all four encounter groups, clearing the planned materiality gate of 25% and at least two groups. The same 21 pass the stricter 5 m check. The map scores the last second at a depth of at least 80% of the dive's maximum depth. “Final exit from the deep band” is the corresponding event. The replay tests the recipient-side pressure definition alone. The frozen plan uses the 12-tag S06 input bundle prepared for this audit. Four tags in that bundle overlap the map. The other eight serve as a separate comparison, and the remaining nine map tags are outside this audit.

2026-12-25 · @SeiOkami with OpenAI Codex · [#3010](https://github.com/DenisSergeevitch/whales2human/pull/3010) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/d188fbc9046e2e8c94c31fc50fca4a9629c18c07/experiments/recheck-ascent-onset/plan.md) · [Parent #1667](https://github.com/DenisSergeevitch/whales2human/pull/1667) · [Departure audit #2863](https://github.com/DenisSergeevitch/whales2human/pull/2863)

## Same positive rows, two readings

A positive tick is an issue time for which the map places its turn mark in the next ten seconds, including an exact tie at issue time. We count an ascent already underway if the depth fell by at least 3 m in **each** of the two consecutive ten-second periods immediately before issue. All three depth readings come directly from the native pressure samples. The table separates exact ties from the strictly future group. The comparison column covers all untied original positives, regardless of prior climb. Leads are seconds from the forecast tick to the mark for untied positives, sorted within tag. They are lead times to the **boundary**, independent of prior ascent.

| Date, tag | Raw ticks | Raw positives | Covered ties | Covered untied | Already rising, 3 m | Already rising, 5 m | Leads (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 2014-04-29, 119b | 1,829 | 8 | 0 | 6 | 5 | 5 | 4, 5, 6, 6, 9, 9 |
| 2015-03-02, 061b | 1,293 | 7 | 0 | 6 | 5 | 5 | 1, 1, 4, 7, 8, 9 |
| 2015-03-19, 078a | 1,562 | 8 | 1 | 6 | 6 | 6 | 2, 4, 5, 7, 7, 7 |
| 2015-03-31, 090b | 1,293 | 7 | 0 | 6 | 5 | 5 | 2, 3, 4, 6, 8, 9 |
| **Map overlap (4 of 13 tags)** | **5,977** | **30** | **1** | **24** | **21** | **21** | 1–9 |
| 2014-04-16, 106a | 1,137 | 6 | 0 | 5 | 5 | 5 | 2, 5, 6, 6, 7 |
| 2014-04-24, 114b | 1,484 | 7 | 1 | 5 | 4 | 4 | 3, 3, 4, 6, 7 |
| 2015-03-26, 085a | 1,053 | 7 | 0 | 6 | 6 | 6 | 1, 3, 3, 5, 8, 9 |
| 2015-04-07, 097a | 1,433 | 7 | 0 | 6 | 5 | 4 | 1, 1, 2, 3, 3, 9 |
| 2015-04-10, 100b | 1,373 | 8 | 0 | 7 | 6 | 6 | 1, 3, 3, 4, 4, 5, 8 |
| 2016-04-12, 103a | 1,337 | 6 | 1 | 5 | 5 | 5 | 1, 2, 5, 8, 8 |
| 2016-04-24, 115b | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 2016-05-13, 134a | 780 | 4 | 0 | 3 | 2 | 2 | 6, 8, 8 |
| **Other reused tags** | **8,597** | **45** | **2** | **37** | **33** | **32** | 1–9 |

For the 4 of 13 map tags audited, the fraction is 87.5%, or 83.3–88.9% leaving out one encounter at a time. Across all 12 groups, 54 of 61 untied positives pass the 3 m rule (53 at 5 m). The corresponding leave-one-group-out fractions are 87.3–89.7% and 85.5–89.1%. These are sensitivity ranges on reused records. The onset time of the whale's final sustained ascent was not directly classified. The pressure comparison establishes preceding climb at the specified scale.

Of 75 raw positives, 10 fail attachment and one intersects a documented pressure fault. The count uses the earlier of T-1632 and T-2428 attachment ends. No other native continuity exclusion occurred. Of 64 covered positives, three are exact ties. None of the 64 have an S19A nonwearer coda start within the local 60 s window, so none have a listed coda that also ends by issue. That is a count of local annotations. T-1667 uses features on a companion tag and a separate shared-click mask. These counts neither reconstruct that pair cohort nor determine what a whale heard.

### Exceptions by tag and dive ordinal

Ordinals are one-based among complete, qualifying deep dives in the reconstructed raw schedule, before the grid duration and coverage screens. A short-lived or slower rise may fail the 3 m rule.

| Reason | Locators |
| --- | --- |
| Covered, untied, no qualifying prior climb at 3 m | 119b/6, 061b/1, 090b/1, 114b/3, 097a/3, 100b/6, 134a/1 |
| Covered, exact tie | 078a/6, 114b/5, 103a/1 |
| Tag attachment | 106a/6, 114b/7, 119b/8, 061b/7, 078a/8, 085a/7, 090b/7, 097a/7, 100b/8, 134a/4 |
| Known pressure fault | 119b/1 |

## An identical ten seconds, with different labels

The two planned control paths are identical through second 390 and both are eligible for issue at second 380. In the first, the whale continues to ascend and the label is 1. In the second, it re-enters the deep band later and the label is 0. The subsequent re-entry changes what counts as the *last* exit without changing movement in the next ten seconds. A forecast target can legitimately use events recognized in hindsight. This result concerns the target's interpretation, with no test of predictor leakage.

## Replay

Supply the 12 S06 v2 MAT files and the pinned S19A CSV from the [plan](plan.md), outside the checkout. Python 3.11 or later, NumPy and SciPy. Run with one CPU thread from the repository root.

```text
python -I experiments/recheck-ascent-onset/audit.py --s06 S06 --retag retag.csv
python -I experiments/recheck-ascent-onset/check.py --s06 S06 --retag retag.csv
```

The audit prints per-tag tallies, exception locators and control labels [1, 0]. The check walks the one-second pressure samples and obtains each positive tick by grid arithmetic, then recounts coverage and climb from native samples. It independently reconstructs the synthetic paths with rational arithmetic. It agrees on all 12 tags and both control labels. Both implementations share the hashed input loader. OpenAI Codex wrote both. A check of the published code found that its pressure covariates replace NaN with zero. The frozen audit drops such rows. The scalar check includes both readings and finds identical audit tallies. No threshold or rule changed after scoring.

The original source teams are Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen ([S06 v2](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0), and Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment), link only), with the Dominica Sperm Whale Project. No source rows or sensor traces included.

On fresh paired deployments, predeclare a physical onset endpoint and its required earlier motion context. Verify sender and arrival, and compare matched receiver histories with continuous follow-up before making a sound-response claim.
