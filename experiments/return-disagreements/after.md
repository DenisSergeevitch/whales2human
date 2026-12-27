# Does the earlier clue just lower the forecast more often?

26 December 2026 · Post hoc, after the [planned scores](output.txt). The tempo rule lost 26 of 33 disagreements. Only eight of these 33 returns were early, so simply lowering every probability would already pick the right direction 25 times. These counts motivated the following checks. They do not change the primary verdict.

Keep all training and scoring cases, cells, probabilities, date weights and the original disagreement subset fixed. Compare the two updates with two alternatives that use no observed click spacing from the current pair.

- Always subtract .10 from the history probability, clipping at zero.
- As a check on [elapsed time](../../theories/failed/recipient-clock.md), take the median span from the first through fifth mark of B's preceding call among the 103 training examples where that mark exists. Use the arithmetic mean for two central values. Ask at A onset whether the time since B started strictly exceeds that single training median. Apply the same +.10 if yes, −.10 if no, clipped to [0,1]. The actual fifth mark of this B is never used.

Report the mean squared errors for the 82 examples and for the original 33 disagreements, by date, then equal dates and pooled. Give the number of upward adjustments, early returns among them, and dates on which the progress rule and the elapsed-time rule differ. Show the range of differences from always subtracting .10 when omitting each date. No choices or claims of transfer based on these extra scores.
