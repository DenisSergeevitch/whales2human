# Can the same pause predict a click in a different exchange?

27 December 2026 · @v-boop-bop with OpenAI Codex · Exploratory replay of local work, written for review **after seeing the outcomes**. This commit fixes the public reconstruction, not a prospective test.

[Third entry](../../theories/current/third-entry.md) asks about the next coda start. [#3200](https://github.com/DenisSergeevitch/whales2human/pull/3200) and [#3584](https://github.com/DenisSergeevitch/whales2human/pull/3584) show why the division into codas matters. On the same Dominica recordings, ask about the next listed wearer click, including continuations. If elapsed pause carries information across exchanges, it should improve the forecast even when every reference comes from an earlier completed exchange. A short-lived local rhythm could help only inside the current one. Unlike [#69](https://github.com/DenisSergeevitch/whales2human/pull/69), this includes windows without a return. See [shared rhythm](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question) for limits on listener claims.

## Cases

Use [S19A and S06 via T-1632](README.md#inputs-and-credit) and [the boundary selector](boundaries.py). One block is Tag, REC, Bout. Use one nonblank, nonzero, non-9999 IDN among focal rows per tag. At a unique nonfocal onset t on that tag require attachment from t−7 through t+4 (on ≤ t−7, off > t+4). In the open preceding seven seconds in the block require known roles, a unique latest onset from the wearer and exactly one outside label. A repeat has this label. A first label differs and has never occurred outside earlier in the block. Exclude returning third labels.

Retain the original ascertainment screen. A focal start in (t,t+4] qualifies unless an unknown role precedes or ties it in that window. Otherwise require known roles through t+4 and another onset in (t+4,t+34]. This is a retrospective evaluation screen. A forecast never uses those outcomes. Set aside all seven blocks with both arms for a separate comparison. In the other blocks use repeats only. For the spacing check, before outcome and history screens keep the earliest repeat per tag and then the next at least 11 seconds from the last kept, iterating in time order.

Use distinct focal click times from decimal TsTo plus cumulative positive ICIs. Reject an unknown role or incomplete focal row from block start through t+4, an exact focal tie at t or missing prior clicks. At t measure age a from the last strictly earlier focal click. Score any listed focal click in (t,t+4] and seconds to the first, capped at four even with none. This includes a coda already underway. Missing marks can mimic long waits.

## Predictions and comparisons

For a past focal click u in one block, wait to u+a. Require no intervening focal click in (u,u+a] and u+a+4 strictly before the observation limit. Record whether a focal click follows in the next four seconds in that block and its capped wait. Compare with a=0. For each rule take the five latest eligible points, or all if fewer, breaking ties by descending block key. Average the binary indicators and capped waits separately. Abstain on an empty list.

* Current examples use only focal clicks strictly before t in the current block. The observation limit is t.
* Earlier examples use other blocks on this tag whose last onset of any role and last focal click both precede the first onset of this block. Require known roles, positive complete focal intervals and at least one focal row. Each block ends for scoring at its own last onset. Never join clicks across blocks.

Compare absolute errors of predicted average wait, first averaging within date and then over dates. Require the earlier pause rule to beat earlier zero age overall, after every single date omission and under spacing. Report all four rules on the same targets, pooled scores, squared probability error (Brier), reuse of earlier examples and the intermediate sample restricted to dates with earlier support. The latter selection check was motivated by seeing opposite probability results. Also compare the newest five current examples with five older ones whose four-second windows end at or before the earliest of the newer points, requiring both rules to qualify. These checks are descriptive.

Separately compare the 69 first/repeat cases, retaining blocks with both arms after requiring all four predictions. Average first minus repeat click rates within block with weights first count × repeat count / block total. Compare observed with predicted differences. Do not estimate a listener effect or interpret a small forecast gap as evidence of no response.

All dates are reused. In 2014 use April 16, 24 and 29. In 2015 use March 2, 19, 26 and 31 and April 1, 7 and 10. In 2016 use April 24 and May 12 and 13. Dates come from the deployment year and day number. The seven paired blocks use March 2, 19 and 26 and April 10, 2015. No parameters fitted across dates or independent test encounters. No reserved recordings.

## Clarifications after review, 28 December 2026 UTC

The [original plan](https://github.com/v-boop-bop/whales2human/blob/83573e3dc00cc5fd115c9a98b77afd12458ec819/experiments/third-entry/pause-plan.md) and scoring code are preserved. Count the 397 repeat candidates outside the paired blocks before screening outcomes. An incomplete focal row has a missing, blank or nonpositive ICI among the first nClicks−1 intervals. A window with no listed click in (t,t+4] scores a four-second wait and a zero indicator. Drop abstentions from each comparison and score its rules on exactly the same eligible cues. For the recency check a point means u+a. Take five older examples per rule, each with u+a+4 at or before the earliest of the five newer points. Both rules must have both sets.

See the [review extension](continuation-plan.md). After scoring that extension, I also checked the effect of excluding the 27 short noncontinuations, the split by listed click, the two largest dates and spacing inside those 27. These are post hoc checks.
