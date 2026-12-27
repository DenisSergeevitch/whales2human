# A fixed earlier pair accepted 53 of 116 outside bearings

The [planned](id-bandcopy-next-plan.md) 0.100 ms spacing rule recovered **94/114** unambiguous bearing matches (82.5%). It also accepted **53/116** rows at least 3° from both offered bearings (45.7%). With each evening left out, recovery ranged from 81.2% to 85.5% and outside acceptance from 43.7% to 55.0%. The 75% recovery criterion held and the 10% outside budget failed in every comparison.

## What was available before the query

[#2933](https://github.com/DenisSergeevitch/whales2human/pull/2933) required a match and replaced it by another train. [#3123](https://github.com/DenisSergeevitch/whales2human/pull/3123) tests competition on those lists. This audit freezes the only two clear trains in an even UTC minute when their bearings differ by at least 5° and their spacings by at least 0.100 ms. Each clear train at that site in the following minute is compared independently. No query bearing enters gallery construction. No cutoff is fitted. The fixed radius comes from #2933 on these already studied nights.

Of 209 eligible site-minute galleries, 13 had no subsequent non-echo row and 29 had only unreadable rows. The remaining 167 supplied 294 clear queries. Thirty-four galleries had both a present and an outside query. No reference row was reused as a query. The original [train extraction](who-clicks/voices.py) assigns minutes by the first hydrophone and can match other channels across the boundary. This split separates catalogue rows. It cannot certify disjoint physical signals, separate recording files or online availability at the minute boundary.

| Bearing check | Evenings | Queries | Accepted | Wrong | Held |
|---|---:|---:|---:|---:|---:|
| Reciprocal unique match within 2° | 14 | 114 | 100 | 6 | 14 |
| Outside both by at least 3° | 8 | 116 | 53 | 53 | 63 |
| Unresolved | 8 | 64 | 44 | unknown | 20 |

There were no acceptance ties. Of the outside cases, 26 had a nearby unreadable prior train (12 accepted), four had only a borderline prior direction (zero accepted), and **86 were at least 3° from every prior non-echo bearing** (41 accepted). Three evenings supplied 109/116 outside queries and 95/114 present queries. Sites can hear the same signals.

[Within the same reference pairs](id-bandcopy-paired.md), the result persists after balancing evenings and screening for potential sample overlap. [Using only separate receivers](id-bandcopy-remote.md) left too few readable triples to score.

## Meaning and replay

[WhaleSonic S09 v1.0](../SOURCES.md#s09-whalesonic), Rychen et al., ETH Zurich, CC BY 4.0, via the [T-2686 tables](who-clicks/README.md) by @gulldan. Per [rule 13](who-clicks/plan.md), directions are fitted from arrival times at three receivers assuming a source 6 km away at 150 m depth. Motion, split tracks, echoes and receiver uncertainty can change this proxy. An outside bearing does not prove a new individual. These are exploratory direction errors on reused recordings.

Run from the repository root. The [main script](id_bandcopy_next.py) verifies both compressed inputs. An [integer replay](id_bandcopy_next_check.py) starts from the following minute and verified both references, direction category and decision for all 294 queries.

```sh
python3 -IB experiments/id_bandcopy_next.py
python3 -IB experiments/id_bandcopy_next_check.py
```

[Gallery coverage](id-bandcopy-next-blocks.csv) · [Query decisions](id-bandcopy-next-choices.csv) · [Evening results and omissions](id-bandcopy-next-results.csv). Minute is the earlier UTC Unix centre. Row numbers include the header as line one.

## Other evenings at the same site

The [reviewer's suggestion](https://github.com/DenisSergeevitch/whales2human/pull/3094#issuecomment-8082622511) led to two exploratory checks. [Keeping the original pairs](id-bandcopy-next-evenings.md) and substituting other evenings' queries gives 27.8% acceptance. Keeping the 116 outside queries and substituting reference pairs from blocks with readable queries gives 27.0%. Both use the archived 294 rows.

[Matching the reference pairs](id-bandcopy-next-outside.md) also considers blocks without readable queries, restricts the bearing and spacing separations, and keeps 63 queries. The original pairs accept 49.2% against 32.5% for substitutes by query. Giving each target evening equal weight after averaging its blocks gives 75.3% against 45.5%. Three evenings contribute one matched query each. On the largest evening both query means round to 33%. Only two queries have matched substitutes in the same recording. Source persistence, recording effects and movement cannot be separated.
