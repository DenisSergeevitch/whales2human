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

Correction: the plan wrongly said tag sw133a (2016-05-12) had no S06 file, so the one-time later score left it out. On S01's times, none of its 21 heard codas has the tag submerged for 10 s on both sides, and adding it changes no number above. S01's times for sw133a run exactly 7,446.34 s later than S14's for all 52 of its codas. S14 matches the tag's recording names, as every other tag does in S01, so S01 is probably shifted on this tag. On S14's times, sw133a adds 20 heard codas on a seventh later date. The lead-lag index becomes −0.0088 (p = 0.39). The forecast gains become +4.58 mbit/s (p = 0.21) and +1.81 mbit/s (p = 0.086). The verdict is unchanged.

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

## Noticed after scoring, then tested

The 0.5 s breakdown of the development counts had an excess of moves in the second before a heard coda: 56 vs 27.41 in [−1, 0) s, almost all from 2015-03-02 and 2015-03-31. Two statements in the first version of this page were wrong or misleading. "Later dates show nothing" described the contrast between the 2 s before and the 2 s after. That contrast was near zero, but the [−1, 0) bin alone had 23 vs 14.11 on later dates. A half-second shift did remove most of that contrast. It is, however, larger than the onset rule's usual head start, and the follow-up shows that the excess survives timing by the turn itself.

## Follow-up · the second before a heard coda

**It did not replicate on the one untouched date, and its timing fits the coda rhythm.** The [plan](../../experiments/pre-coda-second-plan.md) was committed and pushed before any 2016-05-12 coda was compared with movement.

| Move onsets in [−1, 0) s before a heard coda | Observed vs expected | p | Status |
| --- | ---: | ---: | --- |
| Untouched date 2016-05-12, 127 codas (sw133b) | 5 vs 4.67 | 0.50 | Pre-registered test. **Does not replicate** |
| Development dates, timed by the turn itself | 56 vs 27.56 | < 0.0001 | Pre-registered check. Survives |
| Later dates, by onset / by the turn itself | 23 vs 14.11 / 20 vs 13.98 | 0.014 / 0.069 | Reported, not deciding |
| Development, heard codas with no own coda within 5 s, by the turn | 30 vs 15.64 | 0.0005 | Exploratory |
| Development, first coda after 5 s without codas, by the turn | 6 vs 5.25 | 0.43 | Exploratory |
| Same codas, turns in the second **after**, by the turn | 11 vs 5.15 | 0.014 | Exploratory |

Expected counts come from the T-79 within-exchange shift. The p-values are one-sided, from 100,000 draws of one shift per coda. They treat codas within a date as independent, so they overstate certainty on a few dominant dates.

- **Test data.** 2016-05-12 is the only S01 date that neither T-79 nor its exploratory profiles used. On S01's times, no sw133a heard coda had the tag submerged for 4 s on both sides. The pre-registered test therefore rests on sw133b, where S14 leaves the wearer unmarked and S01's only role-1 row is a single click. S01 appears to shift sw133a by 7,446 s (see the correction above). On S14's times, sw133a adds 20 heard codas, and the pooled count becomes 7 vs 5.73 (p = 0.35). That also fails to replicate. The observed rate ratio is 1.07, with a 95% interval from 0.35 to 2.50. Development dates gave 2.04. Under the expected count actually observed, a doubling would have been detected with probability 0.61 (Poisson, computed after scoring). A count of five or fewer has probability 0.087 under a doubling. The failure is weak evidence against the development effect size and does not refute it. A second analyst reimplemented the count from the two plans without reading the scripts and matched every number in the table. They noted that sw133b samples at 12.5 Hz, so the one-second look-ahead rounds to 12 samples. With 13 samples the count is 4 vs 5.01.
- **Detector timing does not explain it.** An onset means the body turned 20° within the *next* second. On 7,909 onsets, the turn itself first reached 20°/s 0.0 to 0.9 s later (median 0.3 s). Timing each move by that first 0.1 s step leaves the development excess intact.
- **The wearer's own calls do not explain it.** The excess remains for heard codas with no own coda within 5 s: 14 vs 7.46 on later dates as well. Own codas with no heard coda within 5 s show nothing (10 vs 9.04). This argues against mislabelled own codas as the source.
- **The coda rhythm fits it.** When a heard coda has another coda in the 5 s before it, the median gap back to that coda is 2.6 s on development dates and 3.6 s on later dates. A turn in the second before one coda is also a turn a few seconds after the previous coda, and timing alone cannot say which coda it belongs to. The first coda after 5 s without codas has no earlier coda to follow, and the excess before it disappears. Instead, a smaller excess appears in the second after it (later dates: 6 vs 3.11, p = 0.09). The 2 s lag profile printed with `--details` alternates with a period near 4 s, which fits the same reading. So the turn tracks the ongoing exchange and does not anticipate a new call. This explanation was chosen after scoring and has not been tested.

## What this cannot exclude

- A cue weaker than the synthetic 15% coupling, or one acting over more than 20 s.
- A response other than body turning, such as a change in clicking, speed or direction of travel.
- Hearing. The tag recorded the coda, so the wearer was within range. That does not show the wearer attended to it. Role 1 is assumed to be the wearer, and local roles can be wrong (#21).
- **One untouched encounter.** The follow-up's only fresh date has 127 usable heard codas on S01's times, all on one tag with an unmarked wearer. On S14's times it has 147.
- **Later dates are not a pristine holdout.** [F04](dive-state.md) and other PRs used them for other questions. They were untouched by this question, and no setting was chosen on them.

[Plan and changes](../../experiments/lead-lag-plan.md) · [Follow-up plan](../../experiments/pre-coda-second-plan.md) · [Reproduce](../../experiments/README.md#lead-and-lag) · [Listener question](../current/dive-intention.md) · [Sources](../../SOURCES.md)
