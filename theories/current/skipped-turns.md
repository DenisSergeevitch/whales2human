# When one whale misses a turn, does the other wait?

**A recorded turn can start on schedule while the other voice is still missing.** In seven of nine apparent skips the other series started after the expected window closed and before the missing voice’s next mark. Five were on schedule, one early, one late. In the remaining two, the other voice started late and second. That rules out a strict wait for the next **marked** series. A quiet call could still reach a whale without a recognisable trace on this recorder.

T02 · Exploratory follow-up to [#398](https://github.com/DenisSergeevitch/whales2human/pull/398) on reused Dominica recordings. Owner @yes-i-like-pina-coladas with Codex. [Plan](../../experiments/skipped-plan.md) · [Replay and sources](../../experiments/skipped-replay.md).

## The May 23 gap

On 23 May 2018 in [S04](../../SOURCES.md#s04-may-recordings) `sw143a_Coda_7`, loud role A started at 107.322, 112.273 and 117.290 seconds. That predicts **122.273 s**. The next A mark came at **127.078 s**, just 180 ms short of two periods. Quieter role B had intervals of 4.397 and 4.406 seconds. We predicted **123.812 s** and measured **123.653 s**, 159 ms early and **3.424 seconds before A resumed**.

The continuous audio matters. Throughout A’s window from 121.277 to 123.270 s, the highest 0.25 ms RMS level in the 3–20 kHz band was **52.84 dB below** the weakest of 75 marked wearer clicks from 95 s onward. This is strong evidence against a missed click of the usual loud class. There are faint pulses in the gap. The preceding loud clicks reach the recorder’s limit, the labels depend partly on level, and the recorder measures only one location. We cannot assign every pulse, establish silence at either whale or distinguish anticipation from an independent rhythm.

## What counted as a miss?

A and B denote local series labels. A coda is a series of clicks. We timed starts of codas. At B’s third start we predicted each role’s next start using its previous two intervals. Both had to be 1–8 seconds and differ by at most 25% of their mean. A had to be due at least 250 ms later and at least 250 ms before B’s forecast. On schedule meant within 20% of that role’s period. An apparent skip required the next A mark at 1.65–2.35 periods. The roughly doubled interval is a selection rule. It cannot itself establish a beat.

We checked 3,654 rows including 243 without role labels. Of 340 timing candidates, 61 failed history checks, 17 lacked follow-up and 15 had contested returns. We scored **247 forecasts across 46 recording IDs on 14 dates**. There were nine cases in nine recordings on six dates. The table keeps different assignments separate.

| Source and B role | Scored | A on time | Apparent A skips | B on time in skips | B first in skips |
| --- | ---: | ---: | ---: | ---: | ---: |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) wearer, primary | 104 | 86 | 5 | 3 | 3 |
| S19A other | 115 | 99 | 2 | 1 | 2 |
| [S04](../../SOURCES.md#s04-may-recordings) wearer | 15 | 8 | 1 | 0 | 1 |
| S04 other | 13 | 10 | 1 | 1 | 1 |

**Why the order is easy to predict.** In all nine cases, B’s own forecast was earlier than A’s eventual return. In eight it was also later than A’s window. Selecting long A gaps makes it easy for B to come first even if the two keep time independently. These counts describe the recordings. They cannot establish that B noticed anything.

## All nine recordings

An anchor is the last B series used for prediction. Positive error means B was late relative to its own pace. The last column gives the actual order and separation. Times are seconds on one recorder. Wearer names identify the deployment and do not identify the other voice.

| Date | Recording | Anchor | B role | B error | First start and lead |
| --- | --- | ---: | --- | ---: | --- |
| 2015-03-02 | `sw061b00` | 5721 | Atwood | +0.225 | B by 3.609 |
| 2015-03-02 | `sw061b001_124` | 4969 | Other | −0.182 | B by 0.772 |
| 2015-03-02 | `sw061b002_14375` | 5266 | Atwood | +0.566 | B by 2.154 |
| 2015-03-26 | `sw085a001_2121` | 6634 | Fork | +0.423 | B by 0.512 |
| 2015-03-26 | `sw085a003_20645` | 6837 | Fork | +2.893 | A by 0.797 |
| 2015-03-31 | `sw090a001_587` | 6904 | Pinchy | +17.698 | A by 15.606 |
| 2016-04-12 | `sw103a001_4338` | 8072 | Other | +4.713 | B by 0.763 |
| 2018-05-20 | `sw140b_Coda_25` | 9 | Wearer | −1.100 | B by 3.227 |
| 2018-05-23 | `sw143a_Coda_7` | 36 | Other | −0.159 | B by 3.424 |

Six histories strictly alternated. At 5266 a third role was also active. Fork provides the clearest contrast. On one recording she stayed on pace. In the other she started 797 ms after A resumed. Pinchy’s next mark came after two more A starts. Neither late case proves waiting. In the April case both intervals roughly doubled as the wearer descended. [S06](../../SOURCES.md#s06-depth-and-posture) shows 6.7 m descent in the preceding five seconds and a further 12.7 m to B’s return. A change of activity is plausible.

## Is there a consistent adjustment?

Among the five primary cases the median absolute error was **0.566 s** continuing B’s pace, **1.736 s** adding half an A period and **3.698 s** adding a whole A period. Mean errors were 4.361, 4.055 and 4.872 s respectively. The long Pinchy gap changes which rule wins. In the 86 ordinary primary comparisons B was on time 77 times. For six moderately late A returns, B was on time twice and always came second. Those shorter A delays leave less time for B to come first.

We matched four primary skips to ordinary cycles in the same recording with similar pace and forecast lag. We capped B’s signed error at one period either way and weighted dates equally. B was **0.431 periods earlier** relative to controls on March 2 and **0.390 later** on March 26. The average was −0.021 periods, with a one-sided date sign-flip tail of 0.75. Rotating B’s errors within recordings gave a mean of −0.008. Requiring the same other role drops the 5266 comparison and changes the average to +0.183. All five primary gaps were on previously studied March dates. Only two met the stricter condition that A’s whole window followed B’s final click. The other three windows each contained four or five marked clicks. We needed five matched dates. **Neither systematic delay nor equivalent timing was established.**

A [follow-up](../../experiments/skipped-challenge.md) stopped at A’s deadline without looking ahead to A’s return. With B still due at least 250 ms later, B met its own upper deadline in 6 of 11 outstanding cases and 46 of 55 ordinary ones, with two and three unknown outcomes respectively. Five matches on three dates suggested +0.444 periods. Requiring the full slot after B’s final click left one match at −0.235. Reversing roles gave −0.006 across six matches. These samples include shared interruptions. A shorter history of one interval gave 30 apparent gaps in 570 scores, 22 with B first. Seven gaps overlap the original nine.

One striking follow-up also weakened on checking. In all nine, A’s second start after the gap was better predicted by adding one period to A’s actual return than by continuing the original clock. This update helps even after ordinary returns (131/185) and won just 23/43 in other near-double gaps screened without B’s history. There is no general evidence here for a reset shared by the two roles.

## The May 20 overlap

In [S04](../../SOURCES.md#s04-may-recordings) `sw140b_Coda_25`, B was speeding up before the gap. Its intervals went from 5.189 to 4.322 to 3.656 s. Continuing that trend predicted 29.380 s, close to the observed 29.580 s. A was due at 28.300 s. Its next mark was at 32.806 s.

We found **six unmarked impulses** between 30.065 and 30.496 s inside B’s marked series. A search enforcing 15 ms peak separation lost the last two. They fall about 14 and 5 ms before strong marked clicks. A simple echo of any four earlier clicks from a single marked series fails for the first four impulses. The smallest spread of the required delays was 93 ms against a 4 ms tolerance, still 88.5 ms allowing 2% time stretch. Other sources and complex paths remain possible. The [initial check](../../experiments/skipped-wave-plan.md) and [template search](../../experiments/skipped-paths.md) are post hoc.

A [separate detector](../../experiments/skipped-replay.md#independent-checks-on-the-same-recordings) used only neighboring marked calls as templates. It recovered all six impulses, including the last two whose times were withheld. The same template test misses many known nonwearer clicks and accepts a wearer click elsewhere.

If the first impulse belongs to A, the 1.849-period gap becomes a **1.333-period late return**. B still started 485 ms earlier. Removing this case leaves B first in six of eight, on schedule in five. The original marks are unchanged.

## What would settle the biological question?

[Earlier labels](../../SOURCES.md#s01-dominica-dialogues) agree on all 48 relevant starts in six shared scenes, with no extra A start inside the gaps. They reuse the recordings. A different level, overlapping caller, motion or changed direction could still explain a missing mark.

On new encounters, localize A and B independently with synchronized continuous receivers. Freeze both clocks before the gap. Require A’s full window clear of B’s outgoing clicks and measure detectability by recovering nearby calls at comparable level and orientation. At A’s deadline compare B’s subsequent timing with matched ordinary turns and with joint movement changes. A reproducible shift **after** the deadline across independent dates would support adjustment. Narrow uncertainty around no shift would support continued pace. A single well-covered case with B starting first and no detectable A at B would directly challenge compulsory waiting at the measured detection limit.
