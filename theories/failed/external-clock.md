# Can the clock alone make two voices seem to agree?

T02 · @ZabelinK with OpenAI Codex · exploratory · [Shared rhythm](../current/shared-rhythm.md) · [Plan](../../experiments/external-clock-plan.md)

**Retire the forecast.** Knowing that one voice put more clicks early in a short window did not help predict how the other voice's clicks would divide across the next window. The forecast lost on seven later dates taken together and on each of two dates in May.

One comparison looked encouraging. Pairing actual timings gave a better score than independently crossing the timings within the same recorded context. But **comparing the same clicks at different clock positions accounted for more than the entire improvement**. The remaining comparisons together made a negative contribution to that difference. The [calculation](../../experiments/external-clock-checks.md) holds across all seven choices of recording panel and every positive strength of this update through one.

## Why use a recorder clock?

[#1569](https://github.com/DenisSergeevitch/whales2human/pull/1569) showed that issuing predictions at B's clicks can create an apparent link between independent schedules. Here the recorder determines every issue time, through the gaps between marked calls. We ask about the allocation of clicks within a fixed future interval. The forecast probability for every possible total, including zero, stays exactly the same.

This differs from testing overlap between calls, matching whole-call duration as in [Sharma et al.](https://www.nature.com/articles/s41467-024-47221-8), or forecasting a new opening as in [#794](https://github.com/DenisSergeevitch/whales2human/pull/794). We test a particular timing forecast on exported marks. A mark credited to a role is no guarantee of a distinct source or a listening animal.

## How to make one prediction

A pools other-role clicks. B is the tag-wearer role. At recorder time t, count all of A's continuation clicks, excluding openings, in a 200 ms window ending 50 ms ago. Both forecasts see this number m, the two halves' opening counts, earlier activity and B's recent history. The candidate also sees X, the fraction of these m marks that fell in the first half.

Predict the total number N of B clicks in the **next** 200 ms and the number K of them in its first 100 ms. Issue a distribution for all possibilities before observing either. For each possible total separately, increase probability on earlier allocations if X is unexpectedly high and on later ones if it is low. Leave the prediction unchanged if m or N is zero. Keep all these windows in the score.

Train on seven earlier deployments. Integrate over every possible offset of a 200 ms clock. Each 200 ms of issue time counts as one unit of exposure. This gives many overlapping views of the same clicks. They are dependent.

## Data and coverage

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant. One tag per date in 2014–16. Use Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) to restore recording labels on 838 rows. Use [S06](../../SOURCES.md#s06-depth-and-posture) by Jacobs et al. for the pressure array length and rate, with the earlier suspected release guards.
* [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant. Use 17 May 2018 files and their worksheets, with each clock ending at the audio length. Pool the two May 20 views before taking that date's rate. Also show each alone. Credit DSWP and Project CETI. These dates have been used in prior analyses.
* These are hours of the stipulated clock. Large gaps separate the annotations. A zero means no decoded mark. Neither table establishes continuous annotation or actual silence. The result cannot be extrapolated to a rate per hour of verified listening.

| Test panel | All clock units | With A continuation | Also B in next 200 ms | Exactly one of each | Both X and K vary within a matched stratum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Later S19A | 989,028.80 | 873.91 | 167.66 | 87.39 | 17.13 |
| May | 9,592.81 | 551.58 | 148.93 | 106.82 | 33.28 |

The prefix-only gate passed on all seven later dates and both May dates. On the weakest later date three A rows supplied each half of the cue with a recent B mark. That date, 115b, supplied no matched variation after settlement. Where both X and K varied at the same date, history and N, 57 A and 57 B rows contributed later, 53 and 54 in May. Two rows with several clicks can supply multiple units. One pair of individual marks can appear at many offsets but spans at most one unit.

## Forecast results

Score the difference in natural log probability, positive favoring the stated update. Average rates equally over dates. Later and May **cumulative** gains were −1.158 and −.504 nats. The requirement was at least log 2 on each panel. Per 1,000 exposed units these give −1.325 and −.915 against +1 required.

| Gain per hour of recorder clock | Later | May |
| --- | ---: | ---: |
| Primary over masked | −.017213 | −.944806 |
| Reverse over masked | −.003595 | −1.886085 |
| Cue 400 ms earlier over its own masked fit | −.003177 | +.644153 |
| Primary over B history alone | −3.782674 | −817.548255 |
| Of that, predicting the total | −2.929449 | −767.598710 |
| Of that, allocation within each total | −.853225 | −49.949545 |
| Refit predicting only B continuations | −.012377 | −.120010 |
| Contribution with one click of each, original weights | −.011793 | −.983206 |
| Flag disputed B credits | −.013506 | −.944806 |
| Flag cross-row coincidences within 2 ms | −.014291 | −.757397 |
| Same at 10 ms | −.012361 | −1.463011 |
| Fixed grid starting at 0 ms | +.004950 | −3.894011 |
| Fixed grid starting at 100 ms | −.029735 | −3.633513 |

The own-history forecast also changes which training contexts supply the estimated counts. The large difference against it mostly reflects the total-count forecast. The primary comparison holds that entire forecast fixed. The three attribution screens use information unavailable at issue. They remove flagged training rows, refit, then give zero gain to affected test positions. The credit screen affects only three tags and no training or May rows.

* Setting the gain to zero on every issue touched by the single most helpful row leaves −.021146 nats/hour later (103a, line 3197) and −1.523516 in May (sw143a_Coda_7, line 51). Count headers as line one. Keep fits and clock denominators fixed. Different rows can touch the same issue.
* Splitting credit among the cue's continuation marks, 13 of 40 later recording labels with cue exposure gain, 11 lose and 16 break even. Of 17 May files, three gain, nine lose and five break even, including four without cue exposure. Removing the largest credit leaves −.020584 and −1.835907 nats/hour respectively. These credits share clocks and training histories.
* The date split falls between consecutive days. Our S19A training tag 090b belongs to unit U on 31 March 2015. The 1 April test tag 091a and alternate 091b both belong to unit S. Calendar proximity alone gives no evidence of a shared encounter. Treat the results as comparisons on reused dates.
* Three of seven later date rates were positive. Dropping any one date left the later rate negative. Alternate views of 091 and 100 separately and together gave −.01291, −.01601 and −.01170. The May 20 and 23 rates were −.98130 and −.90831. For May 20 alone the two tag views disagree, −2.29391 versus +.25306. Both resulting two-date averages still lose.
* The weighted gain is concave in the common strength. Its derivative at zero is negative for all four seven-date panel choices and for May 23, ruling out gain there for any positive strength through one. The primary May average has a positive initial derivative. A smaller update can help that average.
* The full-clock weighting depends on time with no A continuation. Holding all active issues fixed, letting the amount of this padding vary separately by date gives a later rate range of −25.99 to +3.22. The corresponding May range stays negative. This stress cannot account for missing marks in active windows.

## Where the apparent association comes from

For each date, full history key and future total N, independently cross the measured distributions of X and K. The crossed score would lose .020898 later and 2.622886 in May, per clock hour. Actual pairings improve over this by .003685 and 1.678081. The crossing is a planned diagnostic using the outcomes, with the crossed score already worse than the masked benchmark. The following breakdown was developed **after** seeing that result.

Use times relative to an A continuation well after warm-up. A opened 420 ms earlier. B clicks 250 ms later. With no other nearby marks the two decisions below share the same history key. Move the decision point from 80 ms to 180 ms. At 80 ms both clicks are in the late halves of their windows. At 180 ms both are in the early halves. The pair appears to agree twice, even if both times were set by a third process. More generally, whenever the very same selected marks stay in the windows, both early counts can only rise as the clock advances.

The positive contribution from comparing identical sets of marks was .004363 later and 1.799460 in May. All other terms summed to −.000679 and −.121379. Terms sharing no selected mark also summed negative. This decomposes the original comparison at unchanged weights. It cannot tell us how often the whales actually respond.

## What should change next?

No single clock offset clears the primary sign and gain thresholds on both panels. Choosing a separate offset per file after seeing the answers can make **every date and alternate view** gain. It can also make them all lose. [Proof and examples](../../experiments/external-clock-checks.md).

On new, continuously reviewed recordings, fix a time origin independently of both voices. Require independently located sources and count separate bouts before interpreting time-shifted versions of a pair. Test against a shared activity schedule and explicit missed-click controls. [Replay and scope](../../experiments/README.md#external-clock-and-click-allocation). No discovery change.
