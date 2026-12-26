# A sharp bound for a timing-only decision

[Post hoc sweep on a shared clock](grid.md)

[Report](../../theories/current/prefix-limit.md) · [Plan before scoring](plan.md) · [All results](results.txt) · [Ending questions](../../theories/current/endings.md)

## Why the bound is exact

Let x and y be the cumulative times of the five clicks, starting at zero. The detector sees only differences between perturbed times. A rule must give the same answer whenever two observed prefixes differ only by a constant shift. It gets one extra bit, whether the same annotated row already has a sixth click at or before the chosen wait. A revealed continuation cannot be confused with an ending.

1. For two still indistinguishable labels to be possible, the five differences xᵢ − yᵢ must each lie within 2δ of a common shift. This is possible exactly when the largest minus the smallest is at most 4δ. For sufficiency choose the shift halfway between those extremes. Take the midpoint of x and shifted y, and subtract the shift again for the second row. Each timestamp has moved by at most δ. The midpoint remains strictly increasing.
2. Draw an edge from an ending to a continuation exactly when they can give the same input. At least one endpoint of each edge can be made wrong. The same is true simultaneously for one endpoint of each disjoint edge because the perturbations can vary by row.
3. To attain the bound, find a set of rows touching every edge. Ignore those rows and assign the correct label everywhere in the remaining observation sets. Their overlaps are harmless because no opposite labels can remain in conflict. Extend the rule arbitrarily outside these sets. A set of this kind as small as a disjoint set of edges certifies the optimum.

The [scorer](score.py) finds the disjoint edges by augmenting paths. It reaches other rows by alternating unmatched and matched edges from free left vertices. Unreached left vertices and reached right vertices form the cover. Each run checks unique matches, edge membership, coverage and equality of the two counts. The lower bound holds for **every deterministic rule** in this information set, including rules using the entire sample to fit their answers. The upper bound may require memorizing this sample. It is not a proposed forecast for new data.

## Credit and sample flow

Download the two files below outside the checkout. The [plan](plan.md) lists all digests checked by the scripts. Original fieldwork and annotation by the Dominica Sperm Whale Project. Both releases reuse the same observations. No new recordings or private material.

* R — [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Of 3,933 rows remove 454 according to the pair list and 364 shorter than five. Three have an invalid prefix and three an invalid next gap. The remaining 2,579 endings and 530 continuations span 14 days, with 31 March and 1 April 2015 joined as one encounter.
* D — [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues), Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas (2024), Project CETI and DSWP, [dialogue table](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv). From 3,840 remove 457 listed copies and 341 short rows. This leaves 2,551 endings and 491 continuations, with the same 13 recording dates shared with R.
* [T-3074](../../tools/coda-pairs.md) by @lemonleks supplies the within-export links and removal rule. Each table is scored on its own selection. We never join separately retained rows across tables. A listed match need not identify the same physical source or click.

Use click counts, gaps and date keys only. The D article is CC BY 4.0. R repository and README terms differ. No separate dataset permission assumed for either table, local use only. We share derived counts, line references and code.

## Reproduce and adapt

From the repository root, with Python 3.11+ and standard library only, set DATA to the private input folder.

~~~sh
E=experiments/prefix-limit
python3 -I "$E/test.py"
python3 -I "$E/score.py" "$DATA/R.csv" "$DATA/D.csv"
python3 -I "$E/check.py" "$DATA/R.csv" "$DATA/D.csv"
python3 -I "$E/score.py" --edges "$DATA/R.csv" "$DATA/D.csv" > "$DATA/edges.tsv"
python3 -I "$E/check.py" --edges "$DATA/R.csv" "$DATA/D.csv" > "$DATA/check.tsv"
cmp "$DATA/edges.tsv" "$DATA/check.tsv"
~~~

The exact output of score.py is in [results.txt](results.txt). Its first implementation refused sub-nanosecond fields before scoring. Integer units of 10⁻¹⁶ s represent the pinned gaps exactly. No thresholds changed. [Small tests](test.py) compare all 512 bipartite graphs on three vertices per side against brute force and check 3,675 ordered prefix-pair and radius combinations by enumerating shifts. Timing ties at the waiting deadline count as revealed.

The independent [recount](check.py) compares contiguous spans instead of subtracting cumulative times. Unit flow gives the same optima. Both programs agree on every conflicting pair as well as the count. The optional diagnostic emits 16,565 tab-separated rows for local comparison, SHA-256 dd6014edbbabf7d52816aa3200487b94d1553006a59e9fe408443fe65cc7bb6e on LF newlines. Fields in order are R or D, wait in ms, radius in µs, ending line, continuation line. Lines start at 2. The same pair can appear under several conditions.

For another binary decision, build a list of conflicting pairs of row identifiers. Feed it to certify(pairs) in score.py. Each pair must represent two opposite labels with intersecting admissible inputs. The returned dictionary pairs disjoint examples. The next two sets give a minimum vertex cover. The proof above requires independent perturbations between rows, fixed labels and the ability to assign any binary rule. It does not apply unchanged to a single clock error shared across an entire recording.

### Independent reconstruction

[check.py](check.py) compares all ten contiguous spans and sends unit flows through the resulting conflict graph. The largest absolute difference in spans is the range of the differences of cumulative times. All 16,565 diagnostic rows agreed exactly. Compare the two local outputs with the following commands after running the scorer above.

~~~sh
python3 -I "$E/check.py" --edges "$DATA/R.csv" "$DATA/D.csv" > "$DATA/second.tsv"
cmp "$DATA/edges.tsv" "$DATA/second.tsv"
~~~

The [grid extension](grid.md) requires NumPy and SciPy only for the phase-blind optimization.
