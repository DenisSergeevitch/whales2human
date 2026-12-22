# T-232 · Does a matching rhythm predict a bigger turn?

**The five-second forecast failed on a separate date.** On seven earlier
dates a better match to the tag wearer's latest click rhythm helped
predict a larger turn. On 12 April 2016 it helped **7 times and hurt 9**.
Mean absolute error rose from **5.31° to 5.37°**. The difference is
small, and all 16 tests come from one deployment. Retire this forecast.
Whether whales respond to hearing a familiar rhythm remains open.

[First plan](https://github.com/Waland2/whales2human/blob/9a41046a4ef5f6c7da696884fe93334fb428572a/experiments/matched-turn-plan.md) ·
[Decisions](../../experiments/matched-turn-plan.md) ·
[Frozen transfer](https://github.com/Waland2/whales2human/tree/3006ba018d32d03ce5e403456c541e1424b069c0) ·
[Replay](../../experiments/README.md#matching-and-turning) ·
[@Waland2, PR #232](https://github.com/DenisSergeevitch/whales2human/pull/232)

## What the tag could tell us

B, the wearer, makes a short group of clicks called a coda. Another
voice A starts within 12 seconds of B's start. We require B's fourth
click at least 100 ms before A starts. At **A's fourth arrival** on
the same recorder, compare the three gaps with B's latest opening
before A. A perfect match scores zero. Larger differences give more
negative scores, using the root mean square of the log gap ratios.

The prediction is how far B's forward axis turns over the next five
seconds. This is a net angle from pitch and heading. There is no
bearing to A. Shared activity might explain both the rhythm and the
turn. Compare four forecasts on exactly the same cases.

1. Repeat B's last five-second turn.
2. Use B's earlier turns, depth, pitch, roll, recent activity of both
   roles and time between starts.
3. Add each opening's three log gaps separately. This is the main
   comparison because either tempo alone could be informative.
4. Add just their similarity. Refit the other coefficients as well.

Lower mean squared error on **ln(1 + degrees)** is better. The plan
required at least 2% less error than separate openings in each set.
Fit ridge models on other dates, then use all seven to forecast
12 April once. Each date has equal weight in the score. Wins are
individual improvements over separate openings, with no ties.

| Date and tag | Wins / cases | Repeat | Movement | Separate | Match |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 · 106a | 1/5 | 1.14190 | .58010 | .56171 | .58481 |
| 2014-04-24 · 114b | 3/4 | 1.23624 | .72590 | .64763 | .58185 |
| 2014-04-29 · 119b | 2/4 | .74598 | .17959 | .12130 | .09764 |
| 2015-03-02 · 061b | 80/146 | .65504 | .46311 | .44462 | .41353 |
| 2015-03-19 · 078a | 10/23 | .35671 | .29683 | .25402 | .25553 |
| 2015-03-26 · 085a | 36/54 | .69578 | .54747 | .55763 | .51603 |
| 2015-03-31 · 090b | 8/9 | .14431 | .49158 | .42916 | .33780 |
| **Development** | **140/245** | .71085 | .46923 | **.43087** | **.39817** |
| **2016-04-12 · 103a** | **7/16** | .85184 | .78740 | **.74267** | **.76523** |

The match coefficient was positive in every fold (+.288 on all
training data). The 7.59% saving reversed to a **3.04% loss**.
Omitting each training day and refitting left gains of .01364 to
.09732 in development and losses of .00726 to .03666 on 103a.
Without 061b the two rhythm models both lost to movement alone in
development. Deleting each of the seven 103a recording labels from
scoring left losses of .01435 to .03156. Absolute errors in degrees
and recording deletions were calculated after transfer.

## Did the most recent call matter?

Often an older rhythm worked about as well. In 210 development
forecasts we could substitute an earlier B opening from the same
recording, keeping the real individual gaps and fitted weights.
Error was **.39146 with the older match vs .38941 with the latest**.
In 11 transfer cases the older one edged ahead, .88049 vs .88579.
Either choice lost to separate openings (.84149) on those 11.

After seeing the development scores we challenged that comparison
before transfer. Swapping the two errors together for each recording
gave one-sided tails .320 and .546 (999 draws with add-one correction).
When both opening histories were available to every model and each
match got its own fit, the latest beat the older by just 0.31% in
development (.37923 vs .38040) and lost on transfer (.83887 vs
.83402). Combining both scored .38006 and .83825. The extra value of
matching **that particular call** is doubtful.

| Challenge | Development, separate → match | Transfer, separate → match |
| --- | ---: | ---: |
| Little prior turn, including through decision | 83 · .24210 → .19575 | 7 · .25689 → .29977 |
| Different within-click pulse spacing | 160 · .51278 → .50514 | 9 · .71249 → .72687 |
| No marked B click during A's opening, post hoc | 156 · .37885 → .34139 | 8 · 1.30658 → 1.32649 |
| Sensor windows 0.5 s earlier | 245 · .47042 → .44184 | 16 · .53981 → .54244 |
| Sensor windows 0.5 s later | 245 · .35240 → .34603 | 16 · .62573 → .64220 |
| Predict the five seconds **before** A starts | 245 · .46410 → .45603 | 16 · .36748 → .37842 |
| Add squared log gaps to both models | 245 · .40977 → .37183 | 16 · .84551 → .76576 |

The past-turn check deliberately supplies future sound. It also
finds a development gain. The squared-gap check, added before
transfer, saved 9.43% on 103a against its weaker comparison. It
still lost to the original separate openings (.74267).

- With held-out fits fixed, rotate the B openings used for similarity
  within each recording. Of 999 draws, 11 matched or beat development
  and 88 matched or beat transfer (241 and 15 movable, tails .012 and
  .089). One label, `sw061b00`, groups 87 forecasts over nearly three
  hours. Also blocking by tag minute after scoring gave tails .038 and
  .161. Neither test establishes that the latest call was special.
- Five of 128 sign flips of whole development dates did as well.
  One wearer accounts for 078a, 085a and 090b. Holding out all dates
  of each wearer together saved 6.50% with 2/32 wearer sign flips as
  good. Removing those three dates entirely left 1.46% on 159 cases.
  These checks describe sensitivity with overlapping training sets.
  The transfer wearer is listed as UNID. One further date cannot
  establish a population effect or even guarantee a different whale.

## Cases and limits

Using [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
line numbers including the header and [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
movement, compare two errors on 103a. A at **3143**, after B at 3141,
was a poor match. The predicted turn fell from 4.14° to 3.73° while
the wearer turned **9.78°**. A much closer match at **3097** after
3096 raised the forecast from 6.75° to 7.08°. This helped, yet both
missed most of a **36.87°** turn. The nine transfer losses were A rows
3104, 3113, 3121, 3143, 3149, 3211, 3214, 3218 and 3220. At 3218 the
wearer had already started a further call (3219) before decision.

| Accounting on one tag per date | Development | Transfer |
| --- | ---: | ---: |
| Recording labels / calls / declared clicks | 99 / 2,423 / 13,938 | 14 / 134 / 659 |
| Click times placed before any invalid gap | 13,854 | 659 |
| Non-wearer starts | 1,575 | 87 |
| Fewer than four placed clicks on A | 36 | 7 |
| No recent B | 842 | 47 |
| Invalid prefix / disputed wearer / competing marks or copy | 9 / 2 / 131 | 0 / 0 / 3 |
| B's fourth too late | 164 | 10 |
| Insufficient buffered sensor coverage | 11 | 0 |
| Within five seconds of a retained forecast | 135 | 4 |
| **Scored cases / distinct B calls / recording labels** | **245 / 227 / 35** | **16 / 16 / 7** |

Use the [T-37](../current/entry-motion.md) tags. Check both credits
across simultaneous tags, excluding disputed wearer calls. Of 45
such credits on the selected development views, only two reached
that exclusion. Require agreement with [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
on the development prefixes. These are overlapping annotations. The
six [spent dates](../../experiments/README.md#which-recordings-count)
were excluded. The 103a recording has no S01 cross-check.

The wearer's movement is measured separately from the acoustic labels.
Local non-wearer roles may pool animals. A 2 ms collision and copy
screen and the [pulse spacing check](https://github.com/DenisSergeevitch/whales2human/pull/71)
cannot exclude echoes or misassignment. Offline labeling may use
later sound. Gaps are measured on B's recorder, with uncertain travel
time and clock alignment. Earlier calls could be missing. We cannot
establish hearing, copying, intended recipient or cause.

This exploratory test combines [shared rhythm](../current/shared-rhythm.md)
with a movement outcome. Earlier work used
[opening resemblance for speaker order](https://github.com/DenisSergeevitch/whales2human/pull/47)
and [fourth-click timing for turns](https://github.com/DenisSergeevitch/whales2human/pull/39)
on overlapping observations. Codex chose the test and wrote the
analysis. A separate calculation using reverse traversal, spherical
angles and augmented least squares reproduced all 261 case selections
and predictions to eight decimals on the same inputs.

**Next test.** On new synchronized pairs, locate the caller before
the turn. Compare the latest and older rhythms when they differ,
forecasting a turn **toward** the caller after accounting for both
animals' prior courses.
