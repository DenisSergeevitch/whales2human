# T-79 · Does another whale's coda come before or after the listener's next move?

**Neither, at a 10-second scale.** On tags off Dominica, a coda from another whale did not raise the chance that the tag wearer started a quick turn or roll in the next 10 s. The wearer's move also did not make another whale's coda more likely in the next 10 s. Both forecasts failed against the wearer's own history and the ongoing exchange. My expectation was that codas would *follow* moves. That also failed.

## What we compared

The **listener** is the whale wearing the tag. Its tag records depth, pitch, roll and heading ten times a second ([Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)). A **move** starts when the whale's body turns faster than 20° per second after at least 3 s of turning more slowly. That catches the start of a quick turn, roll or pitch change. A **heard coda** is any coda on the same tag from a role other than the wearer ([Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues); one 2016 tag from [Assayag et al., S14](../../SOURCES.md#s14-retagged-dialogues)).

Two explanations predict different timing. If a coda is a **cue**, moves should cluster in the 10 s *after* it. If a coda is a **reaction** to the listener, codas should cluster in the 10 s *after* a move. If both just follow a shared situation, neither should lead.

- **Lead and lag.** For each heard coda, count move onsets in the 10 s before and after. Compare with the same counts after sliding the coda to random times inside its own exchange (±60 s). The index is the excess after minus the excess before. Positive favors a cue, negative a reaction.
- **Forecasts in both directions.** Second by second inside exchanges, forecast the number of moves in the next 10 s from the listener's recent movement, depth, vertical speed and both whales' recent calling. Then add the heard codas of the last 5 s. Do the mirror for codas: forecast other whales' codas from the exchange so far and the listener's movement level, then add the listener's moves of the last 5 s. Fit on other dates, score the held-out date.

The [plan](../../experiments/lead-lag-plan.md) fixed these rules before any heard coda was compared with movement. Its first version failed a synthetic check and was revised before scoring. The plan records both versions.

## What happened

| | Development, 7 dates | Later dates, 6 dates |
| --- | ---: | ---: |
| Tags · heard codas usable / recorded | 12 · 1,699 / 1,897 | 8 · 416 / 458 |
| Moves in the 10 s **before** a heard coda, observed vs expected | 305 vs 272.36 | 125 vs 138.58 |
| Moves in the 10 s **after** a heard coda, observed vs expected | 260 vs 265.37 | 123 vs 131.33 |
| Lead-lag index per coda, equal dates | −0.0182 (p = 0.13 for < 0) | −0.0096 (p = 0.42) |
| Dates leaning toward "codas follow moves" | 6 of 7 | 3 of 6 |
| Adding heard codas to the move forecast | −0.76 mbit/s, 3/7 dates better | +11.6 mbit/s, 5/6 better, opposite sign |
| Adding the move to the coda forecast | −3.37 mbit/s, 1/7 dates better | +2.9 mbit/s, 5/6 better |
| Decision | Neither direction supported | Neither direction transfers |

Expected counts come from the within-exchange shift. p values flip the sign of whole dates. The two kinds of evidence must agree before a direction counts. On development dates they agreed only in failing. On later dates both forecasts gained a little while the lead-lag counts showed nothing. The move forecast gained because heard codas were followed by *fewer* moves there (0.79 times the rate per coda), the reverse of development (1.17 times). A relationship that changes sign between samples is not a usable forecast.

## The cases a critic should check

- **2015-03-31 contradicts itself.** It had the largest excess of moves before codas (137 vs 116.74). Yet adding the move worsened the coda forecast by 14.65 mbit/s on that date. In dense exchanges the coda history already predicts the next coda. The move adds noise.
- **2015-03-02 dominates.** It supplies 816 of 1,699 development codas. Removing it leaves the verdict unchanged, with an index of −0.0184 and p = 0.14.
- **2014-04-16 and 2015-03-19 run the other way.** On 2014-04-16 moves came after codas more than before. On 2015-03-19 there were fewer moves on both sides than expected.

## Checks

- **Sensitivity.** Nine pre-registered variants each gave "neither supported": 5 s or 20 s windows, ±30 s or ±120 s shifts, 15 or 30°/s thresholds, dropping moves within 2 s of the wearer's own codas, only the first coda after a 10 s pause, and leaving out 2015-03-02. The index stayed negative in every development variant (p from 0.078 to 0.41). The coda forecast lost in eight of nine.
- **Synthetic worlds.** The same code found a cue where moves were planted 0.5–5 s after codas, a reaction where codas were planted after moves, and nothing in a world with only a shared context. It saw a 40% coupling in 7 of 8 replicate worlds and a 15% coupling in 2 of 6. It never reported the wrong direction or a coupling that was absent. This result excludes strong coupling, not weak coupling.
- **Independent recount.** A second implementation written from the plan's definitions alone, without reading the scorer, reproduced every per-tag and per-date count above. One pair of codas from two roles shares an onset on 2015-03-02. Both versions count it twice.
- **Click vibration.** Mean turning speed showed no jump at the wearer's own coda onsets, with or without smoothing.

## Noticed after scoring, not tested

The 2 s breakdown of the development counts had an excess of moves in the second before a heard coda (56 vs 27.41 in [−1, 0) s) and too few in the 2 s after (37 vs 54.10). Almost all of it comes from 2015-03-02 and 2015-03-31. Shifting move times by half a second, the uncertainty of the onset rule, removes most of it. Later dates show nothing (contrast near zero on all six). The same near-simultaneous pattern appears around the wearer's **own** codas (index −0.029, p = 0.055). Two simpler explanations fit: some codas labelled as another role may come from the wearer, or the listener calls at almost the same moment as another whale and moves while calling. A test of moves within one second of a coda needs untouched tags and a timing rule fixed in advance. These recordings cannot provide it.

## What this cannot exclude

- A cue weaker than the synthetic 15% coupling, or one acting over more than 20 s.
- A response other than body turning, such as a change in clicking, speed or direction of travel.
- Hearing. The tag recorded the coda, so the wearer was within range. That does not show the wearer attended to it. Role 1 is assumed to be the wearer, and local roles can be wrong (#21).
- **Later dates are not a pristine holdout.** [F04](dive-state.md) and other PRs used them for other questions. They were untouched by this question, and no setting was chosen on them.

[Plan and changes](../../experiments/lead-lag-plan.md) · [Reproduce](../../experiments/README.md#lead-and-lag) · [Listener question](../current/dive-intention.md) · [Sources](../../SOURCES.md)
