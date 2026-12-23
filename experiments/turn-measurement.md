# T-59 · Could measurement error hide a useful turn forecast?

**Changing the pulse measurements we could check did not rescue this rule.**
We found two ways to reread the same incoming clicks. Neither is ground
truth. We let even a reader who knew the subsequent turns choose among
the available contrasts. The best possible improvement after refitting was
**under 0.033°**, against the original **0.10°** requirement.

[Turn forecast](../theories/failed/cumulative-turn.md) · [Plan before matching](https://github.com/watchmesink/whales2human/commit/3079ea9db43634ee5c19d85f51b2c1962ce735bf) · [Decision log](turn-source-plan.md) · [Replay](README.md#checking-the-measurements)

This is an exploratory stress test of one feature. Keep the 528 original
forecasts, seven date splits, movement and call history, previous pulse
spacing, spreads and scoring unchanged. Reuse 74 forecasts with a second
tag and 15 others with public audio. They cover just **5 of the 89** original
large changes (>0.20 ms). For the other 439 forecasts we have no alternative
reading. We used neither the 2016 check nor the six F04 dates here.

## Two tags, different readings

A coda is a series of clicks. We matched calls using the gaps **between**
clicks, then checked the spacing of pulses **within** clicks. Recorder A
is on the whale whose movement we forecast. B is another tag on that date.
The recordings can differ because of angle, reflections, interference or
which pulse was marked. We cannot tell which tag gave a better reading.

We linked four opening gaps within 2 ms each in [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment).
No roles, pulses, movement or forecast scores entered the match. The
[densest half-second of clock differences](turn-source-plan.md#measure-the-same-change-twice)
gave 266 one-to-one links. The 20 displaced windows per tag pair gave
zero. These decoys do not account for searching over the original offset.

| Date · A/B | Links | Current linked | Both calls linked | Usable pairs | Error in ms | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 · 119a/b | 73 | 18 | 17 | 16 | 0.1365 | 0.1429 |
| 19 Mar 2015 · 078a/c | 10 | 2 | 1 | 1 | 0.0917 | 0.0917 |
| 31 Mar 2015 · 090b/a | 183 | 71 | 61 | 57 | 0.0308 | 0.0507 |

No other pair qualified. Three pairs failed pulse or timing quality and
two had competing marks. All remaining 74 had distinct gap and pulse
readings on both calls. They reuse 116 linked calls in 17 segment pairs.
Error is the mean absolute difference between the two changes capped at
0.5 ms. Averaging the three dates gives **0.0863 ms vs 0.0951 ms** over
all rotations of B within segment pairs. A singleton cannot rotate.
Only two dates had five pairs and just four large A changes were covered,
all on 31 March. This failed both [support requirements](turn-source-plan.md).
Three were large on both tags. Five more were large only on B. Agreement
was 68/74, against 66/74 for always predicting small on B.

**Counterexample.** On 29 April the eight between-click gaps of two
five-click calls agree to 0.050 ms. The two inter-tag start offsets differ by
0.300 ms. Yet the changes disagree even using all five clicks. These are
absolute shifts in the median, before capping. Rows include the header.

| S19A rows on A / B | First three on A | First three on B | Five on A | Five on B |
| --- | ---: | ---: | ---: | ---: |
| 3550→3551 / 3644→3645 | 0.008 ms | 1.975 ms | 0.008 ms | 1.883 ms |
| 3554→3555 / 3648→3649 | 0.000 ms | 1.367 ms | 0.000 ms | 1.342 ms |

Both survive a [stricter post hoc check](https://github.com/watchmesink/whales2human/commit/42da1a148325f84d0c1b68ff906796e515478966).
Require unique reciprocal four-gap matches over each entire deployment at
0.10 ms, ≤10 ms offset drift, [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues)
agreement on both tags and no competing marks within 2 ms of any of the five
clicks. Of 74 pairs, 47 failed gap matching and three failed mark checks.
24 survived, including five on 29 April. S01 rows 3456→3457 and 3550→3551
give the first example. Both tables share annotations. The five-pulse
spread on B row 3644 reaches 0.167 ms, above our three-click allowance.
In the second example all four five-click spreads are ≤0.075 ms.

Four threshold disagreements cluster in one seven-forecast segment.
Rows 3549, 3551, 3554 and 3555 involve only three unusual B readings.
Removing that segment leaves 65/67 agreements, with rows 2322 and 2497
on opposite sides of the cutoff. The two April examples are evidence
against assuming identical measurements. They share one encounter.

**Could A's wearer have made a marked incoming click?** For each linked
current start compare the arrival difference A minus B to that of a
nearby linked witness. The constant clock offset cancels. In straight
paths at a fixed sound speed, the witness path difference is at least
minus the tag separation. The target path difference is at most twice
the source-to-A distance minus the separation, by the triangle inequality.
Each separation uses the receivers at their respective arrival times.
Allow for their motion between arrivals and the [working timing errors](turn-source-plan.md#measure-the-same-change-twice).
Across 124 comparisons on 66 starts the strongest lower bound was **0 m**
after flooring (best signed margin −7.22 m). No comparison excluded the
20 m proximity scenario. We could not independently certify the caller.

## One tag, different peaks

[WhAM S07](../SOURCES.md#s07-wham-clips) provides audio without deployment
IDs. We searched 219 stereo clips at 120 kHz, matching length to the nearest
sample of each S19A duration plus one second, with ±1 sample tolerance.
Of 231 candidate links, 22 failed click count or minimum gap and 27 failed
the [timing test](turn-source-plan.md#after-matching-before-stricter-checks-or-blind-pulse-reads).
182 passed in order, 10 in reverse and five with one gap moved from first
to last. Exclude all 12 that also matched a decoy and [disputed clip 1301](../discoveries/fourth-click.md).
The 169 unique matches all point to 2 March 2015. Of 37 possible two-call
forecasts, nine failed count or gap, seven failed timing and six matched
a decoy. That left 15 pairs of 22 distinct calls in five segments.

We adapted [Bøttcher et al. S59B](../SOURCES.md#s59b-pulse-variation).
Search the envelope for the strongest peak within 3 ms of each mark,
then the largest amplitude 1–8 ms later or, separately, 2–5 ms later.
Take the three-click median per channel, average the channels per call,
then difference the calls. Keep the 0.5 ms cap for scoring.

| Peak search | Mean error vs S19A | Rotated | Error omitting each segment | Threshold flips vs S19A | Channel flips |
| --- | ---: | ---: | ---: | --- | ---: |
| 1–8 ms | 0.0964 ms | 0.0907 ms | 0.0161–0.1142 ms | 201, 202, 215, 217 | 1/15 |
| 2–5 ms | 0.1183 ms | 0.1490 ms | 0.0482–0.1417 ms | 122, 202, 203, 215, 217 | 4/15 |

**Only one large S19A change qualified.** On rows 200→201, clips 1411→1412,
the uncapped change is 1.475 ms in S19A, 0.083 ms for 1–8 ms and 0.450 ms
for 2–5 ms. The latter is 0.900 ms on channel one and zero on channel two.
On the second call, channel one favors peaks around 3.8 ms and channel
two around 2.7 ms in that narrower search. All six clicks on both channels
were over 56 dB above local noise and at least 16 dB below full scale.
Different peaks remain plausible even on a strong recording.

All 15 pairs passed the [stereo lag checks](turn-source-plan.md#after-matching-before-stricter-checks-or-blind-pulse-reads).
The large case had zero sample lag at all six clicks. Of the 14 small cases,
six shifted by 1–3 samples between calls. First-to-third shifts within
those openings reached at most one sample. One sample is 8.33 µs.
One large example misses the three-per-class minimum. We lack a
[reference direction from usual clicks](../SOURCES.md#s59d-stereo-timing).
We cannot turn these delays into a caller ID or a calibrated bearing.

## How much could better readings help?

All savings are degrees of mean absolute error relative to the original
baseline, with dates equally weighted. Negative means worse. The baseline
was 3.62853°. All features except the added contrast stayed fixed. The substitutions use retrospective matches.

| Allowed changes | Same fits, substitute | Same fits, use the future turn to choose any value from 0 to 0.5 ms |
| --- | ---: | ---: |
| 74 with another tag | −0.00470° | +0.00972° |
| 15 with audio, 1–8 ms | −0.00271° | +0.00186° |
| Both sets | −0.00391° | +0.01507° |
| All 528 | Unavailable | +0.09503° |

For a fixed fit, varying just one input moves the prediction monotonically
between its endpoint predictions. The closest point to the true turn in
that interval gives the best possible error. The last line is specific to
these fits. Removing one date gives 0.030°–0.111° with fixed fits and
0.112°–0.535° with retraining. The original measured contrast lost after
every date deletion with retraining.

**Replace both training and test measurements.** Substituting B and
the wide audio reading costs 0.00205°. Using B and the narrow reading
costs 0.00411°. In an even more favorable test, let every row range from
its lowest to highest available capped change across A, B and the two
stereo averages. Four of the 89 reread contrasts stay fixed. Even allowing
different choices per fold and knowledge of the answers, the improvement
is bounded above by **0.03226°**. The seven upper bounds range from
0.01986° to 0.05388°. This addresses selective replacement. It cannot
exclude gains from different measurements on the 439 unchecked rows,
changing other features, changing eligibility or learning another rule.

### Why the refit bound works

In one fold let $H$ and $L$ map training responses to fitted values on
training and test rows under the baseline ridge model. Let $C$ subtract
the training mean, $n$ be the training count, $y$ the training log of one
plus turn and $z,w$ the raw training and test contrasts. Fixing the added
slope $b$ leaves a baseline fit to $y-bz$. Its intercept absorbs centering.
Standardizing the contrast makes the penalty on $b$ equal to ten times its
training variance times $b^2$. Eliminating the baseline coefficients gives

$$
K=I-H+(10/n)C,\quad b=\frac{z^T(I-H)y}{z^TKz},\quad
\widehat{y}_{test}=Ly+b(w-Lz).
$$

Write the training contrast as midpoint $u$ plus a perturbation bounded
componentwise by radius $v$. The numerator varies by at most
$v^T|(I-H)y|$. The ridge smoother and centering matrix are symmetric
positive semidefinite contractions, so the quadratic remainder lies between
zero and $(1+10/n)v^Tv$. Thus with $d=u^TKu$ and $s=2v^T|Ku|$ the denominator
lies in $[d-s,d+s+(1+10/n)v^Tv]$. The smallest lower endpoint exceeded 2.71.
Bound the slope by all four endpoint ratios.

[As planned](https://github.com/watchmesink/whales2human/commit/a43082f5b9c89ce245046daa92a92e4d7745eb76),
divide that slope range into 256 **intervals**, keeping all intermediate
values. All test rows share a slope interval. Expand the test contrast
radii by $|L|v$ around their midpoints minus $Lu$. Bound each product by
its four corners. Undo the log transform and clip. Give each row its closest
possible prediction in that interval, then take the smallest mean error
across intervals. This can allow mutually inconsistent choices, so it only
gives an upper bound on the saving. A single wide interval gives a loose
0.11127° bound. With 4,096 intervals it falls below 0.03200°.

[The replay](turn_sources.py) checks predictions and slopes against 206
direct fits per date including seeded mixtures. A separate calculation used
decimal times, explicit rotations, direct-form audio filters and a Fourier
envelope. It recovered all 74 reading pairs, 169 clip matches and both sets
of audio changes. A centered singular value decomposition and augmented
least squares reproduced the 0.03225136° bound and direct fits within
10⁻⁹°. These check arithmetic on the same recordings. Independent callers,
new encounters and a bearing to the sound are still missing.
