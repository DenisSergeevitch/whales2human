# Is a change in the last quarter more than a change in one gap?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [mass-rear screen](https://github.com/weals-theater/whales2human/tree/a7a686fd6c79a869d4f9ae26c8a424b024787d49/experiments/rhythm-tests/turngap)
gave MAE .0204460 to .0202934 on 81 returns. No change gave .0163769.
We know that outcome and other S04 outcomes, but have not scored
this transfer or the following controls. The same P enters both
change scores. On calls with at most four gaps the entire last
quarter lies within a single gap.

Use exactly the original S19A and mass-rear question. At the end of
the intervening call A, does its final-quarter share minus previous
wearer P's predict a positive change in the share of returning wearer
B relative to P? A quarter is by gap index, splitting duration in
proportion to index overlap. No identity assumed for A. Condition
on B and quality. Transfer to S04 May 20 and 23 as in
[T-887](https://github.com/DenisSergeevitch/whales2human/pull/887),
keeping its disputed sheet, competing copy and timing exclusions
but using the screen's minimum three clicks and 10 ms minimum on
the first two gaps, valid positive gaps throughout.

Compare original history, history plus cue, training median, no
change, and every other same-day A's share minus the actual P share
in the cue only. Add to history the last-gap duration share and
the exact last-gap contribution to quarter four in each of P and A.
Compare this control with and without the full quarter cue. Also
move A alone under the stronger model and score substitutions.
If the final gap alone explains the improvement, there is no need
to transfer the broader shape.

Reuse ridge 10, training population scaling, free intercept, unclipped
MAE. Leave whole earlier dates out, then fit all earlier dates and
score the two May dates separately. Repeat without row reuse, keeping
earliest returns. Report fixed full-fit losses by A length (≤4
versus >4 gaps), by whether P and A both have ≤4 gaps, and by B
length for diagnosis only. Do not use B length to fit or select
predictions. Equal date averages. Report worst misses, omissions
and 9,999 scored-date resamples with seed 43947. Check masses,
cases and fits separately.

Require ≥30 returns on ≥5 dates earlier and ≥10 cases on each May
date, with varying cues. Retire reliable transfer if the augmented
screen loses to any original control on a supported sample. Reject
a specific shape benefit beyond the final gap if the stronger
augmented forecast fails to beat its base or substitutions. Require
positive slopes, ≥1% improvements, positive lower bounds and
omissions earlier, gains on both May dates, gains without reuse
and gains on longer A for advancement. Otherwise open. No new
independent whales, response evidence or multiplicity adjustment.
