# Same outside queries with substitute reference pairs

The original pair accepted 53 of the 116 outside queries. Holding the query fixed, the excess over other evenings survives matching on site and separation. **Recording context remains unresolved.** Just two queries on one evening have a separation-matched substitute within the same recording and one from another evening.

## Paired results

[Plan](id-bandcopy-next-outside-plan.md) frozen before calculation. The primary panel retains 63 queries (44 at A and 19 at B) in 47 original blocks on eight evenings. It uses 327 links to 103 distinct substitute pairs from 15 evenings. The 53 unmatched queries include 22 original acceptances. No matched link tied.

| Other-evening control | Queries | Own accepted | Query mean own / control | Balanced own / control |
|---|---:|---:|---:|---:|
| Same site and outside both bearings | 116 | 53 | 45.69% / 28.34% | 72.82% / 35.10% |
| Also matched separations (primary) | 63 | 31 | 49.21% / 32.49% | 75.26% / 45.48% |
| Primary, outside all original non-echo trains | 48 | 25 | 52.08% / 37.02% | 67.78% / 39.22% |
| Primary plus matched spacing midpoint | 22 | 15 | 68.18% / 53.11% | 84.49% / 66.80% |

The primary difference is **+29.78 percentage points** balanced and +16.72 by query. Omitting each target evening in turn gives +24.01 to +33.73 balanced, retaining donor pools. The large difference between weighting schemes matters. Three evenings supply a single matched query each, all accepted by their own pair. On 6 December, the largest evening, the query means are 33.33% and 33.26% across 27 queries. Repeated donors, queries and evenings preclude treating links as independent. Panels below 50 queries or three evenings are descriptive only.

## Can the same evening substitute for the original pair?

Each row uses exactly the same queries across three arms. Local means another two-minute block in the indicated context. Entries give balanced acceptance percentages and query means in parentheses.

| Local substitute | Matching | Queries / evenings | Own | Local | Other evening |
|---|---|---:|---:|---:|---:|
| Same file | Base | 51 / 4 | 64.94 (45.10) | 33.65 (36.93) | 23.84 (26.47) |
| Same file | Separations | 2 / 1 | 50 (50) | 50 (50) | 37.50 (37.50) |
| Other file, same evening | Base | 113 / 6 | 55.43 (44.25) | 41.36 (39.16) | 30.05 (27.90) |
| Other file, same evening | Separations | 29 / 3 | 46.75 (37.93) | 41.95 (43.97) | 34.86 (30.71) |
| Other file, same evening | Also midpoint | 9 / 2 | 58.33 (55.56) | 58.33 (55.56) | 48.84 (42.90) |

On the 29 matched queries, own minus another file that evening changes sign with weighting. By evening the balanced differences are +25 points on 25 November (three queries), −10.61 on 6 December and zero on 8 December. Matching midpoint as well leaves zero same-file three-way comparisons. Changing the query mix alone cannot account for the observed paired gap. Shared recording conditions, changes in the distribution of spacing and bearings, and repeated sources could contribute. These tables cannot establish movement, source identity or a physical false-positive rate.

## Reproduction

Run `python3 -IB experiments/id_bandcopy_next_outside.py` with commit `8700deb52380335fe5b2c0203ea4231c409b580a` available locally. [Code](id_bandcopy_next_outside.py) reads only the two next-minute tables, voices and file list via git show. It verifies all 209 prospective galleries and the 116 outside decisions. Ten-minute recording membership uses listed UTC file starts and minute centers. No physical waveform comparison is implied. Other blocks can be later than the query, so this is retrospective.

For each query, substitute intact same-site pairs with both bearings at least 3° away. Separation matching allows differences up to 5° in circular bearing separation and 0.100 ms in absolute spacing separation. The midpoint check adds a 0.100 ms tolerance. Count any nearest distance within 0.100 ms inclusive as accepted, including ties as in #3094. A post-score correction restored this convention. No original query tied. Only the base other-file arm had ties (2 of 2,916 links). Counting them raises its balanced rate from 41.32% to 41.36%. Average substitutes within each donor evening and then across donor evenings for each query. Query means average these values directly. Balanced means average queries within original blocks, blocks within evenings and then evenings equally.

[Query table](id-bandcopy-next-outside-queries.csv) retains missing matches as blank rates. [Summary](id-bandcopy-next-outside-summary.csv) reports coverage, target evening omissions and the three-way intersections. In intersection rows donor counts refer to the local arm and cross columns to the other-evening arm. Delta always subtracts the indicated context from own acceptance.
