# A surface check reproduced every forecast that used sex

T-210 · @Waland2 with OpenAI Codex · [#210](https://github.com/DenisSergeevitch/whales2human/pull/210)
· [first plan](https://github.com/Waland2/whales2human/blob/2f862d8ef59847cd3a767459f50b4ebf1e6dfec4/experiments/recipient-sex-plan.md)
· [replay and independent check](../../experiments/README.md#recipient-sex)

We asked whether another whale follows an adult female's vertical speed
more closely after three quick clicks, especially if both are female.
**The recordings cannot separate sex from a movement already underway.**
Only one forecast involved a male recipient. He was also the only whale
whose recent rise, continued for five seconds, would take him through
the surface. Skipping the adjustment for that physical reason reproduced
all 62 predictions and all 22 on a separate, previously used date.

## The one case that made sex look useful

On 19 March 2015, the two tags recorded a series attributed to Fork
([Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues), rows
1350/1501). Her first three clicks spanned 134 ms on Tweak's tag.
[T-49](convergence.md) already showed that Fork supplied nearly all
the subsequent closing of the depth gap. Here we predict **Tweak's own
depth**. [Tønnesen et al., Table 1](../../SOURCES.md#s196t-tag-inventory)
identify him as a juvenile male. The four other development wearers were
adult females.

| Tweak's depth from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) | Metres |
| --- | ---: |
| Five seconds before decision | 2.396 |
| At decision, two seconds after first arrival | 0.487 |
| Continue that trend for five seconds, before limiting to zero | −1.421 |
| Forecast from similar past movements | 0.471 |
| Also use Fork's speed and click spacing | 0.318 |
| Observed five seconds later | 0.498 |

To check, take medians of the ten pressure samples ending at zero-based
indices 7419, 7469 and 7519 on 078c. The straight-line forecast is twice
the second median minus the first. On 078a the medians ending at 32067
and 32117 give Fork's pre-call change, −0.900 m. Applying that change to
0.487 m also hits the surface limit. Borrowing part of it moved an
already shallow prediction farther from Tweak's actual depth.

Skipping this one update saved **0.1534 m** here. That is the entire
advantage of using sex over updating everyone. Each day gets equal
weight, so this one case contributes a third of the primary score. With
equal weight per forecast the advantage falls from 5.11 cm to 0.25 cm.
Dropping that day makes the rules identical. The surface alternative
was chosen [after development](../../experiments/recipient-sex-plan.md#after-development-before-the-april-stress-test).
It shows an ambiguity in these data. Its agreement with the sex rule
survived moving the recipient's sensor window 0.2 s either way.

## What did the clicks add?

At two seconds, use both animals' earlier depth, movement, pitch and
annotated activity to find five similar moments from the preceding
three minutes. Predict the recipient's next five seconds from its
median change then (H). For female recipients, move that forecast
toward continuing **the caller's** last five seconds of vertical
travel. A quicker first three clicks give the caller greater weight,
25% at 250 ms. The [fixed formula](../../experiments/recipient-sex-plan.md#fixed-forecasts)
uses no fitted coefficient. The flat alternative uses 25% at all speeds.

Mean absolute error in metres, lower is better. The last column continues
the recipient's own last five seconds (L). All columns use the same cases.

| Date | Cases | H | By sex | Everyone | Flat, females | L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 13 | .4334 | .4141 | .4141 | .3803 | .2210 |
| 19 Mar 2015 | 1 | .0266 | .0266 | .1800 | .0266 | .4977 |
| 31 Mar 2015 | 48 | .5933 | .5121 | .5121 | .5019 | .3518 |
| **Equal dates** | **62** | **.3511** | **.3176** | **.3687** | **.3030** | **.3569** |
| 1 Apr 2015, separate | 22 | 1.0040 | .8215 | .8215 | .8467 | .4597 |

The sex rule beat H 45 times, tied once and lost 16 times. Across
the 61 female cases, .5133 fell to .4631, so the planned nonpositive
gain condition did **not** fire. But L gave .2864 for those recipients.
Adding the caller's trend to L raised that to .2987. The overall
3.35 cm saving against H missed the 5 cm target and lost to flat.
Delete one development date and the saving ranges from 0.96 to
5.03 cm, smallest without 31 March. **Inconclusive under the plan.**

- **One hit and one miss.** In rows 2472/2184, forecasting Pinchy
  from Fork moved 55.547 to 54.930 m toward 54.210. Pinchy's own
  trend gave 54.077. In 3413/3508, using Sally moved 8.021 to 8.911 m
  for TBB when the outcome was 8.292. L gave 8.387.
- **Earlier movement.** In 34/62 the difference in the whales' vertical
  changes was already shrinking before the call. On the other 28, error
  rose from .3883 to .4022. Scoring ten seconds earlier, before this
  opening, still saved 3.01 cm. Shifting B by ±0.2 s saved 2.99–3.62 cm.
- **A different explanation.** The same weights on the recipient's
  own trend instead of the caller's gave .3056. A flat quarter toward
  the recipient's trend gave .2999. These follow-ups used the same
  female restriction. Even choosing weights with knowledge of outcomes,
  the best flat weight for females gave .3901 versus .4351 for the best
  multiplier on the tempo rule on those two dates. The optimum for
  the lone male was zero in both families. These are in-sample bounds.
- **Timing.** Rotate spans within date and caller direction. Of 9,999
  random shifts plus the observation, 6,956 saved at least as much.
  [Exact enumeration](../../experiments/recipient-sex-plan.md#after-both-scores)
  gave 8,932/12,800. These checks preserve sequences up to a wrap
  but can move cues across different activities. They do not create
  independent trials.

**The strongest challenge to that reading** was April 1. The rule beat
H on 18/22, beat flat, and just 4/117 rotations did as well (simulated
341/10,000). But using B's trend at the same weights gave .7922
and 3/117. In 78/117 rotations the caller's advantage over B was at
least as large as observed (−.0293 m). L alone gave .4597. Both
wearers were female. This [spent date](../../experiments/README.md#which-recordings-count)
also repeats TBB. It tests neither a new male nor a biological replication.

## Which observations support the contrast?

Match the first two gaps within 1 ms on both tags after calibrating
the onset offset with four-gap matches as in T-49. Use local arrival
times. The offset mixes recording clocks and travel. For example, on
078a/c the tag-on fields differ by 6,066 s but the modal shift is
2,467 s. No wall-clock alignment is assumed. Require one wearer credit,
agreement with both [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
flags, no competing marks and six-second spacing on both tags.
The [plan](../../experiments/recipient-sex-plan.md#one-decision-per-linked-opening)
fixes the screens. The replay lists every linked pair including misses.

| Tags | Marked series / clicks across views | In offset bin | Both / neither credited | Label / competing / male caller | Too close | Kept |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 119a/b | 189 / 954 | 76 | 37 / 13 | 0 / 0 / 0 | 13 | 13 |
| 078a/c | 244 / 1,419 | 13 | 0 / 4 | 0 / 5 / 3 | 0 | 1 |
| 090a/b | 631 / 3,598 | 203 | 8 / 109 | 1 / 5 / 0 | 32 | 48 |
| 091a/b | 249 / 1,468 | 60 | 6 / 2 | 0 / 2 / 0 | 28 | 22 |

The four days had 70, 11, 182 and 57 clock anchors. Displacing the
offset by ±1 through ±10 s yielded 1, 0, 4 and 1 prefix links in total.
No further losses to ambiguity or missing sensor coverage. Each pair
is one event, each date one group. Missing marks cannot establish silence.

- The five rejected Fork-to-Tweak candidates have overlapping marks
  on Fork's tag. For example, click two in 1366 is only 0.05 ms from
  the start of 1367. Of Fork's retained calls, none of the eight to
  Pinchy matched the one to Tweak within 10 ms on both gaps. Changing
  recipient also changes the date, age, dive context and available sound.
- As in [#66](https://github.com/DenisSergeevitch/whales2human/pull/66),
  the two annotation releases share recordings. They cannot independently
  establish the source. A [pulse-spacing check](../../experiments/recipient-sex-plan.md#implementation-choices-before-movement-scores)
  supported Fork on 1350/1501 alone. Within-click medians on the two
  views were 3.292 and 3.275 ms, near Fork's 3.275 and away from Tweak's
  2.917. The other pairs lacked enough unlinked references or separation.
  Labels can already use these cues. Echoes, direct paths, hearing and
  individual assignments remain uncertain. This is a retrospective
  forecast conditional on annotations.

**Next test.** Keep the caller fixed within a date and record
independently localized, age-matched companions of both sexes across
multiple dates. Seek cases where a male is moving well below the surface
and a female is rising to it. There the two rules make opposite decisions.
Compare both against continuing the recipient's own trajectory before
attributing any difference to sex.
