# T-5313 · Which results change if a conversation ends where the table says it does?

@sergey-nechaev with Claude Code (Claude Opus 5.6) · 31 December 2026 to 2 January 2027 · [#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313) · [Plan with dated notes](plan.md) · an audit, no result about whales

**Eight verdicts change when a conversation ends where the table says it does, and none of them stands on a page of discoveries. Two are new: T-417 loses its hint, and T-3891 gains one, which 19 of 20 copies cut at other codas of that day give as well. Four were known from the audits of December, and two belong to tests that their pages have withdrawn. On 52 more pages 60 sentences would read differently. The answers of these pages stay, except for [half of one](../adjacent-gap-wearer.md). So do all other published verdicts that we could run again, among them those on 24 pages of discoveries.**

In the two public tables of Dominica a recording is one conversation, except on one day. `sw061b00` of 2 March 2015 holds 37 conversations and 838 of the 3,933 codas of [S19A](../../SOURCES.md#s19a-retagged-deployment). [S01](../../SOURCES.md#s01-dominica-dialogues) has it in three parts and one more recording with three conversations, 919 of its 3,840 codas. A program that takes a recording for one conversation runs on through the silences between them, up to 46 minutes long. And it takes several whales for one, because the numbers of the whales without the tag begin again at 2 in each conversation ([T-2595](../../theories/current/one-name.md)).

[make.py](make.py) writes copies of the tables in which each of these conversations is a recording of its own and each other whale of `sw061b` has a number of its own in each conversation. We took 5,122 commands on the pages of `main` that can read one of the tables. 3,960 of them came to an end here on both versions. On 1 January we saw that our search had missed programs, and we ran 1,163 more commands. 226 of them opened a table and came to an end on both versions ([below](#programs-that-our-search-had-missed)).

## The words that change

A word is what the study's own rule says, fixed before its score.

| Study | Published rows | Conversations apart | Rows of S19A repaired | Repaired and apart | Borders at other codas, 20 copies |
| --- | --- | --- | --- | --- | --- |
| [T-417 · Quiet-wearer recruitment](../../theories/current/quiet-recruit.md) | "evidence gap" | "evidence gap" | "inconclusive" | **"fails"** | "inconclusive" in 20 of 20, on repaired rows |
| [T-3891 · Which voice stays in place](../../theories/current/switch-cuts.md) | "lost" | **"retained"** | "unresolved", or "lost" with the joined codas cut apart too | **"retained"** | "retained" in 19, "lost" in 1, on published rows |

**T-417 loses its hint.** Its grid of moments ran through the breaks between the conversations of 2 March, where nearly every moment counts as one in which the tagged whale did not begin. With the borders 407 of that day's 5,697 moments are left, and the difference in risk over all dates goes from +.027 to −.027. Borders at other codas do not do this: the difference stays between +.018 and +.052, and 5,214 to 5,446 moments are left.

**T-3891 gains one, and 19 of 20 copies cut at other codas give it too.** The primary tail goes from .061 to .017. The study follows the tagged whale through a whole file, and 2 March alone gives 1,133 of its 1,897 pairs with a score of about zero. Each cut takes pairs away from that day, wherever it falls. In 19 of the copies the tail falls below .05 and the word becomes "retained". In one it rises to .063 and the word stays "lost". So the word mostly depends on whether the tagged whale is followed through the day in one go, and it says nothing new about whales changing together.

**Four more words were known to change.** Earlier audits had read these studies conversation by conversation, and our copy gives what they found.

| Study | Published rows | Conversations apart | Borders at other codas, 20 copies | Told on |
| --- | --- | --- | --- | --- |
| [T-1752 · Do two voices change their kind together?](../../theories/current/joint-switch.md) | "not shown", p .75 | p .04, under its limit of .05 | p falls in all 20, to .021 to .510, and is under .05 in 8 | its own page |
| [T-267 · Does a run of identical codas silence the others?](../../theories/failed/stereotyped-run.md) | "fail" | "inconclusive" | "fail" in 20 | [#2623](../number-scope/README.md) |
| [T-1002 · Does synchrony build up during an exchange?](../../theories/failed/sync-buildup.md), our own | "standing", as the scorer ran | "decay" | "standing" in 15 and "decay" in 5 | its own page |
| [T-1530](../../theories/failed/call-memory.md), its fourth prediction with the types of the table | "supported, unconfirmed" | "not shown" | "supported" in 15, "not shown" in 3, "supported, unconfirmed" in 2 | [the audit of the types](../listed-types/README.md#p4-other-calls-pull-it) |

None of the four is evidence about whales, and the pages in the last column say why. T-1752 passes only if the calls of the tagged whale are cut between the conversations too, and she is one whale throughout. Only for T-267 does the place of the borders matter in all twenty copies.

**Two more words belong to tests that their pages have withdrawn.** The transfers of [T-255](../../theories/failed/floor-holding.md) and [T-260](../../theories/failed/quick-answer-quick-return.md) to three new dates had a frozen rule that gave "inconclusive" for both. With the conversations apart T-255 would read "support", p .009 for .020 with a limit of .0125, and T-260 "fail", with a gain of −.00033 for +.00002. Four and two of the twenty copies with other borders do the same. Both pages have called these transfers descriptive only since 22 December.

**Three of the 23 words of T-4592 move again.** These are the words that change when the [faulty rows of S19A are repaired](../s19a-rows/README.md). We ran all of them on the repaired rows with the conversations apart too.

- T-417 goes on to "fails", as in the table.
- [T-1268](../../theories/current/switch-distribution.md) gets its published "passes" back. When a slide stays inside its conversation, 37 of 999 slides reach the value in place of 78.
- The side question of [T-1806](../../theories/current/after-overlap.md), an early return of the tagged whale, is "a lead" again with every click listed once: × 1.28 (1.01 to 1.74). With the joined codas cut apart as well it stays "not robust", × 1.11 (0.91 to 1.47).

Nineteen keep the word that the repair gives them. One cannot be asked: [run.py](../bout-links/run.py) of T-3605 links the conversations of one recording, and on the copy there is nothing to link.

**Fewer words change than we had expected, and more of them gain.** The plan allowed for up to 2% of the commands and for more losses than gains. On the published rows 16 of the 3,960 commands that ended give another word, or the number on the other side of its limit. They belong to seven studies. Five of these move towards an effect: T-3891, T-1752, T-267, T-255, and T-1002, whose effect runs against its own prediction. Two move away from one, T-1530 and T-260. On the repaired rows T-417 loses its hint.

**The main results on joining do not change at all.** [T-737](../../theories/current/wearer-join.md), [T-865](../../theories/current/lead-placebo.md), [T-929](../../theories/current/catch-up.md) and [T-465](../../theories/current/own-cycle.md) print the same on the copy. Their programs read neither the recording nor the number of a whale, and they begin a new stretch of time after 30 s without a call.

## Sentences that would read differently

No study's own word changes here. We met these sentences while reading the marked lines and in the searches that we name [below](#what-was-run). A sentence is on the list by the rule of [T-4592](../s19a-rows/README.md#limits). It, or the row of a whole comparison, would have to be written differently: a gain becomes a loss, a limit is crossed, an order turns, a range begins or stops to include zero, or the verb of a headline no longer fits. A number that only moves is not on it, nor is the row of a table for one date, one case or one omission. Some pages say how many mistakes in the table would undo a result. Such a sentence is on the list if the number that suffices no longer does. One that names a least number stays true when more are needed, and is not. Another reader may draw this line elsewhere, and we do not claim that the list is complete.

| Page | It says | With the conversations apart |
| --- | --- | --- |
| [T-506 · Return to an earlier pace](../../theories/current/rhythm-return.md) | "Only three pairs qualified, all on one day" | None of 1,095 comparisons qualifies (three of 1,241 before) |
| [T02 · Does a pause reset the pace?](../../theories/current/pace-reset.md) | "Nineteen crossed REC boundaries. The eight within one REC came from only one date" | All 27 cross a border. The eight lay between two conversations of `sw061b00` |
| [T-1083 · Holding back after the wearer's coda](../../theories/current/other-shortage.md) | "Four of the plan's five conditions hold" | Three hold. The hazard ratio is 0.68 (0.37 to 1.25) in place of 0.63 (0.39 to 1.02) |
|  | "the term improves the forecast on held-out dates" | It does not: −0.0004 in place of +0.0023 nats per start |
| [T-3606 · Alternative speaker assignments](../../theories/current/role-envelope.md) | "With equal weight per start all permitted maps give positive gain" | Not all: from −0.0066 to +0.0327 bits on 646 starts in place of +0.0136 to +0.0357 on 1,209 |
| [T-1805 · Order of calls](../../theories/current/call-entropy.md) | "over 40 starts p lies below .025 in 18" | In 3 of 40 starts, and in 16 with the rows of S19A repaired as well |
|  | "with all callers of a day turned round together, p lies below .025 in 15 of 40 starts" | In 5 of 40 starts, and in 4 with the rows of S19A repaired as well |
| [T-548 · Joining when others call](../../theories/current/joining-when-busy.md) | "In its quiet moments 2 March looks like the other days" | 41 against 28.3, 1.45, with no other call and 1.30 with three or more, in place of 1.77 and 1.24: most of the contrast between quiet and busy moments goes |
| [T-4238 · Breaks and missing starts](../../theories/current/rebuild-runs.md) | "breaks after repair and 116 remain protected, 117 can suffice" | 134 remain protected, 135 can suffice |
| [T-4142 · Mistakes a switch count survives](../../theories/current/mixed-switches.md) | "any 134 missing starts in these blocks. At 135 it can disappear" | Any 141. At 142 it can disappear |
| [T-3974 · Role changes and mistakes of the list](../../theories/current/switch-margin.md) | "It takes at least 230 unlisted interior events, or just 104 wrong binary credits" | 236 unlisted events or 110 wrong credits. Without `sw061b` the minima stay 133 and 60 |
| [T-4283 · Changes that arrival order can hide](../../theories/current/delay-order.md) | "the number of label errors sufficient to erase that excess falls from 104 to 63" | From 110 to 69. Timing alone leaves 176 more changes in place of 169 |
| [T-4275 · A caller that cannot overlap itself](../../theories/current/role-intervals.md) | "The residual can disappear under 26 exchanges of two role labels" | 27 exchanges, and 50 in place of 49 with overlaps allowed. The restriction on one role removes 46% of the excess in place of 47% |
| [T-352 · A split opening and a descent under way](../../theories/current/descent-reinforcement.md) | "The fitted slope was positive in every primary fold" | 22/82 split and 20/83 other, so the order turns. The slope is below zero in three of five folds, +0.868, −0.097, +0.235, −0.013 and −0.097. The error goes up from 7.587 to 7.887, 3.95% worse. The study leaves out the whole recording of each of its two examples, and here that is one conversation, so 165 decisions are scored in place of 144 |
|  | "MSE gains were +0.564% and −0.162%" | +2.16% and +1.78%, on 27 and 22 flagged cases. Both still lose when controlling for the raw flag and time eligibility, −0.23% and −0.31%, and on spaced cases, −0.69% and −1.08% |
|  | "Before the earlier control interval" | Speed alone 10.794 and separate adjustments 10.752, so the order of these two turns. In the two other rows speed alone stays best |
| [T02 · The gap ratio with every role 1 position fixed](../adjacent-gap-wearer.md) | "R must exceed 1. It need not exceed 1.8" | R must still exceed 1, the lower bound rises from 1.617 to 1.733. The smallest ratio that the program builds is 1.843 in place of 1.728, so by the rule of the page its second sentence is open. Without the overlap rule R need not exceed 1.8, the program builds 1.524 |
| [T-269 · Tempo across coda types](../../theories/current/tempo-following.md) | "p = 0.0070 for a shuffled cue and 0.0310 for a rotated one" | 0.0150 and 0.58: a cue moved to another call of the same conversation does as well |
| [T02 · Which exchanges passed](../tempo-controls.md) | "Preserving REC and role leaves about 70% of the original gain even at the shuffled median" | 92% of it, and all of it once overlapping calls are left out. Shuffles within a conversation and a role reach the recorded gain in 211 of 999 draws in place of 2, and in 506 in place of 3 |
| [W04 · History order](../../theories/current/w04-two-prior-sequence.md) | "both date-bootstrap intervals included zero" | The second one does not: +0.0005 to +0.0047 over an unordered pair |
| [Ornament echo](../../theories/current/ornament-echo.md) | "On that date, 2 March 2015, the gain of +0.52 bits comes from the 442 turns *without* an ornamented cue (+0.54)" | The gain of that date is +0.01 bits on 457 turns in place of 468. As before 3 of the 4 dates of this reading gain |
| [T-548 · Joining beyond the own cycle](../../theories/current/join-cycle.md) | "the per-voice hazard ratio is 1.38 (0.82–2.30), not distinguishable from none" | 1.49 (1.004 to 2.20) per voice and 1.57 (1.03 to 2.41) per tag, just above none by the page's own way to get the range. With Student's t, as in T-1935, both still include 1 (0.96 to 2.29, 0.98 to 2.51) |
| [T02 · What the failed shift forecast leaves open](../floor-transfer/README.md) | "S19A's corresponding lower bounds are +18.75 and +4.98" | +16.90 and −0.11 points. In S01 they are +20.38 and +1.86 in place of +21.95 and +7.02 |
| [T-429 · Movement around a companion's call](../../theories/current/heard-call.md) | "Only 22 of the 603 comparison moments, and 13 of 345 with 8 s of silence, fall between the first and last marked coda of any excerpt (`REC`) on their tag" | 1 of 603, and none of 345. The other 21 and 13 lay between two conversations of `sw061b00`. The limit is stronger than the page says |
| [T-426 · A coda and the next tail stroke](../../theories/current/stroke-pause.md) | "Controls restricted to the annotated span of each recording segment (247 controls): risk difference +0.153" | No control is left: all 247 lay between two conversations of `sw061b00`. So this check says nothing |
| [T-477 · Ship noise and turns](../../theories/current/ship-noise.md) | "The bootstrap intervals exclude zero and the label rotation does not" | Both intervals include zero: −0.048 to +0.006 for overlaps and −0.048 to +0.123 for turns. The differences shrink to −0.013 and +0.019 |
| [T-1239 · Starts within ten seconds](../../theories/current/ten-second-total.md) | "This descriptive interval includes zero" | It runs from +0.0006 to +1.066 and no longer does, by a hair. The same happens with the day in one piece, so the borders are not needed for that. The May test still blocks a positive verdict |
|  | "found fewer starts after the cue in both panels" | In the first panel 67 starts after the cue and 66 at the control on 36 pairs, in place of 79 and 84 on 47. With each date counted alike there are still fewer, −0.363 in place of −0.410. The day in one piece gives 83 and 80, so the borders are not needed for that |
| [T02 · A long coda and the next return](../../theories/current/partner-onset-reflection.md) | "gain was −1.89% and fold slopes straddled zero" | The slopes of all six folds lie above zero, +0.0064 to +0.0341 in place of −0.0004 to +0.0280, and the gain is −1.97%. On 214 returns in place of 218 the first fit says the same as before, and 25 paired anchors on two dates are still short of 60 on four |
| [T-3462 · One rule for two waits](../../theories/current/race-ranks.md) | "A single rule for pairing two waiting times can reproduce both observed counts to numerical precision, even if neither side changes its own clock" | No such rule comes closer than 0.80 points to both rates, and the finest grid of 4,096 intervals misses by 0.84. With the joined codas of S19A cut apart as well one does it again |
| [T-446 · Voices and the identity coda](../../theories/current/audience-identity.md) | "The coefficient is +0.132 and positive in all 13 folds" | −0.027, and positive in 3 of 13, when a whale of the next conversation counts as another one |
| [W01 · The call before a rapid call](../../theories/current/w01-previous-template.md) | "The observed gain was reached by 3.5% of draws in A and 16.5% in B" | By 8.1% of 1,000 draws in A and 14.3% in B. The borders are not needed for that: 2,000 draws on the published tables give 5.4% and 15.9%, and ten other cuts 5.8 to 33.5% in A |
| [T-5016 · Gaps to check in the sound](../../theories/current/bridge-checks.md) | "finds five specific windows on 2 March that together intersect every reconstruction at this saving on the full list, including both S19A repairs" | No reconstruction saves 10% any more, so none is left to rule out: 342 starts in place of 375 with fixed blocks, 8.8%, and 8.6% on the repaired lists. 15 of the 32 gaps end a conversation, 3 of these five and 7 of the ten windows among them |
| [T-4476 · Two whales that start together](../../theories/current/synchronous-whale-responses.md) | "So the four 2-second readings bracket the excess between 0.2% and 11.8% of shuffles reaching it" | The four readings give 1.7% to 24.8%. The two that count each shared coda once pass from 17 and 21 of 1,000 shuffles to 61 and 90. 2 March shows no excess itself (20 pairs against 21.2), and in 37 conversations it holds more pairs. Any cut of that day does it: 25 to 73 of 1,000 for the first of the two on 20 such copies |
| [T-4977 · Two clocks and the early returns](../../theories/current/early-race.md) | "The maximum required change in delay probability from the all-returns distribution is about 6.33 percentage points" | The early count alone needs at least 20.6 points, and 17.5 in place of 5.85 with the S01 onsets. Where the day is cut decides it: borders at other codas give 0 to 13.8 points, and on two of 20 such copies no freedom is enough |
| [T-4954 · An hourly break of the recorder](../../theories/current/hourly-gaps.md) | "needs a missing coda start in each of 16 particular gaps to erase an excess of label changes with only 239 additions" | 342 additions are the fewest, and four gaps have to hold one of them: 2, 6, 11 and 24. Gap 9, the shortest window of the 16, ends a conversation |
| [T-4036 · Checks for excess changes](../../theories/current/role-budget.md) | "The original prediction of at most 100 comparisons at 144 missing starts fails too" | The corrected bound needs 94 in place of 101 and meets it. The first design, for which it was made, needs 238 in place of 276 and still fails |
| [T02 · A forecast of the next clash](../../theories/current/projected-clash.md) | "On the date with ten of thirteen forecasts, the rhythm adjustment made the error larger" | It makes the error smaller: 226.64 to 224.06 ms on nine forecasts, in place of 216.25 to 228.80 ms on ten. The tenth took its last interval from the end of one conversation to the start of the next |
| [T02 · A faster return and the next two](../../theories/current/conductor.md) | "Omitting any date's score leaves gains of .00753–.03610 vs baseline but losses of .00190–.01143 vs shift" | With one date left out there is a small gain against the shifted cue too, .00067. On all dates the loss against it is .00432 in place of .00762 |
| [T02 · When two clocks disagree](../../theories/current/divergent-clock.md) | "They gave 87 vs 41.79 (2.08), more than half the Disagree excess" | 64 against 36.13 (1.77), 37% of it. 370 overdue cases are left of 1,509, because most of the others waited for a whale of an earlier conversation |
| [T-3148 · Which views carry the gain](../../theories/current/sixth-selection.md) | "One view already reverses the sign" | Nothing is left to reverse: the original gain is a loss already, −0.000475 in place of +0.000165 |
| [T-3148 · A sixth click after six](../../theories/current/sixth-after-six.md) | "adding A's length cut mean squared probability error by just 0.000165" | It raises the error by 0.000475 |
| [T02 · On the beat or off it](../../theories/current/off-beat-join.md) | "\| In the second after (not yet heard), on the beat \| 108 \| 68.86 \| 1.85 (0.98–3.51) \|" | 1.87 (1.01 to 3.47) leaves out one. Two rows below, with no beat known, 1.67 (1.03 to 2.71) becomes 1.65 (0.99 to 2.74) and takes it in |
| [T-1095 · Which opening the return resembles](../../theories/current/coda-1095.md) | "Removing each date in turn gave W gains (rival minus W) of −0.04115 to −0.00406 versus P" | −0.04115 to +0.00028: without the date of `sw106a` the sign turns |
| [T-416 · Joining a chorus](../../theories/current/chorus-join.md) | "with unknowns counted as starts, gain −0.00059 and difference +0.027" | Gain −0.00049 and difference −0.021 |
| [T-1164 · The tempo of a joiner](../../theories/current/joiner-tempo.md) | "\| Pause 30 s \| 63 \| +0.013 [−0.180, +0.753] \|" | −0.023 [−0.233, +0.753] on 67 joinings. With a pause of 60 s it is −0.014 in place of +0.037, and with type 1+1+3 only −0.002 in place of +0.015. Every range includes zero as before |
| [T-2720 · Answers that cannot happen together](../../theories/current/reply-witness.md) | "\| [#267 run](../../theories/failed/stereotyped-run.md) \| −.001269 \| 838/1496 \| 175.1 \| 1000 \| .686 → .565 \|" | +0.00015 \| 793/1394 \| 153.5 \| 1000 \| .692 → .606 |
| [T-310 · One rhythm and the other](../../theories/current/reciprocity.md) | "Double approaches contributed +2.49 points and double retreats +0.59 (rounded separately)" | +3.23 and −0.53, together +2.69 in place of +3.09 |
|  | "an approach followed an approach 44.21% of the time against 44.27% under rotation" | 44.30% against 43.35% |
| [T-129 · What makes the overlap ratio large](../../theories/current/role-free.md) | "March 2 alone exceeds the all-start expectation" | No date does. On 2 March 374 starts stand against 485.1 in place of 268.6, and the all-start ratio of all dates is 0.764 in place of 1.017 |
| [T-1866 · Closer in tempo within 5 s](../../theories/current/tempo-agreement-scale.md) | "\| S01 raw `ln(mean_ICI)` \| 13 \| 111 \| 2,124 \| 0.37178 \| 0.42395 \| 0.58348 \| 0.68302 \| `+0.05217 [+0.00383, +0.10374]` \|" | `+0.03942 [−0.00376, +0.08622]` on 2,093 calls in 134 episodes: the range takes in zero. The six other rows whose range leaves out zero keep that |
| [T-2251 · Each date weighted by what it can tell](../../theories/current/date-weights.md) | "\| Seven dates, as on the page \| 991 \| −0.000 \| +0.044 (−0.057 to +0.145) \| 0 → 3 \|" | 984 gaps, +0.005, +0.054 (−0.033 to +0.141), 2 → 3. With equal votes none of 200 broken pairings does as well in place of 20, and without 2 March the gain is +0.001 in place of −0.004. The three other rows keep their steps |
| [T-138 · Where a silent stretch begins](../../theories/current/reply-gap-anchor.md) | "\| Wearer as caller (13 dates) \| 2,033 \| 20/34.88 = 0.573 \| 12/21.50 = 0.558 \| −0.015 [−0.559, +0.838] \| Inconclusive \|" | 19/38.48 = 0.494 and 13/24.12 = 0.539 on 1,722 gaps, a difference of +0.045 [−0.468, +0.965] |
| [T01 · Long marks and three fives](../../theories/current/turns-long.md) | "Descent counts are 13 versus 10" | 2 versus 4 in 54 pairs in place of 69. Among the prior-level pairs 2 versus 2 in place of 10 versus 8 |
| [T-319 · Space between interior clicks](../../theories/current/interference.md) | "Above 10 ms there were 255 against 253.83 (93.01% against 91.37%)" | 246 against 246.06 (93.03% against 91.55%) |
| [T-2524 · The second voice](../../theories/current/second-voice.md) | "The excess is 1.8% (0.1 to 3.7%), against a limit of 1.5%" | 1.4% (0.1 to 3.4%), now below the limit |
|  | "If we ask for more of them, the share of pairs that sound like one whale does not fall: 113 of 355 with at least 3, 95 of 275 with 5, 77 of 193 with 10, 66 of 152 with 20" | 81 of 304 with at least 3, 49 of 200 with 5, 22 of 70 with 10 and no pair with 20, so 27%, 24% and 31% |
| [T-1268 · Pauses at changes of label](../../theories/current/switch-distribution.md) | "Six other single-date omissions give a tail above .05" | Four do, .053 to .065. Without 10 April 2015 it is .041 and without 24 April 2016 .027. On all dates the tail is .019 in place of .030 |
| [T-2742 · Setting and dive](../../theories/current/setting-dive.md) | "\| A whale compared with itself. Only the wearer against other voices \| +1.30 (+.36 to +3.98) \|" | +1.37 (+.17 to +4.32), and by the rule of the plan nothing to divide: the episode and another stage differ by +.162 (−.003 to +.320) in place of +.169 (+.002 to +.325). 19 of 20 copies cut at other codas of that day do the same |
|  | "[−.018, p .68](../../experiments/setting-dive/results/split-joint-switch.txt), still not shown" | +.058, p .022 on 1,590 pairs in place of 3,164, below its limit of .05. On twenty copies cut at other codas of that day p is .05 or less in 12 |

## How a border reaches a result

- **A break as a time when nobody began.** A grid of moments, or a baseline that takes the share of time after a call, counts the minutes between two conversations as minutes without an answer. T-417 does.
- **A step over the border.** The last call of one conversation and the first of the next become neighbours. All three pairs that [T-506](../../theories/current/rhythm-return.md) could use are such steps, and so are all eight long pauses that [the pace test](../../theories/current/pace-reset.md) found inside one recording. For [T-1752](../../theories/current/joint-switch.md) this was known: half of its pairs cross a border, and without them its p goes from .75 to .04 ([T-2595](../../theories/current/one-name.md)).
- **Slid or shuffled calls.** A test that slides the calls of one whale puts them into silences, or onto another conversation. In [T-1268](../../theories/current/switch-distribution.md) 78 of 999 slides reach the value of the recording when the joined codas of S19A are cut apart, and 37 when a slide stays inside its conversation. It can go the other way too. For [T-269](../../theories/current/tempo-following.md) a cue moved to another call of the same recording did worse than the true one, with p = .031. Moved inside its conversation it does as well, with p = .58.
- **Breaks that pass for marked time.** Some checks keep only moments between the first and the last marked call of a recording, because someone went through that stretch. On that day it takes in every break. All 247 comparison moments that [T-426](../../theories/current/stroke-pause.md) kept in this way lie in one, and so do 21 of the 22 of [T-429](../../theories/current/heard-call.md).
- **One number, several whales.** Whoever follows whale 2 through that day follows the second whale of 35 conversations. By their sound these are two or three voices in turn ([T-2595](../../theories/current/one-name.md)). [T-129](../../theories/current/role-free.md) found that codas start inside a coda of another number 1.77 times as often as chance gives, and 1.34 times with each conversation by itself ([#2618](https://github.com/DenisSergeevitch/whales2human/pull/2618)).

## The controls

**34 borders move, four stay.** The copies add 36 borders to S19A, all inside `sw061b00`, and 36 to S01: 34 inside its three parts of that recording and two in `sw100b003`. The 34 stand at the same codas in both tables, and only these move in the controls. The other four are places where the other table already begins a new recording: two of the 36 in `sw061b00`, where S01 goes on to its next part, and the two in `sw100b003`, which is three recordings in S19A. They stay in every control copy. So a control shows what 34 cuts at other codas of 2 March 2015 do to a number while the four real ones stand.

**Two counts for each row.** “The same way” is the number of copies, of 20, in which the number moves in the direction in which the real borders move it, by however little. “The same side” is the number in which it also passes what the real borders make it pass: the study's limit, zero, one or one half. A dash means that the real borders make it pass nothing.

| Study | Published | Conversations apart | Borders at other codas, 20 copies | The same way | The same side |
| --- | ---: | ---: | --- | ---: | --- |
| T-1268, tail of the single switches | .030 | .019 | .018 to .130, above .05 in 8 | 2 | – |
| T-1268, tail of all switches | .033 | .014 | .028 to .115, above .05 in 11 | 3 | – |
| [T-255](../../theories/failed/floor-holding.md), transfer to later dates, p. Its page has withdrawn this test since 22 December | .020 | .009 | .006 to .030 | 15 | 4, at its limit of .0125 or below |
| T-417, difference in risk, on repaired rows | +.027 | −.027 | +.018 to +.052 | 7 | 0, all above 0 |
| T-3891, primary tail | .061 | .017 | .008 to .063, median .021 | 19 | 19, below .05 |
| [T-4557](../../theories/failed/hidden-boundary.md), starts saved by joining blocks. Its limit is 10% | 29.7% | 8.8% | 11.3% to 21.8% | 20 | 0, all above 10% |
| [T-3462](../../theories/current/race-ranks.md), smallest miss of one rule for both rates, on the finest grid | none | 0.84 points | none in 16, 0.005 to 0.52 points in 4 | 4 | 4, a miss in place of none |
| [T-4476](../../theories/current/synchronous-whale-responses.md), shuffles of 1,000 that reach the count, each shared coda once | 17 | 61 | 25 to 73 | 20 | – |
| [T-4977](../../theories/current/early-race.md), freedom in the delays that the early count needs, in points | 6.33 | 20.63 | 0 to 13.8 in 18, none is enough in 2 | 7 | – |
| [T-477](../../theories/current/ship-noise.md), interval for overlaps | −.058 to −.003 | −.048 to +.006 | upper end −.005 to +.009 | 9 | 4, includes 0 |
| T-477, interval for turns | +.024 to +.127 | −.048 to +.123 | lower end −.051 to +.026 | 19 | 7, includes 0 |
| [T-1239](../../theories/current/ten-second-total.md), lower end of the interval | −.008 | +.001 | −.019 to +.005 | 8 | 4, above 0 |
| T-1239, its final check: starts after the cue less those at the control | −5 | +1 | −8 to +9 | 18 | 7, above 0 |
| [T-548](../../theories/current/join-cycle.md) per tag, lower end of the interval. None is 1 | 0.89 | 1.03 | 0.74 to 0.99 | 6 | 0, all below 1 |
| T-548 per voice, lower end of the interval | 0.82 | 1.004 | 0.64 to 1.18 | 13 | 3, above 1 |
| [T-3148](../../theories/current/sixth-after-six.md), gain from A's length | +.000165 | −.000475 | −.000147 to +.001149 | 5 | 4, below 0 |
| [The next clash](../../theories/current/projected-clash.md), change of the error on 2 March by the adjustment, in ms | +12.6 | −2.6 | −1.5 to +38.1 | 8 | 1, below 0 |
| [A faster return](../../theories/current/conductor.md), best gain against the shifted cue with one date left out | −.0019 | +.0007 | −.0019 to +.0051 | 19 | 14, above 0 |
| [Two clocks](../../theories/current/divergent-clock.md), share of the overdue cases in the excess | 55% | 37% | 36% to 51% | 20 | 19, half or less |
| [T-3606](../../theories/current/role-envelope.md), lowest gain of all permitted role maps, equal weight per start, in bits | +.0136 | −.0066 | −.0127 to +.0085 | 20 | 12, below 0 |
| T-1752 with one type split off, as [T-2742](../../theories/current/setting-dive.md) ran it, p | .68 | .022 | .011 to .40 | 20 | 12, .05 or less |
| [T-1866](../../theories/current/tempo-agreement-scale.md), lower end of the interval for the raw pace in S01 | +.0038 | −.0038 | −.0045 to −.0015 | 20 | 20, below 0 |
| [T-2251](../../theories/current/date-weights.md), our own, gain with equal votes on its seven dates, in bits | −.0002 | +.0053 | −.0044 to +.0052 | 11 | 10, above 0 |
| [The next return](../../theories/current/partner-onset-reflection.md), lowest of the six slopes without the five large cues | −.0004 | +.0064 | −.0087 to +.0162 | 14 | 14, above 0 |
| [T-352](../../theories/current/descent-reinforcement.md), gain of its second clock | −0.16% | +1.78% | +1.13% to +1.78% | 20 | 20, above 0 |
| T-352, lowest slope of its five folds | +.054 | −.097 | −.105 to −.097 | 20 | 20, below 0 |
| [The gap ratio](../adjacent-gap-wearer.md) that its program builds, with no overlap allowed | 1.728 | 1.843 | 1.786 to 1.821 | 20 | 7, above 1.8 |
| [T-3974](../../theories/current/switch-margin.md), wrong credits that suffice | 104 | 110 | 103 to 110 | 16 | – |
| T-3974, unlisted events that suffice | 230 | 236 | 227 to 245 | 18 | – |
| [T-4283](../../theories/current/delay-order.md), label errors that suffice at 0.2 s. On one copy its own check stops it | 63 | 69 | 62 to 68 in 19 | 18 | – |
| [T-4275](../../theories/current/role-intervals.md), exchanges that suffice | 26 | 27 | 25 to 28 | 11 | – |
| [T-4142](../../theories/current/mixed-switches.md), missing starts that suffice with 28 wrong entries | 135 | 142 | 135 to 145 | 18 | – |
| [T-4238](../../theories/current/rebuild-runs.md), mistakes that suffice | 117 | 135 | 124 to 134 | 20 | – |

**A number that moves the same way need not say the same.** T-4557 shows it. Every copy lowers its saving, and only the real borders bring it below its limit of 10%.

- T-417, T-4557 and T-548 per tag pass to the other side with the real borders and in none of the 20 copies.
- T-255, T-477, T-1239, T-3148, T-3462, T-548 per voice, the gap ratio and the forecast of the next clash do so in 1 to 7 copies. A cut at another coda can have that effect there, but most do not.
- T-352, T-1866, T-3606, T-3891, the faster return, the next return, the two clocks and T-1752 with the split do so in 12 to 20. There most cuts of that day have the effect, wherever they fall.
- The gain of T-2251 lies above zero in 10, half of them.
- T-4476 and T-4977 have no limit on their pages. The count of T-4476 goes up in all 20 copies, the number of T-4977 in 7.
- The six numbers of mistakes that suffice, from T-3974 down to T-4238, all go up with the real borders. At other codas they do so in 11 to 20 copies, so this too is mostly the number of cuts and not their place.
- The tails of T-1268 go down with the real borders, and up in 17 of the 20 copies each.

**A changed word is rarer still.** Three of these rows stand for the word of a study's own rule. T-417 reads "fails" in none of the copies. T-3891 reads "retained" in 19. In the twentieth its tail rises, and it stays "lost". The withdrawn transfer of T-255 reads "support" in 4.

[T-1164](../../theories/current/joiner-tempo.md) shows what a cut in the wrong place can do. With the conversations apart its word stays "inconclusive". With the borders at other codas it becomes "candidate" in 8 of 20 copies, because a cut in the middle of an exchange makes whales that go on calling look like whales that join.

## What was run

| Commands | First list | Second list |
| --- | ---: | ---: |
| All | 2,755 | 2,367 |
| The same output | 1,620 | 812 |
| Another output | 1,040 | 488 |
| Stops on the copy, also without its own checks | 79 | 21 |
| No end within the time or the memory | 10 | 148 |
| Does not run here on the published table | 6 | 818 |
| Opens neither table |  | 80 |

The first list, [commands.csv](commands.csv), is that of the audit of the rows of S19A ([T-4592](../s19a-rows/README.md)): the commands whose output changed there on a repaired table, or that stopped. The second, [commands-rest.csv](commands-rest.csv), has those that [the shared runner](../../tools/rerun.md) finds on the pages of `main` for the other programs that name S19A or S01's dialogues, and those that we found or started by hand. A command that stands on several pages counts once. Behind the two lists stand 27 pages of discoveries, 629 open theories and 868 failed ones. On both tables at least one command ran to its end for 24, 551 and 763 of them.

**The columns of the two lists.** `corrected names` says what a command does on the copy beside the published tables. `first version` says it of the first copies, which had other names (see “Three versions of the names” below). Where the output is another one and we read it, `picks by number` and `knows the name` say whether it also changes on `names` and `title`, the two control copies of [make.py](make.py). If new numbers alone change it, we read it on `split`, with new recordings and the old numbers, in place of `apart`, which has both. `read` names the copy and `there` says what came out on it. `stops` means that the command ends with another exit code there, with an error of Python or in words of its own. It also stands where an earlier command, whose output this one reads, ends like that. The table above counts by `there`. `without its own checks` means that both tables ran with those checks taken out, and `how` in the second list marks what we ran by hand. An empty field is a question that we did not ask. In the first list `read` is also empty where a command ran by hand or came to no end. [replay.py](replay.py) leaves these out when it draws by lot.

**What we read.** On 1 January at 09:08 UTC 1,603 outputs of the two lists differed. We had read 94 of them because they carry a mark and stand behind an open page, and 44 because they stand behind a failed theory and a word changes in them. A word that changes is mostly no verdict: a case more in a listing, a True in a check of the program's own counts. The other 1,465 went into a draw. We drew 100 of them by lot and read them. None of them holds a changed sentence that our list lacks. Six hold one that is on it: two of W01 and one each of W04, T-426, T-4036 and [#1336](https://github.com/DenisSergeevitch/whales2human/pull/1336). No mark pointed to them there. We had them from other outputs or from the searches below, so the marks alone are not enough.

**From these 1,603 outputs to the 1,528 of the table above.** The draw counted places on pages, the table counts commands, and some commands have another word since.

| | First list | Second list | Together |
| --- | ---: | ---: | ---: |
| Places with another output at the draw, 138 of them read before it | 1,061 | 542 | 1,603 |
| Commands at these places. One that stands at several counts once | 1,061 | 406 | 1,467 |
| “The same” since then | −9 | −2 | −11 |
| “Stops” since then | −16 | −1 | −17 |
| No result after all |  | −1 | −1 |
| Never in the draw | +4 | +86 | +90 |
| Another output, as in the table above | 1,040 | 488 | 1,528 |

- **Another copy.** At the draw the names of the copies had a hyphen. 183 of the 1,528 commands know the recording by its name and count by the copies with S01's names now (see “Three versions of the names”).
- **The same.** Four differ only in the running time that they print (1872, 2339, 2484, 2485). Five give the published output on the copies with S01's names (145, 1945, 1946, [voices.py](../two-forms-apart/voices.py) and [audit.py](../joint-cue-controls/audit.py)). Two change with the new numbers alone (1867, 2459) and give the published output on `split`, the copy for such programs.
- **Stops.** Nine do not give the published output on the published table either once their own checks are out (178, 859, 860, 862, 863, 1250, 2084, 2088, 2473). Six read the output of an earlier command that stops (1495, 1521, 1671, 1969, 2490, 2491). One starts its parts as programs of their own (328). And one, [check.py](../paired-starts-copies/check.py), says “DIFFERENT” and ends with another exit code. It had stood under another output until we made this account, and so had four commands of [csv_only.py](../stagger/csv_only.py) that were never in the draw.
- **No result after all.** [inputs.py](../descent-coordination/inputs.py) fetches files and ends with an error on both tables. Only the names of its temporary files differ.
- **Never in the draw.** Three came to an end only on 2 January, those of [replies.py](../date-weights/replies.py) (below). Of the others 80 ran by hand, six belong to programs in neither list (below), and one took longer than the queue waited (1471). Most of them we had read beside their pages as they ran. For this account we put the marks of the plan and the first four searches below to 76 of them and read every hit. The other eleven, 1471 and ten parts of coda-in-progress, we had compared whole. That gave one sentence that our list had lacked, the row of T-1866.

**Six searches added on 31 December, after most of this was read.** The marks of the plan are a word, a p across .05, .025 or .01, and a sign. They say nothing when a range begins or ceases to include 0 or 1, when a check is left without cases, or when a program prints a bare number and the limit stands only in the plan. And our reader showed a changed sign only where the page writes the number with three digits or more. So we searched every differing output behind an open page again:

1. for ranges that cross 0 or 1,
2. for every changed sign,
3. for counts of five or more that fall to nothing or below a fifth,
4. the other way round for a zero that becomes something,
5. for the pages of evidence in `experiments/` that write a number which a marked line changes,
6. for a changed number that passes a limit, or a second number of a comparison, beside it on the page or in the study's plan.

That gave nine more sentences, those of T-548, T-477, T-1239, T-426, T-429, T-3462, T-4036, W01 and [#2108](https://github.com/DenisSergeevitch/whales2human/pull/2108), and no other answer. The sixth search meets many numbers by chance. We read its hits by eye.

**Four steps added on 1 January 2027.**

- **Programs by hand.** The runner takes its commands from the blocks of commands on a page. It misses one that stands in a sentence, has a placeholder or a loop of the shell, or needs what an earlier step writes. We searched the open pages for such programs that read one of the tables and ran 81 of them by hand, with the earlier steps made again on the copy. That gave ten more sentences: those of T-5016, T-4954, T-4977, T-4476 and T-1866, two of T-3148, and those of three studies of T02, [#245](https://github.com/DenisSergeevitch/whales2human/pull/245), [#307](https://github.com/DenisSergeevitch/whales2human/pull/307) and [#461](https://github.com/DenisSergeevitch/whales2human/pull/461).
- **Every number of a page.** We looked up each number that an open page writes beside the changed lines of its programs, and read the hits by the rule for a changed sentence [above](#sentences-that-would-read-differently). That gave 14 more: two of T-310 and one each of T-129, T-138, T-319, T-416, T-1095, T-1164, T-1268, T-2524, T-2720, T-2742, T01 and [#1336](https://github.com/DenisSergeevitch/whales2human/pull/1336). We had judged some of them before by a looser rule.
- **Programs in neither list.** 249 programs had opened S19A for T-4592 and stood in neither list, most of them because both repairs had left their output as it was. 280 commands of them have run on the copy since. Where a page gives only a placeholder or a loop they took the arguments of T-4592, and the last of them ran after the draw by lot. 210 of the programs came to an end, and we read every output that differs. None changes a sentence of an open page. One does on a failed page, where we had looked for changed words only: "With lockout both weighting schemes favored count" in [wait-count.md](../../theories/failed/wait-count.md) ([#1327](https://github.com/DenisSergeevitch/whales2human/pull/1327)) holds by date and no longer by row. There the count makes the error 0.65% larger in place of 2.28% smaller, and it does so on 9 of 20 copies cut at other codas of that day too. Of the other 39 programs 38 need more time than the plan allows, or sound and files that we do not have. One, [csv_only.py](../stagger/csv_only.py), only compares with a stored output and stops. We ran the four scripts behind it by themselves, and [their page](../../theories/failed/stagger.md) keeps its verdict.
- **Every word of a verdict.** At the end we compared all lines with such a word in every stored output, for failed pages too, whether a mark stood there or not. That gave the four words that were known before and a second sentence of T-2742. A program can also print a bare p and leave the limit to its plan, as T-1752 does. So for the failed pages we searched every quoted number that changes its sign, and every quoted p that passes .05, .025, .0125, .01 or .0024. We found no further verdict that changes. Single sentences on failed pages do, and they are not on our list.

**Runs that had failed alike.** When we tried our own list by lot, a command that gives up without an error text on both tables stood there as "same". 53 commands had such a run: an earlier step, a file or an older version of a program was missing. They ran again with all that they need, and every count on this page is of those runs. [#5450](https://github.com/DenisSergeevitch/whales2human/pull/5450) repairs the two tools that did not notice.

That was the first list. The second kept such rows until our last check of it, on 2 January. 45 of its commands stood as "same" or "other" although they end with an error on both tables, and 65 that end with one before they open a table stood as "does not open it". Most of them need sound that we do not have, or had got another file than they ask for. Another exit code than 0 on the published table is no result now, whatever the program printed before. So 3,960 commands came to an end and not 4,003, and 1,528 give another output and not 1,526. No word and no sentence on this page rests on one of them.

**Three versions of the names.** The first copies gave the conversations names with an underscore, and that let the day into studies that leave out such recordings ([the note of 12:10](plan.md#added-while-it-ran)). 1,497 commands had run on them. All of these ran again on corrected copies with a hyphen, `sw061b00-15466`, and no number on this page comes from the first. In [commands.csv](commands.csv) the column `first version` names what a command said on the first copy and `corrected names` what it says on the second. The second list never saw the first copies.

The hyphen hides the day from other programs. Some look for `sw061b00` by its exact name, to give its codas the three recordings of S01 or to leave it out, and some cut a name at its underscore to find the date. The control `title` shows them, because nothing is new there but the name: 216 commands still print something else when the old name is put back. We had marked them and drew the consequence only on 1 January. A third version, `make.py … --s01-names`, writes `sw061b003_15466`, the form that all other recordings have. We ran these commands on it, and in both lists `read` says `apart-s01` or `split-s01` for them. Three results moved with it. T-920 and T-1027 had stood on our draft list of sentences, one with turned signs and one with a date below zero. On the third version both read as published. T-1002 keeps its changed word, now with the 46 exchanges and the numbers of its own page. For every other sentence on our list either the program gives the published output on `title`, or the sentence reads the same on the third version.

**Programs without their own checks.** 280 programs compare the table or their own counts with stored values and stop on any copy. We ran both tables through them with those checks taken out. Such a run counts only if the program then still gives the published output on the published table. 22 runs did not, mostly because a check of theirs also sorts the rows, and stand as `stops`. Behind an open page we took out only the checks of counts and of the table's checksum instead, and saw that the published output comes out again. Such a program can still have a published result written into the calculation, and then a copy is compared with the wrong number. We looked through all of them for a number that stands in a check and again outside it. Six do that. Four belong to open pages: [refine.py](../race-ranks/refine.py) of T-3462, [bounds.py](../mixed-switches/bounds.py) of T-4142, and [middle.py](../early-race/middle.py) and [corners.py](../early-race/corners.py) of T-4977. They got the counts of the copy, by hand. The other two, [run.py](../shape-risk/run.py) of [shape-risk](../../theories/failed/shape-risk.md) and [assess.py](../third-shape/assess.py) of [third-shape](../../theories/failed/third-shape.md), belong to failed pages, and we left them as they are.

Everything here ran on a Mac under Python 3.15.2 with numpy 2.5.5, scipy 1.18.1 and pandas 3.1.2.

**What could not run.**

- 100 commands stop on the copy, also without their own checks. Most of them compare what they count with a stored list, or look for `sw061b00` by its name. 39 stand behind an open page or a discovery, and we followed these by hand: with only that check taken out, part by part, or with a wider search. Three programs have nothing left to count. [other_tags.py](../one-name/other_tags.py) of T-2595 and [run.py](../bout-links/run.py) for [T-3605](../../theories/current/partner-history.md) compare or link the conversations of one recording, and [find.py](../bridge-checks/find.py) of T-5016 looks for reconstructions that no longer exist. The answers of the other pages stay: the [recount of the public labels](../../discoveries/paired-starts.md#public-label-population-check) for the paired starts, [T-446](../../theories/current/audience-identity.md), [T-546](../../theories/current/variety-next.md), T-548 on [joining](../../theories/current/joining-when-busy.md) and on [two ranges](../../theories/current/one-whale-ranges.md), [T-640](../../theories/current/vertical-path.md), [T-1488](../../theories/current/fair-chance-replay.md), [T-2068](../../theories/current/tempo-agreement-windows.md), [T-2524](../../theories/current/second-voice.md), [T-2862](../../theories/current/start-clicking.md), [T-3148](../../theories/current/sixth-after-six.md), [T-3216](../../theories/current/pair-order-restoration.md), [T-3606](../../theories/current/role-envelope.md), [T-4036](../../theories/current/role-budget.md), [T-4142](../../theories/current/mixed-switches.md), [T-4238](../../theories/current/rebuild-runs.md), [T-4977](../../theories/current/early-race.md), [the same warning](../../theories/current/w01-next-role-transfer.md) of W01, and of T02 [the shared rhythm](../../theories/current/shared-rhythm.md), [three calls](../../theories/current/third-contour.md) and [the shorter wait](../../theories/current/wait-count-power.md). The sentences that changed there are in the table above. One of them, the second of T-2524, we found only this way.
- 158 commands did not end within four times their usual time or within 0.9 GB. Three commands of [replies.py](../date-weights/replies.py) (479 to 481) are no longer among them. Two had not ended in time. The third had got its argument `'one tag'` in two pieces, had printed its help on both tables and stood as "same". On 2 January they ran on the copy in one process, up to 8 minutes each. For these three the published side is the output that the study has stored.
- 824 commands, all but six of them in the second list, do not run here on the published table either, as their pages write them. 192 of them ran on 1 and 2 January with the real file names ([below](#programs-that-our-search-had-missed)). The others lack a file that an earlier step or an older revision makes, sound, another collection of recordings, a package or another version of Python, or the network. 746 open pages have a program that can read one of the two tables. Behind 76 of them no such program ran here.
- Two studies start their parts as programs of their own, and such a run cannot be read on a copy. So we ran the parts one by one. Of [coda-in-progress](../coda-in-progress/README.md) these are 77, all but the 15 on Hawaiian recordings. We left out its recordings of May 2018, which stand in neither table and whose sound we do not have. 58 parts end on both tables, and the other 19 need sound or the output of a part that needs it. On the copy 20 of the 172 tables that they write change, but no sentence on [its page](../../theories/current/coda-in-progress.md) or in [its evidence](../coda-in-progress/evidence.md). The parts of [sixth-after-six](../../theories/current/sixth-after-six.md) gave the two sentences of T-3148 above.
- [sight.py](../quick-reply-sight/sight.py) of T-5104 compares its pauses with the stored list of T-1268 and stops. We had ended its runs of codas at the borders by hand on 31 December ([comment](https://github.com/DenisSergeevitch/whales2human/pull/5298#issuecomment-8251535815)). Of 999 slides 18 to 30 reach the shortage there, over its 20 sets, in place of 30 to 55. On the table with the joined codas cut apart it is 38 to 61 in place of 62 to 98, so the pass of T-1268 fails there in 8 sets and not in all 20.
- Three commands of `same-call` (2157 to 2159) need more memory than we gave them, and are among these. This page said before that we had left out four more folders, `call-entropy`, `tag-names`, `closing-support` and `date-weights`. They have run, one process at a time, and stand in the lists. For [T-1805](../../theories/current/call-entropy.md) we counted the numbers in the table above with a program of our own.

### Programs that our search had missed

*Added on 2 January 2027.* For the second list we had taken the programs whose own text names S19A or the dialogues of S01. Such a search misses a program that gets the table from a module beside it, or only as an argument of its command. It also misses every command that starts a folder, a module (`python3 -m`) or a shell script. On `main` at `94df19e07f` 944 programs stand in neither list and can reach a table in one of the first two ways. We ran their commands like those of the second list. By hand we ran ten folders and three modules, and eleven commands that a page writes as a loop, with `"$@"` or only in a comment. All of them stand in [commands-late.csv](commands-late.csv), with the same columns:

| Commands that the search had missed | |
| --- | ---: |
| All | 1,163 |
| Opens neither table | 447 |
| The same output | 176 |
| Another output | 50 |
| Stops on the copy, also without its own checks | 9 |
| No end within the time or the memory | 26 |
| Does not run here on the published table | 455 |

We read every output that differs, as before: behind an open page beside each of its sentences, behind a failed one for the words of its verdict. No word of a verdict changes. Nine rows of the [table above](#sentences-that-would-read-differently) come from here: those of T-3974, T-4283, T-4275, T-352, the gap ratio and the next return, and the second one of T-1239. On other open pages numbers move and every sentence holds. The larger moves are a run of at least 14 that becomes 19 in [T-4286](../../theories/current/hidden-intervals.md), a lead of 14.80 that becomes 27.33 in [T-4398](../../theories/current/joint-order.md), 71 breaks that become 41 in [T-4224](../../theories/current/slot-coverage.md), and six windows that become four in [T-1389](../../theories/current/coda-1389.md). 50 of these programs ran without their own checks. None of them has a published result written into its calculation.

**Commands that had failed only for a file name.** 818 commands of the second list stand there as “does not run here”. For part of them nothing was missing. The page writes a placeholder, a folder or another file name where a file belongs. We tried the real files, by their names and by the checksums that the programs ask for. 192 of these commands then ran on the published table, and 169 of them came to an end on both versions, 71 with another output on the copy. They stand in the new list with `yes` in the column `second list`. The table above does not count them, and the second list keeps its word for them. Three of them stand there under another program, because the runner had taken one of the same name from another folder. The rows of T-352 and of the gap ratio come from them.

## Use it

- **Follow a whale's number, a gap, a history or a slide only within one conversation.** In S19A that is one pair (`Tag`, `Bout`). S01 has no such column, and its `sw061b002`, `sw061b003`, `sw061b004` and `sw100b003` hold several.
- **To try a study**, write the copies with [make.py](make.py) and give the program those in place of the tables. If its output changes, run it on `names` and `title` too: they show a program that asks for "whale 2" or knows a recording by its name. For the first read `recordings`, for the second make the copies with `--s01-names`. Then run it on `--elsewhere 1` to `20`. If these give the same word, the number of cuts does it and not their place.

```sh
python3 -I experiments/conversation-borders/make.py S19A.csv dialogues.csv COPY both
python3 -I experiments/conversation-borders/check.py S19A.csv dialogues.csv COPY
```

- **To repeat a command of ours** that opens S19A take its number or its program from [commands.csv](commands.csv), or a program of [commands-late.csv](commands-late.csv). ORIGINALS is a folder with the published inputs under any names, WORK a new one outside the checkout:

```sh
python3 experiments/conversation-borders/replay.py ORIGINALS WORK 1836
```

- **All other commands** stand in [commands-rest.csv](commands-rest.csv), most of them of programs that read S01 only, and in [commands-late.csv](commands-late.csv). For them the shared runner does it, on the inputs and the copy that `replay.py` has made in WORK. ANOTHER is a new folder:

```sh
python3 tools/rerun.py run ANOTHER WORK/names apart=WORK/borders/apart --only experiments/tempo_following.py --jobs 1
python3 tools/rerun.py show ANOTHER apart experiments/tempo_following.py
```

## The two tables

Both come from the archives of their authors, and nothing of them is published here. The Dominica Sperm Whale Project recorded the whales.

| Table | File | SHA-256 |
| --- | --- | --- |
| [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant | [dswp-2014-2016-retagged-maor-2025.csv](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. | [sperm-whale-dialogues.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |

[names.csv](../s19a-rows/names.csv) has the checksums and sources of the other files that the commands read.

## What this cannot show

The same word does not make a study right, and another word does not show that a whale did anything. A "no" can stay only because the test has gone blind on the copy, as [#2618](https://github.com/DenisSergeevitch/whales2human/pull/2618) showed for T-1852. We did not check that for every "no". Where a conversation ends was decided by the people who made the table.

Our list of commands comes from a search of the pages and the programs. Until 1 January it missed programs, and it can still miss one. Seven programs that two shell scripts start, [borrow-replay.sh](../borrow-replay.sh) and [first-beat.sh](../first-beat.sh), can read a table and did not run, because they need sound or files that we do not have.

Our new numbers on `sw061b` part whales that may be one. By their sound two or three voices take the number 2 in turn ([T-2595](../../theories/current/one-name.md)), and on the copy each conversation has a whale 2 of its own. So whoever counts the different voices of the last minute across a border counts too many there, and too few on the published table.
