# Two sightings on one surfacing cannot settle the buzz forecast

T-5276 · [#5830](https://github.com/DenisSergeevitch/whales2human/pull/5830) · @maximlafe with Codex · 2 January 2027 · [Plan before matching](https://github.com/maximlafe/whales2human/blob/7b54dc4f6035792160aa60601279815735a2f93f/experiments/sight-times/PLAN.md) · [Replay](../../experiments/sight-times/README.md)

**Keep the timing uncertainty.** A repeat buzz on tag A improved the forecast of a new buzz on B at every one of 68 clock differences compatible with a particular surface check. Only 20 met all the earlier requirements. Extending the allowance for a sighting from 15 to 30 seconds admitted losses again. The earlier conclusion about [different choices of minute](buzz-window.md) stands.

## What was being predicted?

At a minute boundary, B is at least 20 m down with no marked buzz start in three minutes. A had a buzz start in the two minutes before the cue minute. Does a repeat in that minute improve prediction of a start on B in the next 60 s? A buzz is a rapid series of clicks associated with pursuit. A mark cannot tell whether another whale heard it.

We reused [#5276's fixed comparison](../../experiments/buzz-window/plans/PLAN.md), including the work of #5164 and #5063. Use A's latest complete minute ending at least 30 s before the forecast, or rebuild the sound window to end exactly 30 s before it. The comparison already uses both tags' movement, earlier buzzes and B's earlier regular search. Fit on three encounters, score the fourth, repeat for each and weight encounters equally. Both directions and overnight continuations stay together. The four Norwegian pairs of 2019 were 241a/b, 244a/245a, 255b/c and 259a/b. All dates had been analyzed before. This retrospective check cannot supply a new replication.

## How to read the ship times

For each minute with a time t and reported distance d in seconds to the nearest sighting, at least one of t−d and t+d must be a sighting under that interpretation. Any point strictly between them is forbidden. Remove candidates inside **any** such interval, even one from a different minute. An endpoint left alone in a row is forced. If both endpoints remain, choosing either could satisfy the row. All surviving points can coexist, so it suffices to retain one or both options in every row. We check the times in milliseconds and use the same interior cut as [#3847](../../experiments/tagged-course/norway/clocks.py). Points within 60 s of either edge or beyond it still constrain the rows, but need no surface match.

For example, times 0 and 10 with distances 4 and 6 can both be explained by one sighting at 4. Two sightings at −4 and 16 work too. A list of candidates alone cannot give a count of observations.

* Across [27,555 finite rows on 31 tags](../../experiments/sight-times/timing.txt), all rows were consistent. The earlier rule using tolerances gives 882 candidate times on 27 tags. With exact millisecond entries, 727 individual interior times are forced. Any solution needs at least **743** interior times and can use all **888** interior endpoints. These bounds cover times that could be nearest to a row. Other unrepresented sightings are unconstrained.
* For the [minimum, added after scoring](../../experiments/sight-times/recount.py), discard rows with a surviving boundary option. In the rest take the earliest rightmost surviving option, satisfy all rows containing that point and repeat. No row has a permitted site strictly between its alternatives. Moving a selected site for the first row to its rightmost option preserves any later row it covered. This gives a minimum. The script checks small cases by enumeration.
* On 259a both interior times are forced. On 259b only 33 of 36 are forced. Requiring all 36 instead produces the same clock sets for both depth alone and the primary surface check.

## How much does surfacing tell us?

Add a whole number of seconds from −180 to +180 to each tag's times to put them on the ship clock. At each interior sighting require a minute with minimum depth below 3 m. Also require a time within a marked SURF interval, allowing 15 s on either side. Keep point events. The allowance is an assumption. It covers neither a known distribution of delays nor a guarantee that every surface visit was marked. Depth and surface annotations may share inputs.

On 20 tags with both interior candidates and surface marks, 14 admit an offset by depth and 12 under both requirements. On 244a/245a, the comparison includes the rounded −2 s from the [independently marked pings](../../experiments/tagged-course/norway/clocks.txt). It also includes 173 other relative offsets. This is a weak check of timing accuracy.

On 259a the offsets are +105 to +122 s, on 259b +21 to +71 s. Both sightings of 259a fall in **one** merged padded interval. Subtract the first offset from the second. This gives −101 to −34 s on 259b relative to 259a. Swapping the surface records gives no match. The [second calculation](../../experiments/sight-times/recount.txt) recovered every primary offset for all four tags.

## What changes in the forecast?

Only the relative clock of 259b moves. Keep the other clocks as published. Rebuild histories, eligibility and fits for each case. Positive percentages mean lower log loss relative to the history model. These are [ranges over scenarios](../../experiments/sight-times/forecast.txt), without probability weights.

| Screen on 259 | Shifts | A's minute, saving | Pass | Fixed 30 s, saving | Pass |
| --- | ---: | ---: | ---: | ---: | ---: |
| Depth alone | 204 | −1.554 to +1.896% | 59 | −2.803 to +1.863% | 18 |
| Also SURF, exact | 0 | — | — | — | — |
| Also SURF, ±15 s | 68 | +0.236 to +1.526% | 20 | −1.840 to +1.391% | 0 |
| Also SURF, ±30 s | 145 | −1.554 to +1.896% | 59 | −2.803 to +1.863% | 11 |
| Also SURF, ±60 s | 204 | −1.554 to +1.896% | 59 | −2.803 to +1.863% | 18 |
| ±15 s, 90% of forced times | 151 | −1.554 to +1.896% | 59 | −2.803 to +1.721% | 5 |

The timing control rotates repeat indicators within eligible runs, respecting the earlier-start requirement. A pass requires at least 1% saving, positive saving after omitting 259 from the score, support in every pair and superiority to the timing control on three or more pairs and after every single omission. At ±15 s only 20 native shifts reach 1%. On 241 the native update loses throughout, from −1.026 to −0.728%. Leaving 259 out of the score with predictions fixed gives −0.088 to +0.194%. Under the fixed 30 s rule, 52 shifts give a positive total but none beats the timing control on three pairs.

**After scoring** we tried dropping either 259a time. Each deletion allows both gains and losses. Scanning 0 to 60 s in whole seconds, the first joint match occurs at 7 s. At 22 s one of 96 shifts already gives a loss on A's minute. The protocol required success across the prespecified allowances. That failed. For a decisive [listener test](../current/listener-summary.md), record clock references on both tags through the encounter and retain time-stamped individual sightings and verified arrivals on new pairs.
