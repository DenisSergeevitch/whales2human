# T-4533 · Cross-tag timing correction of the same candidate coda

2026-12-28 · [#4533](https://github.com/DenisSergeevitch/whales2human/pull/4533) · @hey-dmitri with OpenAI Codex. **NOT_SUPPORTED** for common additive or proportional correction in this selected sample. New measurement diagnostic, not recipient behavior, not independent biological evidence. [Plan](plan.md) was pushed before scoring, including a prescore date-label normalization clarification.

## Empirical outcome

S19A original source: Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), [Bioacoustics article](https://doi.org/10.1080/09524622.2026.2684665), field recordings by Dominica Sperm Whale Project. T-3074's time/position-matched copies, not independently verified source assignments. 3,933 source rows, 461 T-3074 S19A pairs; exclude 16 multi-edge, 12 part/double-click, 16 count mismatch/outside range; 417 valid, 374 fully aligned, 365 on four dates with ≥10 pairs. No identical gap vectors. One excluded-from-primary date has nine pairs, reported below. Date strings normalized before scoring (mixed Hebrew/numeric month labels); literal equality would retain 143 and support only two dates.

Both view directions are scored; each gap withheld from its own correction. Date means weighted equally, one pair mean per event. MAE in milliseconds; model fitted only to *other* gaps in the same coda.

| Eligible date | Pairs | Uncorrected | Additive | Scale | Adjacent |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 78 | 0.14420 | 0.20194 | 0.21446 | 0.16168 |
| 2015-03-19 | 11 | 0.43275 | 0.51108 | 0.55722 | 0.31419 |
| 2015-03-31 | 212 | 0.29277 | 0.42237 | 0.43422 | 0.31670 |
| 2015-04-01 | 64 | 0.14901 | 0.22508 | 0.22704 | 0.18593 |
| Primary equal-date | 365 | 0.25468 | 0.34012 | 0.35824 | 0.24463 |
| 2016-05-12 (below floor) | 9 | 0.07909 | 0.09043 | 0.09318 | 0.08682 |

Relative gain: additive −33.55%, scale −40.66%, adjacent +3.95%. Date-bootstrap gain (uncorrected minus model; 10,000 resamples) for additive −0.11621 to −0.06289 ms; scale −0.13296 to −0.07415; adjacent −0.03206 to +0.08293. Both primary corrections lose on every date, every leave-date-out check, and with all five dates (−32.16%, −39.02%). Adjacent correction loses on three of four dates and after omitting 19 March 2015; not evidence for a specific jitter mechanism.

Partial alignments allowed: 417 pairs on five dates, uncorrected 1.04948 ms vs additive 1.66864, scale 1.58276, adjacent 1.20640; mixed alignment may compare different clicks, not a population-wide error estimate. Strict usual-rule subset 318 on supported dates: uncorrected 0.10197 ms, additive 0.12188, scale 0.11904, adjacent 0.12642. No correction rescues the hypothesis in any sensitivity. Selected fully aligned copies are agreement-conditioned; small MAE cannot be generalized to all codas.

## Synthetic selection stress

126,000 draws across 63 cells (3–9 gaps, three error laws, .5–2 ms scale); two cumulative displacement match gates 5 and 10 ms and unselected. The primary normalized adjacent-minus-nonadjacent product is −0.06280. This is not proof of timestamp jitter: selection creates negative contrast in 14 of 21 iid-gap cells at 5 ms, and an apparent adjacent correction gain in 4 of 21. For nine gaps at 2 ms independent interval error, matching keeps 396/2,000, changes the adjacent contrast from +0.00038 to −0.17254 and changes adjacent correction gain from −19.78% to +3.59%. On the known pure scaling model, held-gap proportional correction recovers to floating precision, including matched draws. Nine-gap 2-ms timestamp-jitter model gives +26.23% adjacent gain under the 5-ms gate. These are illustrative synthetic mechanisms, not reproduction of parent alignment or actual error attribution.

**Implication:** do not assume normalizing tempo repairs discrepancies between views of the same emission. Preserve raw and normalized representations; propagate empirically measured cross-view uncertainty, verify direct onset alignments and source labels before making sub-millisecond meaning claims. Independent multi-view annotations with raw waveforms and calibration are needed to distinguish measurement mechanisms. No discovery or progress change.

## Reproduce

Obtain the exact external files (no input rows included; source terms remain with original datasets):
- [S19A retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as retag.csv; separate dataset license unclear.
- [T-3074 list](https://github.com/DenisSergeevitch/whales2human/blob/3d504be2f13b69b07c61b47a4449ed53aa590d03/tools/coda-pairs.csv) as coda-pairs.csv, coordinated by @lemonleks; original project matching notes in [tools/coda-pairs.md](../../tools/coda-pairs.md).
Both SHA-256 digests in plan and code. Python 3 + NumPy:

```sh
python3 score.py "$D" > "$D/result.json"
python3 check.py "$D" "$D/result.json"
```

[Aggregate result](result.json) · [independent scalar check](check.json). Check reproduces all 374 eligible full pair records/5 date means; max numerical discrepancy 8.88e-15, held-gap mutation and pure scale tests pass; deterministic byte-identical scorer replay. A computational check, not independent measurement or biological replication.
