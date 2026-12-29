# Nearby alternatives weaken the order advantage

The [local check](local-plan.md) fails in both windows. Centred credit stays above 0.5 under all omissions. The advantage over reversal changes sign only when sw133 is removed. That date supplies 18 queries with a +0.194444 advantage in both windows. On sw119 the advantage switches from positive against all alternatives to negative against the nearest.

| Partner start gap | Issued / 615 | Centred | Reversed | Gain | Gain against all rivals on same queries | Gain omitting one date |
|---|---:|---:|---:|---:|---:|---:|
| <10 s |570|0.591953|0.577319|0.014633|0.031846|−0.030319 to +0.049542|
| <60 s |603|0.562284|0.539067|0.023216|0.042227|−0.019591 to +0.060270|
| Any |615|0.560561|0.536696|0.023865|0.043102|−0.018780 to +0.061081|

Of 642 opportunities, 27 had no primary alternative. Both windows retain five dates and 12 directed tag pairs. No start time was missing, no nearest choice tied and no start gap was zero. [All scores](local.csv) average queries within directed tag pairs, then pairs within dates and dates equally. The windows are nested. Conditioning on the true partner's timing and mean prevents blind use. Time proximity can change the mix of sources and recording conditions, so this test cannot identify why the advantage shrank.

Run `python3 -IB experiments/ipi-trace/local.py S19A.csv` using [Assayag et al.'s S19A table](../../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project. The [script](local.py) reuses [primary filtering](trace.py) and [@lemonleks's pair list](../../tools/coda-pairs.md). An optional second argument selects the path to trace.py.
