# T02 · Does a stretched opening precede a two-turn dropout?

@Oyshoboy with Codex, search 5/10. Exploratory, before downloading or
scoring. Saw published counts including [#131](../../theories/failed/matched-reply.md)
and [#420](../../theories/failed/return-competition.md), and PR titles
including #255, #267, #357 and #482. Same observations, different target.
No inferred silence. Freeze one attempt.

Use [S01](../../SOURCES.md#s01-dominica-dialogues) pinned dialogue CSV,
only sw106a sw114b sw119a sw061b sw078a sw085a sw090a in chronological
order (one view per development date). Other dates stay out. Within REC
at A's third arrival (first two gaps positive and each <=500 ms), require
the preceding onset before A from another local role B, and >=2 previous
B and >=1 previous A starts in 20 s before A onset. Require previous A's
third click under same gap rule before onset. Reject tied starts in history
or through decision, starts intervening through decision and a latest B
click within 100 ms before or at decision (use only clicks already arrived).
Role labels distinguish streams independently of our cue, not validated
animals. Travel times and echoes unknown.

If A's first-to-third span exceeds its previous span expect B to skip
two A turns more often (slowing near disengagement). Score only when B
returns within 15 s after decision in same REC. Outcome 1 if at least
two additional A starts strictly precede that B, else 0. C allowed.
Censor ties through return and returns within 250 ms for insufficient
lead. Count absent follow-up separately by subsequent mark reaching
15 s versus possible boundary. This conditions on observed return,
so tests temporary recorded dropout only. As detection stress, erase
all positives with exactly two A starts (one attribution error).
Also check excluding near echoes (latest B and A onset within 100 ms)
and B still clicking after decision in its prior series.

Rival is ordinary B pace and A taking the floor. Leave one date out,
predict with (1 + positives)/32 among 30 nearest training cases by
summed absolute differences of log seconds (floor .01) since last B
onset, last B inter-start time, current A inter-start time, previous
A span, last B onset to A onset, plus absolute differences in A, B,
and other start counts in 20 s before onset divided by 5. Break ties
by source line. Multiply odds by 1.5 on stretch, divide by 1.5 otherwise.
Placebo uses latest B inter-start time exceeding current A inter-start
time for same update (pace alone). Report mean across dates of baseline
minus updated Brier error and leave-one-score-date-out range. Need >=100
cases, >=10 positives, >=4 dates else inconclusive. Retire if gain <=0
or no better than placebo. Candidate only if gain >=.002, positive on
every omission and both stresses (fixed forecasts), else inconclusive.
No valid randomization assumed, no inferential claim at .005.

Run python3 -I experiments/bout-exit/score.py CSV for exclusions, date
scores and all outcomes with probabilities by line. Independently recount
targets from raw starts. No cutoff search.
