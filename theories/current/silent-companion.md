# T-2437 · A silent listener and the companion’s coda: too few moments to tell

**Not shown, and these pairs could not tell.** On four clock-linked Dominica pairs, a Focal coda on the companion’s tag was followed by almost no moment in which the other tagged whale was 2–10 m, had stayed at least 2 m deep for five minutes, and had listed no Focal coda of its own. One such moment remained. The listener did not reach 30 m in the next minute, and neither did its two matched silent controls (`D = 0`). The planned support floor was 20 matched cues on 3 dates. The verdict is **inconclusive**. The reported p = 1.00 is floor-forced: no shift reached 20 cues, so every shifted `D` was set to 0.

@a-sido · [#2437](https://github.com/DenisSergeevitch/whales2human/pull/2437) · 2026-12-23, wording corrected 2026-12-26 after review · exploratory, reused dates. Plan, programs and checks by Composer. [Plan, committed before scoring](../../experiments/silent-companion/plan.md) (`615e83475`) · [output](../../experiments/silent-companion/output.txt) · [recount](../../experiments/silent-companion/recount-output.txt) · [replay](../../experiments/silent-companion/README.md). Parent: [T-1577](next-move.md). Same four pairs and the same shortage of silent-listener moments: [T-2440](paired-effort.md) · [#2440](https://github.com/DenisSergeevitch/whales2human/pull/2440). Together the two counts are one feasibility result: these pairs cannot support a silent-listener test after a companion coda.

## Why this question

[T-1577](next-move.md) found that a coda in the last minute forecast that a whale would not start a deep dive. Another whale’s coda, while the wearer had been silent for five minutes, was not shown (p = .17 to .31). [T-1593](../failed/next-move-again.md) found 2 such moments on nine other tags. Those tests pooled other whales, scored rests before a dive below 200 m, and did not require the listener tag to be deep enough for the coda table to list calls ([T-1487](deaf-surface.md)).

This test asks a narrower thing. The cue is a coda credited as Focal on the companion’s own tag. The listener’s tag must be 2–10 m at the cue, and at least 2 m for every second of the previous five minutes, so a missing Focal mark is usable as listed silence. The plan does not require the listener to stay at 2–10 m for those five minutes. The outcome is a 30 m descent within 60 s, against silent moments of the same listener matched on depth and time since last at 10 m or deeper.

Shared socializing predicts no difference after that matching. A listener using the companion’s call predicts fewer descents after the cue than at the matched moments, and a within-date shift of the companion’s coda times removes the difference.

## What the pairs held

395 non-disputed Focal codas on the companion tags. The first failing rule, in the plan’s numbered order, with rule 2 split into the listener cut and then the companion cut:

| First reason a companion coda was not a cue | Count |
| --- | ---: |
| Listener window not inside the listener’s on-whale cuts | 76 |
| Companion window not inside the companion’s on-whale cuts | 14 |
| Listener depth outside 2–10 m | 265 |
| Listener shallower than 2 m at some second of the previous 300 s | 37 |
| Listener had a Focal or blank-Focal coda in the previous 300 s | 2 |
| **Eligible cues** | **1** |

Of the 76 listener-cut cases, 19 are companion codas mapped before the usable window on `sw15_078c`, 49 before the usable window on `sw15_090b`, and 8 before the on-whale start of `sw15_091b` at 5,373 s. An earlier wording of this table listed “companion not on the whale” last. Under that printed order those 14 would have failed the depth rule first, and the depth count would have been 279.

The one eligible cue is on 29 April 2014. Listener `sw14_119b` was at 6.47 m when a 3-click Focal coda of `sw14_119a` ended. In the previous five minutes its depth ran from 6.27 m to 19.47 m, and 288 of the 301 one-second samples were deeper than 10 m. It had last been at 10 m or deeper 12.4 s before the cue, and it was coming up. It had listed no Focal coda in that window, and it reached 15.68 m in the next minute, not 30 m.

The listener table lists a Focal 0 copy of the cue ending about 1 ms after the mapped cue time. The listener’s own 5-click Focal coda starts 0.36 s later, and the same table lists further Focal and Focal 0 rows through the next minute. The planned silence rule looks only backward from the cue, so the cue still qualifies. It is not a silent listener in the behavioural sense.

Two matched controls also stayed above 30 m. Both are ascents: the control at 2,190 s came up from about 25.7 m, and the control at 6,410 s from about 41.5 m. An ascending whale is unlikely to reach 30 m within a minute. The control at 6,410 s falls about 63 minutes after the last coda listed on either tag of that pair, so its silence may only be missing annotation.

| Date | Matched cues | Cue departures | Control uses | Control departures |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 1 | 0 | 2 | 0 |
| 2015-03-19 | 0 | – | 0 | – |
| 2015-03-31 | 0 | – | 0 | – |
| 2015-04-01 | 0 | – | 0 | – |

`D`, the equal-date control rate minus the cue rate, is 0. The shift control sets a draw with too few cues to `D = 0`. Over the 999 seeded shifts the most matched cues any shift produced was 4, never the 20 the floor needs, so every draw ties the observed score and p = 1.00. That p-value is uninformative. A second program, written from the plan, matched the cue count, the departure counts and `D`.

A hand check of the one cue: S19A row 3507, tag `sw119a`, Focal 1.0, start 2891.0775 s, 3 clicks, end 2891.212 s. Mapped with the T-244 offset −1870.161 s, the listener time is 1021.051 s. Depth, silence, attachment and the 30 m outcome agree with the scorer.

## Rules found after the plan

These rules were not written in the frozen plan. They are named here with the count under the other reading. None of them changes the inconclusive verdict.

- The scorer starts the control grid at `ceil((on_whale + 300) / 10) * 10`. The plan’s “from the first eligible second” is 1,009 s on `sw14_119b` and gives 3 matched controls (2,189 s, 6,409 s and 21,259 s), not 2. Across 10 s grid phases the count runs from 2 to 4. `D` stays 0.
- Disputed rows use `|lag| ≤ 1.0` s. The plan says “within 1.0 s after”. Counted in both directions, the disputed count is 102 either way, and the one eligible cue is unchanged.
- The own-coda check drops disputed rows, and the future-cue check also requires no companion coda in the previous 60 s. Neither sentence is in the plan. Neither changes a count here.
- The plan’s hole rule, holding gaps over 0.15 s for at most 2 s, is not implemented. The 10 Hz pressure records used here have no such hole.

The committed programs print eligible and unmatched counts by date. The first-reason table above was recounted from the plan and the source files after review.

## Trying to break a stay

The planned checks cannot rescue or refute a stay, because they also miss the support floor.

- Future cue, a companion coda ending in the next 60 s: 4 matched moments, 0 departures, `D = 0`.
- Listener’s own Focal coda, silent before that coda: 1 matched moment, 0 departures, `D = 0`. That moment is the listener’s own coda 1.37 s after the primary cue, so it is the same exchange, not an independent contrast.
- Companion deeper than 10 m at the cue: 0 of the 1 matched cue. The companion was at 6.40 m.

No date had enough cues to drop.

## Limits

- Four reused Dominica dates. A missing S19A row is not silence except under the 2 m rule, and even then only as listed silence.
- Focal is the annotator’s credit. 37 coda pairs on 29 April, 8 on 31 March and 6 on 1 April were credited Focal on both tags and were not used as cues.
- The 2 m coverage rule, taken from T-1487, is what removed most otherwise shallow moments. Relaxing it after this count would be a new plan on the same encounters.
- The joint state used here, 2–10 m at the cue and at least 2 m for the whole previous 300 s, holds for only a small share of on-whale time. With about 395 cues, a handful of eligible moments was the ceiling against a floor of 20 cues on 3 dates. The shortage was visible from coverage before scoring.
- One cue cannot show that a companion’s clicks predict the listener’s next move, and it cannot show that they do not.

## What would settle it

Recordings in which a tagged listener is 2–10 m at a companion Focal coda, has stayed at least 2 m for the previous five minutes, and has listed no Focal coda of its own. That is the planned rule. A stricter design that also requires the listener to stay between 2 m and 10 m for those five minutes would be a new plan; the one cue here would fail it. Either rule needs at least 20 such cues on 3 dates before a stay or a departure can be read. [T-2440](paired-effort.md) asked effort rather than a 30 m descent on the same pairs and also missed its floor. The Jankauskaite Mediterranean table ([S2437M](../../SOURCES.md#s2437m-western-mediterranean-hydromoth)) does not supply a listener or its next move. Hawaii directions ([S08](../../SOURCES.md#s08-hawaiian-array), [T-1539](../../experiments/hawaii-codas-card.md)) do not supply continuous listener depth.
