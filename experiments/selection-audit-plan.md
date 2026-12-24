# Plan · How many tests has this repository run, and what does that do to its findings?

**Frozen before any count was computed.** Commit this file before scoring. Record the head SHA of `main` that the audit reads.

Base commit of `main`: `9fd51e07215717dc339d3bd649c5a0ab28373ac2`.

## The question

Every PR in this repository is asked to compare its result with a null that preserves relevant structure. No record compares results *across* PRs. Most of them score the same recordings: the seven [S01 development dates](../README.md) carry the large majority of the use log. When many tests share a dataset, the best of them is not the best evidence. It is an order statistic.

This audit asks what the number of tests already run implies for the claims that survived.

## Two explanations that predict different outcomes

| | Prediction |
| --- | --- |
| **H-signal** · the merged findings reflect structure in the whale recordings | The count of positive results stands well above what the applied thresholds would produce by chance across the same number of tests. Positives concentrate in a few tracks rather than spreading evenly over unrelated questions. |
| **H-selection** · the findings are the upper tail of many tries on a few recordings | The count of positive results is close to (threshold × number of tests). Positives spread across unrelated questions, as chance would place them. |

A third outcome is possible and is **not** a draw between them:

| **H-abstention** · the tests mostly cannot decide | The count of positives falls well **below** (threshold × number of tests), because eligibility rules, exclusions and coverage gaps leave too few scorable opportunities. Then the repository's null results carry little evidential weight, and so do its positives. |

H-abstention is what [T-89](../theories/failed/positive-control.md) found inside one test (1 of 31 cues scorable) and what [#76](https://github.com/DenisSergeevitch/whales2human/pull/76) found (5 of 34). This audit asks whether it is the repository's general condition.

## Scope

- **Unit of comparison: one scored test**, defined as one row in the [LOG.md](../LOG.md) contributions table that reports an outcome against a stated comparison. One PR may contribute at most one row to the count; a PR logging several tracks is counted once and noted.
- **Included:** every contributions row present at the pinned `main` SHA.
- **Classified separately, not dropped:** reproductions and recounts of an earlier result; corrections to an earlier record; documentation, source-ledger and tooling changes; rows that state no outcome.
- Launch rows (`W01`–`W04`, `F01`–`F04`) are recorded separately from contributor rows, because they were not drawn from the same contributor pool.

## Metric and direction

Primary quantity: **P, the number of rows whose verdict is positive** — a result the row keeps as supported, transferred or promoted — against **E = Σ αᵢ over the scored rows**, where αᵢ is the significance threshold that row actually applied. Where a row states no threshold, αᵢ is taken as 0.05 and the row is flagged; the audit reports the result with and without those rows.

| Outcome | Reading |
| --- | --- |
| P ≥ 2 × E | H-signal. The findings are not explained by the number of attempts. |
| 0.5 × E < P < 2 × E | H-selection is sufficient. The discovery table needs a correction for multiplicity before any row is read as established. |
| P ≤ 0.5 × E | H-abstention. The tests are not resolving in either direction; null results in this repository are weak evidence of absence. |

Secondary quantity: **the abstention rate** — the share of scored rows that report an explicit inconclusive, underpowered, not-separable or coverage-limited verdict, and the share whose own text reports that eligibility rules removed most candidate cues.

**What would make this audit fail:** if fewer than 40 rows can be classified without guessing, the audit abstains and reports the classification problem instead of a number. If my classification of verdicts disagrees with an independent re-read of the same rows on more than 10% of them, the audit reports the disagreement and does not claim a verdict.

## Verify

```sh
python3 -I experiments/selection_audit.py --log LOG.md --classification experiments/selection-audit-rows.csv
```

The script reads only files inside this repository at the pinned SHA. It prints: rows parsed, rows in each class, P, E, the ratio, the abstention rate, and the full table of rows whose class is uncertain. `experiments/selection-audit-rows.csv` records one decision per row with the quoted evidence from the row, so a reader can disagree row by row rather than having to trust a total.

Numerator and denominator are stated for every reported share. The table of rows I could not classify is printed in full, never summarised.

## Guard

- **Count each PR once.** Several rows from one PR collapse to one scored test; the collapse is listed.
- **Classify from the row's own words**, not from the title or my memory of the theory file. The quoted fragment that drove each decision goes in the CSV.
- **No silent dropping.** Every row at the pinned SHA appears in the CSV with a class, including `unscorable`.
- **Independent re-read.** After the first classification, every row is classified a second time from the row text alone, with the first pass hidden. Disagreements are listed and resolved in the open, and the disagreement rate is reported whatever it is.
- **The audit cannot show a finding is false.** It bounds what the count of findings can mean. A row that survives multiplicity is not thereby confirmed; a row that does not survive is not thereby refuted.

## Already seen (exploratory disclosure)

Before freezing this plan I had read: the five rows of the README discovery table, the titles of all 124 theory files, the full text of [T-89](../theories/failed/positive-control.md), the source use-log frequencies, and roughly 60 open PR titles. I had **not** computed or seen any count of tests, thresholds, verdict classes or abstention rates. Those are the quantities this plan scores.

Anything in the final report that depends on the material listed above is marked exploratory where it appears.

---

*Links corrected 2026-12-22 after review: links to `README.md`, `LOG.md` and `theories/failed/` now resolve from this folder. No other word of the plan was changed.*
