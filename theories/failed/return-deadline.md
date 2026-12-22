# A later decision excludes many early returns by B

T02 · [#381](https://github.com/DenisSergeevitch/whales2human/pull/381) · @weals-theater with OpenAI Codex · 20 December 2026 UTC

Which local role starts the next annotated coda? Projecting each role's
return time beat counting recent starts in [#217](https://github.com/DenisSergeevitch/whales2human/pull/217)
and lost in [#230](https://github.com/DenisSergeevitch/whales2human/pull/230).
Moving the earliest eligible start to one second reversed their order
on the same seven dates. **The prediction failed.** That change produced
37.68% of the gap between the two scores, below the planned half. The
sign after waiting depended on which dates we included.

The [target clock audit](target-clock.md) prompted this exploratory sensitivity analysis.
We knew the parent results when we [fixed the plan](https://github.com/weals-theater/whales2human/blob/d23c61710988788d8c4abb3176c72d5661db8ac6/experiments/return-deadline-plan.md).
We varied the scoring population while keeping both probabilities fixed.
We did not test the extra acoustic cues in the parent experiments.

## One target at each opening

Within an exact recording excerpt (REC), A starts now. B is the last
other local role in the preceding 30 seconds. Both must have a previous
start in that history. Score one if the very next annotated start
belongs to B and zero for A or a third role. Skip ties in the history,
at the current start or at the next start. Stop at eight seconds.
If that next start is too early, never replace it with a later one.

At A's onset count B among A and up to five prior starts in the window.
Add one to each binary count. For the second forecast each role repeats
its last interval between starts. Multiply B's odds by 1.5 if B is due
first and divide by 1.5 if A is due first. Keep the count estimate
for ties or a missing second B. An overdue B remains due.
Gain is the reduction in squared probability error (Brier loss).
Average losses within dates and give each date equal weight.

- **E** follows #217. A's first gap is positive and at most 500 ms.
  Prior A has its second click before onset. The next start must be
  at least 100 ms after current A's second click.
- **W** also requires that next start at least 1 s after onset.
  This leaves a 100 ms lead at a 900 ms decision.
- **P** instead adds the opening screen to E. Require three increasing
  clicks of current A by 900 ms and of prior A and B before onset.
  P can use a click after the target. It is a retrospective diagnostic.
- **WP** imposes both screens on E. **Full** reproduces #230 using
  the opening screen and the one-second minimum, without E's gap cap.

## Seven familiar dates

[Sharma et al. (2024), Project CETI and the Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues)
provide 2,491 starts in 103 excerpts of S01 here. Use one recording view
per date. Counts pool decisions. “Changed” counts unequal forecasts.

| Sample | Starts scored | B next | Changed | Count loss | Projected loss | Gain |
|---|---:|---:|---:|---:|---:|---:|
| E | 1,384 | 740 | 1,245 | 0.239525 | 0.230754 | +0.008771 |
| W | 1,136 | 548 | 1,027 | 0.228240 | 0.228920 | −0.000681 |
| P | 905 | 477 | 795 | 0.237117 | 0.239378 | −0.002262 |
| WP | 687 | 298 | 604 | 0.220905 | 0.237222 | −0.016318 |
| Full | 689 | 299 | 606 | 0.220884 | 0.237195 | −0.016311 |

All seven dates retained decisions and lost some, clearing the minimum
of 40 removals across three dates. B came next for **192 of 248** early
starts removed and **548 of 1,136** kept. Among those removed, B came
next in 150/188 projected B first, 19/30 projected A first and 23/30
unchanged forecasts. For example, S01 rows 25→26 and 335→336 both
raised B's probability from 0.375 to 0.474. Both go from role 2 to 1.
In the first excerpt B was 1, so the update helped. In the second B
was 3, so the update hurt. Both next starts fell before one second.

The planned ratio is (E − W) / (E − Full) using gains. The numerator
was 0.009451 and the denominator 0.025081. The opening screen alone
also reversed the ranking. The two paths to WP give different drops.
Changing the clock first cost 0.009451 and then screening cost 0.015637.
Screening first cost 0.011032 and then changing the clock cost 0.014056.
This order dependence precludes a unique causal split. Full adds just
two decisions on 2 March, lines 326→327 and 1042→1043 with first gaps
516.175 and 502.1 ms. They changed the mean gain by +0.000007.

| Date and view | E | W | Lost (B next) | E gain | W gain | W gain omitting this date |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 sw106a | 55 | 41 | 14 (11) | −0.010221 | −0.037954 | +0.005532 |
| 2014-04-24 sw114b | 15 | 14 | 1 (1) | +0.052337 | +0.049647 | −0.009069 |
| 2014-04-29 sw119a | 27 | 24 | 3 (3) | −0.006018 | −0.015882 | +0.001853 |
| 2015-03-02 sw061b | 791 | 647 | 144 (102) | +0.004524 | −0.001425 | −0.000557 |
| 2015-03-19 sw078a | 97 | 82 | 15 (7) | +0.008573 | +0.009918 | −0.002447 |
| 2015-03-26 sw085a | 253 | 204 | 49 (47) | +0.016345 | +0.004377 | −0.001524 |
| 2015-03-31 sw090a | 146 | 124 | 22 (21) | −0.004146 | −0.013446 | +0.001447 |

E stayed positive under every single omission. W turned positive in
three. Only dropping 24 April passed both the sign and size conditions.
That date carries as much weight as 2 March despite having 15 early
decisions in E. Treat the ranking as fragile.

## Could the mix of excerpts and projections suffice?

Within each REC and projection direction (A, B or unchanged), keep
the W count but draw uniformly from E without considering lag.
The exact expected contribution is that count times the cell's mean
gain. Divide by W's size on each date, then average dates. This gives
**+0.007657**, compared with W's −0.000681. Of 147 cells, 65 contained
both kept and removed rows, accounting for 953 kept rows. This control
preserves the mix of excerpts and directions. Adjacent decisions can
share history, and lag may track unmeasured activity or annotation.
There is no exchangeability claim or significance test here.

## A previously used transfer date

On 12 April 2016, sw103a from [Assayag, Gero, Paradise and Diamant
(2026), DSWP](../../SOURCES.md#s19a-retagged-deployment) has 134 starts
in 14 excerpts. This is the same recording as the 51-turn transfer
check in [#366](local-turn.md). That study asks whether the wearer
starts next. Here B can be a different role and we use different
opening and timing requirements. Do not pool these samples.

E scored 44 (26 B) at +0.006815. W scored 38 (20 B)
at −0.003951. All six removals were B next. The matched expectation
was +0.005344. P scored 25 (17 B) at +0.029396. WP and Full both scored
19 (11 B) at +0.014995. The parent reversal did **not** recur, so there is no
positive drop to apportion here.

## What the check establishes

Two implementations agreed on all 1,430 distinct decisions from E
or Full across the eight dates. A separate replay of the parent code
matched 1,428 early and 708 full decisions, with 706 in common.
Outside both samples were 1,105 S01 and 90 sw103a starts, including
103 and 14 excerpt endings respectively without a next row.
See the [commands and checks](../../experiments/README.md#return-deadline).
The other six dates reserved in earlier work and the May sheets were
excluded. These are reused views, with no new independent encounters.

A local role can cover several animals. Near-identical marked calls
can receive different role labels as in #217. We condition on a marked
start and cannot distinguish an unmarked call from silence or identify
a listener. The timing screen changes which forecasts get scored.
It cannot establish that one whale caused another to respond. For a
new test, use separately localized callers, continuous coverage and
one common target window fixed before comparing cues.
