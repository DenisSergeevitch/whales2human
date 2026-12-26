# T-3378 · Which count could we copy when B starts?

@ormeilu with OpenAI Codex · [#3378](https://github.com/DenisSergeevitch/whales2human/pull/3378) · 26 December 2026 · [Plan before scoring](https://github.com/ormeilu/whales2human/blob/88f10cf570e1e4a18c94e45767a70a91016bb535/experiments/count-at-entry/plan.md) · [Coda choice guide](../current/coda-choice-summary.md)

**Hiding later clicks changed the count offered by the other voice, or whether it offered one, on 225 of 991 recorded returns.** Giving the visible count a tenth of the forecast made the next count harder to predict by 0.0172 bits per return compared with using B's own recent calls in the same section.

A coda is a short series of clicks. Call the returning role B and all other roles on that recorder A. We know B has started another coda. We want its final count class (three or fewer, four, five, six, seven, eight or more). The question here is whether the *choice of A's coda* already depends on later clicks.

## How a future click changes the choice

Take [S19A](../../SOURCES.md#s19a-retagged-deployment) on 2 March 2015, counting the header as line 1. B's line 196 had five clicks. When B started line 205, A's line 203 had five and line 204 had reached four. The complete table skips 204 because it will continue and picks 203. Hide the future and the latest mark belongs to 204. The forecast changes from five to four. B gave five. The reverse occurs on 29 April 2014 at line 3510. With 3507 as B's previous call, the completed five on 3508 misses, while the two visible clicks on 3509 put it in the correct short class. These are row assignments only.

We reproduced [T-896](heard-count.md) and [T-3092](count-roles.md)'s 406 cues, including 156 disagreements between repeating B and copying A. We then held the previous B boundary fixed and deleted A marks at and after each return. An unfinished row can now supply the latest visible click. Missing intervals also matter because the original method can use a duration when we cannot place each click.

| On the same 991 returns | A guesses | A hits | Disagreements | Repeat B / copy A / neither on disagreements |
| --- | ---: | ---: | ---: | ---: |
| Last completed A | 406 | 248 | 156 | 101 / 21 / 34 |
| A with latest visible mark | 547 | 196 | 346 | 267 / 15 / 64 |

- The selected row or its availability changed 231 times. There were 142 new guesses, one lost guess and 82 changes of class with a guess on both readings. Six row changes preserved the class. Three hits appeared and 55 disappeared. These are different sets of disagreements.
- With complete interval vectors required for both B rows and every earlier A start in the section, **144 of 779** choices still changed, including 53 replacements and 91 new guesses. The result survives missing-interval checks.
- **Post hoc diagnosis.** Of the 225 changes, 222 select a row with a complete interval vector and a last mark at or after B's onset. In 48 of those even the visible part has at least three clicks. Most visible fragments are very short. A real-time observer might defer a decision. We cannot infer that an observer would assign every fragment to the right row.
- The published tables remain valid retrospective comparisons. This checks access to their cue at onset. We did not refit the T-896 models.

## Could the visible part still help?

The [forecast](../../experiments/count-at-entry/plan.md#two-readings-at-the-same-return) hides later marks from **both** roles, including earlier B rows. The baseline splits weight equally between the previous B class and B's smoothed class frequencies in this recording section over the past minute. Give 10% instead to the class of A's latest visible row in the gap, keeping 90% on the baseline. With no cue keep the baseline. Rotate cue classes within section, tag and prior B class to check if local composition suffices. Of 547 cued returns, 428 have a different class available in that comparison.

| Date | Returns | Changed A choices in audit | Forecast cues | Gain in bits | Rotated gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 73 | 10 | 34 | −0.0410 | −0.0369 |
| 2014-04-24 | 23 | 0 | 13 | +0.0295 | +0.0295 |
| 2014-04-29 | 98 | 6 | 10 | +0.0087 | −0.0002 |
| 2015-03-02 | 376 | 125 | 260 | −0.0703 | −0.0667 |
| 2015-03-19 | 88 | 22 | 50 | −0.0166 | −0.0341 |
| 2015-03-26 | 176 | 34 | 106 | −0.0203 | −0.0207 |
| 2015-03-31 | 157 | 28 | 74 | −0.0104 | −0.0094 |

**The bet failed.** Equal-day log loss rose from 0.96404 to 0.98124 bits (gain −0.01720 versus −0.01979 rotated). The only date above the planned +0.02 had no movable cues. Omitting each date gave −0.02498 to −0.00836. Removing the largest, 2 March, leaves 100 changes in 615 returns and gain −0.00836. The deletion range describes sensitivity on seven reused days. It gives no population interval.

From 2,992 rows in 153 restored sections, 1,116 B starts lost 109 first starts, zero ties and 16 long gaps. All 991 targets have a recorded count. The same 991 rows entered both calculations. One prior B class differs when hiding incomplete intervals too (line 182 before 184, eight recorded but five placeable). Deleting all later marks and inserting a start exactly at forecast time changed no history. Moving the input cutoff 10 ms earlier changed four A classes (Q lines 747, 881, 1373, 1815), with gain −0.01672 versus −0.01945 rotated.

The strict check set aside 444 uncued returns and successively excluded 84 other views, 10 near or past release, five incomplete, 24 cross-tag links, zero further disputed credits, 125 overlaps with the previous B and 178 A rows still open at B's return. This last screen uses hindsight. It removes 158 short guesses among those 178. The remaining 121 returns on six dates gave −0.00088 versus −0.00031 rotated (81 returns on 2 March, zero on 29 April). Omitting one date gave −0.03285 to +0.02934. Neither strict nor earlier timing passed. No absence of a biological response follows.

## Replay and limits

Use Python 3.10+ and the [three pinned files](../../experiments/count-roles/plan.md#inputs-and-split) in an external directory DATA. The programs check SHA-256 for the files they use. Add `--cases` to the first to print every decision, miss, score and screen by line.

```sh
python3 -I experiments/count-at-entry/audit.py DATA
python3 -I experiments/count-at-entry/check.py DATA
```

Codex chose the test, wrote the analysis and independently reconstructed the two choices and score with decimal timestamps, sorted click and end lists and binary search. The second program reads only the two original annotation files. Both give 225 changes, 991 returns, 547 visible cues and −0.01720235 bits.

All dates and other views are shared with the [earlier studies](../../experiments/count-at-entry/plan.md#views). Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) supplies the DSWP marks. Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues) (Project CETI and DSWP) restores the truncated March sections. @lemonleks' [S3092L](../../SOURCES.md#s3092l-cross-tag-links) screens possible cross-tag copies. No raw sound or new observations. Different tags can share calls. Both role and row membership remain retrospective. Echoes, masking, [shared marks](../current/second-voice.md), motion, attachment and timing at the animal remain unresolved. The context control misses changing shared activity. To test a listener, record new localized pairs continuously, establish boundaries and source labels before each forecast, verify arrivals and compare against B's calls and motion in the same activity.
