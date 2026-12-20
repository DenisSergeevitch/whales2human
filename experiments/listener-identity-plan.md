# T-26 plan · Does knowing which whale is listening improve the forecast of its reply?

Frozen on 2026-12-20, before any reply delay was computed. Owner [@vsem-azamat](https://github.com/vsem-azamat). Draft PR [#26](https://github.com/DenisSergeevitch/whales2human/pull/26).

## Why this question

The project wants evidence about recipients. Most open listener tests pool every tag wearer into one "listener" (#1, #2, #13, #14 for movement, and the T02 group #3, #5, #6, #8, #9, #10, #16, #19 and #23 for the next opening). If listeners differ, pooling could hide a real relationship between the sound and the reply. If they do not differ, that is useful too. In that case a listener's identity, age class or social position cannot be read from how it answers in these recordings, and role inference from replies has no support here.

We first planned to compare listeners by life stage or by kinship to the caller. Scouting showed that S01 cannot support either comparison (see [Data already examined](#data-already-examined)). It has one juvenile wearer with 7 candidate replies and no tagged mother–offspring pair on the same day. The usable identity contrast is a **repeat listener**. Fork (IDN 5151) wore a tag on three of the seven development dates. So we ask the narrower question that these data can answer.

**Question.** When another voice finishes a coda, does the tag wearer's reply delay on *other* dates forecast its reply delay today better than other whales' delays do? The forecast already includes the wearer's own replies earlier the same day.

## Design

| Item | Decision |
| --- | --- |
| Acoustic event | The end of a coda attributed to a non-wearer role (`Whale` ≥ 2) on a tag. There is **no contrast between sound types**. The cue stays fixed and the listener changes. |
| Prediction time | End of the incoming coda, `TsTo + Duration`. The forecast uses only codas that started before this time on the same tag, plus data from other dates. |
| Caller | Any non-wearer role on the tag. Roles are local to a deployment and are not identified individuals. |
| Recipient | The tag wearer (`Whale` = 1), named by IDN via the join below. |
| Behaviour | Start of the wearer's next coda, `TsTo` of the reply. |
| Outcome | Reply delay in seconds, reply start minus incoming end. It is negative for overlapping replies. |
| Horizon | The reply must start within 10 s after the incoming end. Later replies count as abstentions. |
| Unit of comparison | One **tag-date**, meaning one listener on one date. Replies within a tag-date are correlated and are not independent trials. |
| Expected direction (H1) | The listener has a stable reply tempo. Its own other-date prior lowers forecast error relative to a prior pooled from other whales. |
| Rival (H0) | The shared situation (activity, group, callers present and annotation segment) sets the delay. A prior from the same whale on another date does no better than one from another whale. |

### Naming the listener

Join each S01 row to DominicaCodas rows with the same date, the same `nClicks` and every ICI within 0.5 ms. Take the IDN carried by `Whale` = 1 on each tag. Scouting confirmed one IDN per tag for role 1 and IDN 0 for every other role. The development tag-dates and their wearers are sw106a 5720, sw106b 5719, sw114b 5987, sw119a 6052, sw119b 5759, sw061b 5586, sw078a 5151, sw078b 5133, sw078c 6070, sw085a 5151, sw090a 5560 and sw090b 5151. sw114a has one wearer coda and is ineligible. The attributes come from Gero (2012, Chapter 3 and the unit descriptions). Fork 5151 is an adult female of unit U. Tweak 6070 is a male born in late 2007, son of Pinchy 5560.

### Eligible opportunities (a "turn")

1. The incoming coda has `Whale` ≥ 2. The next annotated coda by `TsTo` in the **same `REC` segment** is the wearer's and starts within 10 s of the incoming end. It must also start after the incoming coda's start.
2. **Echo guard.** Drop an incoming coda when a wearer coda started within the previous 1 s with the same `nClicks` and every ICI within 2 ms.
3. **Disputed credit.** Find tags on the same day. Estimate a constant clock offset as the mode of matched-coda time differences, using the same `nClicks`, every ICI within 2 ms and at least 3 clicks. Drop a reply if it matches, within ±3 s of that offset, a coda credited to role 1 on the other tag. Drop an incoming coda if it is credited to role 1 on both tags. This follows the [duplicate rule](README.md#which-recordings-count).
4. A tag-date enters the scoring, as either a target or a prior, only with **≥ 5 eligible turns**.

Report the counts per tag-date at every step. Include incoming codas, turns, echo drops, disputed drops, horizon abstentions, segments, whales and dates.

### Forecast

For the *n*-th eligible turn on target tag-date *i*, in time order:

`forecast = (m · median_today + k · P) / (m + k)`, with `k = 5`

Here `m` counts the earlier eligible turns on *i* and `median_today` is their median delay. With m = 0 the forecast is P. P is the prior, which is a delay from **other dates only**.

- **Self prior.** The mean of the per-tag-date medians of the same whale's eligible tag-dates on other development dates.
- **Pooled prior.** The median of the per-tag-date medians of every other whale's eligible tag-dates on dates other than *i*'s date. The same whale's other dates are excluded.

**Score.** The mean absolute error (MAE, s) over the eligible turns of the target tag-date. **Gain_i** = MAE(pooled prior) − MAE(self prior). Positive values favour identity.

## Primary test · Fork on the development dates

Targets are sw078a, sw085a and sw090b, Fork on 2015-03-19, -26 and -31. **T** = the mean of Gain_i over Fork's three tag-dates, each tag-date weighted equally.

**Null (identity permutation).** Treat every set of three eligible development tag-dates on three different dates as a "pseudo-whale". Compute T for it in the same way, with its pooled prior excluding its own members. Fork's real triple is one of these sets. There are about 96–129 sets, depending on how many tag-dates pass the ≥ 5 rule. Exact one-sided p = (number of sets with T ≥ T_Fork) / (number of sets).

**Decision, fixed now.**

- **Identity helps (candidate):** Gain_i > 0 on all three Fork tag-dates, p ≤ 0.05, and T ≥ 5% of the mean pooled-prior MAE across Fork's tag-dates.
- **Identity adds nothing (fail):** T ≤ 0, or p > 0.20.
- **Inconclusive:** any other result. Also inconclusive if a Fork tag-date has < 5 eligible turns, or if fewer than 40 pseudo-whale sets are available (p resolution worse than 0.025).

A pass would still not separate Fork from **her usual company**. Her three dates fall within 12 days in March 2015 with unit U. A pass would mean "this listener or its usual group". A fail is the more decisive outcome. Then even the same whale in similar company 5–12 days apart gives no better forecast than other whales.

## Secondary and descriptive analyses (cannot change the primary decision)

1. **Reused dates, labelled as such.** Repeat the same calculation for every whale with ≥ 2 eligible tag-dates across all 13 S01 dates. These are Fork, TBB 5759 (sw119b, sw091a, sw097a), Jocasta 5987 (sw114b, sw133a), Laius 5981 (sw100a, sw134a) and Sophocles 5979 (sw100b only, so not eligible as a repeat). The six dates from 2015-04-01 on were spent by F04 on another question. They are **not an unseen test**, and nothing is tuned on them. Report the sign of Gain per whale-date. Run a label permutation with 10,000 draws and seed 26. It shuffles IDNs among eligible tag-dates, keeps the count of tag-dates per whale and allows no whale twice on one date.
2. **The juvenile listener.** Report Tweak's (sw078c) eligible turns and median delay, and its percentile among the development tag-date medians. This is one whale on one date. **It permits no inference about life stage.**
3. **Same cue, two listeners.** On 2015-03-31, for third-party codas linked across sw090a (Pinchy) and sw090b (Fork) as role ≥ 2 on both, report which wearer's coda comes next on each tag and its delay. This is descriptive and uses one encounter.
4. **ROLE track labels.** The ROLE track may post role probabilities for non-wearer voices on the shared board before our scoring starts. If so, split the incoming codas into P(non-adult) ≥ 0.8 and ≤ 0.2. Report Fork's and the pooled median delays in each class. We skip this if their features include reply timing, because that would be circular, and we will say so. If no labels arrive, we record "not available".

## Limits stated in advance

- Partial annotation. A missed intervening coda lengthens a delay, and an empty stretch is not silence. Delays are measured only within an annotated `REC` segment.
- Role 1 is the wearer by convention. Close tag pairs share credits, as the disputed-credit rule shows. Hearing, direct paths and attention are not established.
- Callers are unidentified. Caller identity, kinship and unit cannot enter the primary test.
- One repeat whale on development dates. Whatever the result, it concerns this listener and these recordings, not sperm whales in general.

## Data already examined

The work so far is **not exploratory with respect to reply delays**. No delay, reply-time distribution or forecast error has been computed. We have seen these:

- S01 counts per `REC` and role, segment time ranges, and the IDN, unit and clan carried by each role from the DominicaCodas join, posted to the shared track board.
- Cross-tag links per same-day tag pair: offsets, link counts and role pairs, including 37 codas credited to role 1 on both sw119a and sw119b.
- **Counts of other-voice → wearer turns per tag**, without delays or horizons. Because we have seen these counts, the turn-taking *probability* is **not** used as an outcome here.
- DominicaCodas IDN counts per date and the run structure of named callers in row order for 2005–2010 dates with calves. We dropped a mother–calf design because the table has no within-recording times.
- The Project CETI coda-vowel-phonology focal metadata (whale names and tag-on times, licence unstated) was viewed only to cross-check names. The analysis does not use it.
- Thesis text for whale attributes (Gero 2012) and the literature summaries on the shared board.

## Reproduction (to be added with the scorer)

```sh
python3 -I experiments/listener_identity.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv" --details
```

Standard library only, with SHA-256 checks against [SOURCES.md](../SOURCES.md#s01-dominica-dialogues). A separate agent will reimplement the eligibility and the scores from this plan alone and compare every count.

## Revision 1 · 2026-12-20 · condition on "no reply yet"

**Status: revision requested in review, written after the original outcome was known.** Committed before any score of the revised rule was computed. The frozen text above is unchanged. Its result is kept and relabelled a **retrospective comparison of signed delays**, not a forecast.

### What was wrong

The design above fixes the prediction time at the incoming coda's end, but eligibility rule 1 only requires the reply to start after the incoming coda's *start*. A reply that overlaps the incoming coda has already started at the prediction time, so its delay is known before the forecast is made. Of the 595 eligible development turns, **244 have a negative delay** (reply start before incoming end), none exactly zero. Fork: 21/46 (sw078a), 38/115 (sw085a) and 6/13 (sw090b). Example: in S01 data rows 1556–1557 (CSV lines 1557–1558, the locators printed by `--details`) on sw085a, the incoming coda ends at 80.2994 s and Fork's reply starts at 79.8897 s, 410 ms before the decision. The running same-day median also carried these overlapping delays into later forecasts and into every prior. The original T, p and verdict therefore do not score a forecast.

### Revised rule (fixed now)

- **Prediction time** unchanged: end of the incoming coda.
- **No reply yet.** A turn is eligible only if the wearer's reply starts **strictly after** the incoming end (delay > 0) and within 10 s. Every other step is unchanged and in the same order: next coda in the same `REC` segment is the wearer's, echo guard, disputed incoming, disputed reply, horizon. Turns whose reply starts at or before the incoming end are counted as **already replied** and dropped.
- **History.** `median_today` uses only earlier eligible (positive-delay) turns on the same tag-date whose reply started strictly before the current incoming end.
- **Eligibility, priors and comparison sets rebuilt** from positive delays only. A tag-date needs ≥ 5 positive-delay turns. Per-tag-date medians, self priors and pooled priors use positive delays only. The pseudo-whale sets are every triple of revised eligible development tag-dates on three different dates.
- **Score, T, null and decision thresholds unchanged.** Identity helps: all three Fork gains > 0, p ≤ 0.05 and T ≥ 5% of Fork's mean pooled MAE. Fails: T ≤ 0 or p > 0.20. Inconclusive otherwise, or if a Fork tag-date has < 5 revised turns, or if fewer than 40 sets remain.
- **Power check, reported with the score.** The checker's oracle (Fork's self prior equal to each day's own revised median), for k = 5 and prior only, against the same revised null.
- **Reading, fixed now.** T ≤ 0 means Fork's other-day prior again pointed the wrong way, and the page stays in `theories/failed/`. If the revised verdict is "fail" only through p > 0.20 while T > 0, and the oracle shows that p ≤ 0.20 was unreachable, we report the revised forecast as **uninformative**, not as a second failure, and move the page to `theories/current/` with a stub at the old path. A pass would also move it to `theories/current/`, as a candidate needing new encounters.
- **Sensitivity, fixed now.** (a) Leave each non-Fork tag-date out of the pool. (b) k = 1, 2, 10, 20 and prior only. (c) Require the reply to start ≥ 1 ms after the incoming end, because one sw061b reply starts 0.035 ms after it, below the 0.1 ms resolution of `TsTo`. (d) Counts and medians per tag-date and per date beside the original. (e) Secondary 1 (reused dates, seed 26, 10,000 draws) rebuilt the same way. Secondaries 2–4 are descriptive and are not rerun.

### What we already know

This revision is **not blind**. The original `--details` output listed every signed delay, and follow-up F5 reported the share of replies at or below 0.5 s per tag-date (Fork: 57%, 38%, 69%). The positive-delay subset could have been read off those listings. We did not compute positive-only medians, priors, gains, T or p before this commit. The revised result is a correction of the forecast design on the same recordings, not a confirmation.

### What the revision cannot fix

- Turns are still selected on the wearer's coda coming next within 10 s. The forecast is of *when*, given that the wearer replies next, not of *whether* it replies.
- Conditioning on no reply yet removes the overlapping mode of the delays. If a personal tempo lives mostly in how often a whale overlaps, this revision cannot see it. The original signed-delay comparison, which can, is retrospective only.
- The disputed-reply guard still looks at the reply coda's cross-tag credit. It filters ambiguous labels and enters no forecast.

Run with `--no-reply-yet` on the scorer and the checker.

**Erratum, added after the Revision 1 score.** The example under "What was wrong" names the wrong locators. The incoming coda and Fork's reply are CSV lines 1556 and 1557 of `sperm-whale-dialogues.csv` (header = line 1), as printed by `--details` and cited in review, not "data rows 1556–1557 (CSV lines 1557–1558)". The times and the rule are unchanged.
