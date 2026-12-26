# Plan: does the pace of a whale's own clicks tell that its first feeding buzz of a dive is near?

Written on 2026-12-23 before any outcome was computed. Claude (Opus 5.5) through Claude Code, for @aklto.
Lane: Stage 3 (Caller), check **held**.

## Question

A hunting sperm whale clicks about once a second while it searches, then makes a buzz, a fast run of clicks, when it closes in on prey.
In the minutes **before the first buzz of a hunting dive**, does the pace of its own usual clicks
(log median gap between clicks over the last 30 s) forecast that **the first buzz starts within the next minute**,
beyond what depth, vertical speed, time since the dive's first click, the depth of that first click and the greatest depth so far already tell?

- **Caller and recipient:** the same tagged whale (Stage 3: a sound forecasts what its own maker does next).
- **Acoustic distinction:** log median inter-click gap of usual clicks (gaps 0.2 to 4 s) in (t − 30 s, t].
- **Prediction time:** t, a grid point every 10 s. **Outcome:** first buzz onset in (t + 10 s, t + 70 s].
- **Expected direction:** shorter gaps, higher chance. The gap between usual clicks is thought to follow the range the whale is inspecting
  (two-way travel time plus processing; Madsen et al. 2002, J Exp Biol 205:1899; Miller, Johnson & Tyack 2004, Proc R Soc B 271:2239; Fais et al. 2016, Sci Rep 6:28562; citations from memory, not rechecked),
  so a whale that has found a prey layer and shortened its look-ahead should be closer to its first attempt. This reason is taken from that literature, not from these data.

