# A call can sound unusual without telling us who starts next

**Pinchy's two codas started just 4.10 seconds apart.** On 31 March 2015 she produced two 1+1+3 patterns. Both sounded unusual compared with earlier calls at similar depths, rhythms and postures. Four of the five reference codas were the same. Adding this information to a forecast of the next marked role produced our biggest improvement and our biggest miss on consecutive calls. We selected this example after scoring.

| S19A coda | Departure | Probability of a different role next | What followed |
| --- | ---: | ---: | --- |
| 7179 | 5.80 dB | 82.7% → 74.5% | Pinchy again after 2.78 s |
| 7180 | 5.39 dB | 38.6% → 28.3% | Another role after 0.92 s |

The added term reduced the chance of a different voice in both examples. It helped the probability score on the first, although the most likely choice was still wrong. [Plan](../../experiments/individual-sound-plan.md) · [Calculations](../../experiments/README.md#individual-sound-expectations) · [Date scores](../../experiments/individual-check/dates.csv)

## First predict the caller's sound

For each coda we averaged the shape of the first pulse of each click in eight bands from 2 to below 10 kHz, removing overall level. The expectation is the mean of five past codas on this deployment, chosen by rhythm, depth, vertical speed, pitch and roll. All had finished at least 10 seconds before the current call began. We measured the root mean square difference in dB across bands. This describes the tag recording and assumes no model of a whale's ear.

The comparison uses the five most recent eligible calls without matching context. Context reduced the date-averaged error on **10 of 12 dates**. This prediction uses the completed rhythm, so it estimates what sound normally accompanies a given rhythm. It cannot forecast a coda before it starts.

| Period | Acoustic estimates | Five most recent | Context matched | All earlier |
| --- | ---: | ---: | ---: | ---: |
| Seven development dates | 756 | 3.239 | 3.019 | 3.396 |
| Five later dates | 140 | 2.797 | 2.525 | 2.774 |

## Does that expectation follow a whale to a different deployment?

In the [planned follow-up](../../experiments/individual-followup.md) we could predict 251 calls from strictly earlier dates for Fork, TBB, Jocasta and Laius. Using the same whale gave 4.502 dB error against 3.479 for other whales and 3.465 for everyone. Lower error is better. Each date has equal weight.

Restricting references to the whale's most recent earlier date left 183 calls on three test dates with at least five eligible references in each group. We selected the five nearest matches in each library at its original size.

| Test date and wearer | Calls | Same whale (dB) | Other whales (dB) | Everyone (dB) |
|---|---:|---:|---:|---:|
| 2015 day 085 · Fork | 170 | 3.290 | 5.490 | 3.322 |
| 2015 day 097 · TBB | 6 | 5.368 | 5.865 | 5.414 |
| 2016 day 134 · Laius | 7 | 4.307 | 4.039 | 3.560 |
| Mean across dates | | 4.322 | 5.132 | 4.099 |

The same whale beat both alternatives on days 085 and 097. Its larger loss to the pooled library on day 134 outweighed both wins. The plan required an advantage over both alternatives on average and on a majority of dates, so the prediction failed.

The later [equal-size control](../../experiments/individual-check/balance-plan.md) asked how library size affected the comparison. With all earlier dates available, a mixed library beat the same whale on all six dates (3.816 dB). On the most recent earlier date, the same whale still beat other whales on 085 and 097 after balancing. A mixed library of the same size beat the individual on all three dates, 4.028 versus 4.394 dB. The [averages over 500 draws](../../experiments/individual-check/balanced.csv) reuse the observations. Equipment, tag position, behavior and individual differences remain confounded.

## Then predict the next marked role

Following [T-58](../current/spectral-entry.md), make a forecast 400 ms after the end of the call, conditional on the next annotation starting in the same recording within six more seconds. Compare the wearer's continuation with another recorded role starting. That role can include several animals. Our baseline includes recent activity of both roles, posture, movement, rhythm, mean spectrum, level on the caller's tag, history size, match quality and change from the most recent eligible call. Add one value, the departure from expectation. The separate recent-five comparison instead adds distance from the mean of the last five eligible sounds.

Mean squared probability error (Brier score), lower is better. Score each date equally. Train the behavioral model on the other development dates for each early test, then on all seven to score the five later dates. None is new to the project.

| Period | Other next | Baseline | Plus contextual departure | Plus recent-five departure | Dates improved by context |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 90/303 | .141195 | .143410 | .141960 | 2/7 |
| Later | 45/75 | .308090 | .304744 | .308457 | 2/5 |

**The proposed increase failed.** Every fitted coefficient for departure was negative. Development savings ranged from −.002852 to −.001074 when omitting one test date. The small later improvement (+.003346) fell short of the .005 threshold. A constant 50% would have beaten both models on those later dates (.250). Other voices accounted for 30% of early cases and 60% of later cases. Dates, tag wearers and the recording contexts all changed.

- Rotating departures within tag and timing type and refitting gave upper tails .890 and .230 respectively (199 draws, add one). Refitting without 2 March 2015 increased error with the added term by .002836 early and .000593 later.
- Requiring at least a second to the next start gave savings −.001764 early and +.001933 later. A 60-second history gap gave −.028091 and −.001751. We retained both failed checks.
- A [further comparison](../../experiments/individual-followup.md) used the direction of change across each of the four gaps in five-click calls. Adding unexpected changes to raw changes raised development error from .223346 to .233840 on 247 cases and reduced later error from .297969 to .291045 on 71. It failed the joint requirement. These follow-ups reuse the same outcomes.

## Companion movement and simple forecasts

The companion-motion comparison in the [cross-outcome plan](../../experiments/individual-bridge.md) was not run in this study. We withdraw the unsupported statement about a previous failure. For the next-role part, forecasting the pooled training fraction gave .181634 early and .307909 later. The constant 50% forecast gave .250 in both periods. Neither comparison requires refitting the models.

## Limits

Of 1,368 wearer marks on 19 deployments, we excluded 255 for timing, competing clicks or attribution, 68 for metadata, seven for incomplete spectra, 23 for sensor coverage or release and 119 for insufficient history. We obtained 896 estimates on 18 deployments of 12 named wearers. Of those, 99 lacked an in-range next mark, 415 had an ongoing or intervening call and four had ambiguous endpoints. The 378 forecasts cover 90 recording IDs. Missing marks do not establish silence. Repeated calls share contexts and reference sounds.

A recorder switch can change a spectrum. The project already found [conflicting attributions](https://github.com/DenisSergeevitch/whales2human/pull/293). The veto on matching gaps across tagged callers can also discard distinct coordinated whales. The roles, direct arrivals and annotations were not verified independently from continuous audio. The result rejects this forecast. Whether an identified companion perceives an unexpected sound needs paired spectra, independent source assignment and a behavioral test on new dates.

Exploratory analysis by @yes-i-like-pina-coladas with Codex. [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment), [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture), [Beguš et al. S58B](../../SOURCES.md#s58b-spectral-labels) and [S182C](../../SOURCES.md#s182c-click-spectra) (called S293P in the original plan, same file and SHA-256). Two implementations agreed on every primary pair, neighbor list and probability to within .000001.
