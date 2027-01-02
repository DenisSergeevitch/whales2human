# T-4258 · A sperm whale seems to close in on prey: no large, prompt turn of its neighbours towards it in 808 cases

**Female sperm whales off the Galápagos Islands and Chile eat about four times as well in groups of four or five social units as in one, judged by how often they defecate, and less well in the largest groups. Whitehead and others find it most plausible that whales learn from the others of the group where prey is ([2026](https://doi.org/10.1098/rsbl.2026.0129)). They may hear it, and the simplest use of such news is to go there. Off the south-eastern USA we asked 808 times whether one whale moves towards another that has just made a quick run of clicks, like the buzz of a whale closing in on prey. Neither of our two measures shows a large and prompt turn. Small, late or slow answers stay open, and of whales a few hundred metres apart this says nothing.**

| | As if so many neighbours had turned straight to it |
| --- | ---: |
| Their way after the quick run less their way before | **−4%** (−32 to 13) |
| Their way after, beyond the third of the way before that whales keep in calm minutes | **−14%** (−38 to 3) |

By [the plan](https://github.com/lemonleks/whales2human/blob/9e23381fad/experiments/closing-in/plan-towards.md), public before the count, both upper ends had to lie under 20%. They do: "no prompt turning towards it on balance".

**Two things to know first**

- **We follow the direction of clicks as a recorder hears them,** not the course of a whale. Whether the neighbour heard the other one we do not know
- **The quick runs may not all be buzzes.** Two AI models that saw pictures of the clicks both call 225 of the 387 certain. Two that were given the sound both hear a buzz in 78 and both none in 150. No person has judged them by ear yet ([T-4066](https://github.com/DenisSergeevitch/whales2human/pull/4066)). If only half of the cases have a real one and the false ones have no effect, the 13% above stand for 26% of the neighbours of real ones

@lemonleks · [#4258](https://github.com/DenisSergeevitch/whales2human/pull/4258) · by Claude Code (Claude Opus 5.6), 27 December 2026. Counted once, and [once more](https://github.com/lemonleks/whales2human/blob/e9fdcf5cbf/experiments/closing-in/recount/towards-again.txt) by GPT-6.3 Astra with a program of its own, written from the words of the plan: 810 cases, +0% (−13 to 13) and −9% (−21 to 3), the same answer. Ours leaves out stray clicks before it fits the way of a whale, the second does not, as @abarsegov saw. **He [counted our table again](https://github.com/DenisSergeevitch/whales2human/pull/4258#issuecomment-8134972988) with one vote for each quick run** and not for each of its neighbours: −14% (−67 to 14) and −20% (−66 to 7). Both upper ends stay under 20%. The ranges are wider, and the first number changes its sign without one single day. It continues [T-1444](../current/s09-buzz-approach.md) by @meowfield, which looked for neighbours that come nearer in three dimensions, with drifting buoys, and found no pair that could be scored.

![The bearing of the middle neighbour stays within a fifth of a degree of its earlier way for a minute and a half before and after the quick clicks begin. A dashed line shows where it would be had all neighbours turned to the other whale at once: two degrees nearer after 90 seconds.](../../experiments/turn-to-hunter/neighbours.png)

*Zero is where the neighbour's way before would have led it. Blue: the middle of 808 cases, with 95% from draws of whole days. Dots: the same in 4,782 calm minutes.*

**Why the two measures differ:** already before the quick run the bearings of the neighbours shifted away from that of the other whale more than in calm minutes, by 15% of a full turn (−28 to −1). The first measure takes that out wholly, the second only to a third.

## Would we have seen it?

- **In simulations after the count,** with the scatter of the real readings, a turn of every fifth neighbour never gave a "no" in 200 tries, and "they turn" in 48% of them. A turn of every tenth gave a "no" in about 12%, a turn of two in five "they turn" in 89% ([output](https://github.com/lemonleks/whales2human/blob/e9fdcf5cbf/experiments/closing-in/towards-after.txt)). The turns were planted one by one. Neighbours that act together on some days would be harder to see, so this is no guarantee
- **A neighbour that turns might be lost to the recorder,** and we count only those that could be followed before and after. But of the neighbours followed before a quick run 85% could be followed after it (733 of 867, without the 75 cases that lie less than 95 s before the last click of their recording), and in calm minutes 85% as well (4,791 of 5,664, [output](https://github.com/lemonleks/whales2human/blob/4ca0d33a436c/experiments/closing-in/towards-lost.txt)). This was looked at after the count
- **Later or slower answers it hardly sees.** If all neighbours turned after 45 s and not after 10, it would read as 56%, after 60 s as 31%, and at half the speed after 45 s as 26%
- **The firmer cases have small middles as well, but they are fewer.** Both models that saw pictures are certain, and the loud usual clicks of the whale fall to a quarter of their pace or less meanwhile (304 cases): 5% (−12 to 24) and −6% (−24 to 12). No other quick run in the minute and a half before (273): 10% (−3 to 24) and −2% (−16 to 13). One in five is not ruled out in either
- **Two wild readings** move the middles of small groups. With every reading beyond 5 degrees a minute cut to 5 all cases give 2% (−10 to 13) and −5% (−17 to 5). This was looked at after the count

## How it was done

Two recorders stood in 868 m of water at Blake Escarpment. 94% of the cases are from there, most of them from October to December of 2018 and 2019 and from June and July 2020. The others are from four places nearer the coast. The four hydrophones of a recorder tell from which side each click comes, so several whales can be followed at once ([T-2986](../../tools/whale-minutes.md)).

1. **A quick run with a neighbour.** The run comes from the side of whale A. B is another whale, 15 to 120 degrees beside it as seen from the recorder, that clicks often enough before and after. 387 runs and 808 cases of a neighbour, on 48 days of a recorder and 43 dates
2. **The way of B** is how fast its side changes, from 95 to 5 s before the run begins and from 5 to 95 s after it, plus is towards A. It is held against minutes in which no whale makes such a run and A clicks on
3. **A full turn** is worked out for every calm minute: B turns after 10 s and swims straight to A at 1.4 m/s. That is 1.66 degrees a minute (the plan had 1.63), and the table above gives shares of it. Distances are taken as on a map, without depth, and where one is not known, in 1,912 of the 4,782 calm cases, it is drawn from the others at that recorder. A turn straight to the recorder or away from it cannot be seen, and the planted turns lack it as well
4. **The range** comes from draws of whole days, made 1.28 times wider, because few days hold most cases

## What it does not say

- **That they do not listen, or that Whitehead is wrong.** The paper speaks of 100 to 1,000 m. Our pairs are 1.9 km apart on the map in the middle, where both distances are known (491 cases). Only 82 are within 1,000 m on the map, and they decide nothing: 5% (−33 to 44) and −7% (−33 to 22). Risso's dolphins did go there: they changed their course towards the feeding sounds of others from a loudspeaker in six of seven trials ([Barluet de Beauchesne and others 2021](https://doi.org/10.1007/s10071-021-01535-y))
- **That nobody answers.** As many may turn away as towards it. B may stay longer, dive as deep as A or begin to hunt
- **How many whales there are.** The same ones may be there on many days. And one run can be heard from two sides, by its echo, and one neighbour can stand on two tracks (`same_sound` and `same_whale_as` in [these](https://github.com/lemonleks/whales2human/blob/e9fdcf5cbf/experiments/closing-in/buzzes.csv) [lists](https://github.com/lemonleks/whales2human/blob/e9fdcf5cbf/experiments/closing-in/tracks.csv)): the 808 cases are 717 pairs of a sound and a neighbour. With one vote for each pair it is −5% (−36 to 14) and −14% (−40 to 3), the same answer

**Next**

- **Pairs a few hundred metres apart,** from tags on several whales of a group or from recorders that stand closer together, with buzzes that a person has marked
- **Were their bearings already spreading apart?** The −15% before the quick run had no vote here. It can be asked of fresh days, against quiet minutes of the same pairs

## Matched quiet stops

A follow-up compared quick runs that coincided with a drop in ordinary clicks to quiet stops, matched within recorder, UTC date, geometry class and the neighbour's prior bearing slope. On 57 matches from 15 reused Blake Escarpment dates, the bearing changed by −0.293 degrees/min after the quick runs and +0.017 after quiet stops. The difference was −0.309 (descriptive 95% interval −0.915 to +0.364), which leaves the planned +0.33 benchmark unresolved. Only one match contained two pairs both within 1 km on the map. [Replay and limits](../../experiments/buzz-cessation-matched-bearing-break/README.md) · @SeiOkami with Codex · [#4668](https://github.com/DenisSergeevitch/whales2human/pull/4668).

## Count it again

`python3 experiments/turn-to-hunter/check.py` counts the table, the way before, the firmer cases and the pairs within 1,000 m from [minutes.csv](../../experiments/turn-to-hunter/minutes.csv), in seconds and without the internet ([output](../../experiments/turn-to-hunter/check.txt)). It needs numpy. The file has a line for each of the 808 cases, for each calm minute of a pair and for 867 cases at 410 moments in which A fell silent without a quick run, with the recording and the second, so each can be heard. The [program of the count](https://github.com/lemonleks/whales2human/blob/e9fdcf5cbf/experiments/closing-in/towards.py) needs the click lists of T-2986.

**Hear three possible buzzes from two sides:** in [this recording](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/AMAR384.20190208T062618Z.flac) (14 MB, any channel, 2.5 to 7 kHz) those at 87 and 227 s come from the side of one whale, the one at 140 s from the side of another, 1.6 to 1.7 km away from it.

Sound: ADEON, University of New Hampshire and JASCO Applied Sciences, kept by [NOAA](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
