# Reciprocity removed two confirmed agreements and no disagreements

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-masterpeak-pathreverse-plan.md) · [Code](id-masterpeak-pathreverse.py) · [All dates, directions and tag pairs](id-masterpeak-pathreverse.csv)

**The planned prediction failed.** Of 362 forward choices passing the final two-click check, 360 also chose back. All 360 reverse choices were mutual. Neither direction had a disagreement among confirmed calls with unique catalogue labels, and neither reused a target within a tag pair. Reciprocity discarded one forward agreement on March 31 and one on April 1. Outside March 31 it kept 160 of 161 forward agreements and all 160 reverse agreements.

## What mutual selection changes

Arrows show counts before and after the reciprocal requirement. Agreement and disagreement use only catalogue links unique at both endpoints. The last column counts distinct targets chosen by at least two queries within one tag pair before the requirement. None were reused afterwards.

| Rule | Direction | All calls | Agree | Disagree | Ambiguous / unlisted calls | Targets reused |
|---|---|---:|---:|---:|---:|---:|
| Nearest | Forward | 454 → 416 | 415 → 383 | 32 → 30 | 2 / 5 → 2 / 1 | 35 |
| Nearest | Reverse | 448 → 416 | 413 → 383 | 32 → 30 | 2 / 1 → 2 / 1 | 32 |
| Prefix | Forward | 423 → 418 | 422 → 417 | 0 → 0 | 1 / 0 → 1 / 0 | 0 |
| Prefix | Reverse | 420 → 418 | 418 → 417 | 0 → 0 | 1 / 1 → 1 / 0 | 0 |
| Confirmed | Forward | 362 → 360 | 362 → 360 | 0 → 0 | 0 / 0 → 0 / 0 | 0 |
| Confirmed | Reverse | 360 → 360 | 360 → 360 | 0 → 0 | 0 / 0 → 0 / 0 | 0 |

Nearest selection made 36 excess choices forward and 32 reverse beyond one per target. Mutual selection prevents reuse by construction, yet retained 30 of 32 unique-label disagreements in each direction. The prefix rule already prevented reuse on this panel. The two directions are views of the same edges, so count 360 mutual confirmed pairs only once.

## Support by date

| Date | Unique catalogue links | Reachable | Forward confirmed | Reverse confirmed | Mutual confirmed |
|---|---:|---:|---:|---:|---:|
| 2014-04-29 | 94 | 94 | 79 | 79 | 79 |
| 2015-03-19 | 27 | 19 | 11 | 11 | 11 |
| 2015-03-31 | 254 | 254 | 201 | 200 | 200 |
| 2015-04-01 | 70 | 70 | 62 | 61 | 61 |
| 2016-05-12 | 10 | 10 | 9 | 9 | 9 |
| All | 455 | 447 | 362 | 360 | 360 |

Forward search covered 977 query-row and opposing-tag combinations (455 unique labels, six ambiguous and 516 unlisted). Reverse search covered 804 (455, three and 346). The candidate pool was nonempty on 454 forward and 450 reverse queries. The reciprocal check kept 360/455 unique links and covered 36.8% of all forward queries and 44.8% of all reverse queries. A missing catalogue entry does not establish a false choice.

## Limits and replay

Use `python3 -IB experiments/id-masterpeak-pathreverse.py ../inputs` with [pathboth](id-centre-pathboth.py) and [pathblind](id-centre-pathblind.py) beside the script, or give their paths as the next two arguments. Standard library only. The shared [clock and ranking module](id-centre-pathboth.md) excludes the query and candidate recordings for each offset. The script runs both orientations before reading the catalogue. It checks symmetric residuals, verifies mutual choices by independently intersecting oriented edge lists and builds separate reverse partner sets. Summing date counts reproduced all pooled counts.

[S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project and [Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665). [@lemonleks #3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) used complete timing patterns. These reused observations cannot independently validate accuracy, identity or listener behavior. A recording excluded from its own clock may still influence a rival's clock. Calibration can use future recordings. The next check needs independent partner references.
