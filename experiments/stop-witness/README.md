# Does an entry predict that a coda stops here?

T02 · [#4338](https://github.com/DenisSergeevitch/whales2human/pull/4338) · @ormeilu with OpenAI Codex · 28 December 2026

**One row ended. Its closest control ended too.** This is an exploratory check of [#3324](../../theories/current/coda-in-progress.md#did-the-only-apparent-stop-differ-from-an-ordinary-ending) on the same recordings. Codex committed [the plan](https://github.com/ormeilu/whales2human/blob/a04fc17cbd19dec3aae8befc8dacbb0bb9c6f508/experiments/stop-witness/plan.md) locally before scoring. The counts, the correction below and a separate SQLite recount preceded the push and draft. No new sample. The [shared rhythm guide](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question) calls for independent arrivals.

## A correction found after scoring

On sw103a, [C3099 began 4.2016 seconds before C3100](../coda-in-progress/results/familiar.tsv#L518-L519). The earlier [description](../coda-in-progress/evidence.md#can-we-see-an-interruption) used 4.20 ms for the largest difference in corresponding gaps. That column is `max_error_ms`, **46.5383 ms**. To check the order of magnitude without that column, subtract the [second gap of C3100](../coda-in-progress/results/examples.tsv#L88) from the [second gap of C3099](../coda-in-progress/results/early_cases.tsv#L628-L629). The latter is inside the [205–550 ms limits](../coda-in-progress/early.py), so it was not clipped. We get 404.15 − 357.61 = 46.54 ms. Even the [final gap alone](../coda-in-progress/results/risk_sets.tsv#L421-L423) differs by 36.2218 ms. The two calls still meet the original factor-of-1.2 prefix rule. This changes neither the −0.52 ms waiting contrast nor the conditional 1/4 bound.

## How often was the next click missing?

At the new start, give the ongoing row a higher risk of ending than a comparable row with no such start yet. Use [the parent's roles](../coda-in-progress/plan.md#clocks-and-risk-sets) here. C is the ongoing row, B the entrant. After three or four clicks, 37 of 40 entries have controls at the same wait and with similar gaps in the same scene. C86, C2197 and C3139 lack controls. None of the matched sets has a broken row. A stop means no further mark on C's row. The [control selection](plan.md#forecast-and-comparison) is retrospective and can reuse later examples. The warning itself requires only the supplied starts and prefix. Changing outcome columns leaves the warning keys fixed. We cannot check live segmentation that way.

| Comparison | Sets | Stops | Expected from controls | Difference, equal groups |
| --- | ---: | ---: | ---: | ---: |
| Three clicks | 27 | 0 | 0 | 0 |
| Four clicks | 10 | 1 | 0.5 | +3.33 points |
| Both | 37 | 1 | 0.5 | +2.38 points |
| Also match recent movement, calling and previous pace | 23 | 1 | 1 | 0 |
| Exclude sets with near marks or matching trains | 23 | 0 | 0 | 0 |
| Both checks | 16 | 0 | 0 | 0 |
| Both trains also linked on another tag after screening | 2 | 0 | 0 | 0 |

Expectations sum within-set control fractions. Seven groups contribute to the main contrast. Matched sets by tag are 114b (3), 061b (6), 078a (6), 085a (10), 090a (6), 097a (1), 100b (2) and 103a (3). The [plan](plan.md) groups 097 and 100 together. Omitting one group gives 0 to +2.78 points. Dropping 12 April 2016 erases the entire gain. In the 31 sets with two or more controls, warning the first control instead and comparing it to the remaining controls gives +4.76 points versus +2.38 for real entry against all controls. The mock comparison also depends on C3099. No stable gain.

Only C3100 disagrees with any of its controls. C3096 continued. C3099 stopped and is the only one of the two retained by the [history match](../coda-in-progress/results/prior_matching.tsv). The set has a cross-row contact within 2 ms somewhere among the rows. This flag alone cannot locate a spliced click. The history and overlap checks use published subset flags, including full rows for the overlap screen, never forecast features. At two clicks, 65 of 67 entries matched and neither arm had a stop. A two-click attempt can drop out of this catalogue entirely.

## Which rows have a second view?

[Tag links](../../tools/coda-pairs.md) cover both trains on sw090b for C2146, C2199 and C2201, all 31 March 2015. Only C2146 and C2201 pass the [whole-set screen](plan.md#what-survives-a-check-of-the-marks). Both continued. No linked recipient crossed the stop boundary by count. No stereo-supported pair remained after at least three clicks. That stereo test itself requires a next click, so it cannot verify a stop.

With the [direct-path assumptions](../coda-in-progress/capacity-plan.md) and 100 ms minimum latency, three continuations after at least three clicks have enough time even at the lower limit. C1687, C1701 and C1987 have 105.14, 144.53 and 121.87 ms respectively. None of these three or C3100 has links for both rows on a second tag. The other 33 sets do not decide the bound. Including two-click prefixes reproduces 1/42.

* With fixed assignments the upper fraction is 1/(1+3). Omitting a group gives 0 to 1/2. All three continuations pass the contact and shape check, which leaves this result unchanged.
* Allowing every continuation without a second paired view to be a spliced tail permits 4/4. This is a worst case with fixed prefixes. It supplies no estimate of the actual number spliced.
* Allowing surface reflections also leaves no forced continuation among the 37. The fraction becomes 1/1 and is undefined without the group containing C3100.

No identified listener or verified absence of sound. The last click precedes entry and the whale may already have finished. The data cannot exclude an occasional interruption. Seek continuous synchronized records with independently localized short attempts and coverage through the expected next click.

## Replay

From the repository root with Python 3.11+ and the standard library, run

```sh
python3 -I experiments/stop-witness/audit.py
```

[Code](audit.py) checks seven [planned digests](plan.md) and three additional tables for the correction. The independent SQL check grouped cases and controls by C, intersected the earlier-history list and joined the two directions of the tag links. It agreed on the one discordance, 23 history matches, three paired views and the four decisive rows. This checks published summaries only. [Original credits and reuse](../coda-in-progress/sources.md) cover DSWP recordings, Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment), Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) and Paradise et al. [S07](../../SOURCES.md#s07-wham-clips). No raw files needed.
