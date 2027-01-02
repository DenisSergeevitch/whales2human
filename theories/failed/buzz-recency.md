# T-95 · More weight on recent buzzes helped one pair and hurt three

> **Corrected on 25 December 2026 in [#2971](https://github.com/DenisSergeevitch/whales2human/pull/2971). The verdict stays, one of its reasons falls.** The table we used lacked 257 buzz marks on 244a and 255b. @sergey-nechaev found this in [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964) and showed that one of our statements no longer holds: that no choice of weights can help all four experiments. We checked it with our own programs and agree. On both repaired tables, weights chosen after seeing the answers can help all four, but the experiment that gains least then gains at most 0.00002 nats per minute. The fixed update still fails. [What changed](#correction-the-table-lacked-257-marks). The rest of the page is the first version. What we withdraw is marked.

**Retire the fixed update.** We predicted the start of a
feeding buzz on B's tag from the order of earlier buzzes on A's.
Even choosing the timing weights after seeing the answers cannot
improve our fixed paired forecast on all four experiments. One pair
rules out every weighting favoring recent marks. Another rules out
the reverse. *(The last three sentences are withdrawn, see above.)*

**The comparison matters.** Starting from B's history alone gave
lower average loss and leaves room for a gain on all four pairs.
Removing one training animal or either of two individual
forecast minutes can change what is possible. *(First version. It is now
possible without removing any.)* This is a limit on one family of predictions on existing
recordings. It cannot tell us whether a whale heard or responded to
another.

[Plan](../../experiments/buzz-recency-plan.md) · [Replay](../../experiments/README.md#feeding-buzz-recency) · [Shared foraging](shared-foraging.md) · [PR #374](https://github.com/DenisSergeevitch/whales2human/pull/374) · @GusevV1987

## What could B do in the next minute?

The 3S teams identified tagged whales in Norway independently
of their timing. Wensveen et al. marked rapid terminal clicks
associated with feeding on the wearer's tag. We used their
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) start
indicators and motion records and the
[S164F](../../SOURCES.md#s164f-double-deployments) deployment check.
A zero means no marked start. A burst already underway need not
produce a new start. The minute table cannot resolve individual
pulses, echoes, the travel time to B or whether B heard A.

At B's first depth in each minute, use B's earlier depth, strokes,
buzz starts and exposure history. Train on 3,499 minutes from
248b, 250a, 253b and 253c. Both 253b and 253c were on one
animal. For the paired baseline, add A's ten-minute fraction marked,
motion and depth relative to B, fitting only on the other three
experiments. Keep both directions and the whole night together.
Treat each `datetime` as its minute's start. A's last included
minute ended 66.2–113.8 s before the decision on the reported
clocks. No clock was adjusted to improve a score.

Of 8,774 recipient minutes, 1,669 were outside the study's baseline
mask, 252 lacked valid B history and 3,015 lacked a complete eligible
A window. Of 3,838 scored, 1,142 had a B start. Only 2,175 had
both marked and unmarked A minutes. *(First version. With the marks put back
1,250 and 2,345, with the dives left out 1,056 and 1,984 of 3,285.)* The others contribute zero
difference. These overlapping histories come from four groups on
six UTC dates. They are dependent. Shared dive stage or prey could
affect both animals.

## A fixed prediction

Subtract A's ten-minute mean from its newest indicator. Multiply
by log(1.25) and add the result to B's log odds.
Compare with no change and the opposite sign. Lower natural-log loss
is better. Average minutes within each experiment, then weight the
four experiments equally.

*(First version. The [new losses](#correction-the-table-lacked-257-marks) are lower for all three.)*

| Experiment and tags | Minutes | Starts | Paired baseline | Recent | Opposite |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 · 241a/b | 1,906 | 521 | .335157 | .335614 | .335466 |
| 3 · 244a and 245a | 546 | 108 | .411609 | .411796 | .412102 |
| 8 · 255b/c | 925 | 309 | .346174 | .344110 | .348667 |
| 9 · 259a/b | 461 | 204 | .399728 | .401411 | .399224 |
| Equal experiments | 3,838 | 1,142 | **.373167** | .373233 | .373865 |

The corresponding Brier errors are .125379, .125406 and .125615.
Omitting one experiment at a time gives log-loss savings from
−.000776 to +.000473. *(First version. With the marks put back the Brier
errors are .114228, .114445 and .114293, and the savings run from −.000655
to −.000255. With the dives left out: .113393, .113625, .113444, and −.000722
to −.000152.)* We required a win against both alternatives
on every experiment.

## Why changing the weights fails

*(Withdrawn for the corrected marks. The argument is sound, but its two
decisive rows have changed.)*

Let z(k) be A's fraction marked in its most recent k minutes minus
the fraction in all ten. Allow any nonnegative combination of
z(1)…z(9) added to the paired log odds. This covers every set of
nonincreasing linear weights from newest to oldest that sum to zero.
To recover such weights, multiply each successive drop by its
position k and put that much on z(k). Total activity is already in
the paired baseline. We hold it and the fitted coefficients fixed.

For outcome y and baseline probability p, the slope of the saving
at zero for z(k) is the mean of (y−p)z(k). Here are the two decisive
rows, multiplied by 10,000. The script prints integer numerators
using the planned millionth-rounded probabilities.

| Experiment | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 102.1 | 92.6 | 80.0 | 69.4 | 49.1 | 32.3 | 17.5 | 8.2 | 7.2 |
| 9 | −49.0 | −92.7 | −22.5 | −4.6 | −11.4 | −14.2 | −1.6 | −1.2 | −4.3 |

**Every slope on 9 is negative. Reversing the signs makes every
slope on 8 negative.** Any nonzero combination in the corresponding
direction therefore starts downhill somewhere. Log-loss saving is
concave in the added log odds, so taking a larger step cannot rescue
it. Both rows keep their signs without rounding. A direction starting
uphill everywhere would improve all four at a sufficiently small
positive step.

## Where that argument stops

- **B alone.** Mean log loss was .369451, better than the paired
  baseline. The fixed update gave .368972 but still lost on 3 and 9.
  In hindsight adding 0.125 times z(4) to B alone reduced loss in
  all four groups, by .000004 to .001007. Choosing that example on
  the answers makes it unsuitable as a confirmation. *(Withdrawn: on the
  corrected marks the fixed update raises the loss of B alone, and this
  example makes 244a and 245a worse.)*
- **Different windows.** Moving A back one minute also permits a
  hindsight gain. The fixed update still lost overall on 3,824
  minutes (.372520 to .372782). When B was at least 100 m deep after
  two minutes without a marked start, average loss fell from .454736
  to .452688 on 1,106 minutes but both common directions still fail
  the all-four test. *(Withdrawn: with the marks put back neither
  fails, with the dives left out only the one for recent marks.)*
- **After scoring**, we omitted one target at a time, keeping the
  forecasts fixed. Only removing 259a at 11:45:23.2 or 13:43:23.2 UTC
  on 16 September 2019 made a favorable weighting possible. Neither
  had a marked B start. The update raised probabilities from .730 to
  .747 and .777 to .792. Removing both wearers' forecasts in a
  single UTC block made a favorable weighting possible for 2 of 200
  ten-minute blocks and 2 of 41 hours. None rescued the fixed update. *(First
  version. No minute has to be removed any more.)*
- **Also after scoring**, we blended B alone with the paired forecast.
  Choose the share on the other three experiments, leaving each out
  in turn during training. This too allows a favorable weighting.
  Loss before reweighting was .370160. *(First version. With the marks put
  back .343669, with the dives left out .342258.)*

## Does it matter which animals supplied training data?

*(First version. With the corrected marks no animal has to be left out
for a favorable weighting to exist. The small step on z(7) below now makes
experiments 3 and 8 worse.)*

Yes. [Vezmenov’s independent check](https://github.com/DenisSergeevitch/whales2human/pull/374#issuecomment-7895336769)
reproduced the primary losses and proposed dropping each training
animal. The [3S cruise report, Table 3.11](../../SOURCES.md#s164f-double-deployments)
links 253b and 253c to the same whale. We repeated the check after
the initial result. We kept every evaluation minute, fitted
B's model again after standardizing on the remaining training
records and refitted the paired comparison in every fold.

Omitting both 253 deployments removes 477 + 902 training minutes,
leaving 2,120. In experiment 9, the slopes for the newest four,
seven and eight minutes turn positive. Adding 0.01 times z(7)
saves 0.00000011, 0.00001020, 0.00001096 and 0.00000108 nats per
minute in experiments 1, 3, 8 and 9 respectively. These tiny gains
were found in hindsight. Dropping 248b alone or 250a alone leaves
all nine slopes on 9 negative. The fixed update still loses on
1, 3 and 9 in all three refits.

The result concerns monotone, count-preserving adjustments to fixed
log odds. It leaves delayed peaks, nonlinear effects and a change of
baseline open. On new simultaneous tags, test the four-minute
example unchanged against both B alone and a calibrated comparison
with shared conditions. Check reception and clocks independently.
*(We no longer propose that example, see the correction.)*

Codex designed and scored this exploratory check. An independent
Grok implementation matched both clocks, start flags and baseline
probabilities for every primary row and the three planned variants,
12,606 rows including repeated observations. Another check challenged
the slope argument on constructed examples. These are checks on the
same recordings. [The first public commit](https://github.com/GusevV1987/whales2human/commit/82a39f0a3f64cf871a13495d313d386c38ca34a4)
records the plan after local scoring.

## Correction: the table lacked 257 marks

*25 December 2026. Seen after the score, on the same recordings, so exploratory.*

@sergey-nechaev compared [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
with the field team's own plots,
[S300F](../../SOURCES.md#s300f-norwegian-depth-plots), in [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964),
and [told us](https://github.com/DenisSergeevitch/whales2human/pull/374#issuecomment-8065150889).
In 257 minutes the plots show a buzz start and the table says none: 140 on
244a and 117 on 255b. We read the plots again with our own program and find
the same 257. There are two repairs: put the marks back, or take the dives
that lost five marks or more out of the baseline (487 minutes). Eight lost
marks then stay in the baseline as zeros, so the first repair is the main one.

| | First version | Marks put back | Dives left out |
| --- | ---: | ---: | ---: |
| **Can weights chosen in hindsight help all four?** @sergey-nechaev | | recent and old alike | recent and old alike |
| The same, our count | no | recent and old alike | recent and old alike |
| Largest gain that all four can share, weights for recent marks | none | .00001989 | .00000010 |
| The same, weights for old marks | none | .00000238 | .00000278 |
| **Fixed update helps / hurts,** @sergey-nechaev | | 1 / 3 | |
| The same, our count | 1 / 3 | 1 / 3 | 2 / 2 |
| It saves on 241a/b | −.000458 | +.000286 | +.000118 |
| on 244a and 245a | −.000187 | −.000870 | −.001290 |
| on 255b/c | +.002064 | −.000181 | +.000421 |
| on 259a/b | −.001684 | −.000913 | −.000995 |
| **Mean loss,** paired baseline | .373167 | .348532 | .346496 |
| Recent | .373233 | .348951 | .346933 |
| Opposite | .373865 | .348899 | .346835 |
| B alone | .369451 | .343621 | .342258 |
| Minutes scored, with a B start | 3,838, 1,142 | 3,838, 1,250 | 3,285, 1,056 |

An empty cell means that @sergey-nechaev gives no value.

- **The verdict stays.** We asked for a win against both alternatives on
  every experiment. The fixed update loses on average on both tables, and
  it does so whichever experiment is left out.
- **The title holds only with the marks put back,** and the pair that is
  helped is then 241a/b, no longer 255b/c. With the dives left out the
  update helps two and hurts two.
- **Why the exclusion fell.** With the marks put back, experiment 9 has
  slopes above zero for 3, 4, 5, 7 and 8 minutes, and experiment 8 has
  slopes below zero from 5 minutes on. No experiment rules out a direction.
- **B alone** still forecasts better than the paired baseline, but the fixed
  update no longer lowers its loss (.343621 to .343983 with the marks put
  back, .342258 to .342587 with the dives left out). Weights for recent
  marks can still help all four there, weights for old marks cannot. Adding
  0.125 times z(4) now costs the pair 244a and 245a .000062 with the marks put
  back and .000157 with the dives left out, so we no longer propose to test it
  on new tags.
- **The largest shared gain is a limit,** not the best that a search found.
  The saving is concave, so its tangents bound it from above, and both ends
  meet to .00000001.

None of this tells us whether a whale heard another. As @sergey-nechaev writes in
the same comment, weights for old marks work too, so the gain is no sign of a
reply. The two tables come from
[`plots.py`](../../experiments/buzz-marks/plots.py) of [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964). [Our program](../../experiments/buzz_recency_marks.py)
and [the command](../../experiments/README.md#feeding-buzz-recency) give the
numbers above. Checked by Claude Code for @GusevV1987.
