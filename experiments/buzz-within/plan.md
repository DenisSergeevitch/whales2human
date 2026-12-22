# Can a feeding buzz pick the minute within a dive?

@Waland2 with OpenAI Codex · 2026-12-21 · exploratory. Before acquiring
the tables I read [#339](https://github.com/DenisSergeevitch/whales2human/pull/339)
(+2.65 percentage points pooled, +9.21 on 241a/b), [T-368](../../theories/failed/buzz-direction.md),
[#401](https://github.com/DenisSergeevitch/whales2human/pull/401) on separation
and related forecasts including #273 and #442. These encounters are spent.
Pair 241 is selected for the reported excess and evidence of proximity.
No independent confirmation. No new cross-tabulation or forecast seen.

**Prediction.** A feeding buzz is a burst of rapid clicks. If A's timing
forecasts B starting one, at least half the reported positive contrast on
241 should survive comparing minutes of the *same* B dive. A's latest
mark should improve a forecast given both animals' histories. Alternative
explanation: the animals share profitable dives or dive stages.

## Keep the original denominator

Rebuild the forward comparison in [T-368](../buzz-direction/score.py)
on [S148M](../../SOURCES.md#s148m-norwegian-minute-records) and
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), including the
extra 254a and caller-only 255d for that audit alone. Use published
wearer assignments, clocks and baseline masks. No 248 or 250 double tags.
At B minute start predict a marked start in that minute (Y) using A's
last completed minute with any marked start vs explicit zero (X).
Require consecutive observed minutes, never carry a mark over a gap.
Match ordered pair, B's last two flags, depth ≥20 m now and last depth
change (<−10, >10, other). No fitted parameters here.

In each cell sum centered products of X and Y and centered squares of X.
Divide total products by total squares for the adjusted difference.
Subdivide cells by B's contiguous run of first depths ≥20 m or <20 m,
breaking at invalid depth or nonbaseline. These runs can be partial.
Report within-run products on the **original** denominator and attribute
the balance to between-run differences by subtraction. Also report the
new denominator, mixed support and within-run contrast on its own scale.
Shuffle timing by circularly rotating X in time order in each subdivided
cell (999 draws, seed 7301). This preserves the counts per cell but can
break serial dependence. Check each direction, omit each B run and
subdivide further into five-minute blocks from run start. These are
retrospective comparisons, never inputs to the forecast.

## Test an actual forecast too

Train only on 199a/b/c (2005), 182a/b and 186a/b (2017), with each
recipient minute weighted once across eligible partners. Freeze code
before opening 2019. Test both directions together for each of 241a/b,
244a/245a, 255b/c and 259a/b. Keep overnight records together.
Require B depth ≥20 m, five prior complete baseline minutes on both
tags with depth, strokes and buzz indicators, a baseline B target with
known outcome, and use A's last minute ending **at least 30 s** before
B's target plus four earlier minutes. A guard cannot establish arrival.
Use only B's first depth at decision, never its target-minute summaries.

Fit ridge logistic regressions with intercept, training standardization
and penalty 10 on slopes (summed negative log likelihood plus 5 times
squared norm). B alone uses current depth, one- and five-minute depth
changes, last and mean prior strokes, last two buzz flags and five-minute
count. Context adds A's latest available first depth, one- and four-step
changes, last and mean strokes, count and latest flag **before** the
cue (four bins), depth gap magnitude and time lag. Estimate X probability
q from those context features on training records. Add log(1.5) × (X−q)
to context log odds for Y. Compare log loss in nats against both models
on identical minutes. Report counterexamples and every miss by row key.
Challenge using a one-minute older cue (rebuild timing and features),
and report the subset with two prior B zeros to screen ongoing activity.
A zero allows ongoing clicks. No pulse, prey or reception records.

**Decision.** Require 100 mixed within-run minutes on 241, plus 100
forecasts with at least 20 of each X there. Below that, inconclusive.
Retire this joint prediction if less than half survives or the update
fails to beat context on 241. Otherwise require a rotation upper tail
≤.05, positive within-run products after each omission, ≥1% lower loss
than both alternatives on 241 and across the four equally weighted
groups, positive gain over context on three groups and after each group
omission, and a larger gain on 241 than with the older cue. Mixed
evidence is inconclusive. Give all four group scores and the central
95% range over ordered group resamples. No minute-level independence.

Run `python -I experiments/buzz-within/score.py D --dev` then without
`--dev` using the two pinned inputs in [T-368's replay](../README.md#feeding-buzzes-after-a-gap).
Independently recount the decomposition and verify predictions. Log
changes before testing them. Seek new pairs with recorded arrivals and
independent prey measurements before interpreting a success.
