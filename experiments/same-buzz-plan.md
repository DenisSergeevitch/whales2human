# Does a stroke peak favor the first of two minutes after the same buzz?

@the-big-clack with Codex · 2026-12-22 · [T01](../theories/current/dive-intention.md)

[#1241](https://github.com/DenisSergeevitch/whales2human/pull/1241)
found 37/319 vs 28/319 brief peaks after recent vs older feeding marks
but worse forecasts. Entering a feeding patch and leaving it can look
different even without a response. Here compare the **same** positive
minute on A at two lags within a single forecast. A delayed, short-lived
increase in effort should favor the first minute on B. Shared hunting
could produce persistent activity, or a short pulse too.

Exploratory. Prior reading includes [#495](../theories/failed/stroke-transfer.md),
[#613](../theories/failed/buzz-order.md), [#216](../theories/failed/regular-time.md),
[#1154](../theories/failed/buzz-maneuver.md) and #1241. Checked the
file digest only for this new endpoint. No 2019 rows used. Fit on two
whole [S148M](../SOURCES.md#s148m-norwegian-minute-records) groups and
predict the third in turn, grouping UTC overnight rows and all views.

| Deployment | Full mtab views, baseline minutes only |
| --- | --- |
| 18–19 July 2005 | 199a/b/c |
| 1 July 2017 | 182a/b |
| 5–6 July 2017 | 186a/b |

No partial dates or alternative views (S23, S101B) across splits.
Use ledger SHA-256 and Start_UTC, no alignment to behavior. Tag
assignments per S95T and S101T as summarized by #216. No verified
arrival, hearing, continuous attachment or individual independence.

At each B minute boundary t at ≥20 m take A's latest boundary u
30 to <90 s earlier. Require five prior consecutive baseline minutes
on both with finite counts (fl_rate, nBUZZ), regular and buzz time
(RC_prop, BUZZ_prop) and depth_first through each boundary. In the
trio choose the qualifying A with shortest lag then name before
testing marks. x=1 for A's final two minutes 01, x=0 for 00
(positive means any start). Abstain on 10/11. Zero allows ongoing
sound. Use three subsequent finite baseline B stroke counts. Log
missing follow-up by class. A peak exceeds each adjacent count by
≥2. y = peak at t minus peak at t+60, so ties are zero. Forecast both
at t. Never require future A silence for selection.

H uses B's five stroke counts, regular and buzz times, binary start
flags, depth changes and boundary depth. C adds same A histories
except final minute's acoustic measures, absolute depth gap and lag.
Fit y and expected x (q, clip to [0,1]) by ridge regression with
training standardization, free intercept, summed squared error plus
10 times squared slopes. Add .05(x−q) to C, a five-point differential
motivated by the scale of #1241. Mean squared error within deployment,
equal weight across three. Require ≥15 marked, ≥30 controls and ≥2
marked discordances per group or inconclusive. Retire if mean saving
<.0001 against either H or C, fewer than two gains vs C or nonpositive
equal-group marked minus control mean y. Candidate also needs gains
over C after every scored-group deletion and add-one upper tail ≤.05
against 1999 cyclic rotations of x within sorted A,B,UTC half-hour
blocks including zero (fixed q, numpy default_rng 1241). Otherwise
inconclusive. No tuning.

Check the same raw contrast with peaks centered at t−5 and t−4
(minutes, require baseline finite flank t−6), ending before the positive
minute. Check B without rising strokes or any buzz time in the last
two minutes, and A with no further start during the next minute
(retrospective only). Shift A clocks ±20 s and rebuild. Verify masked
features and independently recount from source locators. Run python3
-I experiments/same_buzz.py on external Manuscript_mtab_etab.Rd and
an external CSV destination. Preserve errors, exclusions and plan.
Next seek paired arrivals and prey echoes on the same dives.

## After the primary score

10 first vs 22 second, H/C/F .154427/.157596/.158231. Retire.
The restricted contrast was +.00405 vs −.06839 overall. To describe
what the restriction removes, split by any B buzz time over the last
two minutes and rising last stroke count. Also keep just the first
decision per A row (earliest t, then B name) to check trio reuse.
Both are descriptive checks on the same data. No new rule or refit.
Full overnight groups include July 2 on both 182 tags as planned
under the July 1 deployment start.
