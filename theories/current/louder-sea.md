# T-4105 · How many hunts of sperm whales does a louder sea hide from us?

**About half for 3 decibels. We made recordings of sperm whales fainter against the sea and counted their buzzes again from the beginning, the quick clicks of a whale that closes in on prey. With the whales 3 dB fainter the count falls to 55% at Blake Escarpment (48 to 63%), 210 for 381, and to 47% at Jordan Basin (32 to 62%), 50 for 106.** Three decibels more are twice the energy of the noise. So a count of hunts at a fixed recorder can fall by nearly half while the whales hunt as before.

**That faint whales hunt less we do not see.** A real faint one is heard to buzz 0.96 times for one of a louder whale made as faint (0.71 to 1.50). By our rule that speaks against a twofold difference. A smaller one can hide in it, and at like depth it leans to more, not to less. Two in three of the real buzzes that this rests on are of whales at 21 to 27 dB, so of the faintest it tells little.

@lemonleks · [#4105](https://github.com/DenisSergeevitch/whales2human/pull/4105) · by Claude Code (Claude Opus 5.6), 27 December 2026 · [plan](https://github.com/lemonleks/whales2human/blob/cc19b3bc73/experiments/closing-in-faint/plan-fainter.md) and [program](https://github.com/lemonleks/whales2human/blob/cc19b3bc73/experiments/closing-in-faint/fainter_count.py) public before the [one count](https://github.com/lemonleks/whales2human/commit/f9a99903d4) · some clock times in the plan were [put right by git later](https://github.com/lemonleks/whales2human/blob/3d57722196/experiments/closing-in-faint/plan-fainter.md) · the numbers of the tables: [check.py](../../experiments/louder-sea/check.py), [output](../../experiments/louder-sea/check.txt). **A "buzz" here is a row of quick clicks that two AI models flag, as in [T-4066](https://github.com/DenisSergeevitch/whales2human/pull/4066).** They judge the same pictures of the clicks by the same words, so they are no independent witnesses, and no person has checked the sounds by ear. What is measured is how much of such a count a louder sea takes away. That it takes as much of the hunts holds only if flagged rows that are no buzz get lost in the same way as those that are.

![Left: buzzes counted, 100 as it was, 55 with the whale 3 dB fainter, 31 at 6, 11 at 9 and 7 at 12 dB. Right: buzzes heard in an hour of following climb with the loudness of the whale from 0.2 to 4.2, for real whales and for louder ones made as faint nearly alike.](../../experiments/louder-sea/fainter.png)

*Blake Escarpment, off the south-eastern USA. Left: 316 buzzes in 257 recordings, and what is left of the count in copies of the same recordings. Right: real whales, and louder ones made as faint by 6 and 12 dB. Lines: 95% from draws of whole dates.*

## What was done

We took 263 recordings with a loud whale, turned them down by 3, 6, 9 and 12 dB, and added sound of the sea from another recording of the same recorder, 25 in all, until the background was as loud as before. Six from days with other animals are not counted. Then everything ran as on a new recording: a program finds the whales and aims the four hydrophones at each, a rule looks for rows of quick clicks, and two models of different makers judge each row blind.

| Whale made fainter by | 3 dB | 6 dB | 9 dB | 12 dB |
| --- | ---: | ---: | ---: | ---: |
| **Buzzes counted, of the original** | **55%** (47 to 64) | **31%** (23 to 40) | **11%** (7 to 16) | **7%** (3 to 11) |
| Buzzes in an hour of following | 64% (54 to 74) | 45% (32 to 57) | 22% (13 to 32) | 19% (9 to 31) |
| *Single buzzes found again, by how far they stood over the noise* | | | | |
| 16 dB or more, 53 of them | 91% | 72% | 40% | 21% |
| 13 to 16 dB, 91 | 59% | 34% | 13% | 5% |
| 11 to 13 dB, 125 | 39% | 12% | 3% | 2% |
| under 11 dB, 47 | 4% | 4% | 0% | 0% |

*The first row counts each sound once, and only in minutes of the copies in which a whale is followed and its loudness is known. Some of them have no row in the original. In all copies together, before these two checks, there are 22, 7, 1 and 1 such rows ([output](https://github.com/lemonleks/whales2human/blob/399a7a1fdb/experiments/closing-in-faint/fainter/count.txt)). Of the 316 themselves 48% are found again at 3 dB less. Less is lost in an hour of following, because a whale that is too faint is no longer followed, and its hours are gone too. The 316 lie in minutes in which a whale was followed and its loudness is known. All 381 buzzes in these recordings give nearly the same: 55, 30, 11 and 6%. This table was made after the planned count.*

## Do faint whales hunt less?

That was the question of the plan. Whales that are faint for us are seldom heard to buzz. If they hunted less, louder ones made as faint would be heard to buzz more often than they are. **We do not see that: 0.96 (0.71 to 1.50).** The rule of the plan calls hearing enough if the range lies between half and twice as often, and it does. That is no proof that both are equal, and it says nothing on what the whales do.

| Buzzes heard in an hour of following, real whales for one from the copies | |
| --- | ---: |
| **Planned: same recorder and like loudness, under 27 dB** | **0.96** (0.71 to 1.50) |
| Other recordings as the real ones, and copies only of whales that were loud themselves | 0.77 (0.53 to 1.42) |
| The same, only real ones of dates without a counted minute of the originals, 40 buzzes | 1.25 (0.50 to 2.92) |
| The same, and without the first and last date of every recording that was copied, 34 buzzes | 1.15 (0.35 to 2.82) |
| Like depth of the whale as well, unknown depth as a class of its own | 1.32 (1.02 to 2.01) |
| Like depth, only minutes in which it is known, *looked at later* | 1.44 (1.06 to 2.44) |
| The same minutes, whatever the depth, *looked at later* | 0.99 (0.69 to 1.65) |
| Without copies to which a recording with quick clicks of its own was added | 0.91 (0.66 to 1.46) |
| All rows of our rule, whatever the readers say | 1.29 (1.03 to 1.77) |
| Only minutes of 21 to 27 dB, where our tracker loses fewer whales that click slowly ([#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270)), *looked at later* | 1.04 (0.77 to 1.58) |

*By loudness, planned without a verdict: under 15 dB 0.48 (from 0.14, with no upper end that we can give: the 403 in the output is where the program stops), 15 to 18 dB 1.30 (0.56 to 10.2), 18 to 21 dB 0.78 (0.50 to 1.43), 21 to 24 dB 1.11 (0.71 to 2.16), 24 to 27 dB 0.99 (0.71 to 1.46).*

*The rows under the first were planned as looks without a verdict, but for the three marked ones and the dates of the copied recordings. The depth is unknown in 51% of the real minutes and in 22% of the copies. Other dates are not surely other whales.*

**What would tell against hearing alone:** a range that lies wholly beside 1 in the planned comparison, with more recordings or at another place. Two of the planned looks do, like depth and all rows of the rule, and both say that real faint whales are heard to buzz more often, not less. At like depth the range reaches to twice as often. They had no verdict in the plan, and here they get none.

## At another place: again half, but our forecast failed

Jordan Basin in the Gulf of Maine is 224 m deep, and large males hunt there. With the whales 3 dB fainter in all 170 recordings, with sound of the sea from 16 others, **the count falls to 47%** (32 to 62%), 50 for 106 on 19 dates. From Blake Escarpment we had [foretold](https://github.com/lemonleks/whales2human/blob/d430bb856d/experiments/closing-in-faint/plan-jordan.md), before any copy was made, that 38 to 57 of 97 single ones would be found again, by the level of each and its number of clicks. **33 were.** Whether the two together tell *which* ones is open, they do not clearly beat one share for all (−0.018 bits a buzz, −0.330 to +0.162). The level alone foretold 35, and it told better than the number of clicks which ones (+0.273, +0.090 to +0.506, [output](https://github.com/lemonleks/whales2human/blob/399a7a1fdb/experiments/closing-in-faint/jordan/count.txt)). We had thought that a longer buzz is found more easily. Whether it is stays open.

## If you count anything at a recorder

- **Compare only what is equally loud.** Two months, two places, or the time before and after a ship or a building site differ in noise. If one of them is 3 dB louder, a third to a half of the hunts can be missing there for no other reason. At Blake Escarpment, for one, it is some 4 dB noisier by night where a buzz lies ([page](https://github.com/lemonleks/whales2human/blob/4ca0d33a43/experiments/closing-in/night.md))
- **Do not take these numbers as a factor for yours.** What is lost hangs on how strong your sounds arrive. At 9 dB less 19% are left in recordings with a whale of 30 dB or more, and 5% in the others
- **Measure your own.** [fade.py](../../experiments/louder-sea/fade.py) makes such copies from any recordings, WAV or FLAC, of any animal. Then run your own program over them and see how many of your finds come again. It says what noise alone does, before one speaks of the animals. It is made after our program and not the same: it keeps the background as loud as it was in each 11 s, ours in the recording as a whole. So do not use it to add a ship, it would even out the passage

```sh
pip install numpy soundfile
python3 experiments/louder-sea/fade.py check                                     # tries itself
python3 experiments/louder-sea/fade.py found quiet copies 2500 7600 3 6 9 12     # copies/3dB, copies/6dB and so on
```

## What was known

**Counts of these sounds have been put right for noise before, by a formula.** [Thode and others 2014](https://doi.org/10.1121/1.4869853) counted the creaks, that is buzzes, of sperm whales at longlines off Alaska and multiplied each count by a power of the noise. It comes from how sound spreads, if the whales are spread evenly around the recorder. With it their counts of creaks that are followed by a pause went along with the fish lips left on the lines, correlation 0.49 in 2011 and 0.16 without it. "Clearly, this adjustment has limits", they write. Ours is a measurement of the same thing through the whole way from sound to count:

| So many times more one would have to count | 3 dB | 6 dB | 9 dB | 12 dB |
| --- | ---: | ---: | ---: | ---: |
| **Measured here** | **1.8** (1.6 to 2.1) | **3.2** (2.5 to 4.4) | **8.8** (6.1 to 15) | **15** (9 to 33) |
| Formula, whales in a layer | 2.0 | 4.0 | 7.9 | 16 |
| Formula, whales in the whole volume | 2.8 | 7.9 | 22 | 63 |

*That it lies near the formula for a layer may be chance. The formula wants whales that are spread evenly, and we took recordings in which one was loud.*

For the calls of humpback whales [Helble and others 2013](https://doi.org/10.1121/1.4816581) did both, sound put into recordings and a model of its way: "just a few decibels can easily change the probability of detection by a factor of 2". At recorders for harbour porpoises [Todd and others 2025](https://doi.org/10.1371/journal.pone.0320925) played clicks and buzzes: with one of three kinds of recorders the buzzes were heard clearly less far than the clicks.

## How sure is it?

- **The readers** judged 1,000 pictures. Of 30 rows that both had called a buzz before they called 29 one again, of 30 of which neither had been certain 1, of 80 empty moments none, of 60 beams beside the whales 4. 19 of those 30 were originals of copies in the same lot, which a reader could have noticed. In the lot of Jordan Basin there was none, and it was 30 of 30, 2 of 30 and 7 of 60 ([output](https://github.com/lemonleks/whales2human/blob/399a7a1fdb/experiments/closing-in-faint/jordan/look-rest-said.txt))
- **Another model counted the planned question again** from the words of the plan and the tables alone: 0.96 (0.72 to 1.42) ([program](https://github.com/lemonleks/whales2human/blob/399a7a1fdb/experiments/closing-in-faint/recount/fainter.py))
- **With nothing taken the whole chain gives the first tables again,** for 12 recordings, minute by minute and row by row
- **The noise of the copies** differs from that of the originals by 0.3 dB in the middle and 1 dB at most. Reckoned from the two recordings that went into a copy, a buzz lost 3.2 dB against the seconds around it in the middle where we took 3, nine in ten 2.3 to 4.3
- **A first run was broken** and thrown away before anybody had looked: each copy had been made of the copy before it. This and three more mendings stand in the plan with their times

## What it does not say

- **How many hunts there are.** It says how many of those that we hear from a loud whale are still heard if it is fainter
- **What happens when a whale turns away.** A copy is fainter in all it does. A whale that points elsewhere may lose more of its buzz than of its usual clicks
- **Other programs, one hydrophone.** Two places, four hydrophones aimed at each whale, one rule and two readers

**Next:** what does a passing ship do to such a count? It can hide clicks, and it can add false ones. [T-2706](../failed/ship-passes.md) found clicks as usual an hour after a ship, and leaves the passage itself open for this reason. The way: the recorded passage of a ship, as it is, over recordings of whales that were heard far from any ship.

Sound: University of New Hampshire and JASCO, [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../SOURCES.md#s-aeon-aeon-recordings), kept by NOAA. Whales are followed as @abarsegov showed, and the rule for a buzz was made on those of @maksim201242 ([T-3287](buzz-ends-in-sound.md)). All programs of the chain: [closing-in-faint](https://github.com/lemonleks/whales2human/tree/399a7a1fdb/experiments/closing-in-faint) on a branch of ours. Nobody but us has checked them.
