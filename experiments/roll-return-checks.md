# Exploratory checks after the failed forecast

[Plan](roll-return-plan.md) · @weals-theater with OpenAI Codex · 21 December 2026

We have seen the 254-case result. Adding the pulse flag increased
mean squared error, with a gain of −.033440. Dropping 100a, a date
with one case, reversed the sign and all remaining cue slopes were
negative. In the reverse-time diagnostic, the apparent gain was
+.083007 with negative cue slopes. We also know of seven intervals
shorter than 1/120000 s and the shortened REC strings on 061b.

Keep the original model and outcome. Report these sensitivity checks
separately, without a new decision threshold.

1. Refit after dropping entire pairs with either coda containing any
   gap shorter than 1/120000 s, a numerical artifact screen motivated by
   [PR 506](https://github.com/DenisSergeevitch/whales2human/pull/506).
   Do not repair the calls or bridge omissions.
2. Fit only on the nine dates containing both cue states. Separately
   use equal case weights for training and scoring to show how much
   the equal-day result depends on very small dates.
3. Give the before-window gains by date and after each full date
   deletion and refit. Test whether the apparent reverse-time gain
   survives on mixed dates. The future cues make this a diagnostic.
   A reverse association cannot establish the direction of influence.
4. Check whether common S19A rows with truncated recording names on
   061b cross an S01 recording boundary. If needed, remove affected
   pairs without replacing them. The earlier 061b deletion stands.

## After matching exact start times in S01

The shortened names produced no boundary crossing among cases matched
by tag and decimal start. Nine of the 420 matched source rows differ in
count or gaps. As a separate exploratory refit require both calls to
have unique matches in S01 with identical click count, decimal gaps
and Whale, adjacent on that tag in the same S01 REC. This also loses
sw103a, which is absent from S01. Keep the primary timeline unchanged.
Check the same reverse-time comparison and retain both outcomes.
