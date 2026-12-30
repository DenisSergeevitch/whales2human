# Independent pulse-pool verification

The new pool search recovers the ordered first-path E assignments under the registered six-member criterion. The separate held-date abstention criterion fails on correct acceptance. All independent row-level, threshold and aggregate calculations match the primary exported decisions and summaries. This is a fixed reused comparison panel, without verified new emission identity or natural missing-event prevalence.

## Replay

Python and NumPy suffice; the input banks are memory-mapped. No raw pressure bank or primary answer key is copied. The comparison uses the primary numeric score/decision outputs, not the primary answer key or source code.

```sh
python -B audit.py OLD_KEY_TSV OLD_PACKETS_NPY OLD_READER_TSV MASKED_NPY W_SCORES_TSV OUTPUT
python -B compare.py OUTPUT PRIMARY_PRIVATE_DIR
```

The first command reconstructs its own question order and truth from the earlier verified episode bank, recomputes all single-channel similarities, and derives all five-member decisions and weighted summaries. The second compares to `ordered.tsv`, `unordered.tsv`, `references.tsv`, `five.tsv`, `cutoffs.tsv`, `summary.tsv`, `dates.tsv`, and `without.tsv` in the supplied primary output directory. Either command can run from a separate independent directory. The old bank, masked bank and W score table have pinned SHA-256 values built into the code. The W convolution implementation itself is checked separately; this check verifies W's old-grouped assignment consistency and its decisions in the six- and five-member tasks.

Output `references.tsv` contains the independent ordered truth and full-pool, within-given-set and ordinal outcomes per question and reader. `omissions.tsv` has one row for each omitted slot per reader, including exact/set recovery on complete omissions and explicit held-date acceptance outcomes for W and C. U is scored by set only. `cutoffs.tsv` records each of the 72 held-date cutoffs, training denominators, and cumulative weights just below and at the cutoff. `cutoff-weights.tsv` records the exact rational training weight of each incomplete comparison. `aggregate.tsv` contains raw numerators, denominators, weighted rates and exact rate fractions for all links and label groups, dates, date omissions and adjacent subsets. `similarities.tsv` retains the 18 independent single-channel similarities per question. The complete result tables remain local; [primary.json](primary.json) and [cutoffs.tsv](cutoffs.tsv) retain the compact primary result and thresholds.

## Independent selection and scoring

All 520 questions reconstructed byte-for-byte from the 1,040 prior packet-pair rows. For each (case, link, reference u), the two X triples are exactly identical; the corresponding target triple precedes the distractor before the registered six-member SHA-256 ordering. The original correct target order is translated to masked positions, and the complete/distractor omission labels are computed from that ordering. For all 6,240 assignments that are wholly inside either previous triplet, the new W score equals the corresponding previous W score exactly, including both true and exchanged target groups.

For C and U, the separate single-channel implementation constructs the 33-tap Hann bandpass analytically from sinc functions, normalized at the middle passband frequency, and subtracts each channel-3 packet's first sample. The largest coefficient difference from the equivalent SciPy `firwin` construction is 4.34×10⁻¹⁸. It performs centered direct convolution, the prescribed cosine taper and direct integer lag correlation at ±64 samples, normalized by both whole-window norms. C averages the three assigned similarities. U averages all nine similarities within the selected set. Independent comparison to the primary numeric C and U outputs covers 62,400 values per reader, with maximum differences 5.002×10⁻¹³ and 5.000×10⁻¹³ respectively.

All 120 ordered assignments and the 20 set maxima are considered per six-member pool. Deletions select the 60 surviving assignments by membership in the original score vector. The strict 10⁻⁸ winner and acceptance criteria are respected. Weights are exact fractions: date, file pair within date, case within file pair, reference within case, then one third per omission *within the complete or incomplete stratum*. For each cutoff the independent computation removes the held date, sorts the incomplete margins, and finds the first cumulative weight reaching 0.95 with the permitted 10⁻¹² tolerance. The separate comparison script rederives every reference and training weight by cardinality counts rather than trusting the stored weight column, checks all cutoffs, and independently recounts the published summaries.

All 1,560 reference rows, 6,240 W/C five-pool decisions, 72 held-date cutoffs and 16,320 training weights agree. The 48 full/adjacent, 108 date-specific and 108 leave-date-out summary rows agree on all 8,448 compared aggregate fields. No primary answer key was inspected; the corresponding positions published in the decision export match the independently reconstructed truth.

## Primary E AC results

The 55 primary E cases give 110 reference questions and seven days. The unweighted counts and exact hierarchical date-balanced scores are:

| Method or metric | Raw | Weighted |
|---|---:|---:|
| W six-member ordered exact | 74/110 | 0.686833 |
| C six-member ordered exact | 24/110 | 0.253829 |
| W exact with true triplet given | 96/110 | 0.863992 |
| W losses on removing supplied grouping | 22/110 | 0.177159 |
| W six-member set recovery | 81/110 | 0.750788 |
| U six-member set recovery | 57/110 | 0.541533 |
| W worst complete margin > best incomplete | 55/110 | 0.492857 |
| W ordinal margin comparison | 706/990 | 0.712064 |
| W ordinal best-score comparison | 853/990 | 0.866567 |
| W complete five-member exact before abstention | 244/330 | 0.757643 |
| W correct accepted complete | 50/330 | 0.214428 |
| W incorrect accepted complete | 0/330 | 0 |
| W false accepted incomplete | 12/330 | 0.089947 |

The W−C exact gap is +0.433004. W's lowest leave-one-date-out exact rate is 0.634638, so all three six-member goals pass. The omission result satisfies the specified false/incorrect acceptance limits but fails the 0.50 correct acceptance goal. Most complete questions are abstained, despite a substantially higher rate of correct assignments before imposing the cutoff. Under the 19 pre-existing adjacent E cases the W six-member exact rate is 25/38 (weighted 0.663690), and held-date correct acceptance is 16/114 (weighted 0.1875). The adjacent panel uses the same fixed full-stratum cutoffs, with no cutoff retuning. U has no ordered winner or abstention analysis; only its set outcomes are meaningful.

| Held date | W margin cutoff | C margin cutoff | Training incomplete omissions |
|---|---:|---:|---:|
| 2019-10-28 | 0.030519730044 | 0.028604445363 | 276 |
| 2019-10-30 | 0.030201470019 | 0.025709009710 | 276 |
| 2019-10-31 | 0.030519730044 | 0.028604445363 | 240 |
| 2019-11-02 | 0.022136955538 | 0.023477460129 | 312 |
| 2019-11-04 | 0.030519730044 | 0.028604445363 | 294 |
| 2019-11-05 | 0.028494841732 | 0.028604445363 | 318 |
| 2019-11-06 | 0.030519730044 | 0.028604445363 | 264 |

These rates are repeated artificial omissions of previously selected observed packets. The absent case means the selected correspondence was deliberately removed, not a demonstration of a physical non-emission. The recorders, background and original grouping can provide information to the score.

## Reproducibility

A clean independent copy of the two scripts reproduced all seven generated files byte for byte and matched all primary summaries again. Ruff lint and format checks passed. The two large input banks are read-only and memory-mapped; the local outputs are only plain-text tables and the small JSON summary. No public raw acoustic pressure or private answer key is distributed.
