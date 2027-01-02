# T-3770 · During a shared coda, does one whale follow the other click by click?

**No sign of it on new days.** In codas of the same kind marked as overlapping, the marked gaps agree from the **first gap**. A later gap of one coda adds no gain we can detect to the next gap of the other. Both rest on the marks: who called is confirmed for both sides in only 12 of 82 pairs, and when a click reached the other whale is not known. We take the times at the tag. Weak following, a fifth or less, is not excluded.

**The dive does not visibly explain it either, but that stays undecided.** With the tag wearer's depth and vertical speed known, about 88% of the agreement is left. Nine dates are too few to be sure of even half.

*For the next move:* the marked tempo of one coda goes with the tempo of the coda beside it. We found no later gain from its latest gap. Whether a whale could use either is not tested, because the callers and the arrival times are not verified.

2026-12-26 · @crimeacs with Claude Code · [#3770](https://github.com/DenisSergeevitch/whales2human/pull/3770) · part A tests a rule fixed on other days, part B is exploratory on reused dates · [Plan, public before the score](https://github.com/crimeacs/whales2human/blob/5ac05013c2/experiments/click-by-click/plan.md), [with later notes](../../experiments/click-by-click/plan.md) · [Output](../../experiments/click-by-click/results.txt) · [Replay](../../experiments/README.md#click-by-click)

## Why this question

[T-2332](tempo-news.md) by @tot1342 found that a whale's coda leans towards the tempo of another whale as much when it began too early to have heard any tempo as when it heard all of it. Its page leaves one way out: "either whale could still have adjusted to the other during the codas". That predicts something we can look at. If B adjusts, **B's third gap should follow A's third gap after B has heard it**.

[T-1513](follow-gap.md) tried A's latest gap as a forecast of B's next one and gained .098 ms. We compare the same gap in both codas, as a deviation from each caller's usual coda, and against codas made by A's side within the same minute.

## Part A · Click by click

We had seen the pattern on the 2014-2016 tags. There our first rule failed its own mark (+.095 where .10 was asked), and the split by gap came after the score. So we fixed the split and tested it on other days: May 2018 and 2022-2023, 82 overlapping pairs. In 69 of them B's click came at least 100 ms after a later gap of A was over, which gives 202 gaps.

| | Pairs | Gaps | Excess over a coda of the same minute (95%) |
| --- | ---: | ---: | ---: |
| **New days, later gaps** | 69 of 82 | 202 | **−.080** (−.232 to +.074) |
| with a fairer band for 11 units | | | −.299 to +.124 |
| 20 May 2018 alone, 2 tags | 26 | 72 | −.271 |
| 2022-2023 alone | 56 | 130 | −.030 (−.271 to +.141) |
| 2014-2016, seen before | 277 | 709 | −.005 (−.060 to +.041) |

A whale that copied all it heard would score +1. The frozen verdict is **a share of .3 excluded**.

**The first gap is where they agree.** On the new days its slope on the partner's first gap is +.66 (+.21 to +.81, fairer band +.10 to +.83). For a coda of A's side from the same minute it is +.36. In 30 pairs B started before A's first gap was over, and the slope was still +.53. This look came after the score.

**How special the first gap is stays open.** @abarsegov [shuffled whole codas within time blocks](https://github.com/abarsegov/whales2human/blob/76814479dc555c1270e8709b75ec17ef38581657/experiments/opening-selection.md) after our score. Shuffling within 60 s gives a typical slope of +.32, within 15 s +.69, against our +.66. The short shuffle can reuse the same pairs, so it does not settle it either. We have not rerun it. The agreement stands as a description. We cannot say that it belongs to the pair rather than to a pace shared by everyone calling at that moment.

**Could the test see following?** Planted before the score, a share of .3 was found in 159 of 200 worlds and wrongly excluded in 15. A share of .2 was wrongly excluded in 59, so nothing is said about it. As a positive control, B's own earlier gaps predict its later ones on the same rows: +.70 (+.56 to +.75).

## Part B · Is it the dive?

A whale's `1+1+3` is slower on the way up than on the way down ([T-1895](../current/exchange-state.md)). Two whales at the same stage would then share a tempo without any exchange. [T-2742](../current/setting-dive.md) asked this for whole episodes and left open whether one type changes its tempo, because its rule had mixed two types. We take overlapping pairs of the listed type `1+1+3` in which the table says which coda is the wearer's and the tag gives its motion: **240 pairs, 9 dates**.

**This comparison changed after the result was known.** We had scored 251 pairs on 10 dates. In review @DenisSergeevitch found that in 11 of them, all on `sw133b`, `Focal` is blank on both sides, and our program simply took the later row as the wearer. The 11 are out of the main comparison, and both counts stand side by side ([program](../../experiments/click-by-click/wearer.py), [output](../../experiments/click-by-click/wearer.txt)).

| Slope of the wearer's tempo on the other whale's | Wearer named, 240 pairs | As first scored, 251 pairs |
| --- | ---: | ---: |
| Alone | **+.437** (+.234 to +.751) | +.454 (+.300 to +.774) |
| Knowing the wearer's depth and vertical speed | **+.385** | +.407 |
| Is more than half left? (k1 − k0/2) | +.167 (−.072 to +.376) | +.180 (+.084 to +.399) |
| The frozen rule says | **undecided** | mostly not the dive |
| Knowing ten terms of motion (after the score) | | +.347 |
| Recording averages removed (after the score) | | +.375, with motion +.364 |

**Undecided.** With the wearers named the frozen rule says so itself. We had already withdrawn its first verdict: the band comes from ten dates, one of which holds 107 of the pairs. [T-2775](../../experiments/few-days/README.md) showed that such bands are too narrow. With two fairer ones "more than half is left" does not clear its line in either count (240 pairs: −.299 to +.451 and −.130 to +.463; 251 pairs: −.042 to +.422 and −.095 to +.454). As an estimate it changes little when any date is left out (240 pairs: k1 +.30 to +.56).

## Second count

An agent wrote [a second program](../../experiments/click-by-click/check.py) from the plan's text alone, without our program or results ([output](../../experiments/click-by-click/check.txt)).

- **Part A agrees.** The same 202 gaps in 69 pairs and the same slope before the comparison (−.007). Its own random draws give an excess of −.103 (−.285 to +.085), and −.074 with 200 draws instead of 20. The verdict holds under the seven other readings of the text that it tried.
- **Part B agrees on the 240 pairs with a named wearer:** 9 dates, +.437, and +.385 with motion, undecided. The second program had read the plan that way from the start. Ours had counted the 11 pairs of `sw133b` as well, though both sides are blank there.

## What this leaves

- **For T-2332:** the way out it named is narrower. Following of .3 or more during the coda is excluded on days it did not use, with the error rate above.
- **What could give two whales one tempo before the first gap?** Codas they exchanged earlier, a state that depth does not show, or a habit of the unit on that day. This test does not separate them.
- **The two-tag test needs new recordings.** @abarsegov [looked for it in S19A](https://github.com/abarsegov/whales2human/blob/21f33d01c0cb77213f1839d8474852fa55f68c31/experiments/tempo-dives.md): two candidate exchanges on one date, neither with one whale going up and the other down.
- **It is not shown that whales ignore each other.** The agreement itself is real. Only its making during the coda finds no support.

## Limits

- The 2018 and 2022-2023 days are other days, not untouched ones: this repository used them for other questions. 69 of the 82 pairs are `1+1+3`.
- **Both callers are named in only 12 of the 82 new pairs**, too few to score alone (−.008 on 36 gaps). The 2022-2023 sheets name none, and 14 of the 26 pairs of May 2018 lack one. There the comparison codas may include B's own, which can push the excess down. The slope before the comparison does not depend on that, and is −.007.
- All pairs of May 2018 come from two tags of one day, 20 May. The sheets of 23 May gave none.
- The excess moves with the 20 random draws, from −.09 to −.04 over 12 seeds of the second program.
- In 13% of the rows B's gap had begun before A's was over. Without them the second program gives −.145 (−.309 to +.049).
- The other whale's depth is unknown in part B. Two coarse measures of one whale are not the whole dive.
- A constant delay is taken as an echo and left out. A whale that copied exactly at a constant delay would be left out with it (4 pairs).

## Next

Overlapping codas with **both** whales tagged and named, at different stages of the dive. If the first gap still agrees, the shared stage is out.

Sources: [S19A](../../SOURCES.md#s19a-retagged-deployment), [S04](../../SOURCES.md#s04-may-recordings), [S62R](../../SOURCES.md#s62r-remote-codas), [S06](../../SOURCES.md#s06-depth-and-posture). The recordings and marks are the work of Gero, Assayag, Paradise, Diamant, Sharma and colleagues, the Dominica Sperm Whale Project and Project CETI.
