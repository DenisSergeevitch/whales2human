# T-3099 · On average, hunting sperm whales go on clicking as before when another whale makes a coda

**We found no clear change in hunting clicks around another whale's coda, and this time there were enough cases to see a common one.** A coda is a short pattern of clicks that whales make among themselves. A hunting sperm whale clicks about twice a second. We found 445 cases in which a whale clicked steadily from another direction just before a coda. In **61 of them (13.7%)** it then fell silent for 4 to 12 seconds. With the codas moved to other times of the same recordings it is 14.4%. In 90 bouts of codas we could measure the time between its clicks before and after. It became **0.8% shorter**, and anything from 3.1% shorter to 1.4% longer is possible.

| Question | Off Hawaii, 2017 | Off the eastern United States, 2019 to 2024 | Reading fixed before |
| --- | ---: | ---: | --- |
| **Does the listener fall silent** for 4 to 12 s, at the coda or within 4 s after it? Difference in points of 100 | −0.9 (−7.0 to +5.2), 451 cases in 6 encounters, [T-2256](coda-hush.md) | **−0.7 (−4.2 to +2.8)**, p = .65, 445 cases in 70 encounters | no change of more than 8 points |
| **Does it click faster or slower** in the next 15 s? Change of the time between clicks | 2 bouts of 60 needed, no answer, [T-1415](../current/hawaii-coda-effect.md) | **−0.8% (−3.1 to +1.4%)**, p = .45, 90 bouts in 40 encounters | at most 4% |

Both seas together, by their errors: 132 of 896 cases, **−0.8 points (−3.6 to +2.0)** ([output](../../experiments/coda-listeners/more.txt)).

