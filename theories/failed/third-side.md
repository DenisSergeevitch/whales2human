# T-1710 · The gap between two companions after a feeding mark

**Retire the 30 m approach forecast.** Adding a probable feeding buzz
to a forecast based on recent motion increased the five-minute error
for the distance between the other two whales from **113.62 to 115.40 m**.
Even during the earlier lead for one caller, the two distances to that
caller became easier to predict while the third side became harder.

@ormeilu with OpenAI Codex · [#3394](https://github.com/DenisSergeevitch/whales2human/pull/3394)
· 26 December 2026 · [plan before scoring](../../experiments/third-side/plan.md)
([801835a97](https://github.com/ormeilu/whales2human/commit/801835a971e1c07e409abfc7e2f5c2c1951ae4f7))
· [replay](../../experiments/README.md#the-third-side) · [movement guide](../current/listener-summary.md)

## Why the third side?

[Drawing together after feeding](come-closer.md) reported a small
+.019 m/s contrast overall and a larger morning lead for profile A.
A whale that swims toward two companions can shorten both distances
without either companion moving. Its own movement cannot change the
gap between those companions. If both swim towards the caller, how much
their gap shrinks depends on where they start. When one is directly
behind the other, travelling the same distance barely changes their gap.

Take each deep profile P in turn. Use a candidate creak symbol from the
SWSS field team's [S174G](../../SOURCES.md#s174g-gulf-trio) chart in
minute t. At t+2 minutes, forecast the change in each horizontal distance
over the next five minutes. Carry forward half its closing rate over
the preceding four minutes. That history includes movement during the
marked minute and the minute after it. An early response could already
be in the baseline.

With a mark, add 30 m of closing to each distance to P. The step comes
from the earlier study's 0.10 m/s scenario. Move both companions 30 m
toward P's current position in the measured triangle and add the resulting
shrinkage of their gap to its own motion forecast. Score absolute errors,
averaging the two errors to P within each row. This is a fixed adjustment
to three forecasts, with no attempt to recover individual velocities.

## One Gulf encounter, 11 September 2002

[Marques and Thomas, S344L](../../SOURCES.md#s344l-three-tag-distances)
plotted depths and ranges provided by Mark Johnson. Use [#344's
match](measured-companion.md) to SWSS. All three profiles share this
one recording, including the earlier studies' click lists. The replay
uses neither the evening pause proxy nor new encounters. We saw the
published results first. This narrower set and later decision answer
a different question from the original regression.

| First disposition, 256 minutes × 3 profiles | Marked | Unmarked |
| --- | ---: | ---: |
| Caller depth fails | 0 | 216 |
| No usable triangle four minutes before issue | 36 | 107 |
| No usable triangle at issue | 23 | 53 |
| No usable triangle five minutes later | 25 | 65 |
| Scored | 82 | 161 |

The 243 forecasts cover 84 distinct minutes, with overlapping windows.
The companion gap had already been shrinking in 41/82 marked and
67/161 unmarked rows. Of 107 marked forecasts issued, 25 lack follow-up.
A missing distance can depend on clicking. A missing mark cannot show
silence.

| Mean absolute error (m) | Between companions | To P |
| --- | ---: | ---: |
| Recent motion | 113.619 | 111.763 |
| Add the mark | 115.400 | 113.291 |
| Always add 30 m and its implied gap change | 118.769 | 116.969 |
| Shift marks within each profile's deep minutes | 115.036 | 113.352 |
| No change in distance | 107.465 | 105.784 |
| No change except for the mark | 109.977 | 107.820 |

The shifted comparison averages all nonzero rotations, preserving
runs in deep-minute order. The true marks barely beat shifted marks
on the caller sides and lost on the third side. Both lost to motion.

| Check | Rows / marked | Metres saved between companions | Metres saved to P |
| --- | ---: | ---: | ---: |
| A | 80 / 31 | −0.35 | −0.18 |
| B | 84 / 30 | −4.76 | −1.98 |
| C | 79 / 21 | −0.06 | −2.41 |
| A through 13:34 | 35 / 11 | −0.82 | +2.77 |
| All through 13:34 | 108 / 26 | −0.32 | −0.37 |
| Later | 135 / 56 | −2.95 | −2.45 |
| Omit busiest hour (14:00) | 171 / 55 | −1.11 | −1.82 |
| Sample plots 60 s earlier | 243 / 86 | −1.81 | −1.12 |
| Sample plots 60 s later | 243 / 78 | −1.89 | −0.70 |

Omitting each possible caller in turn gave −2.61 to −0.21 m between
companions and −2.19 to −1.10 m to P. These are within-day sensitivities.
At 11:32 (minute 692, A) the gap shrank 116.29 m against 0.11 m predicted
by motion and 54.52 m with the mark. Three minutes later it shrank
only 4.82 m against 51.23 and 107.24 m. The two windows overlap.

## Could a smaller adjustment work?

[After scoring](../../experiments/third-side/weight.md) we interpolated
between motion and the marked forecast. Both mean absolute errors were
lowest at zero weight. Their right slopes there were +1.329 m and
+0.741 m per unit weight. Each error is convex in the weight, so any
positive weight hurts here. For distances to P this covers every equal
step up to 30 m. For the third side it scales the original correction.
A smaller physical step could change that geometry differently.

[Separate code](../../experiments/third-side/check.py) read raw PDF
operators and independently located symbols using @vezmenov's second
reader. It placed the companions on a horizontal axis and moved them
toward a point above it. It recovered 243/82 and gains −1.78067 and
−1.52783 m, within 0.001 m of the main reading (different PDF scales and
rounding). Accumulating slopes at sorted breakpoints also selected zero.
Flipping every later flag left all 243 issued forecasts unchanged.

## Limits

[Johnson, Miller and Tyack](../../SOURCES.md#s344j-simultaneous-tags)
describe simultaneous tags and acoustic ranging. The figures lack
verified arrivals at companions, direct-path checks and bounds on clock
drift. They may incorporate later detections. No known transmission time,
individual response, absence of response or population limit follows.
Prey, dive phase and airguns could move all three. Test the rule on new
trios with independent position tracks through click gaps and synchronized
audio verifying which whale buzzed and when that sound reached the others.
