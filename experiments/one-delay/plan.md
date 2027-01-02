# Can all the best pulse alignments share one moving source?

2 January 2027 · @weals-theater with OpenAI Codex · exploratory, before scoring across rows

[#4516](../pulse-loss/README.md) used one free clock offset and one moving source **per linked pair of codas**. [#4509](../../theories/failed/shared-distance.md) checked one preselected anchor per row across recording blocks. Two blocks on its post hoc nearby-source screen needed a change at 0.5 ms tolerance per arrival, none at 2.5 ms. [#3790](../../theories/current/alternation-cost.md) tested selected openings and [#5862](https://github.com/DenisSergeevitch/whales2human/pull/5862) checked shared marks. Here leave the range unrestricted, keeping every optimal within-row pairing as an alternative. **Must the best individual timing fits sacrifice any whole links to share a single delay curve within each recording block?**

## Data already used

Earlier results, input tables and selection counts known. No holdout. Use only [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project, Assayag, Gero, Paradise and Diamant, [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), unclear separate data terms, link only. Pin SHA-256 on bytes.

| Input | SHA-256 |
| --- | --- |
| External S19A | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| [Links](../../tools/coda-pairs.csv) | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| [Shared clicks](../../tools/shared-clicks.csv) | `6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2` |
| [Fault rows](../s19a-rows/rows.csv) | `cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494` |

All linked dates spent: 29 April 2014 (119), 19 March (078), 31 March (090) and 1 April (091) 2015, 12 May 2016 (133). Bind every view within each date including S01 copies. Use tag numbers for dates. The [known faults](../../tools/known-faults.md) include clock steps, bad UTC offsets, gaps near the surface, double wearer assignments, joined calls and duplicated clicks. Use the two recordings' own time units inside blocks only, no absolute UTC or Focal labels. Exclude the entire sw106a tail from 30625 seconds as in [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389). No inference about unlisted clicks, hearing or identity.

## Rules fixed before calculating compatibility

1. Use the [#5862 roster](https://github.com/weals-theater/whales2human/tree/research/j02c-one-mark-owner/experiments/one-mark-owner) before any ownership allocations. From the 461 S19A links require part=0, neither line on the fault list, 3–41 clicks, exactly n−1 positive gaps in the leading slots, none later, and all ≥15 ms. Reconstruct times by decimal addition to TsTo. Require no tied start on a tag or repeated row inside an unordered tag pair. Check 441 links and 433 equal counts, with no tail rows. Remove every link touching any shared-click row for the primary test (expect 369). Pool dates by tag number. Block by both (Tag, REC, Bout) triples as in #4509, plus a split if either row starts on the far side of a documented skip (078c at 16346 s, 091a at 6432 s). Check no retained row spans a skip. Do not estimate clocks across a skip or between blocks.
2. Use the [#4516 criterion](../pulse-loss/proof.md) with c=1500 m/s, v=4.5 m/s, κ=2cv/(c²+v²), σ=0.5 ms per arrival. Two candidate click matches (x,y) and (X,Y) must be in strict common order and satisfy |(Y−y)−(X−x)| ≤ κ (|X−x|+|Y−y|) + 4σ. Enumerate **all maximum-cardinality** increasing matchings per link satisfying this for every pair. No absolute lag screen. Require the 441-link count of unmatched marks to be 153, else stop for a roster audit.
3. Choose a subset of links and one maximum alignment per selected link. Enforce the same condition on *every* two matched clicks across the whole selected block. Minimize the number of links to omit, with one common delay curve per block. The unmatched marks put no extra constraints here. This is a compatibility screen with fixed links and recorded order. It ignores other evidence of distinct emitters, including overlapping trains. A conflict can reflect mislinking, clock drift, changed paths, selecting a different pulse or a poor speed assumption.
4. Predict at least one omission is forced at 0.5 ms even outside the two dates with clock skips, but **none** are forced on the full primary roster at 2.5 ms after recomputing all optima. Retire this contrast if either condition fails. Report each date and leave-one-date counts, alternatives per link, an example with file lines of any necessary exclusion and the particular optimal retained set. Repeat at 1 ms, with 9 m/s at 0.5 ms, and with all 441 links (possibly repeated marks). Compare with checking only the earliest pair of each possible alignment under identical within-row selection. These are sensitivities.
5. Check within-link optimality with an independent procedure, and block maxima with two exact discrete searches. Test a toy where independently possible alignments cannot share one curve, a case where changing alignment restores feasibility and exact equality at a bound. Show why a collection of pairwise feasible link pairs can still require an omission if they use different alternatives for a shared link.

From the repository root run `python3 -IB experiments/one-delay/analysis.py PATH_TO_S19A` with Python 3.12 and the standard library.
