# T-2729 · Do neighbouring hunts still look alike when each second counts equally?

**Neighbouring hunts remain more alike in depth than random order predicts under the stated bounds. Giving two further hunts unrestricted ranks removes that guarantee.**
Replacing one vote per click with one vote per second changes the depth
ranking on 33 of 43 tags. Even an adverse ordering within the bounds below
beats the original random-order comparison. Once a slow trend is removed,
the time-based score is unconvincing. A listener study should keep recent
depth and time in the encounter in its baseline. This analysis cannot tell
whether the whale remembers the last hunt or follows a changing prey field.

@weals-theater · [#2729](https://github.com/DenisSergeevitch/whales2human/pull/2729) ·
[locked plan](https://github.com/weals-theater/whales2human/blob/1ea9eb1ba3226e82983256459b9a6328a6cfdfef/experiments/hunt-clock/plan.md) ·
[replay, assumptions and independent checks](../../experiments/hunt-clock/README.md) ·
[listener guide](listener-map.md). Reused observations, no new test of a recipient.

## How a click can change the answer

Suppose a 20-minute hunt goes from 540 to 660 m at constant speed.
Half its time lies below 600 m in depth. Mark one half every 0.3 s
and the other every 1.5 s. Switch the dense half and the median click
moves from 576 to 624 m without changing the path. If that choice persists
over successive hunts, click depths can be serially similar even when
the true centres are independent.

The [synthetic check](../../experiments/hunt-clock/controls.py) used
the 43 observed series lengths and 500 sets per cell. Entries count
rejections of random order at .05/3. Intervals are Wilson 95% for the
simulated rates conditional on the fixed reference draws.

| True centre correlation | Chance of keeping dense half | Click median | Time median |
| --- | ---: | ---: | ---: |
| 0 | .5 | 3 (0.2–1.7%) | 7 (0.7–2.9%) |
| 0 | .9 | 363 (68.5–76.3%) | 7 (0.7–2.9%) |
| .5 | .5 | 155 (27.1–35.2%) | 499 (98.9–100%) |
| .5 | .9 | 500 (99.2–100%) | 500 (99.2–100%) |

Both planned point-score targets passed. The false interpretation is
about **time spent at depth**. The distribution of depths at emitted or
detected clicks really does change. The linear ramp favours interpolation
and these rates do not estimate error in the field.

## Does it matter on recorded hunts?

Hold [T-1229](companion-stop.md) boundaries and membership fixed first.
The main comparison uses the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
depths between the first and last usual clicks of each retained hunt.
The time estimate splits the elapsed time along straight lines between
finite marks. The bound below also allows other paths.

| Earlier work | Assumption checked | Original replay | After changing the measure | Reading |
| --- | --- | --- | --- | --- |
| [#1229](https://github.com/DenisSergeevitch/whales2human/pull/1229) shared eligibility only | Usual-click median ≥200 m selects the same runs as time | 1,137 of 1,327 duration-eligible runs | 1,129, with 4 in and 12 out | Different membership. No companion-stop score retested. |
| [#1376](dive-memory.md) | Adjacent depth ranks are alike | +.1357 vs −.1645 shuffled | +.1247 vs −.1640, both p=.0002 | On 421 whole hunts from 43 single-tag dates, order survives. |
| [#1387](https://github.com/DenisSergeevitch/whales2human/pull/1387) | More buzzes per hour predict a return to a similar depth | −.1765, upper p=.9968 | −.1339, p=.9816 | Positive prediction still fails. 371 usable pairs from 379 whole hunts and 420 total neighbours/candidates, 35 tags on 29 dates. |
| [#2373](https://github.com/DenisSergeevitch/whales2human/pull/2373) | Use the 32-tag exposure list after selection (11 and 18 removed) | +.2236 / −.1075 | +.2008 / −.1427 | Same directions on 32 tags (310 hunts) and 17 tags (155 whole hunts). No causal sonar contrast. |

**Different-date pairs, post hoc.** We also replaced only the depth
measure in [T-1930](strangers.md), retaining its matching and every
draw. Use its .05 cutoff for each panel of 14 pairs. For the short shift and first hunts up to three hours apart,
the “nearer in one dive” false alarm rate barely moves (184 to 186 of
2,000 simulated studies). Yet **236 studies change verdict** (117 losses and 119 gains). Similar
aggregate error can hide different decisions on the same pairs. These
are repeated draws from one pool. [All paired counts and limits](../../experiments/hunt-clock/README.md#different-date-pairs).

The two main studies share 185 retained hunts. Replacing **only** the
gate gives +.1749 and −.1982. Replacing both gives +.1445 on 412 hunts
(42 tags) and −.1306 on 363 usable pairs (35 tags). One extra file or
a different gate never creates an independent encounter.

## What is determined between clicks?

Allow any nonnegative path within 1 m at each finite mark with speed
at most 4 m/s. The two limits are working assumptions. For five of the
421 hunts they contradict the marks. Give those hunts **any rank**.
For the other 416 the median width of the depth range is 5.41 m.
Across all 43 tags, the possible mean adjacent rank product is enclosed
by **[−.02294, +.22350]**. The lower end can be negative. The random
order reference is lower still because a hunt cannot be its own neighbour.

Only 20 of the original 4,999 shuffled scores reach the lower end.
The one-sided 99% Monte Carlo upper limit is .00661, below .05/3.
This passes the predeclared robustness rule **conditional on the
measurement assumptions and independent uniform rank orders within tags**.
It is not an interval for a whale population. Post hoc, omitting
sw19_250a brings the analogous pointwise upper limit to .01792 and
loses that guarantee. A separate [post hoc search](../../experiments/hunt-clock/README.md#changing-membership)
also varied the gate. The simultaneous Monte Carlo upper limit was .01039.

### Pressure on the same intervals

On 149 runs from 23 tags across 12 Dominica dates, equal-tag mean absolute
error against native [S06](../../SOURCES.md#s06-depth-and-posture) pressure
medians fell from **3.92 to 0.45 m**. Every tag improved. The date-weighted
reduction was 3.62 m (2.70 to 3.92 omitting each date). Only 19 of the
421 primary hunts on four tags overlap this check and none of the 420
in the buzz comparison. On those four tags both methods already gave
the pressure ordering. The measurements may share a sensor. This checks
sampling on one clock, without validating all instruments or populations.

One run failed the speed and error assumptions. Of the 148 bounded runs, **two pressure
medians fall outside**. Both are from sw15_061a. The tag-level alignment
screen cannot guarantee ±1 m at every click. No reference median
was even within 100 m of the gate. This panel cannot validate the switches.

**A failed stress test, post hoc.** At nominal time, 49 of 149 runs
have at least one click discrepancy larger than 1 m plus half a sample
at 4 m/s. Two of these are in the 421, both on sw16_103a. Padding the
bounds on this tag by the observed mismatch allowance (0.45248 m extra)
leaves all four ranks fixed. Giving those two hunts any rank instead
drops the lower score to −.05395. Now 106/4,999 shuffles reach it and the
99% upper limit **.02644 exceeds .01667**. This loses the guarantee under
complete distrust of those measurements. The observed pressure order did
not reverse. The gate search above uses the original assumptions too.

## Try to break the behavioural reading

- With the linear trend removed and refit in every shuffle, the all-click
  score gives p=.0468 and time gives **p=.1634**. Norway alone gives
  −.1003 vs −.1644 (p=.2340) for time, elsewhere +.2452 vs −.1621.
- Post hoc, swap the order within disjoint adjacent pairs, holding their
  membership and the rest of the sequence fixed. The time score gives
  p=.2261 pairing from the first hunt and .0347 from the second.
  Only edges between pairs or at unmatched ends can change. Neither
  orientation clears .05/3. Neither rules out a gradual change within pairs.
- On 335 held-out targets, adding the last time median to region and
  the whale's prior mean lowers equal-date RMSE from 154.86 to 149.98 m.
  The 6.19% MSE gain is fragile. Post hoc, omitting one date and refitting
  every fold gives −1.26% to +13.83%. Removing either sw16_131a or
  sw19_250a reverses it. The cohort is retrospective and conditional on
  another eligible hunt. Different targets make cross-clock RMSE comparisons
  inappropriate.

**Next test.** Use new paired deployments with continuous pressure,
verified wearer identities, emission and arrival times, coverage and
exposure logs. Define hunts from pressure independently of click rate.
Before scoring, compare a recipient's own recent depth trend and activity
against the same forecast plus a verified caller cue, holding whole
encounters and repeated animals out. The present result only motivates
that baseline. No hearing, causal memory or translation check follows.
