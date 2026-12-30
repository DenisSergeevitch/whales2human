# Two ways to predict the third click

[T02](../current/shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory · 22 December 2026

**A rhythm forecast can look good even if the same prediction comes from two separate timing effects.** Across 59 interleaved pairs of calls, for each interval rule in the family below we can choose two timing curves that agree with it within **0.821 milliseconds on average** in both groups of recordings. Each date gets equal weight within its group. The curves use no third-click times. That number measures how closely two sets of predictions agree. The errors in predicting actual clicks were much larger.

## What could the second whale have heard?

Imagine A clicks, B starts its own call, then A and B each click again. By B's second click, did B adjust to the length of A's opening interval? Or does the time elapsed since each sound matter separately?

Call the lead of A's first click over B's first click *x*. Call its lead at the second click *y*. If the lead shrinks from 170 ms to 130 ms, A's opening interval was 40 ms longer than B's. Moving B's next interval a quarter of the way toward A adds 10 ms. Adding a quarter of the first lead and subtracting a quarter of the second gives exactly the same 10 ms. This identity holds for any pair of leads.

So we tried limiting the adjustment to 10 ms in either direction. A fixed limit can make the two predictions differ. We required room for A's second click to reach B at least 50 ms before B's second emission under [explicit direct-path and tag assumptions](../../experiments/two-offsets-scores.md#was-the-cue-available). The tags do not establish that B heard A or could react that fast.

## Did the forecast work?

Using the Dominica Sperm Whale Project's [S19A marks](../../SOURCES.md#s19a-retagged-deployment) with [S01 recording labels](../../SOURCES.md#s01-dominica-dialogues), we predicted the next wait at B's second click. We averaged absolute errors over calls within dates and gave each contributing date equal weight. Lower is better.

| Prediction | 51 earlier calls, five dates | Eight later calls, three dates |
| --- | ---: | ---: |
| Repeat B's opening | 34.64 ms | 34.52 ms |
| Quarter adjustment, no limit | 32.28 ms | 45.76 ms |
| Quarter adjustment, 10 ms limit | 32.26 ms | 39.96 ms |

The limited adjustment saved 2.38 ms earlier, only .022 ms over the unlimited version against 1 ms required. It lost to repetition on seven of eight later calls. Even moving B's second mark separately by up to 5 ms in whichever direction helps each later prediction most saves at most .775 ms against repetition on the fixed sample. Adding the adjustment to B's recent history appears to help later, but removing a single call reverses that gain. Only eight of the required 20 later calls qualified. Retire this forecast. Whether another whale's timing matters stays open.

## Why the comparison is hard

We then gave each lead its own response curve. Both curves can flatten or steepen, but cannot go backwards or change by more than a quarter of a millisecond for each millisecond of lead. Subtract the second response from the first.

For the eight later pairs alone those curves match the 10 ms rule exactly, failing the planned test for separation. In a further comparison for the 10 ms rule we found **one pair of curves** that matches its adjustments within .741 ms on average on both groups of dates. A [further calculation](../../experiments/two-offsets-bound.md) covers every symmetric pull that starts at most a quarter of the way toward A and stays constant or diminishes in slope as the gap difference grows. For each pull, a pair works on both groups within .821 ms. Whatever the actual third clicks, their mean absolute errors must then be within .821 ms too.

The curves can use the full set of starting times. They cannot see the outcomes. This shows a limit on distinguishing explanations using these particular observations. It gives no guarantee for a predictor trained on earlier calls and applied to new ones, or for every date separately. Two linear responses summed before a shared limit can even reproduce the proposed rule exactly.

**What would help?** Look for [four combinations of early and late leads](../../experiments/two-offsets-bound.md#which-recordings-would-help) in comparable situations, on independent encounters with localized callers. A balanced example separates the predicted adjustments by 5 ms on average. Repeating the most common combinations need not help.

[First plan](../../experiments/two-offsets-plan.md) · [Scores, prior work and controls](../../experiments/two-offsets-scores.md) · [Proof and sampling example](../../experiments/two-offsets-bound.md) · [Replay](../../experiments/README.md#two-offsets)
