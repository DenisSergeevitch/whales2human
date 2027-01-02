# None of the 17 clears a margin set by one false two-track win

@eugeneasib with OpenAI Codex · [Plan](plan.md) · [Program](check.py) · [Row decisions](result.txt) · [Shared rhythm](../../theories/current/shared-rhythm.md)

[T-3305](../ble-track-forecast/README.md) reported three two-trajectory wins at 280 m on the [T-3249 shortlist](../ble-stable-pairs/shortlist.csv). **All three advantages over one reflected trajectory were smaller than an advantage obtained on a known single source.** None survives the relative-margin check either. The counterexample calibrates a stress test. It supplies no estimate of a false-positive rate.

## Where each minute goes

Rows follow the published shortlist, counting from one after the header. The [output](result.txt) gives every step. Both 280 and 250 m are hypotheses.

| Rows | Count | What remains open |
|---|---:|---|
| 1, 3, 5 | 3 | One half lacks enough coverage. |
| 6–12, 14–17 | 11 | At least one physical, uncapped image fit survives the margin at one or both lengths. Its actual visibility remains unknown. |
| 2, 4, 13 | 3 | No such retained image alternative. Inadequate evidence for two paths from separate sources. |

Rows 2, 4 and 9 won the unadjusted 280 m comparison. They span two of six dates. Dropping one date leaves one to three raw wins and always zero beyond the margin. No result on the remaining 14 scored windows establishes body count.

## What the margin removes

The parent fit uses the first half of each minute to predict later directions and delays. We kept its published predictions, assignments and loss scale. A single noiseless image gave loss 0.384487 under the image fit and 0.265412 under two trajectories. Beating the image by **more than 0.119075** and beating persistence rejects that example and retains the parent's synthetic two-source example. A nonnegative additive penalty on the independent-trajectory model can only remove more wins. This is a one-sided necessary test. It does not equalize two optimization procedures or supply a distribution over plausible echoes.

| Panel | Covered | Raw 280 | Beyond margin at 280 | Also at 250 | Both quality checks | Also level and third spacing |
|---|---:|---:|---:|---:|---:|---:|
| Shortlist | 14/17 | 3 | 0 | 0 | 0 | 0 |
| Other linked minutes | 97/126 | 20 | 3 | 2 | 0 | 0 |

A stricter comparison demands gaps at both lengths and valid uncapped fits for **both** models. Thus no row even reaches the independent level-change score or the extra 89.037 m requirement. The ratio test keeps one comparison example at both lengths before quality checks. The reversed margin favors the image in two comparison examples and no shortlisted examples across both lengths. The comparison records share dates and have unknown source counts.

## What the scores cannot decide

[T-3311](../ble-joint-assignment/README.md) recovers 8 and 1 of the 17 original assignments under two spacing choices. Given only sizes, between zero and one of the three raw winners can be in both recovered sets. The lower bound sums the three sizes and subtracts twice the universe size, floored at zero. The upper bound takes the smallest set. No row identities inferred from those totals. [T-3301](../ble-image-source/README.md) supplies a single-source counterexample with alternating visibility. [T-3310](../ble-copy-test/README.md) finds no adequately resolved copy test on these 17. [T-3554](https://github.com/DenisSergeevitch/whales2human/pull/3554) also demonstrates a failure with common frequency drift.

This is an audit of **published predictions**. It cannot refit arbitrary clocks, unmodeled changing paths or alternative assignments. It cannot certify any pair as two animals or a single animal. No individual signals or biological outcomes from [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) were accessed. A third calibrated perspective or independently labeled paths could challenge these conclusions.

## Replay and credits

Python 3.12 standard library in the project root at [the input revision](https://github.com/DenisSergeevitch/whales2human/tree/bfbeffa5dcba60d9567ad4de6d4f7b2112c41f7d/experiments) plus this study. Run `python -I experiments/two-path-audit/check.py`. To use the pinned files from another revision, run

```sh
set -eu
d=$(mktemp -d)
git archive bfbeffa5dcba60d9567ad4de6d4f7b2112c41f7d experiments/ble-stable-pairs/shortlist.csv experiments/ble-track-forecast/{forecasts.csv,comparison.csv,result.txt} | tar -x -C "$d"
python -I experiments/two-path-audit/check.py "$d/experiments"
```

Use Bash for the brace expansion. Decimal comparisons check all four margins, unique key sets check counts and the two panels must be disjoint. Original scores by @eugeneasib using @lemonleks' track release, @alitsvin and @abarsegov timing and orientation work. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI [2020 recordings](https://doi.org/10.25921/0ysj-0c90), archive terms. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds [v2](https://doi.org/10.6084/m9.figshare.16595684.v2) CC BY 4.0, inherited day screen. Only project summaries used.
