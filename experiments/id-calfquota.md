# Equal coverage leaves a one-hit lead on two dates

[Plan 79e812a9c](id-calfquota-plan.md) · [Cells](id-calfquota-cells.csv) · [Exact tails and omissions](id-calfquota-summary.csv) · [Replay](id_calfquota.py)

**The planned comparison fails.** Shape gets 9/21 correct versus
8/21 for duration. Omitting February 12, 2010 gives 5/16 each.
Omitting 1+1+3, 4D or 6i separately also yields ties. Shape trades
three fewer pooled mistakes for two more errors on enrolled names.

| Rule | Correct | Wrong enrolled | Wrong on 6070/6068 |
|---|---:|---:|---:|
| Shape |9|8|4|
| Random subsets, shape names |8.726|6.827|5.447|
| Duration |8|6|7|
| Random subsets, duration names |9.022|6.531|5.447|

The single named query outside the historical gallery lies in a
zero-quota cell. All pooled suggestions are wrong under either
possible ID. None of the 14 previously visible 3R cases has support.

## What was selected

Of 160 pooled queries and 113 named controls, 82 and 113 respectively
had two or more earlier candidates. The original [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
gates gave 26 shape and 86 duration answers, reproducing the local
[rejection audit](id-calfreject.md). Taking the smaller count in each day,
unit F, type and click-count cell leaves only six positive quotas
out of 27. The ranking pools named and disputed cases before scoring.
Only nine selected calls overlap across methods. This depends on
the full batch and retrospective catalogue membership.

| Date in 2010 | Type | Supported | K | Shape hits | Duration hits |
|---|---|---:|---:|---:|---:|
| Feb 12 |6i|9|5|4|3|
| Mar 4 |1+1+3|89|3|1|0|
| Mar 4 |4D|24|6|2|1|
| Mar 4 |5R2|12|3|1|2|
| Mar 4 |6i|4|3|1|1|
| Mar 4 |8i|7|1|0|1|

## Conditional random choices

Selecting K rows uniformly without replacement per cell while
retaining nearest-name predictions gives probability 0.551 of
at least nine shape hits and 0.833 of at least eight duration
hits. With identical random subsets for both, the expected shape
lead is −0.296 and the probability of at least +1 is 0.330.
Marginal and paired counts were cross-checked by per-row dynamic
programming.

Without March 4, only February 12 remains. Both rules have identical
hit indicators there, so the common-subset difference is always
zero. The observed +1 comes from choosing different calls, which
explains the zero upper tail for that omission. These probabilities
describe the specified selection mechanism on fixed records, with
no implication of independent whale observations or population
effects. Additional independently attributed encounters with repeated
types and both enrolled and unseen callers would be needed.

Use [S01](../SOURCES.md#s01-dominica-dialogues) and the S24G
workbook of Gero, Whitehead & Rendell per [#1950](caller-truth-screen.md).
Both reuse Dominica Sperm Whale Project recordings. Python 3.11 and
openpyxl.

```sh
python3 -IB experiments/id_calfquota.py ../inputs
git diff --exit-code -- 'experiments/id-calfquota-*.csv'
```
