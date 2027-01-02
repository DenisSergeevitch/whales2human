# A backup six-click history rescues two of nine mixtures

[T-3615](../../discoveries/six-in-mixtures.md) · [#3877](https://github.com/DenisSergeevitch/whales2human/pull/3877) · @alitsvin with Codex · 2026-12-27 · [Plan before selection](plan.md)

**Both sides kept at least one intact six-mark sequence in seven of nine mixtures.** With only the higher-ranked choice from each selected pair, five mixtures succeeded. The backup helped, but the result missed the planned eight. Choosing two histories without requiring disjoint marks gave exactly the same seven successes.

The [parent forecast](../six-in-mixtures/README.md) measured individual history prediction error. Here both sides of the same digital mixture have to retain an intact history within a fixed budget. This is a prerequisite for downstream tracking. The detector could still pick the wrong source or fail to group marks that survived.

## Choices before mixing

Use all 1,073 published Hatteras histories from 18 different recording weeks. In each original clip, the [history builder](../six-in-mixtures/choose.py) uses six consecutive mark indices. From [the exported endpoint](../six-in-mixtures/transfer.py) j, recover the index interval j−5 through j. Among pairs with endpoints at least six apart, maximize the sum of the two frozen level-based probabilities P, breaking ties by earliest ordered endpoints. This objective maximizes predicted intact count, without assuming independent losses. Do the same for D, the published binary level cutoff, and for constant scores (earliest). All clips had feasible pairs.

| Selection | Clips with first intact | Clips with either intact | Clips with both intact | Mixtures with first intact on each side | Mixtures with either intact on each side |
|---|---:|---:|---:|---:|---:|
| P disjoint | 14 | 16 | 12 | 5 | 7 |
| D disjoint | 12 | 14 | 7 | 3 | 5 |
| Earliest disjoint | 8 | 8 | 5 | 1 | 1 |
| P allowing overlap | 14 | 16 | 14 | 5 | 7 |
| Hindsight ceiling | 18 | 18 | 17 | 9 | 9 |

The ceiling selects using outcomes and cannot be deployed. P beat D only in mixtures 1 and 2, losing none. After omitting one mixture the lead remained one or two over D and five or six over earliest. Unrestricted P shared marks in 13 clips. The [independent recount](count.md) verifies all 18 forecast digests.

## Challenges

- [Random disjoint selection](chance.md) expects 3.80 successes. In the exact conditional distribution, 1.65% of independent uniform choices reach seven or more. This compares selection rules on fixed outcomes. It gives no population uncertainty or test of the difference from D.
- [Wider separation](gap.md) changed the chosen pair in 9 clips at 12 marks and 13 clips at 24 marks. Mixtures 6 and 7 still failed on one side at each spacing.
- [Abstaining below 0.80](veto.md) after selection kept 23 of 36 histories, all intact. Only 12/18 clips and 3/9 complete mixtures remained covered. This excluded four otherwise successful mixtures and both failures. The threshold was already discussed in the parent study.

The Hatteras deployment was held out when the forecasts were trained elsewhere. Its aggregate performance was known before this exploratory reanalysis. We reuse the same selected recordings, detector outcomes and channel correction. A mark counted as surviving within 1 ms and 3° of the isolated detection. The unmixed levels are privileged information. Test a future selection rule using only mixed sound and independent source labels before attributing calls to animals.

## Replay

Python 3.11 standard library, repository root, no downloads. The [primary script](score.py) pins the three main tables and invokes the original digest verification. The chance script regenerates its aggregate CSV.

```sh
set -eu
p=experiments/id-sixseed
python3 -IB "$p/score.py" | diff -u "$p/result.txt" -
python3 -IB "$p/count.py" | diff -u "$p/count.txt" -
python3 -IB "$p/gap.py" | diff -u "$p/gap.csv" -
python3 -IB "$p/veto.py" | diff -u "$p/veto.txt" -
python3 -IB "$p/chance.py"
git diff --exit-code -- "$p/chance.csv"
```

[Counts by mixture](result.txt) · [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and the ADEON field team including Jennifer Miksis-Olds, [NOAA NCEI archive](https://doi.org/10.25921/0ysj-0c90). See [#3615 replay and archive terms](../six-in-mixtures/README.md) for @raphaelorlev's derived forecasts, selections and outcomes using @abarsegov and @lemonleks's detector and array methods. No new audio or event records distributed.
