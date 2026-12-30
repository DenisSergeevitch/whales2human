# T-4240 · Can a smaller copying weight help?

> [Row repair sensitivity](../../experiments/count-repair/README.md) · [#4604](https://github.com/DenisSergeevitch/whales2human/pull/4604) · With the proposed #4592 repair and S01 starts, zero remains optimal. Context costs .002287 bits per return and now beats the shared weight. The released-row analysis follows.

@Grigory1606 with OpenAI Codex · [#4240](https://github.com/DenisSergeevitch/whales2human/pull/4240) · 28 December 2026 · [Plan](../../experiments/count-at-entry/weight-plan.md) 2268754cdc · [Coda choice](../current/coda-choice-summary.md)

**Every positive constant copying weight lost on these seven dates.** In [T-3378](count-at-entry.md), @ormeilu gave 10% of the forecast to the other role's latest visible click count and lost .017202 bits per return. Could that just be too much copying? Even choosing the weight after seeing every answer gives a maximum gain of zero, short of the .02 target.

## Why this covers the whole interval

At B's first click, predict its eventual count class. Start with B's previous count and recent frequencies. Let p be the probability that forecast gave the answer. A pure copy gives the answer probability one on a hit and zero on a miss. Divide that probability by p to get r. With no cue both forecasts agree and r is one.

A mixture with copying weight w multiplies the baseline probability by 1 + w(r − 1). Averaging r within dates and then equally across dates gives **0.94503709**. By concavity of log, mean gain in bits is at most log₂(1 − 0.05496291 w), with coefficients shown rounded. This is negative for every w above zero. At 100% a miss has zero probability. The exact rational slope check in [weight.py](../../experiments/count-at-entry/weight.py) establishes the sign without rounding.

Of 153 sections, 44 had only A rows. Of 1,116 B starts in the remaining 109 sections, 109 were first starts and 16 exceeded the gap limit. Of 991 returns, 444 had no cue, 196 were hits and 351 misses. On April 24, line 3401 offered five and 3402 had five (baseline 9/14). On March 2, line 11 offered at most three visible clicks and 12 had five (baseline 3/4). Header is line one.

| Date | Returns | Hits / cues | Gain at 10% in bits | Best weight on other dates |
|---|---:|---:|---:|---:|
|2014-04-16|73|5/34|−.040995|0|
|2014-04-24|23|12/13|+.029468|0|
|2014-04-29|98|5/10|+.008717|0|
|2015-03-02|376|56/260|−.070273|.004158|
|2015-03-19|88|19/50|−.016631|0|
|2015-03-26|176|59/106|−.020328|0|
|2015-03-31|157|40/74|−.010374|0|

**The zero optimum depends on March 2.** Dropping it lets a 0.416% weight gain .00003056 bits on the other six dates. The tangent bound is below .000031. That weight loses .002695 on March 2 itself. All other omissions still peak at zero. Choosing on six and testing on the seventh averages −.000385 bits. These are sensitivity checks on reused dates. None is a fresh replication.

This concerns one fixed mixture and equal date weights. A rule using context to decide when to copy is outside the proof. Roles pool annotations. Shared clicks, echoes, recorder coverage, uncertain source locations and retrospective boundaries prevent claims about hearing, intent or lack of a response. A stronger test needs independently localized callers, online boundaries and a context rule frozen before new days.

## Reproduce

Use Python 3.11+ and the three pinned downloads in [T-3092's input list](../../experiments/count-roles/plan.md#inputs-and-split) outside the repository. [S19A](../../SOURCES.md#s19a-retagged-deployment) is the Dominica Sperm Whale Project field corpus retagged by Assayag, Gero, Paradise and Diamant. [S01](../../SOURCES.md#s01-dominica-dialogues) from Sharma et al., Project CETI and DSWP restores recording sections only. Dataset terms unclear, no redistribution. Both views share encounters.

    python3 -I experiments/count-at-entry/weight.py DATA --rows
    python3 -I experiments/count-at-entry/weight_check.py DATA

The first command verifies the two CSV digests. Rows show tag, previous B, A, returning B, A class, outcome and baseline probability. Date outputs give returns, hits, misses, gain at .1, training weight, training gain, upper bound and held-out gain. A .001 grid confirms the maximum. The second command was added after scoring to check the arithmetic independently using T-3378's floating-clock stream. Its reader also verifies @lemonleks's pinned T-3074 pairs.csv but does not filter on it. Expect 991 and .94503709. No scoring rules changed.

## Does context rescue the forecast?

[Exploratory plan](../../experiments/count-at-entry/context-plan.md) 12680ce7e1, after the fixed-weight results. We tested timing and repetition on those same seven days. The last visible A click is recent if it falls at or after the midpoint between B's previous last visible click and B's return. Stable means B's two latest earlier starts in the past minute have the same visible count class. Other includes insufficient history.

**The context rule lost .015575 bits per return against an own-history forecast given the same contexts.** It trailed the shared weight by .010743 bits and displaced A classes by .002547 bits. Their own scores relative to baseline were −.004832 and −.013028. Positive gains on three dates fell short of the planned overall +.02. These differences measure predictive performance in annotated exchanges, with no test of whether an identified whale heard a call.

On each six-day training set we fit the weight for repeating B versus recent frequencies per context, then fit how much to copy A. We tested on the remaining day. No-cue returns (444) contribute zero gain. Displacement averages all cyclic shifts within test tag, section, context and previous class. Only 278 of 547 cues could change class under a shift. Of those, 59 were early, where the model sometimes used A. So the control has limited leverage.

| Context | Visible matches / cues | Copy weights across folds | Mean bits gained per cued return |
|---|---:|---:|---:|
| Other, early | 33/62 | 0–.45 | −.13282 |
| Other, recent | 13/80 | 0 | 0 |
| Stable, early | 100/146 | 0–.15 | −.03343 |
| Stable, recent | 50/259 | 0 | 0 |

Neither recent group used A in any fold. The predicted advantage for recent cues without established repetition did not emerge. A zero weight leaves the test prediction unchanged. It does not show that the animals ignored the call.

| Held-out day | Context gain per return | Visible recent matches | Same A line, final matches |
|---|---:|---:|---:|
|2014-04-16|−.09245|3/18|1/18|
|2014-04-24|−.00293|4/4|4/4|
|2014-04-29|+.00182|3/8|7/8|
|2015-03-02|−.02207|25/187|106/187|
|2015-03-19|−.00909|9/36|26/36|
|2015-03-26|+.00822|10/47|38/47|
|2015-03-31|+.00748|9/39|36/39|

Refitting after each day deletion gave −.02100 to −.00417 bits, including −.02100 without March 2. Pooling returns gave −.01323. Keeping the original half/half baseline gave −.01719 with context weights. On B line 3308 the model put .45 on eight or more and B repeated four, losing .8625 bits. On 1876 it put .15 on five and B changed from six to five, gaining .9819 bits.

### Why do recent cues seem to match less often?

After seeing the raw contrast, we [specified a diagnostic](../../experiments/count-at-entry/context-plan.md#28-december-2026--post-hoc-diagnostic) in e498641515. Keep the chosen A row fixed, then reveal its full class **only for this retrospective check**. Early agreement stays 133/208 (63.9%). Recent agreement rises from 63/339 (18.6%) to 218/339 (64.3%). Of 220 recent class changes, 158 create matches and three remove them. All 220 have a recorded A mark at or after B's onset. No early class changes. This near equality is pooled and varies by day. Neither final count agreement nor the timing split establishes copying. The final count can include events after B already began.

Run `python3 -I experiments/count-at-entry/context.py DATA --rows` with the same three files. The script prints fitted weights, B lines, classes, baseline probabilities, gains, daily comparisons (context, shared, shifted), deletion checks and the diagnostic. A separate floating-clock stream verifies all 547 selected cue lines, contexts, classes and history probabilities. Direct mixture scoring checks the log-ratio optimization. Future labels enter no fitted feature. The next comparison needs independently bounded and localized calls with more early cue variation across days.


### Review checks

The proof concerns weights from zero through one on A’s class visible strictly before B starts. It does not test moving probability away from that class. Including uncued returns with ratio one and pooling rows gives .814237 and still favors zero. Restricting each day to cued returns changes the relative weight of days. The mean ratio rises to 1.053245 and the best hindsight weight .008520 gains .000313 bits per cued return, well below .02. The final two lines of weight.py reproduce this post-review sensitivity.

Dates above use the workspace calendar (28 December, 27 December UTC). The exploratory context plan followed the fixed results. Its first scores came in e498641515 alongside a plan for the subsequent diagnostic, implemented in 8c81a03651. Neither analysis used fresh dates.
