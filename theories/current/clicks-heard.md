# Does a joining whale match a call better the more of it had arrived?

[T02](shared-rhythm.md) · [#1310](https://github.com/DenisSergeevitch/whales2human/pull/1310) · @MKGaik with Claude Code (Claude Opus 5.6) · 22 December 2026 · exploratory, reused recordings
· [Plan, committed before scoring](../../experiments/clicks-heard/PLAN.md) · [Replay](../../experiments/README.md#clicks-heard-before-joining)

**Unresolved.** A whale often starts its own coda while another whale's is under way. If it picks its coda type by listening, it should match more often once more clicks have arrived. Matches were rare either way: **9 of 121** joins after at most one click, **17 of 131** after three or more. The matched difference is **+8.6 percentage points** (95% interval −4.1 to +14.9).

The frozen rule printed *failed*, because the interval ended just under the planned 15 points. **That verdict depends on the random seed.** Over 40 seeds the upper end ran from 14.7 to 15.7 points and only 8 fell below 15. A post hoc interval from leaving out dates runs from +0.1 to +17.2. We therefore claim neither an effect nor its absence. **A stronger pattern in one subgroup did not repeat** on [other recordings](#the-lead-did-not-repeat).

## Why count the clicks

Two whales may make the same type because one copies, or because both were about to make it. A finished call cannot separate these. An unfinished one can: after one click **no gap has been heard**, so there is no rhythm to copy. Copying predicts more matches as clicks arrive. A shared plan predicts no change.

We count only informative cases, where the other whale's type differs from the joiner's own previous type. Otherwise repeating oneself looks like matching. Comparisons stay within the same tag, cue type and previous type, so long types do not get an advantage for taking longer to arrive.

## Result

Data are the retagged Dominica codas of Assayag et al. ([S19A](../../SOURCES.md#s19a-retagged-deployment)), one tag per date. "Expected" is how often the same tag's voices made that type after the same previous type with **nobody near**, where at least five such codas exist.

| Clicks arrived before the start | Matches / joins | With a reference: matches vs expected |
| --- | ---: | ---: |
| 0 | 5 / 58 | 3 vs 3.9 of 47 |
| 1 | 16 / 128 | 7 vs 8.7 of 102 |
| 2 | 6 / 75 | 4 vs 3.9 of 61 |
| 3 or more, call unfinished | 6 / 73 | 6 vs 3.7 of 61 |
| Whole call | 29 / 190 | 20 vs 12.4 of 151 |

This table covers all 524 informative joins. The primary score uses the 252 in strata with both arms. **Whales that joined blind did not match more than chance**, so these joins give no sign of a type agreed in advance. That reference ignores changes within a day.

## Trying to break it

The first four rows were planned. The rest are post hoc.

| Check | Informed minus blind |
| --- | ---: |
| Joiner wears the tag, so arrival at the recorder is arrival at the listener | +5.5 points (−5.3 to +30.7) |
| Informed only while the other whale was still clicking | +2.1 (−28.1 to +13.8) |
| Informed only after it had finished | +10.5 (−1.1 to +17.7) |
| 0.3 s allowed for travel · click count instead of type | +7.5 · +8.3 |
| Without 2 March 2015 (180 of 252 cases) | +4.7 |
| **Without the largest recording label, `sw061b00` (144 cases)** | **+3.9, p .30** |
| Also matched on silence since the joiner's own last coda | +8.4, p .029 |

The planned shuffle gave p .013. It treats codas in one recording as independent, and it loses its strength when that one recording label goes. The rule itself behaves reasonably: with planted outcomes at the observed 7.5% base rate it wrongly said *failed* in 3 of 150 runs with a true 15-point effect. At a true 8.6 points it was inconclusive in 92 of 150.

## A lead, and why it is not a finding

Pulse spacing inside clicks differs between whales of different size. In pairs whose spacing differs by more than 0.1 ms, matches rose from **1 of 62** to **12 of 70**, +17.3 points (+6.7 to +28.4). In pairs with similar spacing they did not, 7 of 49 against 4 of 46. A real response could be blurred where callers are confused. Four facts hold us back.

- We chose this split after seeing the main result.
- About half the gap comes from blind joins matching **less** than expected, 2 against 5.7. Informed joins had 11 against 6.5. Copying does not explain the first part.
- 10 of the 12 informed matches followed a **finished** call. Only 2 of 12 unfinished ones matched, too few for the test that motivated this page.
- 8 of the 12 come from 2 March 2015. Without `sw061b00` the difference is +16.4 points with p .056.

## The lead did not repeat

We [froze the split](../../experiments/clicks-heard/TRANSFER.md) and scored it once on 33 remote recordings from 2022–23 ([S62R](../../SOURCES.md#s62r-remote-codas)) and 19 tag clips from May 2018 ([S04](../../SOURCES.md#s04-may-recordings)). Voices were told apart only by pulse spacing in the audio.

| | Matches / joins | Expected with nobody near |
| --- | ---: | ---: |
| At most one click | 4 / 22 | 1.4 |
| Three or more | 13 / 73 | 7.8 |

**Both arms matched 18% of the time.** The difference in excess is −4.8 points (90% interval −25.0 to +14.3, p .71). The frozen verdict is *unresolved* because the interval is wide. The sample was below the 60 per arm this page first asked for, with 46% power at the earlier rates. The planned likelihood ratio favors the expected rates over the earlier ones by about 500 to 1. Much of that comes from four blind matches where the earlier rate predicted fewer than one.

**The voice's own habits are enough here** (post hoc). Compare each join with the same voice's other codas in the same recording that also followed a type unlike the cue. Informed joins matched 4 of 50 against 3.8 expected. On S19A they matched 19 of 106 against 11.5, an excess of +7.1 points with a 95% interval of −2.4 to +14.8. We retire the pulse-spacing lead.

## Limits and next test

After the plan commit the scorer gained one stored field for the later checks. Its scored output is byte-identical.
Caller labels were made afterwards, partly from timing. Every date had been used before. For a joiner without the tag we do not know when clicks reached it. In the second sample a cruder type rule changes 13 of 95 match decisions. Even a firm result would show a dependence on what had arrived, not intent or meaning.

**What a decisive test needs.** At 80% power and a one-sided 5% level, independent joins would have to number about 34 per arm for .02 vs .20, 128 for .05 vs .14 and 306 for .07 vs .13. At the yield of the second sample, 22 blind joins from 1,621 codas, that is roughly 2,500, 9,400 and 22,600 codas. Clustering raises these numbers. Another split of the public tables will not settle it. New dates with callers assigned without timing could.
