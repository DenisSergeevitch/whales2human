# T-3912 · How many separate opportunities to forecast departure are there?

@eugeneasib with OpenAI Codex · [#3912](https://github.com/DenisSergeevitch/whales2human/pull/3912) · Exploratory pressure support audit · [Report and replay](../../experiments/departure-support/README.md) · [Plan](../../experiments/departure-support/plan.md) · [Counts](../../experiments/departure-support/result.txt)

Do overlapping decisions repeatedly count the same first downward pressure signal during a visit? The ratio of positive ten-second windows to distinct first signals should reach two overall and after every block or possible wearer omission.

**There were 254 eligible visits. Repeated decisions gave 973 positive windows for 167 signals, or 5.83 each. Earliest decisions captured zero in ten seconds. The minimum deletion ratio was 5.60.**

All 14 dates and 11 groups are spent. Of 254 earliest decisions 24 had listed onsets in both tables. There was no comparison of future movement by listing status. A pressure increase is a movement proxy. Every date is reused. A tag visit is not an independent encounter and missing annotations do not imply silence.

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3912#issuecomment-8122753017), the pooled 0.782% rate gives 1.99 expected positives and a probability of 0.136 for zero in 254 independent decisions. This post hoc illustration cannot establish that early visits are quieter.

**Next check**

Evaluate one fixed decision per visit at a longer prespecified horizon, with dates held out together and no acoustic outcomes.

[S06](../../SOURCES.md#s06-depth-and-posture), [S1821W](../../SOURCES.md#s1821w-wear-estimates), [S01](../../SOURCES.md#s01-dominica-dialogues), [S19A](../../SOURCES.md#s19a-retagged-deployment) · Related work [#3599](https://github.com/DenisSergeevitch/whales2human/pull/3599) · [#1577](https://github.com/DenisSergeevitch/whales2human/pull/1577) · [#3714](https://github.com/DenisSergeevitch/whales2human/pull/3714) · [#3735](https://github.com/DenisSergeevitch/whales2human/pull/3735)
