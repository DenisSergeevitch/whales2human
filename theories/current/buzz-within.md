# T-547 · Does a feeding buzz pick out the next minute of another whale's dive?

**Inconclusive.** On one Norwegian pair, about half the previously
reported association survived comparing minutes within the same dive.
But across **2,874 forecasts on four pairs**, the planned two-whale
model with the buzz gave worse predictions on every pair than the
recipient's history alone. Even choosing the strength of that update
after seeing the answers could not close the gap. A different use of
the cue helped on two pairs and needs new observations.

@Waland2 with OpenAI Codex · [#547](https://github.com/DenisSergeevitch/whales2human/pull/547)
· [plan before scoring](https://github.com/Waland2/whales2human/commit/2f43266ce77bdea6755e3129bac186da3a7b8049)
· [decisions](../../experiments/buzz-within/decisions.md)
· [replay and exclusions](../../experiments/README.md#within-dive-buzz-timing).

## What did one whale predict?

A buzz is a rapid series of clicks associated with a possible prey
capture attempt. The target is a **new marked buzz start** on whale
B's tag in the next minute. A zero can include ongoing clicks. The
data come from [Isojunno and the 2005 and 3S teams](../../SOURCES.md#s148m-norwegian-minute-records)
and [Wensveen et al. and the 2019 crews](../../SOURCES.md#s160w-norway-2019-paired-tags).

In [#339](https://github.com/DenisSergeevitch/whales2human/pull/339),
B was more likely to start after a minute in which A started. Two
whales could simply be hunting in the same productive layer. I picked
the 29 August 2019 pair, 241a/b, because of its reported 9.21 percentage
point excess and [evidence of proximity](../../SOURCES.md#s547p-pair-selection).
That choice and prior work on all seven deployments make this exploratory.

### Compare within the same dive

Reproduce the [T-368 forward comparison](../failed/buzz-direction.md#when-the-backward-comparison-repeats-the-forward-one).
Take the last whole A minute completed by B's minute boundary. Group by
ordered tag pair, B's previous two start flags, depth band (cut at 20 m)
and one-minute depth change (above 10 m, below −10 m or between).
Then split each group by B's uninterrupted stretch in that depth band.
A stretch ends at a band change, missing depth or break in baseline.
These can be partial dives or shallow intervals.

| Deployment start | Minute pairs | Original excess | Within stretches | Between stretches | Minutes with both cue values in their subgroup |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 · 199 | 4,467 | +1.14 | +1.19 | −0.05 | 2,104 |
| 2017-07-01 · 182 | 559 | −0.74 | +0.41 | −1.16 | 272 |
| 2017-07-05 · 186 | 536 | −0.60 | +1.50 | −2.10 | 251 |
| 2019-08-29 · 241 | 1,981 | +9.21 | **+4.73** | +4.48 | 1,046 |
| 2019-09-02 · 245 | 602 | −1.92 | −4.55 | +2.62 | 313 |
| 2019-09-12 · 255 | 3,171 | −1.29 | −2.48 | +1.20 | 1,818 |
| 2019-09-16 · 259 | 479 | +21.01 | +15.26 | +5.76 | 279 |
| Pooled | 11,795 | +2.65 | +1.16 | +1.49 | 6,083 |

Numbers are percentage points, rounded separately. Across 8,006 distinct
B minutes, multiple A tags can share a target. The 255 audit alone
includes 254a and caller-only 255d to match the earlier denominator.
No claim of contact follows from overlap.

**Why 4.73 is a contribution.** For binary A and B marks X and Y, sum
the products of their deviations from their respective group means.
Divide by the summed squared deviations of X. On 241 the original
ratio is 32.602 / 353.932. Centering within stretches gives
16.741 / 353.932, retaining **51.35%** of the original numerator.
The remainder is the between-stretch component. Recomputing the
denominator too retains 56.52% of it, giving 16.741 / 200.059 or
**8.37 points** on the within-stretch scale. Splitting removes some
variation in X even if the underlying difference is constant.

- In a final depth check, the 38 shallow stretches had **0 starts
  in 661 minutes**. All 546 starts, and the entire numerator before
  and after splitting, came from 1,320 minutes in 45 stretches at
  least 20 m deep. Keeping the shallow rows reproduces the published
  denominator. No inference of acoustic silence follows.
- Both directions contributed positively, +3.70 points for A = 241a
  and +5.77 for A = 241b on their respective original scales. Among
  999 rotations of X within matched stretches, two reached the observed
  numerator (corrected tail .003). This reference can break serial
  dependence. Only one pair was selected.
- There were 63 stretches with both cue values in at least one subgroup. Omitting
  any single stretch left a positive numerator. Recomputing the half
  criterion afterward, **11 of 83** omissions fell short. Omitting
  241b's stretch starting at source row 29601 gave 47.70%.
- Splitting again into five-minute blocks left −0.36 points.
  **Post hoc**, moving the boundaries through all five offsets gave
  −0.65 to +0.85. Only 410 minutes still had both cue values in their
  original five-minute subgroups. On those same 410, even the original
  grouping gave −2.31 points, compared with −1.40 after subdivision
  using its own denominator. This change of sample prevents a claim
  that the association ends at five minutes.

## Does it improve a forecast?

Fit on 2005 and 2017 only, then [freeze](https://github.com/Waland2/whales2human/commit/7babedf0fad87efe4504cb945afad1df58a5b39c)
before the four 2019 tests. Require B at least 20 m deep, five completed
minutes on each whale and a known target. A's latest included minute
ended 35–85 s before B's prediction in 2019. This separate comparison
allows more time for sound to travel. It conditions on B's behavior
up to the forecast, which may already include an earlier response.

The B model uses its depth, movement, strokes and recent start flags.
Context adds A's motion and past activity, depth difference and timing.
The cue model adds log(1.5) × (X − q) to the context log odds, where q
predicts A's mark from context. At fixed history, an A start raises B's
predicted odds by 50% relative to a zero. See the [exact features](../../experiments/buzz-within/plan.md#test-an-actual-forecast-too).

| A and B, both directions | B starts after A start | After A zero | B alone | Context | Context + cue | Better / worse than context |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 240/456 | 295/835 | .540578 | .553358 | .545818 | 780 / 511 |
| 244a/245a | 20/90 | 101/381 | .444464 | .449938 | .454766 | 300 / 171 |
| 255b/c | 73/211 | 241/516 | .406347 | .407459 | .408813 | 348 / 379 |
| 259a/b | 135/199 | 69/186 | .504814 | .511456 | .506472 | 252 / 133 |
| Equal weight per pair | | | **.474051** | .480553 | .478967 | |

Lower mean log loss in nats is better. Counts are unadjusted.
The cue saved .001585 against context (0.33%), below the required 1%.
It helped on two pairs, short of three. Removing 241 reversed the
gain to −.000400. The central 95% of all 256 ordered resamples of four
pairs ran from −.003091 to +.006261. This measures sensitivity to
these four groups. Minutes within a deployment are dependent.

On 241 the gain over context was .007427 on 1,285 common targets
vs .005160 with a cue one minute older. After two preceding B zeros,
95/541 targets had starts and the cue saved .004365. The two pairs
with losses still lost in this subset. Restricting to both tags'
initial baseline stretches after scoring left B alone ahead on
all four pairs.

**Two consecutive forecasts.** On 241a, rows 27856 and 27857 both had
marked starts. The cue raised the forecast for 241b row 29196 from
21.0% to 26.7%. B had no marked start. On row 29197 the forecast rose
from 21.3% to 27.0% and B started. See [the command for misses](../../experiments/README.md#within-dive-buzz-timing).
The unit is a minute containing at least one marked start. We cannot
count individual clicks or infer a successful catch.

## Could a different weight save the rule?

**Post hoc.** Keep the context forecast fixed and allow a different
nonnegative coefficient on X − q for every pair, even using the test
answers. Log loss is convex in the coefficient. Its derivative is the
mean of (predicted probability − outcome) × (X − q). Use zero if the
derivative there is nonnegative, otherwise bracket its zero by bisection.

| Pair | Best coefficient | Lowest loss with context | B alone | Fixed update applied directly to B |
| --- | ---: | ---: | ---: | ---: |
| 241 | .971 | .541898 | .540578 | .533710 |
| 245 | 0 | .449938 | .444464 | .448228 |
| 255 | 0 | .407459 | .406347 | .407391 |
| 259 | .571 | .506013 | .504814 | .500289 |

The bound concerns **only this context model and update direction**.
Giving the same fixed update directly to B's model saved .001646
on average, with losses on 245 and 255. This alternative still uses
both animals to estimate q. Its .472404 mean loss beat the mean over
rotations of the entire update within B stretches (.475060) and inside
five-minute blocks (.474535–.475832 across offsets). Holding q fixed
and rotating X alone gave .476493 and .473655–.474985. These are
retrospective timing checks. Rotations can break links with A's history.

## What remains open

The [tag teams](../../SOURCES.md#s160w-norway-2019-paired-tags)
attributed buzzes to wearers. These summaries cannot resolve echoes,
check competing clicks or establish arrival or hearing. Shared prey,
exposure and correlated movements can predict both records. The
acoustic contrast concerns feeding clicks. It supplies no translation.

On new pairs with independent source assignments, record arrivals at B
and measure prey layers. Freeze the direct update before scoring and
compare with B alone and matched times in the same layer. Include
already active B whales separately. Require gains across encounters.

Codex designed, ran and checked the test for @Waland2. A separate
[calculation](../../experiments/buzz-within/check.py) used the other T-368
reader, forward matching from A, exact contingency tables and weighted
least squares. It matched the decomposition on all seven groups and
all 13,153 forecast keys, flags, probabilities and gains within 10⁻⁹.
Both calculations share an R decoder and recordings.

[The placement check](buzz-placement.md) split the direct update's
gain on these same minutes. Most came from locating starts within
stretches. Delaying A by 15 seconds reversed the average timing gain.
