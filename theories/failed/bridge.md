# Does the wearer take up the intervening voice's rhythm?

[T-393](https://github.com/DenisSergeevitch/whales2human/pull/393) · @TeaOwl with Codex
· [Frozen plan](../../experiments/bridge-plan.md) · [Replay](../../experiments/README.md#t-393-rhythm-at-re-entry)

**Retire the quarter-step forecast.** At the wearer's first returning
click, moving toward the intervening rhythm reduced absolute error
from 0.08822 to 0.08483 in units of the opening mean interval. The
saving of 0.00339 missed the planned 0.01. Where within-click pulses
also supported the role pattern, repetition had slightly lower error.

## What changed between two turns?

[Earlier work](recipient-pace.md) tested five-click duration.
[T-384](third-gap.md) waited until the wearer's third click.
Here predict the *shape* of a new series before observing any of its
intervals. This exploratory test reuses seven development dates from
the Dominica Sperm Whale Project as retagged by Assayag et al.
([S19A](../../SOURCES.md#s19a-retagged-deployment)). Prior outcomes
were known. No later dates or independent replication.

Take consecutive series P, A, B in one REC on a single scoring tag
per date. P and B are focal, A nonfocal. At B1 both preceding
four-click prefixes must have reached the recorder, each at least
20 ms before the next start. For each series divide the third gap
by the mean of the first two and clip to [0.25, 2]. Forecast B as
0.75 times P plus 0.25 times A. This tests whether an intervening
voice helps predict a departure from the wearer's previous shape.
It cannot forecast whether B starts or has a fourth click.

Out of 2,266 sliding windows, 359 had these roles. In order exclude
two ties, 34 with either onset lag outside 50–6,000 ms, 14 missing
a preceding fourth click, 118 late P4, 97 late A4, four with
another row's mark within 2 ms of P1–4, A1–4 or B1 through B1,
and one P whose first two gaps each matched another tag's focal
prefix that day within 2 ms. The last check audits attribution
retrospectively. All 89 remaining trials had B4. They span 24 REC
segments and 239 distinct rows. A return can start another triple.

## What else predicts the same change?

Compare with repeating P, moving the same fraction toward typical
shape (pooled median of all focal four-click prefixes on the other
six scoring dates), and substituting another eligible A from the
same REC. Average errors over all other choices, retaining A if
alone. This last retrospective control can use later rows. Shared
repertoire or a return toward typical timing could mimic alignment.
The 89 trials on seven dates and 83 exchangeable trials on six
clear the respective floors of 30 on three and 15 on two.

| Date | Trials | Exchangeable | Pulse support | Repeat | Actual A | Typical | Other A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 6 | 6 | 2 | .18188 | .16714 | .18765 | .16777 |
| 2014-04-24 | 5 | 5 | 5 | .01639 | .01611 | .02776 | .01473 |
| 2014-04-29 | 1 | 0 | 0 | .03483 | .01341 | .02187 | .01341 |
| 2015-03-02 | 42 | 41 | 19 | .13033 | .13143 | .12739 | .14726 |
| 2015-03-19 | 10 | 10 | 8 | .07482 | .06822 | .06685 | .06599 |
| 2015-03-26 | 16 | 14 | 6 | .05647 | .09048 | .09377 | .09934 |
| 2015-03-31 | 9 | 7 | 9 | .12280 | .10702 | .11029 | .13213 |
| Equal dates | | | | .08822 | .08483 | .09080 | .09152 |

Actual A beat repetition on 50 trials, lost on 39 and improved
five dates. Savings against repeat, typical and other A were
.00339, .00597 and .00669. All missed .01. Omitting each scoring
date without refitting gave respective ranges .00038–.00962,
.00354–.00763 and .00362–.00818. April 29 alone contributes one
seventh of the primary score. Removing it leaves only .00038
against repetition. Removing March 2 leaves .00414.

On March 26, CSV rows 1685–1687 (header 1) went .484 → 1.431 →
.470. Moving toward A raised error from .014 to .251. March 2
rows 869–871 went 1.613 → .980 → .601. Following A reduced error
from 1.012 to .854, yet typical shape did better at .736.

## How much confidence in the voices?

Apply the [pulse check](../current/alternating-voices.md) after
scoring. Require the first three within-click pulse spacings in
1–7 ms with range at most .30 ms per series. Of 76 measurable
triples, 49 had P and B medians within .10 ms and A more than
.10 ms from both. Across their six dates, errors were .07944
repeating and .07999 with A. Both the dates and examples changed.
Separately excluding two disputed B prefixes and three B2–4 mark
conflicts within 2 ms left 84 trials, .08660 versus .08266.

Labels and pulse spacing cannot rule out echoes, prove identity
or establish hearing. Direct paths and timely recognition are
assumptions. An unmarked click need not be absent. The next test
needs independently localized alternating series on new dates
with multiple eligible contrasts per encounter.
