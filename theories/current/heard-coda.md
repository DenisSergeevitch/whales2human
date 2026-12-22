# T-12 · Does a whale follow the coda it just heard?

**Status: inconclusive.** The frozen rule passed narrowly, and still passes after the review correction below. The pass rests on one exchange, so we do not list it as a discovery. Owner [@kotlyarovsa](https://github.com/kotlyarovsa). Pull request [#12](https://github.com/DenisSergeevitch/whales2human/pull/12). [Plan, frozen before scoring](../../experiments/heard-coda-plan.md) · [Replay](../../experiments/README.md#heard-coda)

## The question

A tagged whale hears another whale's coda, then makes its own. Can the coda it heard tell us how long the tagged whale's next coda will be, beyond what its own previous coda already tells us?

We chose the **tag wearer as the listener**. The tag sits on its body, so the moment another whale's clicks reach the tag is close to the moment they reach the listener. That is the closest this archive gets to knowing what a recipient heard.

A forecast that works is not yet evidence of listening. Two whales in the same situation can speed up and slow down together without either following the other. That **shared drift looks the same if you play time backwards**. Following does not: a whale can follow what came before, never what comes after.

So each forecast has a **mirror image**. The forward forecast predicts the wearer's coda from its previous coda and the coda it had just heard. The mirror predicts the same coda from the wearer's next coda and the other whale's coda that arrived *after* it, which the wearer could not have heard. If the heard coda is no more useful than its mirror image, hearing cannot take the credit.

On synthetic sequences this contrast averaged +0.002 under shared drift, +0.057 when the wearer followed and −0.043 when the other whale followed. It cannot separate drift from **two whales copying each other equally**, because that also looks the same in reverse.

## What happened

[Sharma et al. dialogues](../../SOURCES.md#s01-dominica-dialogues), one tag per date, wearer codas with a heard coda, an unheard coda from the same role and both neighbouring wearer codas. Score: squared error in log duration on a date the model never saw. Δ is the heard coda's gain minus its mirror image's gain.

| Sample | Wearer codas / dates | Gain from the heard coda | Mirror contrast Δ | Exact date sign-flip |
| --- | ---: | ---: | ---: | ---: |
| Seven development dates | 131 / 7 | +0.0149 | **+0.0140** | 6/128 = 0.047 |
| Six reused dates, frozen models | 38 / 6 | +0.0082 | +0.0118 | 3/64 = 0.047 |
| Development, same click count throughout | 63 / 6 | −0.0002 | −0.00003 | 35/64 |
| *Review correction:* development, disputed wearer credits removed | 129 / 7 | +0.0156 | +0.0147 | 6/128 = 0.047 |
| *Review correction:* reused dates, refitted models | 36 / 6 | +0.0106 | +0.0137 | 3/64 = 0.047 |
| *Review correction:* same click count throughout | 61 / 6 | −0.0001 | +0.0001 | |

The first three rows are the frozen result. The last three come from the [review correction](#review-correction).

The frozen rule asked for Δ > 0 with a sign-flip share ≤ 0.05, Δ > 0 after dropping any date, and a gain whose rotation tail is ≤ 0.05 (it was 0.001). All four held. An [independent implementation](../../experiments/heard-coda-plan.md#deviations-recorded-after-this-commit) written from the plan alone reproduced every number.

## Why it is not a discovery

- **One exchange carries the result.** Of 131 development codas, 69 favoured the heard coda and 62 the mirror. A single coda (row 3419, 29 April 2014) supplies 67% of the summed advantage. Removing it gives Δ = +0.0026 with a sign-flip share of 58/128. Removing the top three gives −0.0039. After the review correction, removing it gives +0.0027 and 58/128. The reused dates behave the same way: one coda (row 2994) supplies 0.40 of the 0.45 total. After the correction it supplies 0.40 of 0.49, and without it Δ is +0.0026.
- **With the same click count throughout, the heard coda adds nothing.** When all five codas in the comparison have the same number of clicks, the heard coda does not improve the forecast at all. This was a planned check. Click count is a coarse label: one count can group different rhythms, so this is not a test within a rhythm type. Whatever predictive value exists comes from rare large changes in coda length.
- **The wearer did not adopt the heard click count more often than the mirror predicts.** In 55 cases the heard coda had a different click count from the wearer's previous one. The wearer's next coda took the heard count 7 times and kept its own 29 times. The mirror gives 11 of 56. Reused dates gave 2 of 14 against 2 of 13. This count was added after seeing the result.
- **Mixed robustness.** Absolute instead of squared error, also added afterwards, gives Δ = +0.017 with a sign-flip share of 12/128 on the development dates. On the reused dates it gives +0.044 with 1/64. With squared error, 24 of 38 reused codas favour the heard coda. A real but weak effect remains possible.

## The cases a critic should examine

| Rows (previous / heard / target / unheard / next) | Clicks | What happened | Share of Δ |
| --- | --- | --- | ---: |
| sw119a 3416 / 3418 / **3419** / 3420 / 3421 | 3 / 5 / 5 / 5 / 5 | After two brief three-click codas (0.13–0.15 s), the wearer joined the other whale's five-click rhythm. This could be following, or a return to the rhythm it used 14 minutes earlier. | +67% |
| sw061b 402 / 403 / **404** / 405 / 407 | 5 / 4 / 18 / 4 / 18 | **Counterexample to the method.** The wearer went back to its own 18-click train after a 0.19 s fragment. The heard four-click coda only "predicted" it because its duration happened to be similar. | +41% |
| sw061b 740 / 741 / **742** / 744 / 745 | 5 / 5 / 5 / 5 / 4 | The mirror wins because the wearer's next coda was an irregular 0.42 s four-click fragment. | −28% |
| sw100b 2991 / 2993 / **2994** / 2995 / 2996 | 5 / 5 / 5 / 5 / 5 | On a reused date the wearer switched from 0.72 s to the 0.30 s tempo that two other roles were already using. It is the clearest case of convergence, and a single one. **The target began 18.13 ms after the heard coda's last click reached the tag.** That is too soon to be a reply to the complete coda, so the wearer may have started before the cue was complete. | 89% of the reused sum (81% after the correction) |

On both sides, the largest contributions involve an unusually short wearer coda next to the target. Where these fragments fall decides the sign. That is a reason to change the metric, not a sign of following.

## Review correction

*2026-12-21, after the maintainer's [review](https://github.com/DenisSergeevitch/whales2human/pull/12#pullrequestreview-6432531793). The frozen numbers above are unchanged.*

- **Disputed wearer credits.** Some codas are credited to the wearer on two tags of the same day. The correction flags a wearer coda if a wearer coda on another tag that day has the same click count and every gap within 2 ms. No clock offset is required, so ambiguous matches are flagged too. Both rows of a match are flagged. It found 37 on sw119a, 8 on sw090a and 11 on sw091b, and none on the other views used here. Any window whose previous, target or next wearer coda is flagged is dropped. That removed two development targets (rows 2096 and 2261, 31 March 2015) and two reused ones (rows 2833 and 2842, 1 April 2015). In row 2833's window the disputed call is the *next* wearer coda, so screening only the target would have missed it. Row 3419 is not disputed.
- **Refit.** On 129 development targets, Δ = +0.0147, sign-flip 6/128, rotation tail 0.001, and 69 codas favour the heard coda against 60. The frozen rule still prints "supported". Without row 3419, Δ = +0.0027 with 58/128. The reused check falls to 36 targets, with Δ +0.0137 and 3/64, and +0.0026 without row 2994. The verdict does not change.
- **Dates.** The tag number is the day of year, but three reused tags are from 2016: sw115b (24 April), sw133a (12 May) and sw134a (13 May). The dates now come from the Date field of the [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment). Each tag remained its own group, so no score changed.
- **Wording.** "Same click count" replaces "coda type" wherever that was the criterion.
- **Independent recount.** The second analyst added the same screen to its own implementation, without seeing this code. It matched every count and value above, including the four dropped windows.

## What this cannot exclude

- Two whales copying each other equally. Time reversal cannot tell that apart from drift.
- Overlapping duets. The heard coda had to end before the wearer began, so overlapping choruses are outside this test. The [paired starts](../../discoveries/paired-starts.md) show that overlap matters.
- Pooled roles and role errors. A role number is local to a tag. The echo guard (repeat within 1 s, every gap within 2 ms) excluded no coda.
- Reception is not attention. The tag hearing a coda does not show that the wearer used it.

## Related work in progress

Work opened while this test ran reaches compatible answers on the same archive with different controls.

- [PR 4](https://github.com/DenisSergeevitch/whales2human/pull/4) uses all S01 files and both directions. It compares the immediately preceding coda with an equally recent coda 10–40 s away, and reports no adjacency advantage.
- [T-135](../failed/type-switch.md), now merged, asked whether a change of coda type spreads to the next caller. It found no spread. A placebo using the other whale's *next* coda, which could not have been heard, scored higher on the date average. That is the same reversed-time logic, applied to coda type, and it agrees with the 7/55 against 11/56 click-count tallies here.
- [PR 6](https://github.com/DenisSergeevitch/whales2human/pull/6) also uses the wearer as the listener, with the first-to-fifth click span and movement covariates. The cue added 1.7 ms against a 5 ms target.

This test differs in its control. It uses the time-reversed mirror instead of distance or rotation, and it was validated on synthetic drift and following before scoring. It uses whole-coda duration and a fixed development/reused date split, and an independent implementation reproduced it. None of the three supports a listener following a specific coda beyond its own last coda and the shared situation.

## The next decisive test

Freeze a version that fragments cannot dominate before seeing new data. Use per-coda signs of the mirror contrast with absolute error. Score changes of rhythm type, defined by rhythm and not only by click count, separately from tempo within a rhythm type. Name the fragment rule in advance. Then score it once on **tagged encounters outside S01**, with at least 100 eligible wearer codas from at least five deployments. A consistent majority of codas favouring the heard coda would support following. Parity would leave drift or symmetric copying sufficient. Reusing these 13 dates can only check reproducibility.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
