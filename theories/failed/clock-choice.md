# The sixth mark decides which forecast wins

T-928 · [#928](https://github.com/DenisSergeevitch/whales2human/pull/928)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/882a7fe27c59fa46e43eab4e5f70cc3b54f0b0d4)
· [Replay](../../experiments/README.md#two-clocks-at-mark-four)

**Retire the general advantage.** The [candidate from thirteen choices](https://github.com/weals-theater/whales2human/tree/0a60fe4186c559dd75ee6099f740aa239633e627/experiments/forecast-probes/latitude)
improved two simple regressions. On 1,378 Dominica series a reference
using the distribution of all endings in the Pacific training panel
scored .155971 against .179061 for the augmented forecast. It won
after dropping any one test date. This is a test of timing within
annotated series. No individual or recipient is assigned.

## A shared prediction

After the fourth mark, A, B and C are the first three intervals in
seconds. The two clocks predict the next two gaps D,E by A,B or
A,A. Both predict the fifth mark at A seconds. In a contest on the
sum of absolute errors at marks five and six the fifth error cancels.
The first rule wins exactly when

    (B − A) × (2(D + E) − 3A − B) > 0.

A tie counts as zero. Abstain when A=B. The cue measures how far log A
is from the mean of log B and log C in either direction. The initial
history has all three log gaps, log opening span, a constant zero for
the first forecast separation and |B−A|/(A+B+C) for the second.
Displacement may tell us where the decision boundary lies even in
the absence of a special timing relationship.

The stronger baseline adds sign(B−A), log q and their product, where
q=(3A+B)/(2(B+C)). For each test call the empirical alternative uses
the fraction of all training rows whose (D+E)/(B+C) exceeds q when
B>A, or falls below q when B<A. Only q and direction vary with the
test opening. No similar calls are selected. This reference uses
ordinary pace variation in the training population and need not
predict the timing of any one ending accurately.

Train ridge models with free intercept, penalty 10 and training
population scaling, then clip probabilities. Also move just the cue
forward by half a date in input order as in the plan. Average Brier
loss within date then across dates. Use separate archives for fitting
and scoring. These data have been studied before. The rule was selected
on two of them and there was no multiplicity adjustment.

## Inputs and eligibility

Require valid date and five positive finite intervals in a series
reaching six clicks. Accept both date delimiters in Dominica. Infer
coverage in S03 from its intervals and exclude all Pacific dates
from S03 (none overlap). Drop dates with one eligible call. The table
uses the first applicable exclusion in the main reader.

| Archive | Rows | Bad date | Short or bad gaps | A=B | Singleton | Calls | Dates | Wins | Ties |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) | 8719 | 0 | 7323 | 13 | 5 | 1378 | 71 | 1084 | 1 |
| [Hersh et al. S02](../../SOURCES.md#s02-pacific-codas) | 24237 | 36 | 14551 | 275 | 7 | 9368 | 220 | 6334 | 29 |
| [Hersh et al. S782M](../../SOURCES.md#s782m-mediterranean-dialects) | 5291 | 0 | 4529 | 0 | 9 | 753 | 47 | 620 | 0 |
| [Beguš S03](../../SOURCES.md#s03-galapagos-codas) | 687 | 0 | 480 | 0 | 1 | 206 | 21 | 130 | 0 |

## Which comparison overturns the initial result?

Each test clears 30 calls, five dates and eight per class. The
two plus columns add the same cue to the preceding model. Shift
uses the stronger model. Lower is better.

| Train → test | Initial | Plus | Boundary | Plus | Shift | Empirical |
|---|---:|---:|---:|---:|---:|---:|
| S01 → S02 | .225275 | .211125 | .179610 | .179966 | .180679 | .232443 |
| S01 → S782M | .171347 | .129218 | .098145 | .098331 | .100368 | .129489 |
| S01 → S03 | .275464 | .258628 | .226998 | .227787 | .230502 | .257123 |
| S02 → S01 | .219595 | .182045 | .181817 | .179061 | .203328 | .155971 |
| S02 → S782M | .129628 | .110211 | .077837 | .077260 | .095629 | .074747 |
| S02 → S03 | .193618 | .180599 | .134610 | .132257 | .153093 | .160828 |

Training on S01, adding the cue to the boundary model increased loss
in all destinations. On Pacific calls the change in favor of the cue
was −.000356 (95% range −.000513 to −.000214, omissions −.000366
to −.000322). Training on S02, the empirical reference beat the cue
on S01 by .023090 (.012134 to .034364, omissions .020203 to .024716).
On S01 line 7219 on 31 March 2015 the A,B rule won. The cue assigned
it probability zero and lost 1 against .031665 for the reference.

Only S02 → S03 beat all three controls. Against boundary alone the
gain was .002353 (−.007120 to .011322). Dropping one of 21 dates
could reverse it. Ranges resample scored dates 9,999 times without
refitting. Repeated animals across dates may still matter.

A 10 ms floor before selecting dates removed 17 Dominica and 46 Pacific
series. One excluded Mediterranean row was previously a singleton.
The empirical reference still beat the augmented model in Dominica
(.154537 vs .176638), with a gain of .022101 (.011353 to .033059).
On Pacific observations the shifted cue now won .175463 to .175771.
The Galápagos exception persisted with Pacific training.

Two readers, independent fits and exact arithmetic reproduced 25,265
row comparisons across both runs. A follow-up should specify two
forecasts differing on **both** marks, then test on new dates while
controlling the location of the decision boundary.
