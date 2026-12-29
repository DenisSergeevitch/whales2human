# Plan: how large a push could the test of T-3145 have missed?

27 December 2026 · @sergey-nechaev with Claude Code (Claude Opus 5.6) · stage `LISTENER` · follows [T-3145](../../theories/failed/heard-click.md) and its [check by @raphaelorlev](../heard-prefix/README.md) ([#3515](https://github.com/DenisSergeevitch/whales2human/pull/3515)) · Written before any of the sets below was made.

## The question

T-3145 did not see that a hunting whale shifts its next click when a neighbour's click reaches it. How large a push could be there all the same? Our page said less than 1.25 ms. @raphaelorlev showed that this number hangs on how the listening whale keeps time: with another clock a planted push of 2.2 ms gave a limit below 2.2 ms in 64 of 64 sets. Since then the page says that the limit depends on the clock, and not by how much.

**We want one limit for each clock.** No formula is needed for it: we plant pushes and count how often the result comes out as low as that of the real whales.

## Four clocks

B reckons where in A's cycle its own click falls. For that it needs A's last beat and a length for the beat that is running.

| Clock | The last beat of A | How long it lasts |
| --- | --- | --- |
| `completed`, that of T-3145 | the beat that is running | as long as it will turn out to be |
| `beats` | the same | the middle one of the seven lengths before it |
| `kept` | the last beat that our click list has | the same |
| `marks`, that of #3515 | the last mark of our list | the middle one of the seven gaps before it |

Our list is not what a whale hears. 65% of its marks lie on a beat, the others are strays, and 13% of the beats are missing. `beats` hears every beat and no stray. `kept` is deaf to the beats that we lack. `marks` hears our list with all its errors, which is the worst case and hardly a likely one. In `marks` nothing that lies ahead of the moment counts. `beats` and `kept` go by lengths that are over, but on a train that our fit has made with later marks too ([narrowed on 27 December](#changes)). If the length has run out, B is not pushed.

Everything else is as in [T-3145's plan](plan.md): whales of other dates beside B, distances off by 15%, a push of a × cos(phase − an angle of the pair), planted at 2.06 / 2.2 of its size at the whale.

## Rules

1. **Sets.** Seeds 351600 to 351663, 64 sets, the same whales side by side for every clock and push. The program is [`clocks.py`](clocks.py).
2. **As many pair-minutes as the real whales.** Sets of strangers hold about 13,400 pair-minutes, the real one 10,981. So a set is thinned in every recording to the number of the real whales there. Which pair-minutes stay is drawn once for each set. We also give the count without this. ([Not quite reached](#changes), noted on 27 December.)
3. **As low as the real whales** means an estimate of +0.343 ms² or less if every whale pushes, and of +0.303 ms² or less if only the nearest does ([score](results/score.txt)).
4. **A push passes** if at most 3 of its 64 sets come out as low (4.7%).
5. **The limit of a clock** is the smallest push that passes, in steps of 0.1 ms, if all larger ones that were tried pass too. We begin at the push where we expect the limit and go down until one fails, or up until one passes.
6. Both questions of T-3145 are asked: every whale pushes, and only the nearest one that clicks.

We expect the limits at 1.1 (`completed`), 1.2 (`beats`), 1.3 (`kept`) and 1.8 ms (`marks`) if every whale pushes, and at 1.4, 1.5, 1.7 and 2.3 ms for the nearest.

## What the page will say

- **All four limits below 2.2 ms:** the page keeps "a push like the one hinted at off Hawaii would have shown" and gives the four limits in place of 1.25 ms.
- **One of them at 2.2 ms or above:** the page takes the sentence back for that clock, in its first paragraph.
- The same for the nearest whale, apart from the others.
- The formula of T-3145 stays on the page as what it was, with the pushes for which it is too low.

No outcome changes the score of the real whales or is evidence for or against a push. That hangs on the real pairs alone, and they are not scored again.

## What we have seen

This is a calibration after the score, on tracks we know. From [#3515](../heard-prefix/README.md) and [our comment there](https://github.com/DenisSergeevitch/whales2human/pull/3515#issuecomment-8109239201), without rule 2:

| Clock | Push | Sets | As low as the real whales |
| --- | ---: | ---: | ---: |
| `completed` | 1.25 ms | 64 | 0 |
| `beats` | 1.25 ms | 16 | 0 |
| `kept` | 1.25, 1.4 ms | 16, 32 | 0, 0 |
| `marks` | 1.25, 1.7, 2.0, 2.2 ms | 64, 32, 32, 64 | 25, 1, 0, 0 |

They used the seeds 351400 to 351463 and 351500 to 351531. `clocks.py` gives the same estimates for seed 351400 at 2.2 ms (3.0366, 2.7145, 2.0271 and 1.4128 ms², thinned 2.78, 2.43, 1.70 and 1.15). That was its only run before this plan.

## What it cannot tell

- How a whale keeps time. It may do it in none of these ways.
- A limit for whales elsewhere. The sets share the whales of four recorders at one place, so 64 sets tell how the draw scatters and not how other whales would.
- Which marks are beats is told by our fit, and it sees the whole train.
- A limit from 64 sets is good to about 0.1 ms.

## Changes

**27 December 2026, 08:10 UTC: what `kept` assumes, and a fifth clock.** After a [question by the maintainer](https://github.com/DenisSergeevitch/whales2human/pull/3811#pullrequestreview-6520024587). The sets of the four clocks in which every whale pushes were done and read (limits of 1.0, 1.2, 1.4 and 2.1 ms). Those for the nearest whale were being made. No set of the fifth clock with these seeds had been made.

- **`kept` hears less than `beats`, but it does not know less.** Its last beat is always one that our list has. The length is the one that `beats` has there: the middle one of the last seven lengths of our fit. The fit bridges up to two missing clicks and shares the gap out among the beats. So this listener still knows where a beat is missing, and the estimated lengths of such beats count among its seven. 13% of all beats are missing in this way (121,869 of 915,771).
- **Short histories.** After a gap that the fit does not bridge, a run of beats begins anew. In `beats` and `kept` its second beat goes by one length, the third by the middle of two, and so on up to seven. 37% of the beats of `kept` have a length from fewer than seven. The first beat of a run has none and pushes nobody (8%). In `marks` a mark needs seven gaps before it, whatever lies in them. If the middle one is not between 0.2 and 2.5 s, it pushes nobody.
- **`gaps` does without this help.** The last beat that our list has, and the middle one of the seven gaps before it between such beats, with the same limits. A missing beat then makes one double gap. Only which marks are beats and which are strays still comes from our fit. All rules above hold for this clock too. We expect its limit at 1.5 ms if every whale pushes and at 1.8 ms for the nearest.
- **What we have seen of it.** The set of seed 351400 with 2.2 ms gives 2.0424 ms², where `kept` gives 2.0271 (thinned 1.61 and 1.70). The two clocks have the same length within 5% at 67% of the beats, and it is off by more than 20% at 11%.

**27 December 2026, 08:56 UTC: only `marks` goes by what has been heard so far.** After a [second review](https://github.com/DenisSergeevitch/whales2human/pull/3811#pullrequestreview-6520223466). Below the table of the clocks stood that in `beats`, `kept` and `marks` nothing that lies ahead of the moment counts. This holds for `marks` alone. The others go by lengths that are over, but on a train that our fit has made from the whole recording. The sets of all five clocks were done and read when this was written, and nothing in them changes.

- **The example of the review,** by [`ahead.py`](ahead.py): marks at every second from 0 to 7, then one at 9.0. The fit puts a beat at 8.0, so at 8.05 s `beats` has a phase of 0.05. If the later mark comes at 9.2, that beat lies at 8.1, and at 8.05 s `beats` has no phase. Up to that moment both trains sound the same.
- **How often this happens.** For each of the 2,971 whales with a known place we drew ten moments and made every clock twice, from the whole train and from the marks up to that moment ([output](results/ahead.txt)). Of the phases in `beats` 27% are there only because of later marks, in `kept` 15%, in `gaps` 18%, in `marks` none. Half of them in `beats` come from a beat that our list lacks, which the fit puts between the marks on both sides. Nearly all others come from young runs: the fit needs three alike gaps to begin a run of beats, and then counts it from its first mark. Where both have a phase, it differs by more than a hundredth of a cycle in about 1%.
- **What follows.** The limits of `completed`, `beats`, `kept` and `gaps` are for a listener that our fit helps. For one that has only what it has heard they are rather too low, and these sets do not tell by how much. [#3817](https://github.com/DenisSergeevitch/whales2human/pull/3817) by @raphaelorlev plans to test a fit that ends at the moment of hearing.

**27 December 2026, 09:41 UTC: rule 2 was not quite kept.** After a [third review](https://github.com/DenisSergeevitch/whales2human/pull/3811#pullrequestreview-6520437200). The thinning takes pair-minutes away where a recording has more than its real whales, and it cannot add any where a recording has fewer. So the sets are smaller than the real sample ([column 12](results/clocks.tsv)): 10,497 to 10,730 pair-minutes instead of 10,981 if every whale pushes, 2 to 4% fewer, and 5,989 to 6,141 instead of 6,489 for the nearest, 5 to 8% fewer. The limits hold for sets of that size. All sets were done and read when this was written, and none was made again.

## Commands

Python 3 with numpy and duckdb. FOLDER is a folder of yours, the download is 224 MB.

```sh
E=experiments/heard-click
python3 $E/heard.py fetch FOLDER
python3 $E/clocks.py plant FOLDER completed:1.1,beats:1.2,kept:1.3,marks:1.8,gaps:1.5 351600 351663 > all.txt
python3 $E/clocks.py plant FOLDER completed:1.4,beats:1.5,kept:1.7,marks:2.3,gaps:1.8 351600 351663 --who nearest > nearest.txt
python3 $E/clocks.py read all.txt nearest.txt
python3 $E/ahead.py example; python3 $E/ahead.py count FOLDER
```

One line takes about 12 seconds.
