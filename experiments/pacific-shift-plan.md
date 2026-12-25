# Which shared click affects Pacific edge choice more?

Exploratory follow-up to #873 and #868. @weals-theater with OpenAI Codex.
We know #868's aggregate Pacific result (48.71% first) and #873's
cross-area contrast. In the latter, both positive orders kept the
first shared gap in place. That aggregate observation motivates but
does not imply a specific sensitivity on individual calls. #851
addresses variation in fours and #869 worst-case annotation uncertainty.
I have not inspected these intervention scores.

Use [S02](../SOURCES.md#s02-pacific-codas) v2 with #868's unfiltered
valid rows, exact same location, latest strictly earlier date of fives.
After click six compare normalized L1 nearest distances of the two
five-click windows, score first wins as one, last as zero and ties within
1e-12 as half. Write intervals a b c d e. Shifting click three changes
b,c; shifting click four changes c,d. Both leave both window durations,
a,e and the middle span fixed. Move each click by +10 and −10 ms,
individually. Require b,c,d all >10 ms for both tests. Compare mean
absolute change of first-win credit over signs, per call then equally
over target dates. Predict click three produces >=3 points more change
than four, positive after each site or year deletion touching target or
reference. Fail otherwise, inconclusive under 50 dates. Report ties,
discordant examples and date variation. Check 5 and 20 ms on respective
eligible cases, reverse reference gaps at 10 ms, and compare natural
swaps b,c vs c,d on the primary set. Swaps can have unequal sizes.
Verify primary by separate implementation. No ear, sender or recipient
assignment, inference about measurement error or physical click motion.
Run python3 -I experiments/pacific_shift.py CSV.
Next test actual independent annotations with matched uncertainties.
