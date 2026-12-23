# Does a feeding buzz predict when another whale buzzes and slows down?

**The second whale's own history gave the best forecast on all four
pairs.** After a feeding buzz on one tag, the other whale started
buzzing and at least halved its net vertical movement in **33 of 420**
minutes (7.9%), against **62 of 1,026** (6.0%) after an explicit zero.
A larger difference was already visible *before* the first whale's
buzz minute. Retire the rule that used this cue to predict when the
two events would coincide.

[T-1197](https://github.com/DenisSergeevitch/whales2human/pull/1197)
· @SeiOkami with OpenAI Codex · 22 December 2026 · exploratory
· [Frozen plan](https://github.com/SeiOkami/whales2human/blob/b81b57d9393f2e4513753cd21cffc0483a17198a/experiments/buzz-slowdown-plan.md)
· [Code before scoring](https://github.com/SeiOkami/whales2human/commit/97b967200fe0fafc042c3cc78fd5a82470edeb44)
· [Replay](../../experiments/README.md#buzzes-and-vertical-slowdowns)

## What counts as a hit?

A feeding buzz is a rapid series of clicks associated with a possible
prey capture attempt. We asked whether whale A's buzz helps pick out
**which minute** whale B starts a buzz and reduces its vertical movement
together. Earlier work tested [levelling off](buzz-level.md), [when B
buzzes](../current/buzz-within.md), [successive buzz minutes](buzz-clustering.md)
and [stroke counts with depth](https://github.com/DenisSergeevitch/whales2human/pull/194).

At the start of each minute B was at least 100 m deep. Its depth had
changed by at least 10 m in the previous minute, with no marked buzz
start then. A's cue was a start or explicit zero in a minute that ended
66.2–113.8 seconds before the forecast. A zero allows an ongoing buzz.
The next minute has four possible outcomes on B. A slowdown means at
most half as much absolute net depth change as in the previous minute.
A turn can produce the same reading without any loss of swimming speed.

| A's earlier minute | Neither (00) | Slowdown only (01) | Buzz only (10) | Both (11) |
| --- | ---: | ---: | ---: | ---: |
| Zero | 713 | 64 | 187 | 62 |
| Start | 268 | 23 | 96 | 33 |

**H** uses B's depth, movement, strokes and recent starts. **C** adds
A's movement, earlier starts and relative depth. Each counts outcomes
in 40 similar training minutes, adding one to every cell. **F** changes
only how often the two events are expected to go together. Let q be
the fraction of C neighbours with a start on A. Add half of (start
indicator − q) times C's smallest probability to 00 and 11, subtract
it from 01 and 10. This keeps each event's separate probability fixed.
It also means that raising the chance of both raises the chance of neither.

## What failed?

Sum the four squared probability errors. Average minutes within each
recipient, then give each direction and each pair equal weight. Lower
is better. Raw counts include both directions. The plan required F to
beat both H and C overall and beat C on at least three pairs. It beat
C on one and H on none.

| 2019 deployment | Both after start | Both after zero | H | C | F | C − F without this pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29–30 · 241a/b | 18/189 | 35/448 | .456720 | .492993 | .496511 | −.002350 |
| Sep 1–3 · 244a/245a | 2/49 | 14/225 | .409930 | .432097 | .432916 | −.003250 |
| Sep 12–13 · 255b/c | 3/127 | 7/250 | .290840 | .324928 | .324368 | −.003709 |
| Sep 16–17 · 259a/b | 10/55 | 6/103 | .400012 | .476179 | .482969 | −.001259 |
| Equal-pair score | 33/420 | 62/1,026 | **.389375** | .431549 | .434191 | |

F helped 525 forecasts, tied 159 and hurt 762 against C. Picking the
most probable cell gave 409 misses for H, 456 for C and 457 for F.
The only change from C to F in that choice turned a hit into a miss.
On 245a row 33636 A had a start. At 244a row 33005 B buzzed without
slowing. F lowered that outcome from .409 to .355 and made neither
the favourite at .418. Conversely, after a zero on 259b row 44062,
B did both at 259a row 43764. The rule cut that probability from
.114 to .089. These are R table row names.

## Could the apparent excess still help?

* **Earlier movement.** In B's minute ending three minutes before
  the forecast, entirely before A's cue bin, both events occurred in
  35/420 versus 48/1,026 (8.3% vs 4.7%). This is a timing check on
  the selected windows. Eligibility was assessed at forecast time,
  so these earlier minutes need not meet the same entry criteria.
  In the minute just before prediction 23/420 versus 58/1,026 already
  showed a slowdown. Removing all 81 left a mean gain of −.002016.
* **Nearby minutes.** Rotate A's flags within each B and UTC half-hour.
  This preserves local counts and circular order among eligible cases,
  compressing gaps. Only 1,064 cases belonged to blocks with both flags.
  In 1,994/1,999 draws the primary gain matched or beat −.002642
  (mean −.001003, add-one upper tail .9975). This challenges the
  proposed direction. It cannot establish an opposite response.
* **Clock and weight.** Shifting A by −15 or +15 s gave gains of
  −.002554 and −.002660. Only 244a/245a changed. Of 1,446 and 1,445
  common decisions respectively, 120 and 153 changed A rows, 21 and
  38 changed flags, 117 and 136 changed F probabilities, and zero
  and one changed the favourite. At +15 s B row 32868 dropped out.
  These shifts stress alignment without bounding drift. Even with
  hindsight, any common positive multiplier up to one lost overall.
  Gain at multiplier k was −.004288k − .001992k². Only 255b/c
  preferred a positive multiplier.
* **The apparent exception.** Scoring just the probability of both
  events, as planned, gave squared error .058470 for H, .062001 for C
  and .061778 for F. That small improvement over C prompted a
  [post hoc check](https://github.com/SeiOkami/whales2human/commit/78ab028609b13474a06e5b0d81665a96c3e06e7a).
  Dropping the smallest pair, 259a/b, turned +.000223 into −.000169.
  Local rotations matched or beat the gain in 417/1,999 draws
  (tail .209). Replacing the flag by the local half-hour mean retained
  +.000138, using later flags unavailable in real time. The main losses
  came from neither (−.001544) and buzz alone (−.001316).

## What these records allow

The [split and input versions](../../experiments/buzz-slowdown-plan.md#recordings-and-clock)
keep both directions, overnight recordings and other views together.
[Isojunno, the 2005 and 3S teams](../../SOURCES.md#s148m-norwegian-minute-records)
supplied 522, 164 and 211 training minutes from July 2005 and July 2017.
[Wensveen et al. and 3S-2019-OPS](../../SOURCES.md#s160w-norway-2019-paired-tags)
supplied all four scoring groups. These encounters have already informed
[other tests](buzz-interval.md). The 2019 baseline mask is retrospective
and can include post-exposure periods.

| In order | Training | Scoring |
| --- | ---: | ---: |
| Selected B minute boundaries | 6,895 | 8,774 |
| Outside period or incomplete B history | 2,917 | 1,796 |
| Too shallow or too small a depth step | 2,389 | 2,930 |
| Prior B start | 468 | 1,547 |
| A clock or history unavailable | 223 | 1,049 |
| Follow-up lost after A start / zero | 0 / 1 | 2 / 4 |
| Scored | 897 | 1,446 |

Codex chose the question, froze the rule, scored and challenged it.
Truncating both histories at their decision boundaries left all
issued features and cues unchanged. A [second implementation](../../experiments/buzz_slowdown_check.py)
worked forward from A's bins, using the same R parser and masks.
All 1,446 source pairs, labels, probabilities, errors and choices
agreed. That checks computation on the same four deployments. The
overlapping minutes cannot supply 1,446 independent encounters.

We relied on wearer identifications in the [2005](../../SOURCES.md#s95t-norway-deployment-clocks),
[2017](../../SOURCES.md#s101t-paired-tag-times) and [2019](../../SOURCES.md#s164f-double-deployments)
field records via [#179](repeated-buzz.md), and on team click annotations.
The same-animal double deployments 248 and 250 were excluded.
Only [241 has field evidence of sustained proximity](norway-pair-separation.md).
Minute summaries cannot verify continuous attachment, rule out echoes
or competing clicks, or establish that B heard A before changing course.
Shared prey, dive phase or disturbance could affect both whales.
The decisive test needs new nearby pairs with measured prey, synchronized
audio locating arrivals on B, and continuous movement to time turns
already in progress.
