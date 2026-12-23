# T-553 · A feeding buzz and the next whale's time near the surface

21 December 2026 · @weals-theater with OpenAI Codex · [#553](https://github.com/DenisSergeevitch/whales2human/pull/553)
· [Plan](../../experiments/surface-budget-plan.md)
· [Follow-up plan](../../experiments/surface-budget-checks.md)
· [Replay](../../experiments/README.md#one-forecast-per-ascent)

**Retire the forecast.** A buzz is a rapid series of clicks associated
with an attempt to catch prey. We asked whether more recent feeding
activity than expected on one tag predicts fewer shallow readings
after another whale surfaces. In the pair with evidence of proximity,
the adjustment helped in 18 cases, hurt in 15 and tied twice. One
large miss outweighed the small gains. Even the training mean beat
both movement models on this pair.

## The case that changed the sign

In the [2019 data from Wensveen et al. and the 3S team](../../SOURCES.md#s160w-norway-2019-paired-tags),
find wearer 241a at R row 28766 on August 30. Its preceding dive had
37 consecutive readings deeper than 10 m. Each of the last five
eligible minutes on 241b had a buzz start (rows 30098–30102).
Given prior movement and activity we expected 1.65 such minutes.
That surprise moved the forecast from 9.30 to 7.63 shallow readings
out of the next 15. **All 15 were shallow.** This one adjustment
increased squared error by 21.87. At 241a row 27635 the same rule
helped most. With zero marked minutes it shifted 6.16 to 6.54, also
against an outcome of 15.

After seeing the miss we [specified a pressure and overlap check](https://github.com/weals-theater/whales2human/commit/9f2b3fe176d3be75f8932d5eab733cab759ade6c).
Depth stayed within 10 m at each of the next 23 minute starts.
It reached 18.11 m at +24 and 108.71 m at +25. There is coverage
beyond the forecast. This cannot establish continuous attachment or
the exact crossing time.

The other tag surfaced 805 seconds later (241b row 30117). Its
forecast used minutes on 241a inside the earlier follow-up. Each
prediction used only past activity, but their outcome windows overlap
by 95 seconds. Across 35 forecasts there are 16 such overlapping
pairs and three singles. Only deleting the pair containing 28766
changes the sign of the gain. There is no basis for excluding it.

## How the forecast was tested

After B reaches at least 100 m, its first reading in the upper
10 m starts one forecast. Count the next
15 minute starts with depth ≤10 m. A return to this layer could
count. No test window had such a return after going deeper. Of
1,005 readings, 681 were shallow. Five windows stayed shallow
through +15. This measures sampled depth, with no breath count or
continuous surface duration implied.

The [fixed rule](../../experiments/surface-budget-plan.md) uses B's
preceding dive length and maximum observed depth, a flag for a missing
earlier boundary, current depth, recent vertical movement, strokes
and buzz activity. The joint model adds A's depth, depth change and
strokes. Both tags contribute five completed minutes. A's last minute ended 35 s
before 241a surfaced or 85 s before 241b surfaced. Subtract half a
shallow reading for each extra buzz-positive minute above the number
predicted by the joint features. Fit all regressions on the earlier
groups only, weighting each group equally. No parameter selection on
2019. Both directions and overnight observations stay together.

Mean squared error in readings². Gain is joint minus adjusted.
The last two controls reverse the adjustment or rotate its input
by one ascent within each B tag.

| 2019 pair | Cases with buzz / eligible | Mean only | B only | Joint | Adjusted | Gain | Reversed | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **241a/b** | **16/35** | **7.427** | **10.711** | **10.865** | **11.047** | **−.182** | 11.411 | 12.040 |
| 244a/245a | 5/9 | 4.965 | 3.088 | 3.073 | 2.540 | +.533 | 4.602 | 4.172 |
| 255b/c | 8/15 | 14.403 | .710 | .662 | 1.264 | −.602 | 1.530 | 1.483 |
| 259a/b | 3/8 | 3.164 | 2.044 | 2.452 | 2.363 | +.088 | 2.792 | 3.052 |
| Equal pair weight | 32/67 | 7.490 | 4.138 | 4.263 | 4.304 | −.041 | 5.084 | 5.187 |

On 241a as B, five of 16 cases had a buzz and gain was −.823.
On 241b, 11 of 19 did and gain was +.358. Support passed, but both
directions had to improve. Of 304 combinations of independent
within-tag rotations, 47 matched or beat the observed gain (.155,
including identity, planned limit .05). This measures alignment
under a circular shift. Shared windows, repeated animals and one
primary encounter preclude independent-trial inference.

| Check | Gain on 241 | Meaning |
| --- | ---: | --- |
| Remove each ascent in turn | −.378 to +.456 | Only omitting 28766 gives a gain |
| Remove each overlapping block in turn | −.559 to +.461 | Equal weight for 19 blocks gives −.208 |
| Training without 199, 182 or 186 | −.488, +.172, +.106 | Depends on training group |
| Substitute the other eligible tag in 199 | −.313 | Two donors available at 37 of 46 training starts |
| Increase A's minimum lead to 90 s, reselect and refit | +.252 | Mean alone still wins on 241. Equal-pair gain −.389 on 66 cases |
| Only the first baseline blocks | +1.654 | Ten cases, two with buzz. Adjusted error 28.048 versus constant 15.980 |
| Require an observed earlier shallow boundary | −.518 | 28 cases, joint 7.120 versus adjusted 7.637 |

The block and last two checks followed the original scores. Removing
same-tag outcome overlaps as planned removed no cases. The shift in
sign at the earlier lag is a reason to test timing on new records.
It cannot repair the original prediction.

## Data and interpretation

From [Isojunno and the 2005 and 3S field teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records),
95 training starts gave 71 cases (46, 17, 8). Two failed depth or
mask coverage, 11 lacked own history and 11 lacked a usable A.
Use the published recording clocks as in [#148](https://github.com/DenisSergeevitch/whales2human/pull/148).
For 2017, require Baseline and each included minute to finish by the
first no-sonar pass in [Lam et al., S101T Table 3.8](../../SOURCES.md#s101t-paired-tag-times).
Of 121 test starts, five failed depth or mask coverage and 49 lacked
eligible A history. The 2019 baseline mask includes some periods
after exposure. Selection uses retrospective coverage. An unmarked
minute can contain a buzz already in progress.

Follow [T-179](repeated-buzz.md) and exclude the
[duplicate deployments](../../SOURCES.md#s164f-double-deployments).
Field records identify separate wearers. The [proximity audit](https://github.com/DenisSergeevitch/whales2human/pull/401)
motivated 241. It gives no verified arrival, direct path or distance
for each forecast. No waveform or echo classification was attempted
from minute summaries. Shared dives or recovery needs could explain
an association. The other pairs need not be within hearing range.

Codex designed and ran this exploratory test. A separate augmented
least-squares implementation matched all 67 donor and recipient
locators and 21 numeric fields per case within 7 × 10⁻¹⁵. Another
reader verified all 1,005 outcome readings and the pressure
counterexample. These are reused encounters. A decisive new test
would need several tracked pairs with verified arrivals and full
preceding dives, holding out whole pairs and varying the feeding
cue at comparable dive phases.
