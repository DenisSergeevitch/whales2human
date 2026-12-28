# Post hoc audit of second-channel coverage after #2284

The 66 sw061b mixed seconds and their aggregate differences are known.
#2280 reports joint whole-second outcomes. #2284 scores each channel
separately. #2160 matches individual events between channels. Here
ask how much of channel one's Focal 0 deficit a second ranked list
could cover. All groups refer to worksheet flags on one deployment.

Use #2280 native peaks from the clean [#3442 replay](https://github.com/DenisSergeevitch/whales2human/pull/3442) and #2284 mark order rebuilt locally from S19A, channel one first. For
each channel take its estimated count prefix, then in a separate
diagnostic take 13 on both. Rebuild channel one with the same
filter, margins, peak suppression and tie order, extending to 26
without revising the count. Require exact replay of all 13 saved
ranks. For every second compare adding channel two's entire prefix
to adding exactly as many further channel one picks. Verify enough
survivors, otherwise report missing comparisons. Charge each
proposed peak once even when the channels duplicate a target.

Credit nearest same-second worksheet mark within 240 samples, equal
split for ties as in #2284. Keep the larger of the two channels'
credits per mark. This optimistic union presumes all useful picks
can be retained. As a secondary check remove channel two additions
within 480 samples of any first-channel prefix pick before scoring
and compare to the same reduced number of next channel one peaks.
Those excluded neighborhoods overlap in target tolerance. This
rule uses only proposed times, with no mark or role feedback.

Show first, second, joint and equal-budget coverage, baseline misses,
rescues and proposals by cluster and overall, plus Focal 1 checks.
No tuning, independent replications, physical attribution, click
verification or assumed cost per proposal.
