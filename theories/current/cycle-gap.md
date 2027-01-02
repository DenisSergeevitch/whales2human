# T-3222 · Does a third active number postpone FORK's next start?

26 December 2026 · @weals-theater with OpenAI Codex · [#3222](https://github.com/DenisSergeevitch/whales2human/pull/3222)
· [Plan](../../experiments/cycle-gap/plan.md) · [Reproduction and sources](../../experiments/cycle-gap/README.md)

**The fixed delay failed.** On two dates, adding half a second to
a forecast based on FORK's own recent starts increased mean absolute
error by 17.8 ms with three active numbers. Even choosing the best
common delay after seeing the answers saves just 25.3 ms against
a 100 ms target. This limits one forecasting rule on ten annotated
opportunities. It leaves open whether the animal changed its behavior.

## How the same return changes sides

On 19 March 2015 a series assigned to FORK starts at zero. Other
numbers start at +0.0205 and +4.7725 seconds. FORK next starts at
+5.1955. The first cue gives two active numbers and a wait of
**5.1750 s**, outside our four seconds. The second gives three
and a wait of **0.4230 s**, with FORK next. Both score the same
interval, even though only one receives credit for a return.
See S19A lines 1394–1397 and S01 lines 1411–1414 in the
[case audit](../../experiments/cycle-gap/audit.txt).

[The previous analysis](https://github.com/DenisSergeevitch/whales2human/pull/3212)
counted ten returns to three-number windows, representing eight
different starts. Removing duplicate hits alone would leave
inconsistent denominators. Here each preceding FORK start supplies
at most one decision. We take the first qualifying outside onset X,
even if the record ends without another FORK start. At X, slot 1
(B, the marked wearer) must have started in the preceding seven seconds.
Besides X and B, either zero or one further slot C has started
in that history. Numbers are local to the annotated block. They
do not give a census of whales.

| Choice of X, 19 and 26 March pooled | B next, two slots | B next, three | B by four seconds, two | B by four, three |
| --- | ---: | ---: | ---: | ---: |
| All eligible X, reproduces #3212 here | 88/156 | 5/18 | 89/156 | 10/18 |
| First eligible X | 83/143 | 2/10 | 84/143 | 6/10 |
| Last eligible X, hindsight | 88/142 | 5/11 | 88/142 | 8/11 |

With the first rule, four of ten three-slot decisions have a
return behind another start. All four are on 19 March and all
four begin while the previous B series is still marked in progress.
In two, C starts first. In the other two a number outside the
three starts first. Ignoring only C's later starts would change
2/10 to 4/10 for next, leaving 6/10 by four. This changes scoring
only. Both cases that change have possible shared clicks between
X and B. They cannot establish competition between identified whales.

## Which statements survive every choice of one cue?

Seventeen of 153 intervals offer multiple X. Three can change
arm, eight can change who scores next and six can cross the return
deadline. The [exact ranges](../../experiments/cycle-gap/score.txt)
cover all 589,824 ways of choosing one eligible X in each interval,
even using the future. Each entry is the three-slot rate minus
the two-slot rate, in percentage points.

| Weighting | B next | B by four seconds | By four but not next |
| --- | ---: | ---: | ---: |
| 19 March | −49.26 to −16.16 | +0.74 to +17.17 | +22.22 to +62.50 |
| 26 March | −28.70 to +42.73 | −28.70 to +41.82 | −0.93 to 0 |
| Pooled opportunities | −43.79 to −8.04 | −7.43 to +21.26 | +15.96 to +55.56 |
| Equal dates | −38.98 to +13.28 | −13.98 to +29.49 | +10.65 to +31.25 |

The pooled next-turn deficit survives every such selection.
**It need not survive equal weighting of the two dates.** On
26 March a selection can leave just one three-slot decision.
The last column requires the same selection for both outcomes.
The excess comes from 19 March alone. These ranges describe
selection, not sampling uncertainty. The alternate annotation
gives a pooled next range of −44.06 to −6.94 and a by-four range
of −7.69 to +20.97 points. Both exports describe the same fieldwork.

## What FORK's own past could predict

At X, take up to five preceding complete B-to-B start intervals
from the same block. Keep those longer than the time already
elapsed since the last B. Subtract that elapsed time from their
median. Cap both forecast and observed wait at four seconds, using
two seconds if no earlier interval qualifies. All ten three-slot
decisions have history. The clock uses no later clicks of X.
We know the roles from retrospective annotation.

| First eligible cue | Three-slot decisions | Clock error, s | Error with +0.5 s | Gain, ms | Same correction with two slots, gain, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 19 March | 8 | 0.86905 | 0.81843 | +50.63 | −11.10 |
| 26 March | 2 | 0.39310 | 0.47930 | −86.20 | +43.80 |
| Equal dates | 10 | 0.63108 | 0.64886 | −17.79 | +16.35 |

31 March has 17 two-slot decisions and no three-slot comparison.
Each of the two informative dates contributes just **one block**
with three slots. Remove either block and one of the two dates
is lost. The other 17 block omissions leave the three-slot score
unchanged. Grouping by date cannot make those ten decisions independent.

* Across both arms, equal dates, the clock scores 0.9011 s against
  1.5918 for constant two and 0.9104 for the latest surviving interval.
  On S01 the last interval wins, 0.8860 vs 0.9076. The three-slot
  delay score is unchanged. Removing possible shared clicks leaves
  eight three-slot decisions and a loss of 36.0 ms.
* A four-second score can mean the block simply ended. Let the
  unobserved part run from the last recorded onset through the
  deadline. The delay gain ranges from −80.29 to −17.79 ms,
  and its advantage over applying it at two slots from −96.64
  to −26.74 ms. These bounds cover truncation only. Gaps inside
  an excerpt and imperfect role marks remain unresolved.
* The activity comparison matches only three three-slot decisions
  within block, recent outside count and whole-second age. Just
  two can change score under relabelling. Gain among the three
  is 109.2 ms against 136.9 expected from moving labels.
* In the wider S19A check the delay gains 99.6 ms on six dates,
  132.4 ms without 2 March. On 1 April the sole three-slot forecast
  defaults to two seconds and gains 500 ms. On the other five dates
  the gain is 19.5 ms, falling to **−57.3 ms** on those same dates
  when forecasts without surviving history are omitted. No transfer
  claim follows.

## Could a different fixed delay work?

After the planned test we [bounded the whole family](../../experiments/cycle-gap/envelope.md).
At each opportunity the forecast increases with the delay until
it hits four seconds. Its absolute error changes slope at the
observed wait or at that cap. Checking every such bend covers all
nonnegative delays. [Exact results](../../experiments/cycle-gap/envelope.txt)
include a second computation in integer microseconds.

* With the first X, any common delay from 160 to 327.6 ms attains
  the maximum gain of **25.3125 ms**. At the earliest possible
  completion of truncated rows the best gain is 5.3125 ms.
  Allowing a separate best delay on each day gives 46.69 ms
  on the original scores. No delay helps on 26 March alone.
* If hindsight can pick both a common delay and one eligible X
  per preceding B, the ceiling rises to **79.9125 ms**. Only
  when the delay may also vary by day does this combined search
  reach 101.29 ms. The latter changes the question and uses
  the answers to choose both inputs. The original forecast fails.

## A lead and its counterexamples

Only two of the five very early next turns in #3212 are first
opportunities. The original five forecast errors span 76.4 to
3,004.5 ms. The 12.6 ms start has no surviving earlier interval.
The history rule cannot explain all five.

In a post hoc split among the ten retained cues the delay helps
at four first appearances of X in the block (mean gain 286.9 ms)
and hurts at six repeats (−152.5 ms). One first appearance is the
last mark of its block, one has a shared-click flag, and only two
are the strict third entries of [#3048](third-phase.md). For those
two the effects have opposite signs, −180 ms on 19 March and
+327.6 ms on 26 March, the latter with the observed wait capped.
A new number in a block can reflect annotation practice or an
earlier quiet period.

**Next test.** On independent, continuously covered encounters
with three separately localized sources, freeze the forecast
before any qualifying outside onset, distinguish first entry
from repeat, and compare entries at a similar point in the
recipient's ongoing series and movement. Require several blocks
per date. Keep the order and time outcomes separate. See
[shared rhythm](shared-rhythm.md#when-to-revisit-a-timing-question),
[the pause guide](pause-summary.md) and [the joining guide](joining-summary.md).
No inference about a missing response, meaning or translation.
