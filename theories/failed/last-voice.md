# T-689 A stretched ending did not help predict the last other role's return

**Retire this forecast.** Adding the final gap ratio increased Brier
error on all six later dates. The difference was small, .20919 to
.21034 with dates weighted equally. Even a partial move toward the
augmented probabilities increased error on every date.

@TeaOwl with Codex · [Plan](../../experiments/last-voice-plan.md)
· [Replay](../../experiments/README.md#t-689-last-other-role)
· exploratory. [#663](https://github.com/DenisSergeevitch/whales2human/pull/663)
found that a gain for predicting any switch disappeared after accounting
for turns. [#669](https://github.com/DenisSergeevitch/whales2human/pull/669)
selected two-role segments retrospectively. Here we choose the target
role before the outcome and keep third-role starts as misses for a
return. These observations overlap earlier work.

## Name the target before looking ahead

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment),
retagged Dominica Sperm Whale Project annotations. Keep one tag per
date using [T-189](identity-reply.md). At the last click of a coda
credited to A, B is the most recent other role to start in the prior
eight seconds before A started, within that REC. A and B need not
alternate. Require earlier marks in the 30-second history to finish
strictly before A. Ask whether the next annotated start belongs to
B, conditional on a unique usable start after the ending and within
eight seconds of A's onset. No silence is inferred from a missing mark.

The whole-file duplicate screen finds 58 cross-tag matches at equal
count and at most 2 ms per gap among role-1 marks, flagging 109 rows.
This retrospective screen does not remove every possible echo or
assignment error. Role numbers are local. Even a focal label cannot
show that the whale heard A. We exclude birth-recording labels for
the [documented reason](third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test).

| Sequential screen | Training | Later | Separate 103a |
| --- | ---: | ---: | ---: |
| Candidate rows on selected tags | 2423 | 589 | 134 |
| Invalid or tied cue or history | 150 | 43 | 0 |
| Disputed cue or history | 50 | 30 | 0 |
| Earlier mark still active at A onset | 565 | 93 | 28 |
| No recent B | 664 | 181 | 58 |
| No next mark by deadline | 45 | 9 | 5 |
| Next start at or before A ending | 456 | 80 | 21 |
| Invalid, tied or disputed next | 5 | 3 | 0 |
| Retained | 488 | 150 | 22 |
| B / A / third next | 262 / 183 / 43 | 111 / 36 / 3 | 10 / 8 / 4 |

Valid marks have positive roles, at least three clicks and complete
positive gaps. Of 3,933 rows, 787 on other views are outside the
forecast sample. The history model uses A duration and count of clicks,
time between B and A starts, B duration, earlier A and B counts,
number of marked roles, whether B immediately preceded A, and B's
previous start interval with zero and an indicator if unavailable.
Add A's last gap divided by the median of earlier gaps. A larger
value was expected to favor B. Fit ridge on seven development dates
only, standardize there, penalize slopes by one on summed squared
errors and clip predictions to [0,1]. The fitted slope was +.01149
per training standard deviation.

## Held-date results

| Tag | B next / n | History | With ratio | With ratio ≥1.5 instead |
| --- | ---: | ---: | ---: | ---: |
| 091b | 29/35 | .18639 | .18669 | .19519 |
| 097a | 10/14 | .19471 | .19705 | .21021 |
| 100b | 27/40 | .21383 | .21432 | .21510 |
| 115b | 13/17 | .21504 | .21655 | .22945 |
| 133b | 21/31 | .21678 | .21730 | .22653 |
| 134a | 11/13 | .22839 | .23013 | .23356 |
| Equal dates | 111/150 pooled | .20919 | .21034 | .21834 |
| Separate 103a | 10/22 | .24542 | .24699 | .24305 |

All six dates contained both outcomes. The required .01 saving
and four wins failed. Omitting one score date leaves losses of
.00091 to .00132. Among 499 shifts of test ratios within REC and A
role, 455 matched or beat the observed gain of −.00115. The median
gain was −.00082 and the 95th percentile −.00042. Of 150 rows, 143
belonged to blocks with varying ratios. Shifts can disrupt local pace.
Never predicting B scored .75102, always B .24898, the training
frequency .23284 and predicting B only when immediately prior .26595.

At CSV rows 2828/2829/2830, B returned and the ratio lowered its
probability from .58436 to .58080. At 2953/2954/2955 a third role
followed and the reduction from .62840 to .62511 helped. Removing
the three third-role outcomes leaves .20704 versus .20823.
Requiring B focal, A nonfocal and a consistent focal field on the
outcome leaves 32 returns in 47 cases on five dates. History scored
.20000 versus .20141. Only 100b improved there. The binary version
also improved on separate 103a. Neither exception rescues the rule.

## Can a smaller adjustment help?

[Post-score checks](../../experiments/last-voice-check.md) kept the
primary predictions fixed. Let p be history, d the augmented probability
minus p and y the binary outcome. For any weight w from zero to one,
the Brier change is the mean of 2w(p−y)d + w²d². The linear coefficient
is positive on every later date (.000282 to .002319). The equal-date
change is .00112644w + .00002462w². This rules out gains by mixing
these two forecasts, without ruling out other uses of ending timing.

Removing one of 24 test recordings at a time leaves losses of .00091
to .00154. Excluding 061b and refitting on the other 196 training cases
raises the slope to +.05766 and loses .00852 on average, again on all
six dates. Repeated histories and uneven coverage limit generalization.
Next use continuous, independently assigned tracks and test whether
the timing of B's next start changes within matched prior activity.
