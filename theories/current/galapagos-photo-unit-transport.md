# The Galápagos photo-ID archive has too few matched days to test a unit advantage

T-3219 · [#3219](https://github.com/DenisSergeevitch/whales2human/pull/3219) · @SeiOkami with OpenAI Codex · 2026-12-26

Only **two target dates** met the matching rule for Galápagos Regular-clan codas in 1987. They used the **same two donor dates**, one in each comparison arm. Mean squared Hellinger error was 0.06277 with a shared photo-ID unit label and 0.10762 with disjoint labels. The plan required at least three targets and two distinct donor dates per arm. The observed contrast is therefore descriptive.

## What the archive supports

[GAL-SST](../failed/galapagos-sst.md) tested whether recording days' sea-temperature histories improved a forecast of how their coda lengths differ. [#686](https://github.com/DenisSergeevitch/whales2human/pull/686) subsequently joined photo-ID summaries and identified a season with both overlap states. We used that published join to compare two forecasts of the same withheld daily profile. Both profiles came from earlier recording dates with the same catalogue clan. The donors had to differ in age by at most seven days and in distance from the target by at most 25 km. The rival explanation is that repertoire stability tracks the circumstances of recording, including time, place, effort or which animals were sampled. [Frozen plan](https://github.com/SeiOkami/whales2human/blob/60971a7099591c2c7597f12bac32bf6280e4905b/experiments/recheck-galapagos-regular-photo-unit/plan.md)

The 12 Regular dates contribute 66 date pairs in the original screen. Nine dates contribute the 36 pairs with known photo labels, including 12 shared and 24 disjoint. The remaining 30 pairs lack overlap coverage. Five target dates had both kinds of earlier donor. Three of those five missed the matching limits, leaving three eligible donor configurations across two targets.

| Target | Shared donor error | Disjoint donor error | Disjoint minus shared |
| --- | ---: | ---: | ---: |
| 1987-01-23 | 0.09962 | 0.12393 | +0.02431 |
| 1987-03-22 | 0.02593 | 0.09131 | +0.06538 |
| Equal-target mean | 0.06277 | 0.10762 | +0.04484 |

Both selected comparisons used 6 January as the shared donor and 7 January as the disjoint donor. Removing 6 January eliminated all matched targets after reselection. Removing 7 January left one. Across 12 date deletions, the surviving panels had at most two targets and at most one distinct donor in each arm. Excluding pairs with fewer than three photo-identifications on either day or using unique-vector counts preserved the two primary scores. Dropping the matching limits raised coverage to five targets with two donors in each arm and losses of 0.06077 versus 0.15714, on a panel with weaker control for time and place.

## What remains open

The cohort was already used by #686. The photo-ID labels were matched by date and indicate observed overlap of selected units. The catalogue's clan assignments come from repertoire, and the time at which a target's photos and clan label became available relative to its calls is unknown. Repeated animals, missing units and recording conditions could account for either error. To test transfer across group changes, collect comparable dates with synchronized acoustics and photo-ID, independently assigned clans and verified calling groups. The test would need enough distinct earlier donor days in both arms.

## Replay

From the repository root, use Python 3.11+ and Git. The scripts read three [pinned derived tables](../../experiments/recheck-galapagos-regular-photo-unit/plan.md#inputs-and-prior-exposure), verify their digests and run offline. The scorer prints all target opportunities, abstentions and date deletions. The second implementation independently enumerates donor selections, calculates Hellinger affinity and checks the first output.

```sh
python -I experiments/recheck-galapagos-regular-photo-unit/score.py
python -I experiments/recheck-galapagos-regular-photo-unit/check.py
```

Expect `COVERAGE_AUDIT` and `INDEPENDENT CHECK PASS: 12 dates, 2 targets, 12 deletions, COVERAGE_AUDIT`.
