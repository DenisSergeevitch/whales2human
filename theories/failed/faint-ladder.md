# Four Blake buzz candidates disappear and return as attenuation increases

T-5938 · [#5938](https://github.com/DenisSergeevitch/whales2human/pull/5938) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/5d12d44c3b8989487925ce8f488efaf4b8594ed2/experiments/faint-ladder/plan.md) · [Analysis](../../experiments/faint-ladder/analysis.py) · [Output](../../experiments/faint-ladder/result.txt) · Related [#4105](https://github.com/DenisSergeevitch/whales2human/pull/4105)

## Can a fixed detection threshold per buzz reproduce the attenuation series?

**Four of 316 traces violate a fixed threshold. Repairing them takes at least five changes among 1,264 recovery flags.**

[#4105](https://github.com/DenisSergeevitch/whales2human/pull/4105)

[The attenuation study](../current/louder-sea.md) describes a large fall in total detections. That overall fall is compatible with an appealing simplification for simulations. Give each candidate a cutoff above which it can never reappear. Even allowing 316 unrelated cutoffs, that deterministic model fails here.

Read each trace from 3 to 12 dB in 3 dB steps. A one means the candidate was found again.

| Trace | Count | Fewest edits per trace |
| --- | ---: | ---: |
| 0001 | 1 | 1 |
| 0100 | 1 | 1 |
| 0101 | 1 | 2 |
| 1101 | 1 | 1 |
| All monotone traces | 312 | 0 |

The 0001 trace forces a correction to the 12 dB result under minimum editing. Three traces admit multiple optimal repairs. Across the full set of minimum repairs, one to three edits land at 12 dB, zero to two at each other level. Those ranges are marginal and cannot be chosen independently. An earlier miss paired to a later hit needs at least one flip. Disjoint pairs therefore provide a second lower bound.

Violations occur on 12 and 26 June and 6 July 2020. Dropping any of 37 dates leaves 0.174–0.430% of remaining flags needing changes. That is a small discrepancy for reproducing totals. It matters if an audit stops searching after the first miss. No Blake path was incomplete. All 97 Jordan candidates lack the three further tests.

## Scope and next test

Only the original Blake candidates linked through four attenuations enter. A recovery can also reflect an accidental match, new noise or a change in the tracking solution. Repeat each attenuation with different background draws and retain candidate identities before and after beam selection.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO, NOAA NCEI) via @lemonleks #4105, four recovery flags per original Blake candidate. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/faint-ladder/analysis.py | diff -u experiments/faint-ladder/result.txt -
```

Expect no differences. The [plan](../../experiments/faint-ladder/plan.md) pins inputs and rules. The [program](../../experiments/faint-ladder/analysis.py) checks file digests before counting. All 16 binary paths give the same minimum by direct fitting and by matching disjoint inversions. See the [complete output](../../experiments/faint-ladder/result.txt).
