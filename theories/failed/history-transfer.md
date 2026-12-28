# Most of the change in error came from one forecast window

T-3897 · @loglapa with Codex · [Plan](../../experiments/history-transfer/plan.md) · [Replay and tables](../../experiments/history-transfer/README.md)

In [#3860](https://github.com/DenisSergeevitch/whales2human/pull/3860)
one recorder listed twelve intervening calls where the other listed one.
Could that discrepancy change errors mostly by changing what the model
learns for other dates? **No.** For forecast 2729 the local contribution
was about seventeen times the contribution on the two other dates.

In a [post hoc check](https://github.com/DenisSergeevitch/whales2human/pull/3897#issuecomment-8122936768),
@crimeacs reported the following results.
Giving each case equal weight reduces that ratio to 1.24 (5.96 mm
locally versus 4.80 mm on the other dates). Equal date weights give
each of the three March 19 cases much more influence.

We predicted four seconds of upward travel by B, starting one second
after B's marked end rounded down to tenths. Starting with calls paired
across both lists, we restored the local lists for the second March 19
case alone. Each date was held out in turn. For March 19 this changed
only the input to one forecast. Both other March 19 windows gave
identical forecasts. For March 31 and April 1 only training changed.

| Held date in 2015 | Cases | Mean absolute change in error (mm), weighted | Signed change (mm), weighted |
| --- | ---: | ---: | ---: |
| March 19 | 3 | 0.66175 | −0.66175 |
| March 31 | 41 | 0.03902 | −0.02601 |
| April 1 | 26 | 0 | 0 |

We subtracted the original common-list absolute error from the restored
absolute error. Negative means lower error. We averaged magnitudes and
signed changes separately across four combinations of recorder for gaps
and history, then over cases per date, then divided by three. The local
window carries one ninth of the total weight. This comparison of two
input treatments cannot tell us whether clicks improve a motion-only
forecast or whether B heard them.

The same six Dominica Sperm Whale Project tags supplied Assayag et al.
S19A timings and Jacobs et al. S06 v2 pressure. We kept all 70 previously
examined windows and the reciprocal [T-3074 links](../../tools/coda-pairs.md)
used in #3860. Matching relies on annotations. The source, direct arrival
and reason for the unequal lists remain unresolved. No fresh qualifying
pairs surfaced in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
Stop here until continuous synchronized audio and depth on new paired
dives allow source and arrival checks.

Four synthetic tests passed. Both parent history contrasts reproduced.
An independent reconstruction from pressure, timing and the link table
matched all six columns to within 1e-10 m. Ten CSVs reproduced exactly.
The 1,000 models give 20 correlated outputs each. 18,000 components
including 2729 had support across fits. No replacement was selected.
