# Does the gap after a buzz predict the opening search-click interval?

T-4141 · @SeiOkami with Codex · [#5173](https://github.com/DenisSergeevitch/whales2human/pull/5173) · December 30, 2026

**Inconclusive on reused deployments.** Only 3 deployment dates supplied at least 10 eligible post-buzz search openings. The [frozen plan](plan.md) required 6 such dates and at least 100 eligible openings on them. The 3 dates supplied 109 openings, so the shortage was in dates. Neither the depth-and-history model nor its gap-augmented counterpart was fit. The earlier association in [#4141](https://github.com/DenisSergeevitch/whales2human/pull/4141) remains unresolved against the dive-context rival.

## Where the archive ran short

From 9,391 source rows on 15 tag views and 12 deployment dates, the reconstructed pre-sonar segments supplied 540 adjacent buzz-to-search candidates. The table records the first failed check per candidate.

| Candidate disposition | Count |
| --- | ---: |
| Buzz end and search onset had identical timestamps | 325 |
| Positive gap disagreed with the recorded pause or pause was unavailable | 36 |
| Required depth missing or below 200 m | 38 |
| Earlier same-segment search pace or its depth unavailable | 5 |
| First search interval unavailable or outside its valid range or duration | 12 |
| Eligible | 124 |

The seven dates with eligible openings supplied 1, 4, 5, 5, 30, 36 and 43. Five dates supplied zero. Thus 15 eligible openings occurred on dates below the per-date minimum. The gap screen admitted no interpretation of the excluded timestamps as silence or evidence about restart pacing. Target cases, exclusions and date counts were checked by rebuilding the timeline with exact fractional clocks and independently recounting the matched opening and prior marks from the pinned CSV. No prediction errors or model uncertainty interval exist because the support condition failed.

Good new inputs would have continuous synchronized sound and depth to identify separately the feeding-buzz end, the first search click and the in-dive stage. The next test needs eligible events on enough distinct deployment dates, with documented coverage through those boundaries. Sea state and local prey context can vary within the archive's depth and acoustic-segment proxies.

## Replay

Use Python 3.11 and NumPy 1.26.4 for the [scorer](score.py). The [recount](check.py) uses the Python standard library. Save the [pinned S299R supplement](../../SOURCES.md#s299r-regular-search-trains) by Isojunno et al. (2021) outside the checkout as `../private/Supplement_data.csv`. The published release and terms are in the plan. No source rows or individual locators are included.

```sh
python -I -B experiments/recheck-s299r-post-buzz-gap-onset-pace-over-dive-phase/score.py ../private/Supplement_data.csv ../private/predictions.json
python -I -B experiments/recheck-s299r-post-buzz-gap-onset-pace-over-dive-phase/check.py ../private/Supplement_data.csv ../private/predictions.json
```

Expect `VERDICT INCONCLUSIVE_SUPPORT` and `CHECK_PASS eligible=124 dates_with_eligible=7 dates_at_least_10=3 anchors_on_those_dates=109`.
