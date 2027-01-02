# T-5573 · When A passes B’s last count, does B give more clicks?

@nadezhdaz with OpenAI Codex · 1 January 2027 · [#5573](https://github.com/DenisSergeevitch/whales2human/pull/5573) · [Plan before scoring](https://github.com/nadezhdaz/whales2human/blob/25afc53ee3051ec38349333180e47a43cc5aadd8/experiments/visible-overrun/plan.md) · [Coda choice](../current/coda-choice-summary.md)

**The forecast failed.** A coda is a series of clicks. Suppose B last gave five clicks. Before B starts again, A has already given six. We predicted that B would now be more likely to go past five than if A had reached at most five. A can still be clicking when B starts. We count only what the recorder had marked before B’s first return click.

Across the seven [Dominica dates](../../experiments/visible-overrun/plan.md), B went longer on **7/39** returns after A passed the prior count (18%) and **42/466** otherwise (9%). These groups mix recording sections and different starting counts. Holding section, recorder and previous count fixed gave **14 comparisons for the forecast and 28 against**, with 363 ties. The difference was −3.46 percentage points against a planned +5. Randomly distributing the same number of longer returns in each group gives zero on average.

## Why the direction can change

A return can have many comparisons. Of 505 eligible returns, 234 had an opposite cue in the same group. Even counting those returns once gave 5/29 versus 17/205. Comparing each flagged return with **all** its local alternatives gives more weight to returns with many alternatives. Just three flagged returns supplied all 14 wins. One supplied nine. Fourteen different flagged returns supplied losses. The two rates and the pair comparison answer different questions.

Five was B’s prior class in 394 of 405 comparisons (13 wins and 26 losses). The single comparison after class three favored the prediction. After four there were two losses in ten comparisons. Prior six and seven supplied 40 eligible returns together but no matched comparison. This largely tests going past five. [#5239](leave-five.md) counted either direction away from five against an exact five. [#251](count-direction.md) conditioned on a change. Here repetitions count as failures to lengthen and A may still be in the middle of its call.

| Date | Eligible | Matched returns | Wins / losses / pairs | Difference without date |
|---|---:|---:|---:|---:|
| 2014-04-16 | 28 | 13 | 0 / 2 / 12 | −3.05 pp |
| 2014-04-24 | 13 | 0 | 0 / 0 / 0 | −3.46 pp |
| 2014-04-29 | 10 | 2 | 1 / 0 / 1 | −3.71 pp |
| 2015-03-02 | 234 | 150 | 0 / 19 / 250 | +3.23 pp |
| 2015-03-19 | 47 | 14 | 9 / 3 / 40 | −5.48 pp |
| 2015-03-26 | 100 | 47 | 4 / 4 / 90 | −4.44 pp |
| 2015-03-31 | 73 | 8 | 0 / 0 / 12 | −3.56 pp |

March 2 alone reverses the sign on deletion. Even without it the gain is below five points. Wins occurred on three dates. The series can share animals, marks and histories. The 405 comparisons reuse returns, so an independent-trials interval would exaggerate precision.

| Challenge | Distinct returns used | Groups with a win or loss | Wins / losses / pairs | Difference |
|---|---:|---:|---:|---:|
| Same section and previous class | 234 | 10 | 14 / 28 / 405 | −3.46 pp |
| Rotate the cue to the next return in group | 234 | 10 | 11 / 33 / 405 | −5.43 pp |
| Compare within one minute | 109 | 8 | 13 / 11 / 144 | +1.39 pp |
| Also match which half of the gap contains A’s last mark | 182 | 10 | 6 / 15 / 205 | −4.39 pp |
| Exclude flagged source rows | 136 | 5 | 0 / 9 / 133 | −6.77 pp |

The real cue beat rotation but lost to zero. Only the nearby comparison turned positive. The timing check had discordant pairs on five dates, as did the primary comparison. A short visible count can reflect the gap available to count clicks. Calls can also change together with group activity.

**Could these groups have cleared the primary threshold?** For a group of n returns with m flags, k longer returns and h flagged longer returns, wins minus losses equals n × h − m × k. The smallest possible h is max(0, m + k − n), the largest min(m, k). Keeping the margins gives an attainable range of −40 to +297 net wins over 405 pairs, or −9.88 to +73.33 points. Timing groups allow −23 to +145 over 205. The margins allow +5 points. These bounds describe possible arrangements of labels, not uncertainty about a biological effect.

## Replay

From the repository root with Python 3.11+ and the two [versioned downloads](../../experiments/count-roles/plan.md#inputs-and-split) saved as retag.csv and dialogues.csv in DATA outside the checkout:

    python3 -B experiments/visible-overrun/test_score.py
    python3 -I experiments/visible-overrun/score.py DATA

The [reader](../../experiments/count-at-entry/check.py) checks SHA-256 and reproduces 991 returns and 547 cues. Across 153 sections with 1,116 B rows, exclude 109 initial rows, 16 gaps over 30 s, 444 without intervening A marks and 42 already in the top class. Of the 505 left, 271 lack a comparison. The [score](../../experiments/visible-overrun/score.py) reports date codes by tag prefix in the [plan](../../experiments/visible-overrun/plan.md), counts and bounds. Five tests check one-use bounds, the onset cutoff, strict comparisons, margins, rotation and restrictions. A separate raw CSV pass scanned every previous row and directly enumerated opposite cues. It agreed on the four unrotated pair totals and wins and losses. The additional breakdown by prior count, reuse of individual returns and matched raw rates came after scoring. No decision changed.

[Assayag, Gero, Paradise and Diamant (S19A)](../../SOURCES.md#s19a-retagged-deployment) supply recorded marks and roles. [Sharma et al., Project CETI (S01)](../../SOURCES.md#s01-dominica-dialogues) supply section boundaries on the same Dominica Sperm Whale Project recordings. Separate table rights unclear. Use the released rows. The last check excludes any triple touching the [pair list](../../tools/coda-pairs.md), [shared marks](../../tools/shared-clicks.csv) or [repair list](../../SOURCES.md#s5064r-s19a-repair-list) at the pinned base. This cannot catch every echo, duplicate, missed click or label error.

B is a focal label and A pools other labels. The table supplies neither independent source locations nor sound arrival at B. A return may already have been prepared. On fresh days, locate both sources, establish that the excess arrived before the return decision, and compare within similar prior runs and gaps with continuous coverage. The failed forecast leaves open whether an identified whale reacts.

## Why March 2 changes the sign

[Post-score plan](../../experiments/visible-overrun/plan.md#post-score-audit-of-march-2-2015) · [Line-by-line replay](../../experiments/visible-overrun/audit.py) · 1 January 2027

**Five returns produced the 19 losses.** Each repeated five after a previous five. A loss compares that repeat after a longer cue with a longer return after a cue of at most five. No comparison favored the cue that day. Source lines below count the header as 1 in [S19A](../../SOURCES.md#s19a-retagged-deployment). The program gives the previous B, selected A and target B lines for both sides of each loss.

| Recording section | Prior B / A / return B | A marks before return | Opposite-cue targets that lengthened | Losses |
|---|---|---:|---|---:|
| sw061b001_124 | 53 / 52 / 54 | 21 | 38 | 1 |
| sw061b001_3872 | 128 / 129 / 130 | 8 | 104, 116 | 2 |
| sw061b002_14375 | 354 / 356 / 357 | 14 | 338, 372 | 2 |
| sw061b003 | 584 / 585 / 586 | 6 | 607, 727, 822, 828, 860, 943, 1158 | 7 |
| sw061b003 | 778 / 779 / 780 | 7 | 607, 727, 822, 828, 860, 943, 1158 | 7 |

A line 129 still has clicks to come, so its eighth mark, just 11.76 ms before 130, sets the cue. A counts in this table are unclipped. These are 17 distinct target rows, five on the left and twelve on the right. Two targets in the final section each met **the same 106 alternatives**. Seven lengthened and 99 tied with each target. This gives 212 comparisons, 14 losses and 198 ties. Removing just those two targets as a diagnostic leaves 14 wins and 14 losses in 193 pairs across dates. March 2 supplies 250 of 405 pairs because the original rule weights each group by the product of its two arm sizes. On the other six dates the margin is only five wins (14 against 9).

The two returns occurred in bouts 28 and 37. Listed counts agree with the [dialogue table](../../SOURCES.md#s01-dominica-dialogues) at the same tag and onset for 48 of the 51 distinct history lines. The three differences are 779 (seven vs five), 859 (eight vs four) and 860 (eleven vs five). These are two views of the same observations. Only 607 shares the former bout and only 822 and 828 share the latter among the seven. Thus 11 losses crossed bouts, some nearly 40 minutes apart. On the original 19 losses all three lines of each history fall in the same bout. [Numbering can restart](../current/one-name.md) between histories. A section does not fix a partner. The original one-minute check left four losses on March 2 (130 vs 116, 357 vs 338 and 372, 586 vs 607).

### What the row checks change

- **Seven losses hinge on one count.** In A line 779 the third and sixth gaps are about 1 and 1.9 microseconds. [S01 line 786](../../experiments/short-return-checks.md) lists five clicks. [The recount](../../experiments/s19a-rows/README.md) takes seven to five. B line 780 stays at five and moves to the comparison arm. Its seven losses disappear. Only 586 remains above the threshold, with 107 controls including 780. That is why the group goes from 212 to 107 pairs. The six visible marks on line 585 still precede 586, the last by 86 ms. No listed repair affects that triple. The 779 diagnosis uses annotations and gap lengths. The [stereo join](../current/stereo-caller-label.md) covers S19A lines 2–219 on this tag.
- **Call boundaries matter separately.** Under the S01 split, line 860 becomes five then six. The latter part still supplies a loss against 586, with a different previous B and cue. Splitting 396 supplies a new previous five for 398, which now loses against 357 from the forecast's perspective. This alternative grouping adds one loss to the date. Treating long rows as several calls is a sensitivity analysis.
- **Shared marks warrant a separate check.** Controls 727, 822, 828, 860 and 943 touch a [shared mark](../../tools/shared-clicks.csv) through at least one of their three lines. That touches ten losses, including five already affected by 779. The planned exclusions remove the union of twelve losses, leaving seven. The five earlier losses and 586 against 607 and 1158 remain. Excluding a shared mark can remove two real clicks. The filter also removes every win on the other dates.
- **Two acoustic omissions leave the cue intact.** I replayed [#2698](../../theories/current/ending-sound.md) on two [S07 stereo clips](../../SOURCES.md#s07-wham-clips). Clip 1257 has a candidate inside line 52 (waveform similarity .975), 3.922 s before 54. All 21 listed marks precede the cutoff. Clip 1335 gives a candidate .853 s after 130 starts (.882). Eight marks of 129 were already visible at onset. Adding the first and ignoring the late one leaves both above five. Excluding both triples altogether would drop three more losses under the original guard. These are annotated arrivals on one recorder. No other waveform was replayed here.

| March 2 treatment | March 2 losses / pairs (zero wins) | Seven dates, wins / losses / pairs | Other dates, wins / losses / pairs |
|---|---:|---:|---:|
| Original | 19 / 250 | 14 / 28 / 405 | 14 / 9 / 155 |
| Match Bout as well within and across triples | 8 / 89 | 14 / 17 / 244 | 14 / 9 / 155 |
| Recount clicks on all dates | 12 / 145 | 14 / 19 / 304 | 14 / 7 / 159 |
| Recount and match Bout | 6 / 68 | 14 / 13 / 227 | 14 / 7 / 159 |
| Recount and split using S01 onsets | 13 / 147 | 14 / 20 / 308 | 14 / 7 / 161 |
| Recount, split and match Bout | 7 / 69 | 14 / 14 / 230 | 14 / 7 / 161 |
| Exclude shared marks only | 9 / 172 | 1 / 11 / 209 | 1 / 2 / 37 |
| Exclude triples touching the repair list | 11 / 142 | 1 / 16 / 261 | 1 / 5 / 119 |
| Original exclusion of flagged triples | 7 / 101 | 0 / 9 / 133 | 0 / 2 / 32 |
| Also exclude lines 52 and 129 | 4 / 86 | 0 / 6 / 118 | 0 / 2 / 32 |

The historical exclusion uses every repair, shared mark and duplicate link. The additional omission check is retrospective. Rebuilding the entire table matters. Recounting line 779 alone explains seven losses here. Other dates lose two more comparisons against the rule on recounting. The resulting 14 to 19 still misses the original target. The positive margin after recounting and matching Bout is just one pair.

**Without reusing a target, March 2 can contribute at most five losses.** Form as many pairs as possible per original group, using each target once. The date gives six pairs, from zero to five losses depending on the controls. Both extremes can occur. Across seven dates there are 25 pairs, from seven net losses to three net wins. For the other dates alone, 19 pairs range from two net losses to three net wins. These are all feasible extremes, not confidence intervals. If m pairs can form, a side with h lengthenings among n returns can contribute between max(0, h − (n − m)) and min(m, h) lengthenings. Subtract opposite extremes to bound net wins. Shared history remains possible.

From the root with the same DATA as above, run `python3 -I experiments/visible-overrun/audit.py DATA`. Expect 19 triples against triples followed by the table counts and matching ranges. The script verifies original and [#4592 repaired hashes](../../experiments/count-repair/replay.py). For the optional audio check follow [#2698](../../experiments/ending-sound/README.md#replay) for clips 1257 and 1335 only. Put both WAVs directly beside the CSVs in DATA and add `--audio` with NumPy installed. Expect −3922.075 and +852.558 ms relative to B's return. The [two pinned clips](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be) come from the same tag. The [S07 release](../../SOURCES.md#s07-wham-clips) is by Paradise and colleagues using Dominica Sperm Whale Project audio. No sound or source table is distributed.
