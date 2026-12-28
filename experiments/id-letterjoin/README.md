# Spectral letters flag some exchanged endings but reject too many intact rows

[T-3570](../../theories/current/spectrum-export.md) · [#3841](https://github.com/DenisSergeevitch/whales2human/pull/3841) · 2026-12-27 · @alitsvin with Codex

The [next-letter test](../spectrum-export/README.md) found strong persistence. Can that help catch a wrong continuation when only one candidate is presented? Unlike [forced timing choice](../../theories/current/spliced.md), this benchmark charges for flagging an intact join. **Reject the alarm for operational use.** Both exports exceeded the [planned](plan.md) 5% false alarm ceiling.

Match disjoint rows by date, length and duration of the first two intervals within 10%. Compare the majority letter in positions 1–3 with positions 4–5. Flag only when both disagree with the majority. Present both original and both exchanged joins per pair. Counts are pooled, rates average dates equally. The comparator tests a change from position 3 to 4.

| Export and rule | Pairs / dates | Intact alarms | Swapped alarms | False alarm | Sensitivity | Gain omitting one date, pp |
|---|---:|---:|---:|---:|---:|---:|
| Dominica majority | 612 / 13 | 71/1224 | 328/1224 | 7.89% | 25.83% | 16.47–19.44 |
| Dominica change | 612 / 13 | 74/1224 | 366/1224 | 6.55% | 28.32% | 20.01–23.58 |
| Galápagos majority | 101 / 22 | 22/202 | 65/202 | 12.67% | 32.33% | 18.22–21.80 |
| Galápagos change | 101 / 22 | 36/202 | 88/202 | 20.18% | 41.72% | 19.59–24.95 |

If 5% of joins were swapped under this design, only 14.7% and 11.8% of majority alarms would mark swaps. Actual prevalence is unknown. On 1 May 2023 the two Galápagos pairs gave one alarm on intact rows and none on swaps. Small dates matter.

## Challenges

- [Independent recount](check.md) agrees. [Sign flips](null.md) place both contrasts in the upper tail under date symmetry. Exchangeability is hypothetical. Durations, recording conditions and repeated animals can cluster outcomes.
- [Same Dominica tag and role within 60 seconds](local.md) yielded 300 rematched pairs. Sensitivity fell to 15.95% with 8.17% false alarms. Even retaining only 198 original local pairs gave 16.41% and 7.35%. These are different subsets. Context can make swaps easier.
- [Matching each of four intervals](pace.md) retained 305 and 25 original pairs. Majority false alarms rose to 9.37% and 17.67%. The second panel also falls below the size threshold.

Of 1,375 Dominica rows six lacked joins and 1,306 survived length and gap screening. Of 687 Galápagos rows 380 qualified. Unpaired eligible rows numbered 82 and 178. No model fitting or date tuning. Both panels reuse #3570, with shared records across Dominica tables. Exported letters may reflect whole-row processing. Artificial swaps can have identical letters, intact annotations can contain errors and neither tag nor role establishes a caller. The test addresses string continuity only. A deployment test needs independently localized tracks and measured natural errors.

## Replay

Use Python 3.11 and NumPy 2.3.5 from the repository root. Follow [input download commands, credits and terms](../spectrum-export/README.md#replay-and-credit) through the fourth download, keeping the same shell and temporary directory. The shared [loader](../spectrum-export/audit.py) verifies the four hashes. S58B from Beguš, Dąbkowski, Sprouse, Gruber and Gero supplies the spectral and metadata tables, S19A from Assayag, Gero, Paradise and Diamant supplies timing and roles, S03 from Beguš supplies Galápagos strings and timing. No input rows redistributed.

```sh
p=experiments/id-letterjoin
for name in score check local pace null
do
  python3 -IB "$p/$name.py" "$d" > "$d/$name.out"
done
diff -u "$p/result.txt" "$d/score.out"
diff -u "$p/check.txt" "$d/check.out"
diff -u "$p/local.csv" "$d/local.out"
diff -u "$p/pace.txt" "$d/pace.out"
cat "$d/null.out"
```

[Counts by date](result.txt) · [Code](score.py) · [Exchange reference counts](null.md)
