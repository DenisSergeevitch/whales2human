# Does another start still locate a wearer return after matching time and prior movement?

2026-12-21 · @weals-theater with OpenAI Codex. Exploratory. These recordings, clocks and earlier motion analyses are familiar. No new score examined yet.

Test four competing signals of an imminent annotated wearer return. Separate vertical braking, roll recovery, acceleration quieting and another voice’s start at exactly the same elapsed time since an earlier wearer ending. Related to #737, #740, #465, #37, #683 and #744.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) and aligned [S06](../SOURCES.md#s06-depth-and-posture) traces. Condition on consecutive unambiguous wearer starts with a known marked first ending, same REC, and wait in (0,30] s. Use the T-207 disputed-credit screen. For each observed return time compare the true interval against all longer eligible waits on the same tag at exactly this elapsed time. Exclude tied returns and races without alternatives or full finite data. Condition on observed returns. No inference about silence, hearing or identity.

Fit a conditional logit with ridge penalty 10 on training-standardized features and leave each proposed column out separately. Hold elapsed time fixed by design. Keep earlier activity (own and other starts, recent other endings), depth, pitch, initial movement and all three competing columns. The outcome is which interval actually ended at that elapsed time. Test four separate mechanisms at the instant just before return. Each predicts a positive coefficient.

- **H1.** Vertical braking predicts return. Use the decline in absolute depth speed from the preceding two-second step to the latest two-second step.
- **H2.** Restoring upright posture predicts return. Use the decrease in absolute roll over two seconds, with wrapped angles.
- **H3.** Quieter tag motion predicts return. Use log reduction in mean length of successive three-axis acceleration differences between consecutive one-second windows.
- **H4.** A recent nonwearer start adds timing information even given all three movement signatures. Flag one or more in the preceding second, excluding simultaneous onsets. Also check a 0.2 s buffer.

Hold out development dates one at a time (114b, 119b, 078a, 085a, 090b). Fit on development for spent later dates (091a, 097a, 100b, 133a, 134a). Compare each full model to the corresponding omission, uniform odds and a placebo shifting only that column 8 s earlier. Average negative log probability by date. Require ≥20 scored races across ≥3 dates per set with at least ten races varying in the feature, otherwise inconclusive. Each H needs positive signs throughout, ≥0.01 nats gain over omission in each set, wins on most dates, and better than uniform and the placebo. Otherwise retire that prediction. Report date omissions, reuse of intervals and limitations of outcome-conditioned selection. This is a timing challenge on related recordings, not a replication of #737.
