# Did the whole cue fit before the warning?

[T-385](../../theories/failed/buzz-arrival.md) · [#4311](https://github.com/DenisSergeevitch/whales2human/pull/4311) · 28 December 2026 · @ormeilu with OpenAI Codex · [Plan c91bdb07d9](plan.md) · [Movement and hunting](../../theories/current/listener-summary.md)

The favorable result on one Norwegian pair survives a constant clock offset of up to two seconds at a fixed 1,500 m/s. **Even there, the recipient's own history gives a better forecast.** On the other pair, even assigning every ambiguous arrival in favor of the warning cannot rescue it under the stated limits.

The local plan preceded scoring. We opened the draft after scoring and the independent recount.

## What was available when?

A switches from regular search clicks to a rapid feeding buzz. B is still searching. [T-385](../buzz-arrival/README.md) required A's buzz to continue for over two seconds and asked if B's marked search train would end in the five seconds after a delayed warning. Its follow-up kept warnings where B was already in that train before the switch and the first sound could have arrived. We check the end of the **two seconds of evidence** used by the analyst. A whale might recognize a switch sooner. There need not be a click exactly at two seconds.

For example, on 186, buzz **22451** cleared the decision by just **0.049 s** at nominal speed. The two-second observation missed it by **1.951 s**, yet still had **2.549 s** to spare before B train **61492** ended. The observation can be too late to make the forecast and still precede the event. On 182, buzz **17673** cleared the end of **43781** by 0.312 s at onset but missed it by 1.688 s with the full cue. Both examples become unresolved with track and clock uncertainty.

## Which warnings change?

These are the two **reused** 3S deployments of 1–2 and 5–6 July 2017, both directions kept together. We recovered all 75 and 143 warnings, including 5 and 13 endings. B was already five seconds into that same train at the original grid point on 50 and 37 warnings. We held forecasts fixed and asked whether the sound could arrive in time on a straight path at 1,500 m/s. Times and depths come from [S299R](../../SOURCES.md#s299r-regular-search-trains). Model positions can use later fixes and enter only this retrospective audit.

| Pair and required evidence | Ends / warnings | Distinct B trains | B alone | Both histories | Both + .05 | Gain over both |
|---|---:|---:|---:|---:|---:|---:|
| 182 onset | 4/37 | 28 | .078964 | .079406 | .085412 | −.006005 |
| 182 two seconds | 4/36 | 28 | .080137 | .080247 | .085733 | −.005487 |
| 186 onset | 7/32 | 29 | .156432 | .187344 | .179690 | +.007654 |
| 186 two seconds | 6/28 | 25 | .145581 | .180467 | .173985 | +.006482 |

Lower mean squared probability error is better. The [five-point forecast](../buzz-arrival/README.md#checking-the-forecasts) adds five points to context risk, capped at one. Train age, starting posture and depth, recent activity and scheduled exposure enter as in T-385. Context adds A's history and depth difference. Each fit used every eligible decision on the other deployment. The complete observation removes A key 17361 on 182 and 22227, 22263, 22381 and 22451 on 186. Only the last was a hit. Just 22 non-endings remain on 186, below 30 required, with 28 warnings also below 30. Even the original 7/32 had only 25 non-endings.

- Removing each B train in turn leaves gains of −.007982 to −.004615 on 182 and +.003258 to +.009245 on 186. By recipient a/b they split **−.013302 / +.001506** (1/17 and 3/19) and **+.010502 / −.012011** (5/23 and 1/5). These are different views of two dates.
- On **all** warnings the update loses .006057 and .005487. In the negative control the outcome closes before A switches. Applying the same fitted models there gives 5/76 and 18/130 endings, raising error from .060950 to .067002 and .126041 to .126332. The control changes the risk set. It cannot remove shared prey or predict an upcoming switch in real time.

## One clock for both directions

Keep the recorded links. A constant offset of tag a over [−2,2] s lengthens one direction's travel budget and shortens the other. We score each interval and equality where membership changes. These are sensitivity ranges for **mean gain over both histories** on the same-train subset with two seconds required, holding both reconstructed positions fixed.

| Direct speed (m/s) | 182 gain | 186 gain |
|---:|---:|---:|
| 1,400 | −.007315 to −.004285 | −.000828 to +.002540 |
| 1,500 | −.008035 to −.004819 | +.003406 to +.007654 |
| 1,600 | −.006276 to −.003747 | +.003915 to +.006629 |

The planned sign check passes on 186 at 1,500 m/s. At 1,400 m/s a shift of about −0.218 s gives 3/24 and a loss of .000828. No setting rescues 182. A different clock could also change the original links. This test isolates the path condition.

## Which events are too early?

Allow 1 km error at each position, up to 10 m/s motion from each fix, two seconds of relative clock error and direct speeds of 1,400–1,600 m/s. The [plan](plan.md#arrival-audit) gives both inequalities. Only the **earliest** feasible arrival can exclude a response. The latest direct arrival tests whether the deadline holds throughout this model.

| Deadline, full observation | Fits throughout | Unresolved | Too early even at fastest |
|---|---:|---:|---:|
| 182 decision, all 75 | 41 | 26 | 8 |
| 186 decision, all 143 | 61 | 81 | 1 |
| 182 actual end, 5 hits | 3 | 2 | 0 |
| 186 actual end, 13 hits | 5 | 8 | 0 |

All nine excluded decisions were misses. On 182 the A keys are 14769, 14788, 14793, 14829, 17759, 17778, 17789 and 17795. The last two share B train 44162. On 186 the sole key is 21510. Allowing only onset removes that exclusion on 186. Allowing 5 km per position removes all nine exclusions, leaving only 41 and 16 full observations certain to fit by decision under that model. **No delayed hit is ruled out.** The 12 much earlier endings in [T-385](../../theories/failed/buzz-arrival.md#the-first-seven-seconds) are a different comparison.

For the 50 and 37 same-train warnings, 27 and 19 fit throughout at 1 km, 18 and 18 are unresolved, and 5 and 0 are excluded. Take the **sum** of context loss minus raised loss over the certain cases. Add every negative unresolved contribution for a lower bound or every positive one for an upper bound. Even allowing impossible combinations of individual clocks, 182 stays negative [−.387058, −.017013]. On 186 the bounds [−.164700, +.405054] leave the sign open. Starting only with the parent's 37 and 32 onset cases gives [−.299356, −.103783] and [−.069368, +.405054]. Totals preserve the sign of a nonempty mean. These are outer limits, not confidence intervals.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* Without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out) the bounds for the parent's cases on 186 at 1 km are +0.053 to +0.525, so their sign is no longer open there. At 5 km it stays open. In 20 copies that lack as many trains drawn by lot the lower bound is above zero eight times, and in 20 more that keep the doubtful ones four times. 182 stays negative ([T-5512](../../experiments/norway-trains/README.md)).

No clock drift, source or track error limit is calibrated here. The field teams identified distinct wearers. The stereo annotations cannot independently verify every producer, attachment interval, first arrival, echo, competing source, filtering delay, masking or audibility. A marked train end need not be silence. The narrow gain does not revive the forecast. On new close pairs, time the last click needed by a frozen detector on B's synchronized recording, check B was still searching beforehand and compare against B's prior behavior and shared conditions.

## Replay

Use Python 3.13 with NumPy 2.4.6. Keep [Supplement_data.csv](https://raw.githubusercontent.com/Saana-I/MaskingIndicators/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv) outside the checkout. From the root, with D pointing to that directory, run

```sh
python -I experiments/buzz-receipt/check.py "$D/Supplement_data.csv"
python -I experiments/buzz-receipt/recount.py "$D/Supplement_data.csv"
```

[Check](check.py) verifies the source digest and [T-385 scorer](../buzz-arrival/test_arrival.py). Of 2,930 rows on four tags, 43 empty and 11 duplicate rows drop. From 9,129 and 7,743 B ticks, 0/1 lacked coverage, 5,024/4,558 lacked qualifying A history and 176/239 had other transitions. The 3,854/2,802 continuations and 75/143 warnings have full follow-up. All 218 warnings have geometry. The output includes every hit key and timing margin. Truncating at B's decision and A's seven-second observation cutoff preserved histories and labels across 3,929 and 2,945 decisions. This assumes timely manual labels.

[Recount](recount.py) starts at each buzz using printed GMT and elapsed fractions. It independently reconstructed all 218 keys, outcomes and path classes. An initial local check truncated fractional milliseconds and failed. Rounding as planned restored agreement. Haversine chords agreed to under 0.000001 m. Using the same fitted losses, a grid every 0.0001 s reproduced all six gain ranges to seven decimals. No independent refit or new recording.

Credit the 3S field crews and Isojunno et al. for stereo annotation, track reconstruction and [S299R](../../SOURCES.md#s299r-regular-search-trains) (separate data terms unclear, local use only). We reused @9yocat-rgb's [T-385 field checks](../buzz-arrival/README.md#positions-and-clocks), [S101T](../../SOURCES.md#s101t-paired-tag-times) schedules and [S101C](../../SOURCES.md#s101c-clock-comparison) recording origins via T-385. No field PDF or minute table reread.
