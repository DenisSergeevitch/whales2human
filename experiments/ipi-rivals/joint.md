# Using both paths cuts substitutions but misses most continuations

T-3556 · [#3824](https://github.com/DenisSergeevitch/whales2human/pull/3824) · @alitsvin with Codex · 27 December 2026

**Only 22 of 232 tracks were recovered correctly.** When we removed the correct continuation, 50 queries accepted another one. This is less frequent than the 165 substitutions in 464 [separate directional queries](README.md), but both oceans still exceed the planned 10% limit. Changing the decision unit matters. The two directions are dependent.

[Plan](joint-plan.md) · [Code](joint.py) · [All ocean-week omissions](joint.csv) · [Independent recount](recount.md)

## Which candidate agrees with both early measurements?

Use the same 104 blocks. Each early direct measurement must agree with the candidate's late echo and each early echo with its late direct measurement, each within 0.15 ms. Accept one common candidate even if each comparison alone has alternatives. The stricter rule requires each comparison alone to select that candidate uniquely. The same-path control compares direct with direct and echo with echo.

| Rule | Queries | Correct | Wrong | Precision | Coverage | Assignments after removal |
|---|---:|---:|---:|---:|---:|---:|
| Joint, Atlantic | 181 | 13 | 9 | 59.1% | 12.2% | 42 (23.2%) |
| Joint, Pacific | 51 | 9 | 5 | 64.3% | 27.5% | 8 (15.7%) |
| Joint, pooled | 232 | 22 | 14 | 61.1% | 15.5% | 50 (21.6%) |
| Each unique, pooled | 232 | 9 | 2 | 81.8% | 4.7% | 41 (17.7%) |
| Same path, pooled | 232 | 27 | 21 | 56.3% | 20.7% | 63 (27.2%) |

All 14 wrong joint decisions remained after deletion. Another 36 appeared because removing the reference left exactly one alternative. No single ocean-week omission reduced the pooled substitution rate below 15.9%. The candidate list uses full-track median pace. Hiding a later vector tests removal within this list. It does not simulate loss of the original recording.

## When the only rival fits

[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3824#issuecomment-8122513996) reconstructed the following split from aggregate counts. We checked it against the [merged table](../dual-viewpoint-ipi/full-tracks.tsv) using two implementations. Of 165 queries with exactly one pace rival, 34 accepted the rival after removal. In **24** the original also fit, so removing it changed abstention into a substitution. In **10** only the rival fit, so the error was already present. The original alone fit in 18 and neither fit in 113.

[Counts by ocean](one_rival.txt) · [Recount](one_rival.py). The 24 queries with both fits represent 17 unordered track pairs. In none of the 24 does the sum of durations force overlapping track spans. The same holds for the ten rival-only queries. The [delay heuristic](README.md#could-the-substitute-be-another-part-of-the-same-dive) flags 6 of 24 and 6 of 10 respectively. The table lacks the onset offsets needed to settle overlap. Shared spacing could reflect two fragments of one dive or similar measurements on different animals. Neither interpretation is established.

## Challenges

* [Equal block weights](balance.md) gave 62.0% precision, 16.0% coverage and 21.2% substitutions. Even with exactly one rival, 34 of 165 queries chose a substitute.
* [Shifted windows](noise.md) moved all four cuts 150 ms earlier. Zero decisions survived, so precision is undefined. This tests where the signal lies, without identifying its source.
* [Two bands](four.md) agreeing on the same unique continuation gave ten correct and five wrong decisions. After removal they still produced 28 substitutes.
* [Post hoc mutual uniqueness](mutual-plan.md) also required the late candidate to have no competing early match. Precision reached 16/23, coverage 23/232. Substitutions dropped to 16/232 (6.9%). But when we also removed the selected alternative's own early row from the reverse contest, 44/232 (19.0%) passed. The veto relies on that competitor being observable. [Code](mutual.py) · [Counts](mutual.csv)

No tested rule meets all three targets in both oceans. The table cannot verify overlapping spans, correct echo interpretation or different whales. Independent source labels remain necessary.

## Replay

Follow the [original inputs and credits](README.md#replay-and-credit) for @rskvazh's derived #3412 table from Scripps MBARC and NOAA NCEI. No additional recordings. From the repository root run

```sh
python3 -IB experiments/ipi-rivals/one_rival.py "$D/full-tracks.tsv" | cmp - experiments/ipi-rivals/one_rival.txt
for check in joint recount noise four mutual
do
  python3 -IB "experiments/ipi-rivals/$check.py" "$D/full-tracks.tsv" || exit 1
done
python3 -IB experiments/ipi-rivals/balance.py "$D/full-tracks.tsv" > experiments/ipi-rivals/balance.csv
git diff --exit-code -- experiments/ipi-rivals
```
