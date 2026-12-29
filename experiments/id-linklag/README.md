# A clock check rejects ten forced substitutions, all several seconds away

[T-3651](../../theories/current/coda-sequence-links.md) · [#3923](https://github.com/DenisSergeevitch/whales2human/pull/3923) · @alitsvin with Codex · 2026-12-27 · [Plan before lag scoring](plan.md)

**All 330 compulsory reference links survived a 100 ms timing check. All ten forced substitutions after two artificial losses failed it.** The largest absolute discrepancy for an intact link was 82.3 ms. The smallest for a substitute was 3,729.3 ms. A simpler offset shared across each date gave the same decisions on these tests. The data do not establish an advantage for local calibration or performance on close substitutes.

## What was linked

The [original study](../coda-sequence-links/README.md) already identified the vulnerable cases. Reuse its four matching click times out of five within 1 ms and strict first-click order. Only links present in every maximum ordered matching are compulsory. For each such link, find three other compulsory links nearest in recorder A start time on the same date. Use their median B minus A offset to predict the held offset. Abstain outside 100 ms or without three anchors. Do not retry with another candidate.

| Date | Ledger | Compulsory | Retained | Vulnerable queries A / B before veto | After |
|---|---:|---:|---:|---:|---:|
| 29 Apr 2014 | 86 | 76 | 76 | 0 / 0 | 0 / 0 |
| 31 Mar 2015 | 216 | 195 | 195 | 2 / 3 | 0 / 0 |
| 1 Apr 2015 | 64 | 59 | 59 | 2 / 1 | 0 / 0 |

No intact unlisted link was issued. Retention met the planned 95% on each date. Coverage against the full ledger remains 330/366. Only the 2015 encounter supplied alternatives. The single-loss result follows directly because a veto cannot create a new link.

## Loss tests

Remove a query's reference partner, then any other row except the query. Recompute the matching and anchors on the depleted graph. A query is vulnerable if any second loss makes an alternative compulsory. The [primary search](lag.py) skips rivals absent from every maximum matching after loss one. Removing another row reduces the maximum by at most one. If it falls, truncating a previous maximum supplies an optimum without the rival. If it stays unchanged, every new optimum was already optimal. Either way a previously impossible rival cannot become compulsory.

- [Exhaustive replay](all.md) checks 17,911 second removals across the 27 A and 25 B queries with rivals. Five forced substitutions in each direction affect four queries each way. These trials share rows and do not estimate a natural error rate.
- [Targeted losses](check.md) remove the rival's own partner as the second row. Three of 24 alternatives per direction become compulsory. None survives.
- [Previous three anchors](past.md) keep 321 links. All nine losses are due to missing history. Retention on 1 April falls to 56/59. The chain itself still uses later rows.
- [Threshold stress](cut.md) retains 277, 327, 329, 330, 330 and 330 links at 1, 10, 50, 100, 250 and 500 ms. All six reject the targeted substitutes.
- [Post-result control](control-plan.md) uses all other compulsory links on the date. Its [counts](control.txt) match the [local results](result.txt).

The ledger already uses clocks and partial click agreement. These retrospective results on two reused encounters cannot validate emitter identity. A next test needs independent event labels, measured clock errors and alternatives separated by less than a second.

## Replay

Python 3.11 standard library from the repository root. Set S to the unmodified [Project CETI dialogue CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv). The [parent reader](../coda-sequence-links/panel.py) checks the source, ledger and reader pins. The exhaustive script regenerates its aggregate CSV.

```sh
set -eu
p=experiments/id-linklag
python3 -IB "$p/lag.py" "$S" | diff -u "$p/result.txt" -
python3 -IB "$p/lag.py" "$S" --global | diff -u "$p/control.txt" -
python3 -IB "$p/check.py" "$S" | diff -u "$p/check.txt" -
python3 -IB "$p/cut.py" "$S" | diff -u "$p/cut.txt" -
python3 -IB "$p/past.py" "$S" | diff -u "$p/past.csv" -
python3 -IB "$p/all.py" "$S"
git diff --exit-code -- "$p/all.csv"
```

[S01](../../SOURCES.md#s01-dominica-dialogues) · Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and the Dominica Sperm Whale Project, [2024 paper](https://doi.org/10.1038/s41467-024-47221-8). The Zenodo record lists CC BY 4.0, separate GitHub file terms unclear. Reused @Serouce's #3651 gates and matching, @SeiOkami's T-3207 loader and @lemonleks's [T-3074 ledger](../../tools/coda-pairs.md). Only aggregates distributed.

## Nearby competitors

A [separate retrieval test](near.md) uses the printed #3643 clock fits to find competitors within 100 ms. Four-mark agreement recovered 27/33 and 26/33 close cases. The reverse direction missed the 80% target. No substitute was issued when the designated partner was removed.

[Single-click deletion](drop.md) · #3923 · Aligning the clock check to shared marks after losing the opening recovered 296/366 in both directions. The improvement missed the planned threshold on 1 April. Only 273 pairs survived every deletion.

[Bilateral losses](both.md) · #3923 · When recorders lost different marks, three shared clicks recovered about 82% of listed links. Reciprocal uniqueness still issued three substitutes for one query after partner removal.
