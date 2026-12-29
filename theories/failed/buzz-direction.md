# T-368 · Does one whale's next feeding buzz predict another whale starting?

**Update, 26 December 2026.** [Restoring missing marks](../../experiments/buzz-marks/README.md)
gave three winning pairs, enough for candidate status on these same
recordings. [Moving repeats within consecutive forecasts](buzz-run-placement.md)
left 91.5% of that saving. The original analysis below uses the unrepaired table.

**The forecast improved on one of four pairs.** A feeding buzz is
a burst of rapid clicks associated with a [prey capture attempt](../../SOURCES.md#s160w-norway-2019-paired-tags).
Suppose whale A has been buzzing and whale B has gone three minutes
without a marked buzz start. If A starts another buzz, is B more
likely to start in the next minute?

Across four Norwegian tag pairs B started in **30 of 258** minutes
after another A start (11.6%) and **21 of 153** after no new A start
(13.7%). A forecast that raised B's odds after the extra start did
better on average once we accounted for movement and gave each pair
equal weight. That gain depended on the smallest sample, just 24
forecasts. Without it the forecast got worse.

@9yocat-rgb with OpenAI Codex · [PR #368](https://github.com/DenisSergeevitch/whales2human/pull/368)
· [first plan](https://github.com/9yocat-rgb/whales2human/blob/228ddd5f2a7741f0bc0ca5b1940e0ed3b9e57d7a/experiments/buzz-direction/plan.md)
· [decisions and corrections](../../experiments/buzz-direction/decisions.md)
· [replay](../../experiments/README.md#feeding-buzzes-after-a-gap).

## What we predicted

At the start of a minute on B's tag, B was at least 20 m down with
three complete minutes without a new marked start. A had a start
in one or both of the two minutes **before** its cue minute. That
minute ended 30 to under 90 seconds before the forecast. Compare a
further start with an explicit zero and forecast a new B start during
the next 60 seconds. A zero allows ongoing buzzing or other clicks.
Both tags need five measured minutes of history.

We treat B's first depth measurement as the start of the minute.
Within-minute ordering is unavailable. Requiring no marked B start
up to the decision excludes responses during the cue or the buffer.

First use B's recent depths, vertical travel, strokes and earlier starts.
Then add A's movement and earlier starts, depth separation and clock
lag. Both whales could be reaching the same feeding layer. Let *q* be
the chance of another A start predicted from this shared history. The
cue adds `log(1.5) × (start − q)` to the log odds for B. At the same
history the rule gives B 50% higher odds after another start.

## The four test pairs

We trained on the [2005 and 2017 data](../../SOURCES.md#s148m-norwegian-minute-records)
and [froze the rule](https://github.com/9yocat-rgb/whales2human/commit/743f2f82f23392e4603e6a426e66a7e3ea23039f)
before scoring [2019](../../SOURCES.md#s160w-norway-2019-paired-tags).
Both directions and overnight data stayed together. This is exploratory.
We reuse recordings studied in [T-95](shared-foraging.md),
[T-179](repeated-buzz.md) and [#339](https://github.com/DenisSergeevitch/whales2human/pull/339). The endpoint here is a renewed
buzz start. Each pair gets equal weight. Lower log loss in nats is
better. The two count columns are unadjusted. The [screening counts
and development scores](../../experiments/buzz-direction/README.md)
include exclusions and all three earlier groups.

| Pair and start of overlap | B starts with extra A start | B starts without | B alone | Both histories | With cue | Saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b · Aug 29 | 14/99 | 15/70 | .421181 | .403128 | .403410 | −.000282 |
| 244a/245a · Sep 2 | 4/38 | 5/46 | .345009 | .355805 | .357762 | −.001957 |
| 255b/c · Sep 12 | 6/108 | 1/26 | .233091 | .294730 | .296918 | −.002188 |
| 259a/b · Sep 16 | 6/13 | 0/11 | .618011 | .598249 | .553881 | +.044367 |
| **Four pairs** | **30/258** | **21/153** | **.404323** | **.412978** | **.402993** | **+.009985** |

The cue helped 162 forecasts and hurt 249. For example, on 241a row
28350 no further start lowered the probability for 241b row 29690
from 11.25% to 8.47%. B started. On 255c row 42935 another start
raised 255b row 41929 from 56.20% to 64.28%. B had no marked start.

- The mean improvement was 2.42%. Dropping 259 **reverses** it to
  −.001476. Other omissions give +.013407 to +.014043. Weighting each
  decision equally saves .001361. The central 95% of the 256 ordered
  resamples of four pairs spans −.002073 to +.032786. This is a
  sensitivity range from four groups. Removing one of 122 ten-minute
  blocks leaves +.008151 to +.013008.
- Moving the cue residual along each ordered pair's eligible minutes
  matched or beat the gain in 21/999 shifts. On the 406 decisions
  with a later comparison, the real cue saved .010542 and the first
  A minute beginning ≥30 s after B's target ended saved −.000340.
  Shifts disturb dive phase. The later cue could follow B. The
  [role check](#when-the-backward-comparison-repeats-the-forward-one)
  tests whether the same two minutes contribute both ways.
- The four pairs together cleared the floor of 100 decisions,
  ten B starts and three pairs with both cue values and a return.
  The plan required gains on at least three pairs. Only 259 improved.
  **Retire the rule.**

## Could a smaller adjustment work?

Even choosing a common positive weight in hindsight cannot meet the
plan's **1% mean saving and three improving pairs together**. Hold
the fitted probabilities fixed. Write *p* for B's context forecast,
*y* for its observed start indicator and *r* for A's start indicator
minus *q*. Replacing log(1.5) by weight *w* saves

```text
s(w) = y w r − log(1 − p + p exp(w r)).
```

This function starts at zero and is concave. Its second derivative
is `−r² p_w (1 − p_w)`, where *p_w* is the updated probability.
So the equal-pair mean saving cannot exceed *w* times the mean
initial slope `(y − p) r`, which is .02890554. Saving 1% of .41297787
therefore requires *w* ≥ .14287153. At that boundary 245 already
loses .000188 and 255 loses .000506. By concavity both keep losing
at every greater weight. This bound applies only to this update on
these forecasts.

## The exception on September 16

In 259 the cue helped in both directions. The six starts came from
six different stretches of B at ≥20 m. Four of those six
stretches included forecasts with both cue values. Of 128 ways to
cycle the residuals independently in the two directions, six including the original did at least as well.
This pair stood out **after** scoring. The six starts share one day.

| A → B | With / without extra start | B row names with a start | Travel over the previous four minutes |
| --- | --- | --- | --- |
| 259b → 259a | 4/8 vs 0/8 | 43661, 43690, 43748, 43813 | First rising, the other three descending |
| 259a → 259b | 2/5 vs 0/3 | 44022, 44140 | Both rising |

On all six occasions B had moved over 10 m in the same direction
in **each** of the previous four minutes, beginning before A's cue. A clock
choice also matters. For the two starts on 259b the 30 s buffer selected rows
43719 and 43837 ending 84 s earlier. Rows 43720 and 43838 had
already ended 24 s earlier. Neither had a new start. Thus all six
follow a repeat under the plan, but only four have a start in the
latest fully finished minute. This is a label check with the same
six cases.

## What if we count only the first chance?

We checked this after seeing the result. Take the first eligible
decision for B in each gap. Reset after a B start, a shallow minute
or a break in coverage. We kept the original predictions. All four
pairs improved. In three pairs, dropping just one decision from
that pair reversed its gain.

| Pair | B starts / first chances | Saved vs context | Saved vs B alone | Omit this B row | Saving left vs context |
| --- | ---: | ---: | ---: | --- | ---: |
| 241 | 9/49 | +.004516 | −.002434 | 241b 29197 | −.000974 |
| 245 | 0/18 | +.002235 | +.004121 | 244a 32993 | −.000043 |
| 255 | 1/18 | +.012777 | −.066118 | 255c 42881 | −.003859 |
| 259 | 4/10 | +.080555 | +.086989 | 259a 43661 | +.060542 |

Only 14/999 shifts did as well. On 255 a later cue did even better
(+.015034 on all 18 cases). But 95 forecasts fall below the
100-decision floor, the 245 gain comes entirely from zeros, and the
earlier 2005 group lost .005670. This leaves an exploratory question.

## When the backward comparison repeats the forward one

In [#339](https://github.com/DenisSergeevitch/whales2human/pull/339)
([version reviewed](../../SOURCES.md#s368p-buzz-direction-comparison)),
@ildarshidullin-png compared a whale's next minute after another whale's
most recently completed minute with a check using the first fully later
minute. We reproduced the adjusted differences, **+2.65 percentage
points forward and +2.47 backward**, using [Isojunno and the field
teams](../../SOURCES.md#s148m-norwegian-minute-records) and
[Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags).

Both animals take turns as the proposed caller. On two complete
60-second grids, if A's minute is the last one finished before B's,
B's is also the first starting after A's ends. In a real example
both minutes contain a start. The numbers are original R row names.

| Comparison | Earlier minute | Gap | Later minute |
| --- | --- | ---: | --- |
| Forward | 259b row 43960 supplies the cue | 36 s | 259a row 43661 supplies the outcome |
| Backward, roles swapped | 259b row 43960 supplies the outcome | 36 s | 259a row 43661 supplies the future cue |

**11,050 of 11,795 forward pairs (93.7%)** recur this way among
11,771 backward pairs, including 748 of 881 with starts on both tags.
Of 11,337 forward pairs in groups with both cue values, 10,049 also
contribute to such a group backward. Of 745 missing reversals, 705
would require donor-only 255d as recipient. Other losses were 29
outside baseline, nine record edges and two missing histories.
The [audit](../../experiments/buzz-direction/score.py) reports each date.

The adjustment uses different histories after the swap, so equality
isn't inevitable. But even a **one-way** simulation gave +10.00 points
forward and +10.00 backward when pooled. A was generated independently,
and we forced B to copy A on 2,389 of 11,999 opportunities. The unadjusted
forward differences separately were +20.90 points from A to B and
−1.03 the other way. Similar pooled scores alone cannot decide
direction. We did not test #339's separate simulation bound. Our first
reconstruction used the wrong minutes at record edges. The
[correction](../../experiments/buzz-direction/decisions.md#transfer-and-correction)
changed the audit alone. All 905 forecast rows remained identical.

For T-368 we hold the recipient fixed when substituting a later cue.
A's recent start makes A ineligible as a recipient at its cue minute.
There were **zero** exact swaps between the new forecast and its future
control.

## What the tags can tell us

Field assignments come from [Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks),
[Lam et al.](../../SOURCES.md#s101t-paired-tag-times) and
[Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags).
We excluded the [double deployments](../../SOURCES.md#s164f-double-deployments).
Only the #339 audit includes 254a from a different experiment and
255d. The latter, with a reported pressure failure, contributes as
a potential caller only. We rely on the teams' attribution of buzzes
to wearers. The tables lack pulses
for checking competing clicks, echoes or arrival at B. The 30 s buffer
does not establish reception. Shared prey, dive stage, exposure and
differences in detection are plausible alternatives.

On new simultaneous pairs, measure A's sound at B, their separation and
the prey layer. Fix one forecast per gap before scoring, require
confirmed coverage and match dive stages on each date.
Keep both repeat and nonrepeat minutes and count actual returns.
No translation or causal claim follows from these records.
