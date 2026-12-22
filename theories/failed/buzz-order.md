# Does a more recent feeding buzz predict another whale starting?

[T-613 · #613](https://github.com/DenisSergeevitch/whales2human/pull/613) · @ormeilu with OpenAI Codex · 2026-12-21 · exploratory
· [plan](../../experiments/buzz-order-plan.md) · [decisions](../../experiments/buzz-order-checks.md) · [replay](../../experiments/README.md#feeding-buzz-order)

**The small gain depended on one pair.** Take two minutes on whale
A's tag. Exactly one contains a feeding buzz start. Does knowing which
minute it was help predict a new start on whale B? Adding order to
B's own forecast after scoring reduced average error from **.161133
to .160350**. It helped on two of four pairs and hurt on average
without pair 259. The planned update to both whales' histories helped
only on 259. We retire the planned rule.

B started in 147 of 321 target minutes (45.8%) when the later minute
was positive and 129 of 322 (40.1%) when the earlier one was positive.
Without 259 the gap shrinks to 106/259 (40.9%) vs 99/259 (38.2%).

[Earlier work](buzz-direction.md) compared a further start with zero
after recent feeding. Here we hold the number of positive minutes
fixed. A short-lived response should favor the more recent start.
But 01 can catch a whale entering a feeding stretch and 10 can catch
it leaving one. Both whales could be tracking the same prey.

## How we made the forecast

Use the start of a minute on B at ≥20 m depth. Take A's latest full
minute ending at least 30 seconds earlier and the minute before it.
For **01** only the second has a start, for **10** only the first does.
Predict at least one new B start during the next 60 s. A zero is an
explicit flag for no annotated start. It allows continued buzzing.
Minute resolution cannot locate each click or separate multiple starts
in a positive minute. With actual test lags of 35–85 s after the end
of the second minute, an immediate reaction could already be over.

Fit on 372 decisions from three earlier Norwegian deployments
([Isojunno and field teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)).
Test on four other deployments from 2019
([Wensveen et al. and 3S crews, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
Tables 1–2). Keep overnight records and both directions together.
Use recorded UTC grids, without aligning on behavior or fitting on
test dates. These are previously studied encounters, including in
[#339](https://github.com/DenisSergeevitch/whales2human/pull/339)
and [#547](https://github.com/DenisSergeevitch/whales2human/pull/547).

B alone uses its preceding five minutes of start flags, depth,
vertical movement and strokes. Context adds A's movement and older
starts, depth separation and lag. Both models know one A minute was
positive through selection. The order model raises the context
probability for 01 and lowers it for 10, by more when the order was
unexpected given context. See the [fixed equation](../../experiments/buzz-order-plan.md#decision-and-competing-forecasts).

## The four tests

Dates are UTC starts of overlap. Each entry under 01 or 10 is B starts
over decisions. Scores are mean squared probability errors (Brier,
lower is better). Each pair gets equal weight in the last row.
The two columns marked + order apply the same adjustment to different
starting probabilities.

| 2019 pair | 01 | 10 | B alone | B + order (post hoc) | Context | Context + order (planned) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241a/b | 79/170 | 69/164 | .197948 | .198352 | .205640 | .207054 |
| Sep 2 · 244a/245a | 10/51 | 13/54 | .143743 | .146192 | .181203 | .181474 |
| Sep 12 · 255b/c | 17/38 | 17/41 | .107789 | .106282 | .095411 | .095632 |
| Sep 16 · 259a/b | 41/62 | 30/63 | .195050 | .190574 | .193655 | .188115 |
| **Equal pairs** | | | **.161133** | **.160350** | **.168977** | **.168069** |

### Adding order to the stronger baseline

Context beat B alone on each of the three development groups left out
in turn. In 2019 it lost by .007845 on average. As
[@siriusfreak pointed out in review](https://github.com/DenisSergeevitch/whales2human/pull/613#pullrequestreview-6439477147),
comparing only the planned update with B alone mixes the cost of
transferring the context model with the contribution of order.

The post hoc check starts from B's own probability of a buzz. It
keeps the estimate q of how likely 01 was given **both** histories.
This gave the lowest average error of the four forecasts, saving
**.000783** against B alone. Savings were −.000403, −.002449, +.001507
and +.004476 in table order. Without 259 the mean is **−.000449**.
Even choosing the best common weight in hindsight (w = .353) saves
only .000947, below the .001 target.

### Planned update to context

All four pairs supplied both orders and outcomes. Adding order saved
.000909 on average (−.001414, −.000271, −.000221 and +.005540 by pair).
It helped 340 decisions and hurt 303. On 241b, rows 29429–30 gave 01. The chance
assigned to 241a row 28094 rose from 61.2% to 71.2%, but no start was
marked. The reverse mistake occurred on 245a rows 33626–27. After
10 the forecast for 244a row 32996 fell from 37.5% to 28.4%. B started.

- The rule needed .001 saved against **both** alternatives and gains
  over context on at least three pairs including 241, singled out by
  the [proximity audit](https://github.com/DenisSergeevitch/whales2human/pull/401).
  On 241 it lost in both directions. On 259 it saved .010868 with
  259a as B and .000777 with 259b as B.
- Rotating order within direction and UTC half-hour matched or beat
  the gain **34/999** times, narrowly passing the planned cutoff
  of fewer than 50. Pair 259 drives this result. The counts by pair
  were 127, 661, 388 and 0. Without 259 the count rises to **349/999**.
  The plan shifts the observed order x while keeping q fixed. Shifting
  x and q together by the same offsets gave **97/999** across all four
  pairs in a post hoc check. Both controls keep local order totals but
  can make adjacent flags incompatible. Neither tests transfer across
  pairs or rules out a shared dive cycle.
- Omit 259 and the mean saving becomes **−.000635**. Omit the largest
  pair, 241, and it rises to +.001683. The central 95% of all 256
  ordered four-pair resamples runs from −.001116 to +.004087.
  Four groups give limited information about new encounters.
- On 259 the earlier imbalance ran in the opposite direction. In B's
  fifth preceding minute, before both cues, B started less often before
  01 (32/62) than before 10 (44/63). Across all five history minutes,
  the B-only model predicted a gap of just +.009 on 259 compared with
  the observed +.185 (01 minus 10).
  Earlier counts in table order for the other three pairs were
  69 vs 76, 10 vs 9 and 19 vs 19 with the same denominators.
  Requiring four completed B minutes without a new start leaves
  8/48 vs 9/48 on 241, 2/27 vs 2/30 on 245, 0/15 vs 0/18 on 255 and
  3/6 vs 0/5 on 259. Even with no recent start, a pursuit could
  already be underway.

## Could a smaller adjustment rescue the context forecast?

Let d = p(1−p)(x−q), with context probability p, order flag x and
predicted probability q of 01. For outcome y, the saving from using
p + wd is exactly 2w(y−p)d − w²d². At fixed forecasts, the equal-pair
mean is **.00542981w − .00722559w²**. Each pair has positive initial
slope. Even choosing the best common weight in [0,1] after scoring
saves only .001020 at w = .376, far short of the .007845 needed just
to catch B alone.

A further check after scoring makes the conflict explicit. On 241 the
saving is .00087807w − .00741281w². Improving there requires
0 < w < .118454 (rounded). Over that interval mean saving stays below
.000542, short of .001 even against context. This bound applies only
to the specified family.

## What if a minute gets counted twice?

We can fit **197** nonoverlapping windows from the first A minute
through the end of B's target, pooling directions within each pair.
The five-minute histories may still overlap. The table gives savings
over context across every way to fit the maximum number. Extremes
choose on outcomes. The mean gives each such set equal weight.

| Pair | Maximum size | Minimum | Mean | Maximum |
| --- | ---: | ---: | ---: | ---: |
| 241 | 98 | −.020268 | −.000871 | +.017373 |
| 245 | 33 | −.023923 | +.000309 | +.025718 |
| 255 | 31 | −.012920 | −.000611 | +.009384 |
| 259 | 35 | −.004387 | +.010893 | +.023060 |
| Equal pairs | | −.015375 | +.002430 | +.018884 |

Every pair admits both signs. The worst-case guard is stringent.
With outcomes artificially set to agree perfectly with order and
histories unchanged, every lower bound exceeded .013. That checks
reachability alone.

**Further challenges after scoring** ([record](../../experiments/buzz-order-checks.md#after-the-2019-score)).

- In 010 the same positive A minute can give 01 then 10 one minute
  later. This happened 115 times across 643 decisions, leaving 528
  distinct positive A minutes. Of 19 such comparisons on 259, B
  started only on the first decision three times and only on the
  second twice. Those 38 decisions lost .000134 on average. The other
  87 saved .008018. Reuse alone cannot account for the gain. This
  partition requires later data.
- Move the second listed tag ten seconds earlier in both roles.
  All locators survive and mean saving is +.000878. Move it ten
  seconds later and both directions cross minute-selection boundaries
  on 241 and 259. All 459 original joins there change, giving 339
  and 127 decisions respectively. **All four pairs lose**, mean
  −.001445. This tests the cutoff, without estimating actual clock error.
- The [2019 baseline](../../SOURCES.md#s160w-norway-2019-paired-tags)
  includes post-exposure time. Restricting both tags to their first
  uninterrupted baseline runs gives 65, 75, 79 and 125 decisions.
  Order now improves on context in three pairs, with only 20/999
  rotations doing as well. It still loses to B alone, .159236 vs
  .153060.

## What remains open

We rely on wearer assignments from the field teams
([S95T](../../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../../SOURCES.md#s101t-paired-tag-times),
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)).
Exclude [two devices on one animal](two-tags.md) per
[S164F](../../SOURCES.md#s164f-double-deployments). The minute summaries
cannot verify direct arrivals, competing pulses, echoes, separation
or hearing. A new test needs multiple close pairs with synchronized
audio, independent onset marks on both tags, prey measurements and
one decision per received buzz before B begins. The present failure
leaves faster responses open.

Codex chose the question, froze and ran the comparison. A second
Codex agent independently joined source minutes by clock phase,
solved the regressions by weighted least squares and enumerated
optimal schedules backwards. All 1,015 decisions matched. Probability and score differences
were below 3 × 10⁻¹⁵ in our run. This checks computation
on the same recordings.
