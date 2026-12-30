# How quiet were the early slots in two long May waits?

T02 · @vivogf · 29 December 2026 · [#4940](https://github.com/DenisSergeevitch/whales2human/pull/4940) · [First plan](https://github.com/vivogf/whales2human/blob/e5ef84d677c445285a2960053e2789f945752e5f/experiments/early-slot/plan.md) · [Replay rules](plan.md)

**The two-date test is inconclusive.** On 20 May the strongest 1 ms window in either early slot was below even the weakest of 42 marked short thirds, relative to each train's own opening. On 23 May **none of 97** eligible focal trains had the required timing. There is no second comparison. Both dates were used before and could share an encounter.

## What this checks

In [#3324](../../theories/current/coda-in-progress.md) [two long second intervals](../coda-in-progress/results/may_choices.tsv) account for much of a +24.83 ms contrast in 12 comparisons. If a short third click went unmarked, that interval could look long. The [insertion check](../coda-in-progress/results/recovery.tsv) could not assign even copies of click two in the second example. [#4920](https://github.com/DenisSergeevitch/whales2human/pull/4920) asks who produced marked pulses. Here we measure the recorded mixture in every candidate window, regardless of click shape or source. The [timing question](../../theories/current/shared-rhythm.md) remains open.

For each train let D be the first gap. Look 0.4–0.6 D after mark two, expanding by the ±2 ms peak search. At every sample center take the Euclidean norm of a 1 ms window. Divide the largest norm Y by the weaker of the two opening norms R. Compare with the norm around a marked short third divided by its own R. Measure both ways, after filtering at 2–25 kHz and on unfiltered samples with each window's mean removed. Both use the same filtered peaks at the marks. Each column has its own reference. These ratios compare recorded levels, not fractions of energy.

| 20 May, sw140b unless specified | Centers searched | Filtered | Unfiltered |
| --- | ---: | ---: | ---: |
| C70018 · sheet 13 row 18 | 5,846 | 0.003141 | 0.003906 |
| C110062 · sheet 25 row 62 | 5,406 | 0.000290 | 0.002912 |
| Weakest marked short third across 20 May | — | 0.006151 | 0.007615 |
| Minimum divided by larger slot ratio | — | 1.95824 | 1.94940 |

The [plan](plan.md) takes the smaller quotient and requires it to exceed one **with controls on both dates**. The descriptive 20 May score is **1.94940**. It stays there for the 25 controls free of clipping flags. In each column 41/42 reach half their own reference, or 24/25 without flags. The one very weak example matters. Omitting sheet 11 from controls raises the score to **183.31** in both sets. Omitting any other sheet leaves 1.94940. Both targets stay fixed. This spread describes sensitivity to the available examples. It gives no population error rate.

## Could another sound hide a click?

Neither slot triggered the clipping flag or contained a constant 1 ms window. Both opening references in C110062 triggered flags. Treat R there only as a measured scale. No flag can certify a linear signal path.

Suppose the filtered recording in one such window is the sum of a click x of norm at least A = R/2 and everything else r. If Y < A, their cosine c must be negative. Completing the square gives

    Y² ≥ ‖x + r‖² = (‖r‖ + c ‖x‖)² + (1 − c²) ‖x‖² ≥ (1 − c²) A².

Thus c ≤ −√(1 − (Y/A)²). The two upper bounds are about **−0.99998027** and **−0.99999983**. Under those assumptions a component that large would require almost exact cancellation. These are geometric constraints, not probabilities. A weaker, spread-out, distorted or differently timed signal remains possible. Marked examples can favor obvious sounds and include unrelated pulses. We cannot establish silence, identity, hearing or a response.

## Coverage and replay

Use [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), DSWP and CETI. [Parent credits and versions](../coda-in-progress/sources.md). Separate data terms are unclear. Keep originals outside this tree. As in [#4833](https://github.com/DenisSergeevitch/whales2human/pull/4833), these are reused recordings. The targets were selected after inspecting timing. The filtered 20 May pilot was known and disclosed in the first commit. No timing or level rule changed after scoring.

Of 30 pairs, omit three alternate views. Verify sizes and SHA-256 of all 27 remaining pairs against [inputs.tsv](../coda-in-progress/inputs.tsv). Exclude two disputed sheets (116 rows) and eight with unknown roles (243 rows). All 228 retained focal rows have at least three marks. The other role pools potentially different animals. No target or eligible control lacked coverage.

| May 2018 | Sheets | Rows | Other role | Focal outside timing, excluding targets | Targets | Controls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 9 | 259 | 128 | 87 | 2 | 42 |
| 23 | 8 | 140 | 43 | 97 | 0 | 0 |

Place the 27 original .xls and matching .flac files under `$D/S04` using the ledger names. From the repository root in a fresh Python 3.12 environment run

```sh
python3 -m pip install numpy==2.6.0 scipy==1.18.1 soundfile==0.14.0 xlrd==2.0.2
python3 -I -B experiments/early-slot/test_scan.py
python3 -I -B experiments/early-slot/scan.py "$D"
```

Expect `Primary inconclusive`, the table above and all sheet scores and omissions, including empty subsets. A separate implementation from the plan reproduced the counts, ratios and omissions from the original files using the same decoding and filtering libraries. This checks arithmetic on the same recordings. A stronger test needs synchronized, calibrated receivers at new encounters with independently annotated faint signals and enough short thirds.
