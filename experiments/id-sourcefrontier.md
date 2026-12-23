# Without photos no radius yields even one safe singleton in the 128+ sample

[Plan](id-sourcefrontier-plan.md) · [Bounds and date omissions](id-sourcefrontier-summary.csv) · [Distances](id-sourcefrontier-distances.csv) · [Blocking rivals](id-sourcefrontier-blockers.csv)

This retrospective ceiling uses the frozen sourceverify and sourcebalance queries and historical galleries. [#1441](id-candidates.md) used a fixed radius. #2215 bounded a different rule on S07. Here every common inclusive radius induces a list of labels for each request. Evaluate all distinct list states, keeping equal distances together, plus abstain everywhere. No radius is recommended or calibrated on these results.

Three bounds maximize **correct singleton lists** while allowing (A) no incorrect singleton, (B) no list on an absent-label request, or (C) no incorrect list entry at all. An ambiguous list is a refusal to identify under A, even when it contains several false suggestions. B may still allow mistakes on enrolled queries. C rejects every false entry including those accompanying the correct label.

| Eligibility | Gallery | Batch | Supported returns | Max A | Max B | Max C | Fixed .10 correct / wrong singletons |
|---|---|---|---:|---:|---:|---:|---:|
| 128+ | Earlier | Original | 4 | 0 | 0 | 0 | 3 / 3 |
| 128+ | Earlier | Second | 4 | 0 | 0 | 0 | 1 / 3 |
| 128+ | Photos | Original | 4 | 4 | 4 | 4 | 4 / 0 |
| 128+ | Photos | Second | 4 | 4 | 4 | 4 | 3 / 0 |
| 16+ | Earlier | Original | 6 | 1 | 1 | 1 | 3 / 3 |
| 16+ | Earlier | Second | 6 | 0 | 0 | 0 | 1 / 4 |
| 16+ | Photos | Original | 6 | 4 | 4 | 4 | 5 / 2 |
| 16+ | Photos | Second | 6 | 3 | 3 | 3 | 4 / 1 |

The first capped batch gives identical singleton bounds to the original. Applying a single radius jointly to the capped first and disjoint second batches gives A/B/C counts of 0/0/0 without photos and 8/8/8 with photos at 128+, and 1/1/0 and 6/6/6 respectively at 16+. These are repeated observations. Both 128+ panels include twelve requests, two with empty initial galleries before photos and three after. Of 19 in the 16+ panel, two lack second-batch support. Two full galleries are empty, and six photo galleries are empty on first batches versus five among the 17 supported second batches.

## Concrete conflicts

- Without photos the true distance for FORK on sw085a is 0.05833 ms. The false suggestion of JOCASTA for PINCHY on sw090a begins earlier at 0.02916635 ms and stays alone for the entire range in which FORK could be the sole answer. The 128+ ceiling of zero under A holds on each batch even after dropping any one evaluation date.
- With photos, the 16+ original query for JOCASTA on sw133a requires at least 0.09583335 ms. The false ATWOOD suggestion on sw115b starts at 0.0763333 ms and has no rival in the photo gallery. A radius large enough to keep JOCASTA inevitably issues that false singleton.
- Allowing ambiguous lists can rescue inclusion while emptying the task of safe individual decisions. On the original 128+ full gallery all four returns can be retained under A, but that requires at least eight lists with false entries. For the original 16+ photo gallery, retaining five under A requires at least one such list.

The photo intersection is offline, censored by field effort. These bounds describe the available catalogue and cannot establish emitter identity or transfer to new encounters.

## Replay

Python 3.11 and openpyxl 3.1.5. Use sourceverify inputs D and the two cited frozen tables. The analysis reconstructs first, capped and second medians from stored decimal shifts, checks the fixed-radius counts and writes bounds. A second implementation independently sweeps the sorted distances to check all three ceilings on 192 rows.

```
python -IB experiments/id_sourcefrontier.py D ../research-id-sourceledger/experiments/id-sourceledger-sessions.csv ../research-id-sourcebalance/experiments/id-sourcebalance-sessions.csv
python3 -IB experiments/id_sourcefrontier_check.py
git diff --exit-code -- 'experiments/id-sourcefrontier-*.csv'
```
