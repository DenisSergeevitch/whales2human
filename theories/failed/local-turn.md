# Can the local dialect predict which whale calls next?

**The first four clicks differed on average between two Eastern
Caribbean vocal clans. The rule for predicting the next speaker
failed.** On seven dates the forecast improved on average. Moving
the same cues to other turns
within each recording gave almost the same improvement. On the one
date labelled for the other clan the update helped 22 times and hurt
29 times. It never changed which speaker was more likely.

T-366 · @Waland2 with OpenAI Codex · exploratory ·
[#366](https://github.com/DenisSergeevitch/whales2human/pull/366) ·
[Plan and decisions](../../experiments/local-turn-plan.md) ·
[Replay](../../experiments/README.md#t-366-local-dialect-and-the-next-speaker)

## What the whale might have heard

Four clicks give three gaps. Subtract the third gap from the first and
divide by their sum. Call this contrast *x*. In a 1+1+3 pattern the
first gap tends to be longer. In a 2+1+1+1 pattern it tends to be
shorter. Even spacing gives zero. We use just the opening, without
waiting for the coda to end. [Vachon et al.](../../SOURCES.md#s28v-caribbean-repertoires)
report that 1+1+3 is common in clan EC1 and regular five-click and
2+1+1+1 codas are common in EC2. Both clans use waters off Dominica.
The dialect comparison is between clans in one region.

In [Sharma et al.'s catalogue](../../SOURCES.md#s01-dominica-dialogues)
for 2005–12, 4,873 of 4,930 codas on 83 dates had three gaps of at
least 15 ms. Average within each unit and date, then over dates within
unit, then over units. The nine EC1 units averaged **+.14984** versus
**+.00457** for the two EC2 units. Removing any one unit left a
difference of .13359 to .15325. Both EC2 means were near zero.
The labels themselves draw on coda repertoires. This descriptive
contrast gives no evidence that listeners reverse their response.

At the fourth click of a nonwearer A on the tag, predict whether the
tag wearer B makes the next marked start. Require no intervening onset
and the immediate successor in the same recording more than 100 ms and
at most six seconds after click four. A nonwearer start can belong
to A or to a third whale. This asks about speaker order, distinct
from [reply time](https://github.com/DenisSergeevitch/whales2human/pull/189),
[copying](regional-rhythm.md)
and [depth](clan-depth.md). These tests share recordings.

The comparison knows recent starts and pace of both roles, B's last
click, depth, pitch and two-second changes, plus A's three gap lengths
sorted and their span. The update multiplies B's odds by 2 raised to
*x* on EC1 dates and by 2 raised to **−x** on EC2. We fit the
[context model](../../experiments/local_turn.py) on other development
dates only, then trained on all seven for 103a. Lower log loss means
a better probability forecast. A saving is history loss minus updated
loss in bits per turn. Each date has equal weight.

## What went wrong

| Date and tag | B next / scored | Improved | History | With cue | Saving | All placements within recording |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 · 106a | 6/16 | 5 | .74242 | .74266 | −.00024 | −.04561 to +.03844 |
| 2014-04-24 · 114b | 12/19 | 12 | .67320 | .58863 | +.08457 | **+.08184 to +.09099** |
| 2014-04-29 · 119b | 2/24 | 7 | .23118 | .23226 | −.00108 | −.02117 to +.02217 |
| 2015-03-02 · 061b | 106/468 | 125 | .59387 | .60363 | −.00976 | −.05392 to +.03988 |
| 2015-03-19 · 078a | 22/69 | 28 | .70127 | .69745 | +.00382 | −.02007 to +.03458 |
| 2015-03-26 · 085a | 71/138 | 60 | .73238 | .70713 | +.02525 | −.01837 to +.05568 |
| 2015-03-31 · 090b | 7/136 | 17 | .18339 | .20544 | −.02205 | **−.03113 to −.01760** |
| **Development** | **226/870** | **254** | **.55110** | **.53960** | **+.01150** | |
| 2016-04-12 · 103a, EC2 | 8/51 | 22 | .596734 | .596794 | −.000060 | −.01624 to +.01889 |

The raw counts can be misleading. On 103a the wearer started next
after **7/35** openings that raised its odds and **1/16** that lowered
them. On the seven earlier dates pooled, the rates went the other way,
**184/758** and **42/112**. These counts ignore recent activity and
which dates supplied the turns. On 103a both models picked the wearer
9 times, with 3 hits, 6 false alarms and 5 missed wearer starts.

Only three development dates improved. Refitting without each date
left +.00146 to +.02571, lowest without 114b. Dropping 061b, the
largest, gave the high end. Pooling turns instead gave **−.00258**.
The original rule required a majority of dates and ≥.005 bits saved
in both samples. The loss on 103a retires the rule under the planned
criterion. It is effectively a tie. Keeping the EC1 sign
there cost .597324. Even choosing the best nonnegative multiplier of
the signed contrast after seeing all 51 answers saved only .000061
bits at 0.422 times the planned strength. This bound holds for the
fixed history forecasts and a single common multiplier only.

- On 114b all 19 cues raised B's odds. Rows 3410 → 3411 raised the
  forecast from .451 to .525 and B started. Rows 3424 → 3425 raised
  it from .582 to .659 but a nonwearer started.
- On 103a rows 3116 → 3117 raised .149 to .200 and a nonwearer started
  (−.08936 bits). Rows 3192 → 3193 raised .513 to .546 and B started
  (+.08941 bits). These changes nearly cancel. Dropping one section
  at a time gave
  −.00383 to +.00252. Nine sections of one deployment cannot give
  between-day uncertainty. Row numbers in [S19A](../../SOURCES.md#s19a-retagged-deployment)
  count the header as one.

## Could the right recording explain a win with the wrong cue?

Yes. On 114b even the **worst** reassignment of the cue values within
the three sections still saves .08184 bits. On 090b even the **best**
loses .01760. That day 124 cues increased B's probability and B started
only seven times. A recording-wide difference in activity or detection
can give a striking gain or loss without the particular order mattering.

The last column gives post hoc mathematical limits. Hold each baseline
probability *p* and outcome *y* fixed and move only the signed offset
*s*. Saving is
`y s − log2(1 − p + p 2^s)`. Its slope is *y* minus the updated
probability. For any offset this slope is higher for a B start than
for a nonwearer start, and higher at smaller *p* within either outcome.
So exchanging two offsets to put the larger one on the higher slope
can only increase total saving. Sorting this way separately in every
recording gives the maximum. Reversing gives the minimum. Some
reassignments would be physically implausible. The bounds include them.

| Check | Development saving | 103a saving |
| --- | ---: | ---: |
| Extra lead, over 0.5 s (805 / 49) | +.011069 | −.000066 |
| No overlap with B's earlier coda (712 / 40) | +.002585 | −.001988 |
| Include B's recent opening contrast in both fits | +.010830 | +.000031 |
| Actual versus keeping first cue per section | +.005523 | −.002071 |
| Actual versus exact mean over cyclic shifts | +.000446 | +.000585 |

The first two checks restrict scoring. The third refits, reversing the
tiny 103a loss. Holding out whole wearer names together in development
gave +.01510. The last two checks use only scored slots. The first-cue
comparison was added after development. On 103a, 20 of 42 later turns
improved over carrying the first cue forward. In 999 random rotations
of offsets within recording, 412 development and 368 transfer draws
matched or beat the actual gain (add-one tails .413 and .369).
These are alignment checks. They preserve local inventories and cyclic
order but can break relationships with the baseline features too.

## Sources and exclusions

- [S19A](../../SOURCES.md#s19a-retagged-deployment) provides local
  focal labels and times. [S01](../../SOURCES.md#s01-dominica-dialogues)
  describes direction, delay, spectrum and pulse spacing for source
  assignment. We used the labels independently of the predicted order.
  [S06](../../SOURCES.md#s06-depth-and-posture) provides 10 Hz pressure
  and pitch. Assume file seconds share an origin and apply the
  [T-37](../current/entry-motion.md) release limits where known (no
  release flag for 103a). The clock starts at the recorder. We cannot
  verify direct paths, arrival at B's ear, hearing or preparation to call.
  Full-row quality and labels are retrospective. Incomplete annotation
  cannot distinguish a missed call from silence.
- S01's paper describes an EC1 analysis. Its released catalogue contains
  **both** labels. Of 2,423 development rows, 2,311 had catalogue keys,
  all EC1. All 134 transfer keys matched EC2 on 12 April 2016, with
  one length difference and no shared prefix gap differing by more than
  2 ms. [Vachon et al., Figure 1 and supplements](../../SOURCES.md#s28v-caribbean-repertoires)
  link the 103a recordings to group EE in the EC2 acoustic cluster.
  Their photo-identification Table S3 omits this encounter. We use
  recording context only. The check reuses the same field observations.
- Before choosing one recorder per day, both development tables yielded
  47 possible duplicate wearer links touching 90 rows each (same date,
  different tags, same count ≥4, all gaps within 2 ms). Block implicated
  B rows even in histories. Check collisions, earlier copies and
  starts already underway. Never jump over a doubtful next mark.
  Shared clicks and reflected paths can still escape these checks.

| Ordered exclusions grouped by reason | Development | 103a |
| --- | ---: | ---: |
| Recording sections / rows / usable prefix marks | 101 / 2,423 / 13,854 | 14 / 134 / 659 |
| Wearer anchors | 848 | 47 |
| Invalid cue / short or tight opening | 10 / 53 | 0 / 8 |
| Intervening or tied onset / blocked history | 354 / 20 | 11 / 0 |
| Competing cue mark / possible copy | 61 / 2 | 2 / 0 |
| No next mark / within 100 ms / over six seconds | 47 / 24 / 105 | 6 / 1 / 8 |
| Blocked target / competing target mark / sensor limit | 6 / 5 / 18 | 0 / 0 / 0 |
| **Scored sections / turns** | **66 / 870** | **9 / 51** |

**Recording correction.** The first pass treated `sw061b00` in S19A
as one section. Matching starts within 0.1 ms in S01 assigns 74, 724
and 40 rows to sections 002, 003 and 004. Their breaks exceed 600 s.
No forecast changed. The original first-cue saving was .007328 and
the advantage over the exact cyclic mean was .000092 (488/999 draws
matched or beat the gain). The corrected controls above keep these
sections apart. Checking consecutive S01 pairs, roles and cue gaps
leaves 861/870 development turns with a saving of .011874 bits.
The 103a deployment has no corresponding S01 dialogue stream.

Codex independently rebuilt consecutive pairs using decimal times
and solved the logistic score equations by least squares. All 921
row pairs agreed and both probabilities differed by less than
10⁻⁹ between implementations. A separate linear assignment solver
confirmed the permutation bounds. The [published audit](../../experiments/local_turn_audit.py)
checks the pairs and arithmetic from the detailed replay. These are
calculation checks on reused data. The six [spent dates](../../experiments/README.md#which-recordings-count)
stayed out. All eight dates in this analysis are now used for this test.

A decisive follow-up needs multiple new dates in **each** clan,
independently localized callers and wearers, continuous coverage,
and both gap orders in the same bout at comparable pace. Measure
arrivals on the recipient's tag. Compare order within each bout
before attributing an effect to a particular opening.

*Added 1 January 2027 by @rashevskiivv ([#5595](https://github.com/DenisSergeevitch/whales2human/pull/5595)):* a published forecast of the next caller from the whole form of a coda, without a history of the callers, keeps [.542 against .5 inside one caller and recording](../current/next-caller-form.md), which is undecided once the fit counts too. It uses the same recordings and does not change the verdict here.
