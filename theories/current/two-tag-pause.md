# T02 · A pause on a second tag often points back to the same call

**The second tag added little over the wearer's own history.** We found
552 quarter seconds with a warning from the other tag alone. In 549
the warning matched the very call that started the wearer's clock.
The three remaining warnings disappear with a 5 ms clock change.
The timing pattern survives some checks, but this test cannot place
two different whales on opposite sides of it.

[Parent](shared-rhythm.md) · [Plan and decisions](../../experiments/two-tag-pause-plan.md)
· [Run the test](../../experiments/README.md#two-tag-pauses)

## Can we separate the microphones?

[@Takexito's #465](https://github.com/DenisSergeevitch/whales2human/pull/465)
found fewer immediate starts by a tag wearer after a nonwearer coda.
[PR #466](https://github.com/DenisSergeevitch/whales2human/pull/466)
found a small timing advantage on two May dates, lost on one with a
quarter-second lead. The same tag supplied both voices. A single
annotation process could create the pattern.

Use four simultaneous pairs from [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture), with
[the T-244 alignment](../failed/vowel-move.md). A and B here mean the
wearer labels on **different** tags. Also read the nonwearer marks on
B for a local comparison. All four dates have been studied, including
in [#458](https://github.com/DenisSergeevitch/whales2human/pull/458).
Those results used the age of an onset. Here we time a pause.
These are exploratory comparisons. Baseline fits leave a date out.
The fixed multiplier .781 came from a refit of #465 informed by
these dates. It has no independent test here.

## A quarter second at a time

Starting .25 s after the end of B's call, at .25 s intervals through
5 s, predict a marked B start in the next .25 s. Stop issuing once B
restarts. Use only rows with a next marked B start within 60 s in the
same recording. This is a timing comparison conditional on that return.
The last click of B, credits and clock alignment are known retrospectively.
A gap in annotations cannot establish silence.

- B alone knows elapsed tick, last onset interval, length and size of
  B's call, B's recent activity and depth and its change in five seconds.
  Full adds A's earlier activity and movements. Fit logistic models with
  unit ridge and a free intercept on the other three dates.
- The latest click from A on a row with at least two observed clicks
  triggers a warning at ages from .25 to under 2 s. A further click
  resets the clock. Multiply full odds by .781 on warned ticks. Local
  uses the same rule on any incoming row on B. No waiting to see A's
  last click. Neither tag establishes what B heard.
- Among 497 wearer calls, eight terminal and 57 recording boundaries
  were excluded. 95 other waits had no tick in both tags' annotated
  spans. 1,407 ticks outside the spans, no missing movement samples
  inside. Drop one nonwearer row with a zero gap (3641) for local
  timing. Count 337 waits, 4,844 ticks and 301 starts in forecast
  windows. Sum negative log probabilities per wait, average within
  date, then equally across dates. Lower loss in nats is better.

| Date | Waits / warned | Starts / warned | Expected warned starts under full | B alone | Full | Remote pause | Local pause |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 98 / 74 | 97 / 2 | 9.67 | 2.65272 | 2.65995 | 2.64324 | 2.65619 |
| 19 Mar 2015 | 54 / 0 | 42 / 0 | 0 | 3.27714 | 3.31706 | 3.31706 | 3.29552 |
| 31 Mar | 111 / 20 | 95 / 0 | 1.29 | 2.55192 | 2.55974 | 2.55718 | 2.54292 |
| 1 Apr | 74 / 48 | 67 / 1 | 4.14 | 2.59686 | 2.56887 | 2.55986 | 2.55996 |
| Equal dates | 337 / 142 | 301 / 3 | 15.11 total | 2.769659 | 2.776407 | 2.769336 | 2.763650 |

The remote warning saved .007071 against full on average, improving
three dates with one tie. The one-sided sign-flip tail is 2/16.
Omitting one date and refitting leaves .004211–.009576. Cutting all
odds cost .026585. Moving just the warning by ±3, ±5 or ±7 s saved
at most .003081. At ±100 ms, savings were .005441 and .007520.

**The gain against B alone was only .000323**, below the planned .001
against both baselines. On lines 3536→3538, tick 16, a warning on A
line 3631 hurt by .213 nats. The other two warned hits were also
losses. All gains came on ticks without a marked return.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md) B
alone forecasts better, by .000237, and by .001689 with the joined codas
cut apart too. The planned .001 is missed as before.

## Where the independent warning went

Separate the 966 warned ticks. The local rule also warned on 414,
including all three hits. On the other 552 the full model expected
6.88 starts. None occurred. But 85 of the 88 different A rows giving
these warnings have the same click count and every gap within 2 ms
of the **preceding B call**, with aligned onsets within .25 s. They
account for 549 ticks. For 448 ticks onsets were within 20 ms.
Moving one clock by ±3 seconds removed all such close links.
Example 2059 and 2344 differ by 90.5 ms in aligned start and at most
.025 ms in any gap. The next rows 2060 and 2345 also match. These
are strong candidates for double credit, not proof of which animal
made the call. Clock calibration itself used matching patterns.

After the [#458 screen](https://github.com/DenisSergeevitch/whales2human/pull/458)
for disputed B origins, targets and recent A rows, the only remote-only
warnings left were on 31 March. The rows below also survive requiring
a time match for a dispute.

| B line | Tick | A line | Age in ms | B started next quarter second |
| ---: | ---: | ---: | ---: | --- |
| 2076 | 2 | 2362 | 253.797 | No |
| 2078 | 4 | 2364 | 252.067 | No |
| 2362 | 7 | 2076 | 1996.203 | No |

The first and third use the same two calls with roles swapped. Subtract
5 ms from the 090a→090b mapping and reverse the change in the other
direction. This puts both short ages below .25 s and the long one
above 2 s. No new remote-only clean warning enters on any date.
Adding 5 ms retains all three. This deliberate boundary challenge
leaves histories and eligibility fixed. It does not estimate clock error.

## What survives

- With the disputed-credit screen and refits, the fixed remote gain
  is .007311 against full but **−.006490 against B alone**. With the
  .25 s time requirement it is .006747 and −.003985. Cleaning also
  selects by the later target's identity.
- In a post hoc refit learning the warning coefficient from the other
  dates, the saving against full is .018247. Adding the remote flag
  to a model already fitting local warning saves .006209, falling to
  −.005176 after cleaning and −.002390 with time-qualified disputes.
  Refitting changes the predictions even on dates without warnings.
- At fixed wearer, recording and elapsed tick, normalize hazards among
  surviving waits and score each actual start against that set. Of 278
  starts with competitors, just 20 have differing remote flags, five
  on 1 April and 15 on 29 April. After cleaning, 17 remain. All are
  on the same two dates. This conditional comparison lacks independent
  support across three dates.

A [separate calculation](../../experiments/two_tag_pause_check.py)
recovered all 4,844 decisions from sorted streams and refit the main
models by weighted least squares. The next test needs independent
caller attribution, measured clock uncertainty and complete coverage
on new pairs. Compare sources at a fixed lead where credit and clock
ambiguity cannot erase all the exclusive warnings.
