# Does the latest nonfocal prefix matter more than its predecessor?

Local T02 follow-up by @alitsvin with Codex. Exploratory. The same
seven development dates were used in [#781](https://github.com/DenisSergeevitch/whales2human/pull/781).
That analysis rotated cues among eligible trials and used an even
reference. A local rhythm might explain any gain. Here a substitute
is available before the cue, even in a recording with only one trial.

Keep the S01 focal B returns from #781. Use masked.data with S19A
agreement, one recorder per date. In one REC the immediate neighbors
of nonfocal A must both be B. Require B's preceding opening within
30 s before A. All four series must have unique starts and good
three-click prefixes. Both B prefixes must finish before A starts.
Forecast at A click three, by 900 ms. Condition on B returning at
least 300 ms later and within 10 s of A onset. Exclude series ending
at or beyond S06 release minus 30 s. Require A's most recent earlier
same-role opening within 30 s, good with unique start and third click
before current A onset. Do not skip bad intervening calls.

Predict the first gap divided by the sum of the first two gaps of
B's return. If current A's fraction is strictly closer to older B,
predict the average of both B values, else repeat recent B. Compare
on identical events to replacing A by previous A or 0.5, repeating
and always averaging. No fitting. Use equal date means of squared
error. Report disagreements, wins and losses and all event locators.
Primary screen discards any competing marked click from another
series in any of the five prefixes padded by 10 ms. Also show counts
and scores before this screen and greedy disjoint trials after it.

Require at least three dates each with five disagreements against
each substitute, else inconclusive. Require 2% lower error than
each alternative, else retire. A candidate must still improve on
all after dropping any date and when disjoint. No hearing or causal
claim. Independently reconstruct decisions and losses from source
decimal gaps. Run python -I experiments/rhythm_specificity.py INPUT.
