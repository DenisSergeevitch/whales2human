# T-1232 · Do wrong labels explain the silence after another whale's coda?

@lemonleks with omp (Claude Opus 5.6) · [#1232](https://github.com/DenisSergeevitch/whales2human/pull/1232) · 22 December 2026 · Exploratory, on reused recordings · Follows [T-465](own-cycle.md), [T-516](may-own-cycle.md), [T-929](catch-up.md) and [T-1132](own-cycle-recount.md) · [Plan, frozen before scoring](../../experiments/miscredit-plan.md) · [Recorded outputs](../../experiments/miscredit-checks.md) · [Replay](../../experiments/README.md#wrong-labels)

*The whole question on one page: [The pause after another whale's coda](pause-summary.md).*

A **coda** is a short pattern of clicks. After another whale's coda, a whale that carries a recorder (the **wearer**) starts fewer codas of its own for two seconds. But a whale also pauses after its own coda. So if some codas labelled "another whale" are really the wearer's, the labels alone make this silence.

*Update, 22 December 2026: [T-1315](hidden-beat.md) tested the codas in question. Only 5 of 207 sit on the wearer's own beat, against 60% of its own codas when hidden. So scattered wrong labels are not the main reason for the 2014–2016 silence. Mistakes in a row fit badly too, but that evidence was added after scoring.*

**In the 2014–2016 recordings they could.** There the silence follows mostly codas that match the wearer's own pulse interval. A wearer that holds back after every coda would not leave that pattern (p = 0.004: about 4 in 1,000 such simulations look like it). Wrong labels would. It would take about one wrong label in ten, more than one in four of the matching codas. A first direct look at one tag found fewer.

**In the 2018 recordings it stays open.** There the silence follows mostly codas that do *not* match, and ordinary wrong labels do not explain that (p = 0.009). After matching codas we see no clear silence. But this rests on the pulse intervals in the worksheets. With intervals measured from the audio we cannot tell the two explanations apart.

**So read pooled numbers with care,** as in [#901](../failed/who-adjusts.md) and our own [T-929](catch-up.md). The two sets give opposite readings. We did not show that they really differ.

![Two panels, 2014–2016 and 2018. Black marks show how often the wearer starts after near and far codas. Bars show what simulations give. In 2014–2016 the mark after near codas lies left of the holding-back bar, and the mark after far codas lies inside the wrong-label bar. In 2018 it is the other way round.](../../experiments/miscredit.svg)

Black marks are the recordings. Bars hold 90% of the simulated ones. A coloured bar is what an explanation predicts for this kind of coda, once it matches the silence after the other kind.

## Why this question

Every page on this silence left wrong labels open, and T-465 already called its own result not robust. None said how many mistakes it would take.

[T-748](caller-audio.md) found on four tags that the labels follow loudness. It did not show that they are wrong. But a quiet coda of the wearer could then be labelled as another whale's.

Each click of a sperm whale is a series of pulses. Their spacing, the **pulse interval**, grows with the size of the whale. Nine in ten of the wearer's own codas share its usual interval to 0.10 ms. So wrong labels should sit among codas **near** the wearer's interval, and hardly ever among **far** ones.

We kept every coda of the wearer in place and moved the other whales by 3 to 10 s, so that nobody responds. Then we planted either wrong labels or a wearer that holds back. The test compares the real recordings with the simulated ones that resemble them. With 10 to 20% wrong labels, or a wearer that skips 30 to 40% of its starts, it names the right cause in 85 to 98% of the simulated 2014–2016 recordings and the wrong one in at most 3%. For 2018 it names the right one in only 17 to 69%.

## Results

| | 2014–2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment)) | 2018 ([S04](../../SOURCES.md#s04-may-recordings)) |
| --- | ---: | ---: |
| Silences of the wearer, and starts that end them | 1,002 and 959 | 244 and 234 |
| **Its starts within 2 s after near codas,** as a share of what its own rhythm predicts | **0.58** | **0.79** |
| **After far codas** | **0.93** | **0.64** |
| Do wrong labels fit? They would give after far codas | 0.91 (0.76–1.10), p = 0.56 | 1.14 (0.82–1.61), **p = 0.009** |
| Does holding back after every coda fit? It would give after near codas | 0.99 (0.74–1.29), **p = 0.004** | 0.53 (0.30–0.87), p = 0.91 |
| **Reading by the frozen rule** | **only wrong labels fit** | **only holding back fits** |

- **"Only wrong labels fit" does not prove wrong labels.** A wearer that holds back only after whales of its own size, after one close companion, or after loud codas nearby could leave the same trace. A weaker response can also hide behind it. With 10% wrong labels and a wearer that skips a fifth of its starts, simulations still give this reading in half of the cases. If it skips 30%, "neither fits" comes out most often (54 to 60%). That reading would have pointed to both.
- **The reference is above 1.** If nobody responds and all labels are right, the measure gives 1.14 (0.96–1.34) in 2014–2016 and 1.13 (0.84–1.52) in 2018. [T-1132](own-cycle-recount.md) and [T-1059](../failed/audio-caller-check.md) had found medians from 1.06 to 1.16. Against that, 0.93 after far codas is low as well (1.11 expected, so low in 3.5% of simulations). Wrong labels would also give it (0.91).

## Are there that many wrong labels?

| | 2014–2016 | 2018 |
| --- | ---: | ---: |
| Wrong labels at which half of the simulated recordings reach the published silence (0.78 and 0.68) | 9–12% | 27% or more |
| At which one in twenty does | 5% | 10% |
| Highest share of wrong labels that the overlaps allow (recount) | 9.7% (7.7%) | 24.5% (20.5%) |

**The overlaps do not exclude it.** Two codas of one whale almost never overlap. So wrong labels would make near codas overlap the wearer less often than far ones. They overlap it slightly more often, which speaks against wrong labels. But the limits leave room for enough of them (frozen rule, both sets). At the limit for 2014–2016, 54% of our simulated recordings reach the published silence with the most favourable amount of joining, and 14% in the recount, which averages over it. All this assumes that near and far companions overlap the wearer equally often. And tags differ. On sw085a, the second largest, 64 of 87 near codas overlap the wearer, so they are other whales. Yet the silence is there too, on four starts only.

**A first direct look found fewer than needed.** One tag of 2015 (sw061b) has public stereo audio for 218 codas, which gives nearly every coda a direction ([T-914](stereo-caller-label.md)). It holds 43 near codas:

- 28 overlap the wearer, so they are other whales. 3 lie within a second of it, and 1 has no usable direction.
- Of the other 11, **6 come from the wearer's direction.** Of comparable far codas, 4 of 31 do.
- That makes about 5 wrong labels among the 43, with limits from 2 to 7 (in the recount 2 to 9). One in twenty simulated recordings reaches the published silence with 5.4, so by our rule the check is **undecided**. Half of them need 12, more than either limit. So on this tag wrong labels probably explain only part of the silence.
- The limits are too narrow. The six form only two or three runs, and four of them are compared with the same coda of the wearer, 25 to 64 s earlier. All six are quieter than the wearer's codas around them, by 4 to 29 dB. They may be its own quiet codas or one companion beside it.

## How solid is 2018?

**Not solid.** Three checks weaken "only holding back fits":

- **It assumes that wrong labels look like the wearer.** If a quarter of them had a strange pulse interval, wrong labels would still be rejected (p = 0.018). If half had one, no longer (p = 0.08). Then simulations with 10 or 20% wrong labels give this reading falsely in 11 to 41% of cases.
- **It is borderline at another distance.** With 0.30 ms instead of 0.10, wrong labels are rejected with p = 0.04, in the recount not quite (0.067). The reading for 2014–2016 stays the same (p = 0.011).
- **It depends on who measured the intervals.** By the worksheets 142 of 241 codas are far. The audio gives an interval for 170 ([T-1059](../failed/audio-caller-check.md)), and 45 of these are far. The other 71 can be counted either way. Counted as near, starts are 0.66 after near and 0.79 after far codas, and both explanations fit (p = 0.39 and 0.44). Counted as far, they are 0.45 and 0.92. That leans towards the pattern of 2014–2016 (p = 0.48 for wrong labels, 0.06 for holding back). By our rule neither version can tell.

Remote recordings of 2022–23 also show a silence after far codas ([T-1056](remote-shortage.md)). That result is fragile too.

## What this does and does not show

- **It does not show that whales ignore each other.** Whales also *join*: the wearer starts 2.5 and 2.0 times as often within a second after another coda begins. Codas of the wearer labelled as another whale lower that number, so they cannot fake it. The opposite mistake could. We did not simulate it. On sw061b it looks rare: 106 of 107 codas labelled as the wearer's share the direction of the closest other one.
- **It does not show who adjusts.** Another whale that times its codas to the wearer's rhythm would look the same as a wearer that holds back.
- **It does not explain the later excess.** T-929 also found more starts 2 to 4 s after the other coda. Its simulations with mislabelled codas did not give that. A weaker mixture was not tested.
- **Pulse intervals in the 2014–2016 table can be wrong too.** T-748 found about one in five wrong for other whales on sw061b. If half of the wrong labels looked far, 10 to 20% of them would read "only holding back fits" in 55 to 75% of cases. We got the other reading.
- **Mistakes are random in our simulations.** Real ones may cluster. In runs of three it takes more of them (19% instead of 12% in 2014–2016). We also moved 167 of 2,341 codas that are marked as recorded twice. The recount keeps them in place.
- **An independent recount** from the plan gives the same start rates and the same readings ([outputs](../../experiments/miscredit-checks.md#independent-recount)).

## Next step

**Test the near codas one by one.** A whale repeats its codas at a steady pace. A hidden coda of the wearer should sit on that beat, a companion's should not. [#1315](https://github.com/DenisSergeevitch/whales2human/pull/1315) does this without audio and finds 5 of 207 on the beat, as few as of codas unlike the wearer's. That excludes scattered wrong labels, but mistakes in a row less firmly. By sound, one in eight near codas must be the wearer's for even one in twenty simulated recordings to reach the published silence. So if none of 23 randomly chosen ones is, wrong labels cannot be the whole reason. Direction alone is not enough for that, because 4 of 31 far codas also came from the wearer's direction. A second tag would do.