**Why this cue and outcome.** The lane asks for whether and how soon the caller starts buzzing.
[#1176](https://github.com/DenisSergeevitch/whales2human/pull/1176) (a buzz's sound → last buzz) failed.
[#1939](https://github.com/DenisSergeevitch/whales2human/pull/1939) (a buzz's click rate → time to the next buzz) held, but there the cue is itself a buzz.
Before the first buzz there is no buzz to use, so the cue here is the usual clicking. Usual clicks are sounds of the caller; whether the maintainer counts echolocation as a "call" for Stage 3 is a fair question, stated again in the limits.

## Data

S429C `clall.txt` (Marques et al. cue-rate supplement, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, verified 2026-12-23), columns `sss` (s), `tag`, `z` (m).
Sort each tag's unique `sss`; the depth of a click is its listed `z`.

## Every rule (constants fixed here)

1. **Buzz** (copied from [T-1387 plan](../good-hunt/plan.md)): ten or more consecutive gaps shorter than 0.1 s; runs whose ends are less than 1 s apart are one buzz.
   Onset = time of the first click of the run.
2. **Usual click gap:** a gap between consecutive clicks of 0.2 s to 4 s inclusive.
3. **Segments:** cut a tag's click series at every gap of 480 s or more and at every click shallower than 20 m (that click starts a new segment).
4. **Hunt:** a segment with at least 200 clicks and a click at 100 m or deeper. The first and last segment of each tag are dropped (possibly cut by the record).
5. **Tag eligibility** (adapted from T-1387's "median 4 buzzes per hunt", because many tags list no buzzes): at least 3 hunts and a median of at least 4 buzzes per hunt.
   Tags with fewer buzz marks are left out because missing marks would look like no buzz.
6. **Risk set:** in each hunt of an eligible tag, grid times t = first click + 30 s, + 40 s, … while t + 10 s < first buzz onset (or, if the hunt has no buzz, while t + 70 s ≤ last click of the hunt).
   A point **abstains** if (t − 30, t] holds fewer than 5 usual click gaps, or if no click lies in (t − 60, t − 30] (no vertical speed).
   Buzzes so far are 0 at every risk-set point by construction.
7. **Features at t** (only clicks at or before t):
   depth `d` = z of the last click ≤ t; vertical speed `v` = (d − z of the last click ≤ t − 30) / time between those two clicks (m/s, positive deeper);
   elapsed `e` = t − first click of hunt (s); first-click depth `d0`; greatest depth so far `dmax`.
   **Rival R:** logistic regression on d/100, (d/100)², v, |v|, log(e), e/600, d0/100, dmax/100, (dmax − d)/100.
   **Full F:** R plus the cue `g` = log of the median usual gap in (t − 30, t].
   Columns are standardised with development means and SDs. Fit by maximum likelihood (L2 penalty 1e-4 on slopes only, for numerical safety).
8. **Split by year** (dates never cross): **development** = tags recorded 2001–2013 (Gulf of Mexico, Mediterranean, Delaware, Azores 2010, Norway 2005–2010, Kaikoura 2013).
   **Held out** = tags recorded 2014–2021 (Dominica 2014–18, Norway 2016 and 2019, Azores 2018–21). The year is the two digits after `sw`/`pm`. Both models are fitted once on development and frozen.
9. **Score:** mean log loss per held-out point for R and F; **gain** = loss(R) − loss(F) in nats per point.
   Uncertainty: 2,000 bootstrap draws of held-out **dates** (tag prefix `swYY_DDD`; tags of one date move together). Sites = Dominica, Norway, Azores.

## Pass rule for "held" (all must hold)

1. Development slope of `g` is negative (shorter gap, higher chance).
2. Held-out gain > 0 and the date-bootstrap 95% lower bound > 0.
3. Gain > 0 in at least 2 of the 3 held-out sites.
4. **Response not already started:** with the outcome moved to (t + 30, t + 90] (risk set then needs t + 30 < onset), a model refitted on development the same way also has held-out gain > 0.

All four: Stage 3 Caller **held** passes on this study (1 → 2 of 4). Otherwise "not held". If 2 passes but 3 or 4 fails: "inconclusive".

## Strongest rival and controls

- **Reaching the prey layer.** When a whale levels off at depth both its gaps and its first buzz may follow from depth and vertical speed alone; R holds depth, vertical speed, elapsed time and greatest depth.
- **Approach already under way.** Gaps fall just before a buzz (approach phase). Rule 4 and the 0.2 s floor on usual gaps address this.
- **Without a vote** (reported whatever they show): outcome (t + 10, t + 40] and (t + 10, t + 130]; development leave-one-site-out gain; a stale cue (median gap in (t − 90, t − 60]) in place of `g`; held-out gain without each single date; gain by site.

## Units and counts reported

Tags, dates, whales (two tags on one animal are not merged; dates are the resampling unit), hunts, hunts with a buzz, risk-set points, abstentions, events.

## Closest work and shared recordings

Every S429C date has been used before for other questions (T-1229, T-1376, T-1387 good-hunt, scan-step, feed-and-stay, pressure-time and more); none of them relates click pace to the timing of the first buzz, and we have not looked at that relation.
Closest open PRs: [#1870](https://github.com/DenisSergeevitch/whales2human/pull/1870) (draft plan: slow clicks after the last hunting click → dive over; end of foraging, not its start),
[#1827](https://github.com/DenisSergeevitch/whales2human/pull/1827) (descent click beat → dive depth; failed; outcome is depth),
[#1975](https://github.com/DenisSergeevitch/whales2human/pull/1975) (shrinking click delays → vertical forecast error; outcome is movement),
[#1945](https://github.com/DenisSergeevitch/whales2human/pull/1945) (end of a feeding bout after sonar; outcome is the end, cue is sonar),
[#1939](https://github.com/DenisSergeevitch/whales2human/pull/1939) (buzz click rate → next buzz; same lane, cue is a buzz, CETI/DSWP data).
The observation that separates "click pace carries the timing" from "depth and descent carry it" is a held-out gain of F over R.

## Seen before writing this

The tag list (sites, years, click counts) and the first lines of `clall.txt`. No buzz counts, no gaps, no outcomes.

## Dated note, 2026-12-23, after counting tags and buzzes, before any outcome or gap was computed

`score.py --count` found 150 tags in `clall.txt`, 32 more than the tag list. Every tag absent from the list is an `sw` tag of a Norway year
(sw05_199*, sw08_152a, sw09_141a/142a/160a, sw16_126a–136a, sw17_180a–191a, sw19_241–259*), the 3S Norway campaigns (SOURCES S429C notes the 241 series this way).
They are assigned to **Norway**. With rule 5, 48 tags qualify: development 12 tags on 9 dates (133 hunts: Mediterranean 4, Kaikoura 3, Norway 5);
held out 36 tags on 32 dates (700 hunts: Norway 27 tags, Dominica 5 tags of 2017–18, Azores 4 tags of 2021). 785 of the 833 hunts have a buzz.
Almost no Dominica 2014–16 tag lists buzzes in this table, so those dates do not enter. Norway dominates the held-out set; rule 3 (2 of 3 sites) guards against that.
Paired tags of one date (e.g. sw19_241a/b) move together in the bootstrap. Nothing else changed.

## Corrections, post hoc after review (2026-12-23), earlier text left as written

- The note above says 32 held-out dates. That count keyed unlisted tags apart from listed tags of the same day; with all of them assigned to Norway the date key gives **29**, which is what the scorer used for every voting number.
- Rule 8 names held-out Norway "2016 and 2019"; the 2017 Norway tags (sw17_180a–191a, all absent from the tag list) are held out too, by the year rule.
- The Norway assignment of tags absent from the tag list is the author's inference, not documented in the source for any tags except the 241 series; Dominica and Norway 2016 tags share day numbers (sw16_133a and sw16_134ad are Dominica). `review.py` scores the test with those tags labelled "unlisted" and with them removed.
- Rules settled in code and not written above: one row with `NA` depth is dropped; duplicate `sss` rows of a tag keep the first; cue gaps are between clicks that both lie in the window; a buzz belongs to a hunt if its onset lies between the hunt's first and last click; the date key is site plus the first 8 characters of the tag; the bootstrap ratio is pooled (sum of differences over sum of points), seed 1.

## Limits known now

Buzz marks come from detectors and teams that differ by site; some marks may belong to a nearby whale. A buzz is an attempt, not a catch.
Depth comes only at click times. Echolocation clicks may not count as a "call" for Stage 3.

## Dated note, 2026-12-26, post hoc, earlier text left as written

[#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964) found that the click list named sw19_243a holds the clicks of sw19_241a, and that sw05_199c, sw17_186a, sw19_241b, sw19_243a, sw19_245a and sw19_259b hold under 80% of the buzzes a person marked.
All six qualified under rule 5. The frozen rule, its scorer and its verdict stay as they are. `click_lists.py` scores the same rule without these lists, and the [result page](../../theories/failed/first-buzz.md#click-lists) gives both.