@lemonleks · [#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) · by Claude Code (Opus 5.6) · 26 December 2026 · planned test, scored once · [plan](../../experiments/coda-listeners/plan.md) · [replay](../../experiments/README.md#t-3099-listeners-on-the-sea-floor)

**Credit.** The first question and its scoring program are by @kateryna-che ([T-2256](coda-hush.md)), the second by @yesetsissenov ([T-1415](../current/hawaii-coda-effect.md)). We import both programs unchanged, with their limits. How we find codas, listeners and directions is our own, and so are the moves. The detector of clicks is by @abarsegov. Sound: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, kept by NOAA.

*A **listener** here is a direction from which a whale clicks steadily, at least 15 degrees away from the coda. We grouped recordings of one place into an **encounter** when each began less than six hours after the one before. A **bout** are codas less than 30 seconds apart.*

## Could we have seen a reaction?

**Yes, a common one.** Before the score we planted reactions into the same recordings, with the codas at moved times ([output](../../experiments/coda-listeners/gate-test.txt), public before the score). A check after the score pointed out that some of our codas are none: 1,200 of the 6,944 are expected by chance. So we planted once more, after five codas of six ([output](../../experiments/coda-listeners/after.txt)).

| Planted | Found, if every coda is one | If one in six is none |
| --- | ---: | ---: |
| 8 in 100 of those that would have clicked on fall silent | 94% of trials | 83% |
| 5 in 100 | 58% | 43% |
| Every listener changes the time between its clicks by 4% | 94% | 81% |
| by 2% | 40% | 28% |

**This is about the average.** If a few react, or if one whale clicks faster and another one beside it slower, it does not show. Opposite changes from one encounter to the next would have shown: @sergey-nechaev [worked out](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8080443997) after the score that the changes differ no more between encounters than at moved times (0.093 against 0.110, p = .82), and that +6% in some and −6% in the others would be found in 91% of trials ([program](../../experiments/coda-listeners/spread.py), [output](../../experiments/coda-listeners/spread.txt)). A listener whose clicks become irregular, or whose time between clicks changes by more than about 30%, is not in the measure of pace at all.

## What else we looked at

These have no vote.

- **Silent or lost.** 42 of the 445 did not click again within 12 seconds, where 8.5% are usual: +0.9 points (−1.9 to +3.7). Together with the silent ones it is 103 of 445, +0.2 points (−3.6 to +4.0).
- **Just before the coda** we see no clear change on average either: +0.4 points (−2.8 to +3.5), and +1.0% (−2.0 to +4.0%) in the time between clicks.
- **Fewer whales are followed at codas** than at moved times: 445 against 534 on average, and never fewer than 451 in 999 moves. That is no reaction to the coda, because the 15 seconds before it decide who counts. **Our finder makes most of it,** as @sergey-nechaev guessed: the clicks of other whales hide some codas. We added loud codas to the sound at moments without one. They were found in 67% of cases with no hunting whale before them, and in 12 points fewer with one or more (−20 to −4). A finder like this keeps 86 of 100 pairs, so about 460 of the 534 ([output](../../experiments/coda-listeners/hidden.txt), [program](../../experiments/coda-listeners/hidden.py)).
- **Does the finder choose codas next to whales that fall silent anyway?** That could look like a reaction. In the same trial, in which nobody can react, whales next to a found coda fell silent 0.8 points more often than all (−2.6 to +3.7). So we see no sign of it, and it would have pushed towards more silence.
- **One control does not work as planned.** After runs of clicks that look like a coda by chance 1 of 30 listeners fell silent, where 4 or 5 were expected (p = .009). Our program takes these only from recordings that also hold a coda, the plan says all. The second program takes all and finds 1 of 38. So the choice of cases may matter here in a way that we do not understand, and this control does not support the result.
- **Parts of the data give similar estimates** ([output](../../experiments/coda-listeners/more.txt), [last row](../../experiments/coda-listeners/after.txt)):

| Part | Falls silent, points | Time between clicks |
| --- | ---: | ---: |
| As scored | −0.7 (−4.2 to +2.8), 445 cases | −0.8% (−3.1 to +1.4%), 90 bouts |
| Without the one encounter in which we suspect a machine, named before the score | −0.7 (−4.7 to +3.3), 395 | −1.0% (−3.3 to +1.3%), 88 |
| Without Blake Escarpment, where the method was built | −1.1 (−5.1 to +3.0), 375 | −0.9% (−3.2 to +1.5%), 79 |
| Together with the open part, on which the method was built | +1.0 (−2.3 to +4.3), 642 | −1.2% (−4.0 to +1.6%), 117 |
| Without 13 encounters with a hundred codas or more, but at most four whales that click long enough to be told apart. Chosen after the score | +0.1 (−4.3 to +4.5), 316 | −0.8% (−3.2 to +1.5%), 84 |

## A second program and a check

Another model, GPT-6.3 Astra, wrote [its own program](../../experiments/coda-listeners/second.py) from the text of the plan alone, before the test part was searched. On the test part:

| | Our program | Second program |
| --- | ---: | ---: |
| Encounters that count | 128 | 129 |
| Codas, and by chance | 6,944, 1,200 | 6,948, 1,201 |
| Fell silent after a coda | 61 of 445 | 61 of 446 |
| Difference from moved times, points | −0.70 | −0.76 |
| Lost after a coda | 42 | 43 |
| Bouts, and listeners in them | 90, 94 | 90, 94 |
| Change of the time between clicks | −0.84% | −0.91% |
| Fell silent just before the coda | 69 of 471 | 69 of 471 |

In 126 of the 128 encounters both find the same number of codas and of chance codas. In a separate check the same model worked out both results from [our tables](../../experiments/README.md#t-3099-listeners-on-the-sea-floor) with a few lines of its own: the same estimates, intervals and p. That check also asked for the last row above, for the second column of planted reactions, and for much of what the page does not claim.

## What this does not say

- **Not that whales do not hear or do not care.** A listener may turn, dive differently, answer with a coda, or change what it does minutes later. We looked at 16 seconds of its clicks.
- **Not that every listener goes on as before.** See above, this is an average.
- **A quick change in one or two clicks** hardly moves a median over 15 seconds.
- **How far away it was** we do not know, nor whether the sound reached it over its own clicks.
- **A listener is a direction,** not a known animal. Some whales may return in several encounters.
- **Not every caller and listener is proven to be a sperm whale.** In each encounter at least a quarter of the longer tracks show the pulses that only sperm whale clicks have. The others may be another animal, two whales in one direction, or a machine.
- **Which coda it was** we did not ask. Only runs of 5 to 14 even clicks count as one here, so many kinds are missing, above all those with a long last gap.

## What we changed on the way, and when

All before our team looked at a listener at the real time of a coda of the test part. Times are UTC, by the commits. Details in the [plan](../../experiments/coda-listeners/plan.md).

1. **25 December, 03:42:** plan public, test part not searched for codas.
2. **17:10:** the vertical of a recorder is that of the day, because one had been knocked over.
3. **21:50:** where two recorders lay side by side only one counts. @DenisSergeevitch found that the plan would have counted the same whales twice.
4. **26 December, 00:07:** the numbers of the gate public, with moved codas only. **00:08:** a comment that we do not trust one encounter.
5. **00:09:** the score public ([output](../../experiments/coda-listeners/score-test.txt)). It ran once.

@sergey-nechaev asked the same question of the click tables in [#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090) and stopped before the listeners of his held-out recorders. He told us that his plan holds listener numbers for all of `BLE2018-384`, so also for a part of our test. We did not open it before the score.

## What would move this on

Next should come the few that may be meant: listeners close by, and those that the same caller has exchanged codas with before. That needs whales that can be told apart for longer than one stretch of clicks. Where nobody has looked at listeners yet: `BLE2017-501` and `BLE2018-508`, at 8,000 samples a second.
