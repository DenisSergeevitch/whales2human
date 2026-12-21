# W03 · Allow the lag boundary to move under the null

Exploratory reuse of [W03](../discoveries/paired-starts.md), S01 and S04.
I saw all three positive lags, the 4/252 rotation count and
[#221](https://github.com/DenisSergeevitch/whales2human/pull/221)
before planning. That check varies the boundary on real outcomes.
Here every null history gets the same freedom to choose its best boundary.

At the second recorded onset, does a short delay from the first onset
flag that both local roles will finish split fives? Score only the 19
published pairs with regular histories and marked follow-up through both
codas. Abstain elsewhere. This conditional classification uses hindsight
eligibility. Neither a forecast of entry nor evidence of a listener.
Shared timing within recordings could explain the alignment.

Run python -I experiments/lag_scan.py on the tracked paired-starts.csv.
For every distinct lag leaving both sides populated, count joint changes
at or below it. Compute the fraction of all within-recording cyclic label
rotations tying or exceeding each count. Take the smallest fraction per
history. Count how many histories attain a minimum at least as favorable
as the observed minimum, including ties and identity. Check 250 ms first.
Require a tail <= 5% overall and after dropping each positive date for
robust discrimination. If even the smallest attainable tail exceeds 5%,
call that panel unresolved. Report all rows, group sizes and misses.
No fitting, new encounters or correction for selecting the pair definition.

Timing disclosure: the plan was drafted in the research session before
enumeration. Shell access stalled. This first Git commit is retrospective,
after an in-memory calculation. Treat all results as exploratory.
Owner @serg-yalosovetsky with OpenAI Codex.
