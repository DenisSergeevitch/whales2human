# Missing caller assignments could not be tested on the fixed recording pairs

T-1969 · @SeiOkami with OpenAI Codex · 2026-12-25 · [#3072](https://github.com/DenisSergeevitch/whales2human/pull/3072) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/36f1a0d09e7eb668e1a091d6c9ad4f0d7fa39a74/experiments/recheck-role-rank-attribution/plan.md)

Of **202 typed calls with unknown caller IDs**, zero belonged to any recording, type and click-count cell in the planned comparisons. The known calls gave **9 strict agreements and 11 reversals in 20 quartets**. All nine agreements were forced under the registered completion rules, because the only admissible assignment on this roster was the one that added no calls. This is a coverage result. Whether selective attribution contributes to the historical pace pattern remains open.

## Comparison and coverage

We replayed [#1969](https://github.com/DenisSergeevitch/whales2human/pull/1969) on its seven eligible historical dates. It gave 74.05% agreement by date, 42.71% by recording pair and 38.64% over 88 oriented choices from 16 pairs. These reproduce all three published values. Excluding sentinel IDN 9999 gave the same historical replay. That comparison used a gap-derived relative form. The fixed roster for this audit instead requires two different reported callers, one supplied type and click count per caller that recur in both recordings, and different click counts across callers. Each unordered caller combination and form choice on a recording pair supplies one quartet. Unassigned calls may enter the exact recording, type and count cell to which they match. A known assignment stays fixed.

| Date | Typed known calls | Typed unknown calls | Eligible pairs | Quartets | Strict agreements | Eligible unknown calls | Pair mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005-02-07 | 30 | 0 | 1 | 1 | 1 | 0 | 100.00% |
| 2008-05-03 | 96 | 0 | 0 | 0 | 0 | 0 | — |
| 2009-01-31 | 98 | 9 | 0 | 0 | 0 | 0 | — |
| 2010-01-24 | 50 | 0 | 0 | 0 | 0 | 0 | — |
| 2010-02-02 | 49 | 12 | 1 | 1 | 1 | 0 | 100.00% |
| 2010-02-12 | 192 | 13 | 6 | 18 | 7 | 0 | 33.33% |
| 2010-03-04 | 118 | 168 | 0 | 0 | 0 | 0 | — |

Among 894 rows, 633 had usable types and known IDs, 202 had usable types and unknown IDs, 49 lacked a usable type, and 10 typed rows had other caller labels such as composites. All rows on the seven dates passed the metadata, gap and duplicate-vector screen. Four dates supplied no quartets, including the one with 168 typed unknowns. The three dates on the fixed roster held 25 typed unknowns. All 25 were outside the eligible recording, type and count cells. There were no ties and no reversal assignments. The 11 disagreements also stay unchanged.

| Weights | Known IDs | Outer bounds | Lowest attained | Omit 2010-02-12 |
| --- | ---: | ---: | ---: | ---: |
| Equal dates | 77.78% | 77.78–77.78% | 77.78% | 100.00% |
| Equal pairs | 50.00% | 50.00–50.00% | 50.00% | 100.00% |
| Equal quartets | 45.00% | 45.00–45.00% | 45.00% | 100.00% |

The omitted date supplied 18 of 20 quartets and all 11 rank disagreements. The two remaining dates each supplied one quartet. Omitting either single-quartet date instead gives 66.67% by date and 8/19 (42.11%) pooled. The four date omissions outside the roster leave the estimates unchanged. The outer bounds describe assignment uncertainty over this catalogue. They are not sampling intervals, and different quartets can reuse the same cells.

## Replay

Use Python 3.11+ and the original [S82R Results.xlsx](../../SOURCES.md#s82r-recording-identifiers) from Diamant, Gruber, Gero and Beguš (2026), Project CETI, with field collection and attribution by DSWP. Both programs verify its frozen SHA-256. The checker uses openpyxl, verified with version 3.1.5. From the repository root, run:

```sh
python -I experiments/recheck-role-rank-attribution/score.py /path/to/Results.xlsx
python -I experiments/recheck-role-rank-attribution/check.py /path/to/Results.xlsx
```

Both programs emit identical aggregate JSON, including 20 choices, eight pairs, three eligible dates, `date: "7/9"`, `pair: "1/2"`, and `pooled: "9/20"` in all four primary panels. The checker rebuilds quartets by indexing recordings within caller and form, and computes bounds from counts at ordered span thresholds. Codex wrote and ran both implementations. After scoring, a synthetic check confirmed that two individually reversible quartets could only reach 50% agreement jointly when the same unknown row was needed to reverse either. Exhaustive subset enumeration also reproduced the bounds on small artificial cells. Those diagnostics used no additional whale data. The scorer's optional `--cases` emits private source locators and should be kept outside the repository.

The seven dates are reused. Distinct codes are catalogue attributions, and no calibrated common clock or independently localized callers were available. A decisive attribution check needs continuously marked recordings of repeated fixed-form calls, blind marks, calibrated clocks and independent caller assignments. Undetected calls and errors in existing labels remain outside this audit.
