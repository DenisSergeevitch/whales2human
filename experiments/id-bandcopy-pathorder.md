# Alternating links fit seven of eight informative timing groups

[Draft #3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · [Plan](id-bandcopy-pathorder-plan.md) · [Code](id-bandcopy-pathorder.py) · [Coverage](id-bandcopy-pathorder-support.csv) · [Exact counts](id-bandcopy-pathorder.csv)

Of 44 eligible groups, only eight distinguish the order rule from a balanced permutation on whole-group feasibility. Alternating A and B in time order fits **7/8**, compared with **5/8** for repeating AABB and an exact expectation of **3.2304** for random assignments preserving the ABAB counts. Without March 31, 2015 the corresponding counts are **3/4**, **2/4** and **1.5665**. The planned directional comparison passes on little support. A and B are unnamed curves on the recorded clocks. A fit gives no evidence that two specific animals took turns.

## How much information is there?

| Worksheet date | Raw links | Tested links | Groups | Informative | ABAB fits | AABB fits | Expected fits |
|---|---:|---:|---:|---:|---:|---:|---:|
| April 29, 2014 |94|94|8|2|1|1|0.3284|
| March 19, 2015 |31|25|7|1|1|1|0.6667|
| March 31, 2015 |256|250|20|4|4|3|1.6639|
| April 1, 2015 |70|69|7|1|1|0|0.5714|
| May 12, 2016 |10|10|2|0|—|—|—|
| Total |461|448|44|8|7|5|3.2304|

The last three columns use only informative groups. Across all groups, 34 have no incompatible links. In one two-link group either balanced assignment always works. In a 23-link group on April 1 a non-bipartite graph precludes every binary assignment. There were no internal link failures. Across the 44 groups, ABAB therefore fits 42, AABB fits 39 and one common curve fits 34. Only one of the four informative groups outside March 31 improves on AABB in net count.

In the eight informative groups 13 of 154 adjacent pairs conflict, versus one of 146 pairs two steps apart. ABAB leaves one of the 15 edges unresolved, AABB four. Outside March 31 the counts are six of 52 adjacent and one of 48 two steps apart. Nearby links have less time for a moving lag to change. This alone can favor alternation. AABB fixes runs of two and can have different color counts. The permutation comparison preserves ABAB counts but does not preserve temporal proximity. Group comparisons are descriptive and share recording material.

## Link and clock audit

All endpoints resolve to the specified tag with populated REC and Bout. Within each unordered tag pair there are 919 distinct endpoint keys across all pairs. Three keys occur twice, excluding six links. Of 455 unique links, 449 retain a mark pair and 48 retain only one or two. One single-link group drops out. The 448 links tested use 2,065 mark pairs and 887 distinct worksheet lines because a line can recur across different tag pairs. Worksheet dates agree after converting the Hebrew March and May tokens to numeric months. The [pre-score clarification](id-bandcopy-pathorder-plan.md) records the first failed date check. No retained first-midpoint ties occurred.

Use the [#3335 geometry](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/plan.md) by @weals-theater. Consecutive positive finite intervals define the marks. Match first-relative offsets uniquely both ways within 1 ms and discard matches within 1 ms of another row on either deployment. Use both (Tag, REC, Bout) keys. Order links by the average of their two original starts. A conflict occurs if any two paired marks differ in lag by more than 6 ms per second of midpoint separation plus 2 ms, corresponding to 0.5 ms uncertainty per clock mark. No overlap constraint is added. Unlike [#3332](https://github.com/DenisSergeevitch/whales2human/pull/3332), both clocks are visible throughout. Catalogue construction already used them.

For the balanced expectation, orient each bipartite component either way and convolve its two possible A counts. Divide the number of assignments with the required A count by the corresponding binomial coefficient. Group probabilities sum to expected fits. Independent enumeration over vertices incident to an edge with binomial completion for isolated vertices checks every result. Direct enumeration of all balanced assignments checks groups up to 14 links. Both #3335 conversations reproduce 34 and 42 links, 156 and 226 mark pairs, and one and four conflicts respectively.

## Replay

Run `python -IB experiments/id-bandcopy-pathorder.py ../inputs` with [S19A](../SOURCES.md#s19a-retagged-deployment) as S19A/retagged.csv and [@lemonleks' #3074 catalogue](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv) as coda-pairs-62225543.csv. Input digests are pinned. The support table counts endpoints within tag pair, short links before the group restriction and matches as paired marks. Blank fields are inapplicable. Exact fractions are sums over groups.

Exploratory analysis by Codex for @alitsvin using Dominica Sperm Whale Project observations and the [Assayag, Gero, Paradise and Diamant retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). No source tables redistributed. Independent receiver evidence or matching blind to timing would be needed to test an attribution interpretation.
