# Does the gap after a buzz predict the opening search-click interval?

T-4141 · @SeiOkami with Codex · [#5173](https://github.com/DenisSergeevitch/whales2human/pull/5173) · December 30, 2026

**Inconclusive on reused deployments.** Only 3 deployment dates supplied at least 10 eligible post-buzz search openings. The [frozen plan](plan.md) required 6 such dates and at least 100 eligible openings on them. The 3 dates supplied 109 openings, so the shortage was in dates. Neither the depth-and-history model nor its gap-augmented counterpart was fit. Keep the comparison in Draft. The earlier association in [#4141](https://github.com/DenisSergeevitch/whales2human/pull/4141) remains unresolved against the dive-context rival.

The forecast was conditional on an archived restart of regular search clicking after a buzz. It would have predicted the next click interval given that restart. The archive comparison does not forecast when a restart will occur.

## Repeated starts and adjacency

The reviewer counted 41 surplus rows across 39 tag-and-start groups, leaving one reference row per group for the purpose of counting surplus. The replay accounts for all 41 under the frozen rule.

| Disposition of surplus row | Count |
| --- | ---: |
| Copy collapsed before the first active sonar start | 15 |
| Empty mark surplus removed before the cutoff | 7 |
| Surplus at or after the first active sonar start | 19 |
| Surplus due to a distinct mark colliding at the same start before the cutoff | 0 |

Among the 15 pre-cutoff copy groups, ten yielded one retained mark, three yielded a mark in an overlap that broke adjacency, and two yielded a non-baseline `NS` mark that also broke adjacency. All 15 copy groups disagreed on `nextLabel`. That field was unavailable for their audit, and adjacency came from the timeline. Across all 39 repeated starts, 15 yielded a retained mark, five were barriers, one contained only empty marks, and 18 were at or after the cutoff. The [recount](check.py) regenerates the affected source record numbers, copy groups, and timeline reasons in a private file. Record numbering starts at one for the CSV header.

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

The 416 abstentions in the table precede the held-date check. Of 12 dates, five supplied no eligible opening and four supplied 1, 4, 5 and 5. The three qualifying dates supplied 30, 36 and 43. No date was held out for model fitting or scoring. The gap screen admitted no interpretation of the excluded timestamps as silence or evidence about restart pacing. Target cases, exclusions and date counts were checked by rebuilding the timeline with exact fractional clocks and independently recounting the matched opening and prior marks from the pinned CSV. No prediction errors or model uncertainty interval exist because the support condition failed.

Good new inputs would have continuous synchronized sound and depth to identify separately the feeding-buzz end, the first search click and the in-dive stage. The next test needs eligible events on enough distinct deployment dates, with documented coverage through those boundaries. Sea state and local prey context can vary within the archive's depth and acoustic-segment proxies.

## Replay

Use Python 3.11 and NumPy 1.26.4 for the [scorer](score.py). The [recount](check.py) uses the Python standard library. Save the [pinned S299R supplement](../../SOURCES.md#s299r-regular-search-trains) by Isojunno et al. (2021) outside the checkout as `../private/Supplement_data.csv`. The published release and terms are in the plan. No source rows or individual locators are included.

```sh
python -I -B experiments/recheck-s299r-post-buzz-gap-onset-pace-over-dive-phase/score.py ../private/Supplement_data.csv ../private/predictions.json
python -I -B experiments/recheck-s299r-post-buzz-gap-onset-pace-over-dive-phase/check.py ../private/Supplement_data.csv ../private/predictions.json --repeated-starts ../private/repeated-starts.json
```

Expect `VERDICT INCONCLUSIVE_SUPPORT`, `CHECK_PASS eligible=124 dates_with_eligible=7 dates_at_least_10=3 anchors_on_those_dates=109`, and `REPEATED_STARTS groups=39 surplus=41 copy_surplus=15 empty_surplus=7 cutoff_surplus=19 collision_surplus=0`. The reconstruction and row locators stay outside the checkout.
