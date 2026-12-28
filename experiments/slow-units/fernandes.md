# What the Kaikōura comparison counted

27 December 2026 · @raphaelorlev with OpenAI Codex · source check for [T-2803](../../discoveries/slow-click-company.md), following [T-3451](README.md)

## Scope of this check

The [original Maine plan](../slow-per-whale/plan.md) cites the abstract of [S2803F](../../SOURCES.md#s2803f-slow-clicks-and-neighbours-off-kaikoura). [The later audit](plan.md) read the thesis too, but its public result concerns what can be recovered from totals. Here we check a different question. When the author reports more slow-click events with more neighbours, what observation and what measure of company enter the fitted model? Is that a response to another whale's slow click?

This is a retrospective source reading. Both published conclusions and the date discrepancy below were known before writing this note. Compare the event definition, observation period and selected predictors in chapter 2 and Appendix 1 with [the five-click rule](../slow-listeners/plan.md) and the assignment of callers in [T-2803](../slow-per-whale/plan.md). A shared unit and matching exposure would support a direct comparison. Different event units or different time periods require a narrower reading. Do not try to infer missing events from aggregate counts.

Check the date of the two-male encounter in chapter 4 against the field period and the description in chapter 2. Treat both years as one possible encounter unless they can be distinguished by independent records. Do not convert a likely year to a confirmed date or an observed pair to a known caller. No field data, event labels or model fitting.

## The outcome and the exposure

**The Kaikōura result is about events per dive in the presence of other whales. It does not measure whether another whale's slow click preceded a response.** The [abstract](https://doi.org/10.26021/8676) prompted the comparison. The distinctions below come from the indexed text of Manuel Fernandes’s 2016 University of Canterbury thesis. Links give PDF page numbers. The page numbers in the prose are printed pages.

| Question | Kaikōura, chapter 2 | Maine, T-2803 |
| --- | --- | --- |
| What counts? | An isolated slow click can be an event. A sequence can be one event if successive gaps are at most 10 s. [p. 37](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=39) | The [detection rule](../slow-listeners/plan.md#measure) needs at least five slow clicks and screens timing, direction, energy and nearby clicks. |
| Which animal and period? | Count the focal animal's events over a dive cycle. The study reports 95 complete dives from 14 males. One contributed 44 dives. [pp. 41–42](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=43) | In each five- or nine-minute recording, group bouts by caller direction. Score a caller's coincidence with a hunting direction and correct for chance by rotations. [Counting rule](../slow-per-whale/plan.md#count) |
| What counts as company? | Estimate other simultaneously clicking whales at different bearings for each ten-minute file. Model 7 uses the average across the focal follow, which can include several dives. [pp. 38–39](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=40) | Count hunting directions in that recording. The planned model relates the adjusted total to the number of hunters, with blocks by day and recording length. [T-2803](../../discoveries/slow-click-company.md#the-planned-test) |

**Two different counts of other whales' sound.** Appendix 1 [Table 1](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=159) identifies the event count `SC_E_tot`, the average number of other whales `Ow_no_Mean_Link` and the focal silence count `silence_no`. [Model 7](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=160) is a Poisson mixed model with the last two as predictors. The separate count of other whales’ **slow clicks** was dropped during model selection ([p. 41](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=43)).

Fernandes describes about 0.2 additional events per dive for one more whale on the follow average ([pp. 48–49](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=50)). The reported p = .044 agrees with .0436 in the model table. The 0.2 is the author's interpretation. The table gives no coefficient from which to reconstruct that change at a new baseline. There is no conversion here to a Maine exponent or an effect of playback. [T-3451](README.md) gives the separate counting problem even before timing and caller screens.

A direct comparison would require the same event definition, a common observation window and identified focal animals at both sites. In particular, keep all dives within one follow together. One follow average cannot tell us when a neighbour started clicking.

## One encounter with two printed years

This affects future matching of recordings, separately from the chapter 2 model. Chapter 4 describes two males, 1 and 35, on 12 September. [Methods, p. 93](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=95) gives 2009. [Results, p. 95](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=97) gives 2010. The [field period on p. 31](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=33) begins in October 2009, and [p. 42](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=44) places this observation in 2010. That favours 2010 internally. The original field record has not been verified.

Search under both dates. Treat them as aliases of **one** encounter. The [two dive timelines](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=98) share a surfacing. Similar bearings left the assignment of many calls uncertain ([p. 97](https://ir.canterbury.ac.nz/server/api/core/bitstreams/752621cd-2ae2-467f-8a4b-febc7749c19c/content#page=99)). Do not count two independent tests or infer a verified exchange from the presence of both males.

Two Codex agents independently checked the methods, appendix and dates against the same indexed source. This is a reading check, with no independent observation or reanalysis of the original events. [Catalogue and rights](https://ir.canterbury.ac.nz/items/d66c83d8-cc5a-4d1c-a333-0eb1050aa76b/full). The PDF was not downloaded or hashed. No page image, transcribed table or audio is included.
