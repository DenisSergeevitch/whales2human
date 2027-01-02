# The first four peaks seldom allow a balanced partition

Local follow-up to wholebudget. [Plan d5c38049e](id-fourrecover-plan.md) · [Code](id_fourrecover.py) · [Seconds](id-fourrecover-seconds.csv) · [Files and date omissions](id-fourrecover-summary.csv)

**Only 13 of 419 Remote and 4 of 444 S04 raw proposals could recover
two marks per row using the strongest four.** Even on seconds with
exactly two rows and four uniquely matched leading peaks, the marks
were usually unbalanced. The result limits a four-peak input strategy
before any classification of waveforms.

| Panel, pool | ≥4 picks | Seconds by row count 0 / 1 / 2 / >2 | ≥1 unmatched among four | Four clean and two rows | Strict 2+2 | Oracle 2+2 | Strict gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| Remote raw |419|33 / 244 / 135 / 7|179|102|13|62|49|
| Remote gated |412|27 / 252 / 126 / 7|162|99|12|56|44|
| S04 raw |444|26 / 260 / 150 / 8|166|100|4|44|40|
| S04 gated |401|29 / 233 / 131 / 8|121|97|3|35|32|

Of 228 Remote / 155 S04 seconds with at least two marks on both
of exactly two rows, 118 / 37 received fewer than four raw picks and
123 / 53 fewer than four gated picks. Unmatched counts overlap the
row-count categories. Among clean leading fours on two-row seconds,
89 / 96 raw and 87 / 94 gated fours used an imbalanced row count.

Use wholebudget height prefixes for every complete second, with no
further filtering. Strict requires exactly two rows in the second
and two distinct marks on each, nearest within ±2 ms with no tied
nearest distances. The oracle can choose any four within the same
issued prefix. Peak separation >10 ms prevents shared matches.
Two raw and one gated Remote leading fours contained nearest ties.
Allowing any match in tolerance increases the Remote raw oracle to
63, consistent with fractional credit in wholebudget. No other strict
count changes. Also allowing additional rows elsewhere in the second
gives optimistic first-four counts 14 / 4 raw and 13 / 3 gated,
leaving 405 / 440 and 399 / 398 proposals incompatible even then.
Optimistic any-four counts under that reading are 66 / 46 and 58 / 37.

Across date-group omissions strict raw first-four rates ranged from
2.21–3.26% Remote and 0.60–1.79% S04, versus oracle ranges
12.73–15.59% and 7.14–10.84%. Gated first-four ranges were
1.97–3.18% and 0.65–1.05%. The same recordings have been reused,
Remote includes filename proxies, and S04 has two dates. A row is
an annotation unit. Failure here cannot establish the number of
animals, or whether unmarked peaks were real clicks.

## Replay

From the same checkout, follow the [wholebudget replay](id-wholebudget.md)
for audio and worksheets. The script checks the saved table digest,
rebuilds peaks and validates k and hit counts. Exhaustive checks of
4096 patterns with four peaks and three possible labels confirmed the
feasibility predicate against direct enumeration.

```bash
python3 -IB experiments/id_fourrecover.py ../inputs experiments/id-wholebudget-seconds.csv
git diff --exit-code -- experiments/id-fourrecover-*.csv
```
