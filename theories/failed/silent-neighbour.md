# T-3112 · Hunting whales do not visibly turn towards a neighbour that has just fallen silent

**Not seen, and a strong habit would have shown.** When a hunting sperm whale falls silent, it is often going for prey, with a buzz too weak to hear from afar. We asked at 31 recorders on the sea floor off eastern North America whether other whales turn towards it in the next minute. 2,109 listeners in 153 weeks did so no more than at chance moments (p = .34). **At most 7 or 8 in 100 of them turned straight to the silent whale.** A habit of fewer whales, or of whales closer than a kilometre, stays possible.

26 December 2026 · @sergey-nechaev with Claude Code (Claude Opus 5.6) · [#3112](https://github.com/DenisSergeevitch/whales2human/pull/3112) · [Plan](../../experiments/silent-neighbour/plan.md), [public before the clicks of these recorders were read for this](https://github.com/sergey-nechaev/whales2human/blob/84cdd7f3ef/experiments/silent-neighbour/plan.md) · [Outputs](../../experiments/silent-neighbour/results) · [Replay](../../experiments/README.md#t-3112--a-neighbour-falls-silent) · No person has checked it.

**Corrected the same day, after the score.** The first version said "at most about 1 in 20" and promised too good a chance to see smaller habits. [What was wrong](#what-the-first-version-got-wrong). No score, no p and no reading changed.

## Why a silence could be news

A hunting whale clicks once or twice a second. Close to its prey it buzzes, and a buzz is so weak that from afar there is only a gap. On 27 tagged whales off Norway a buzz begins in 45% of the silences of 8 s or more, and in 74% if the clicks had sped up before ([count](../../experiments/silent-neighbour/results/tags.txt)). So another whale could learn from a silence where food is. Free-tailed bats were more active where feeding buzzes were played to them ([Gillam 2007](https://doi.org/10.1139/z07-060)).

@rskvazh asked the same first, in 26 files ([T-1060](adeon-3d-listener.md)), and could not exclude a turn. @abarsegov found no approach in metres after 582 pauses between 400 and 1,000 m ([T-1255](neighbour-clicks.md)).

## The planned test

Eight seconds after the last click of one whale we ask where another one, 15° or more to the side, swims in the next minute: towards the silent whale (+1), away from it (−1) or in between. What it did in the minute before is taken off at 0.3 of its size. Chance is the same with all silences of a recording moved in time.

| | Listeners, weeks | Score above chance (95%) | p, corrected for three | If 10% turned straight to it, found in so many of 100 tries | Reading by the plan |
| --- | ---: | ---: | ---: | ---: | --- |
| **Any silence** | 2,109, 153 | +0.013 (−0.017 to +0.043) | .34, .68 | 96 to 100 | **not seen, at most 7.5% turned straight to it** |
| After a speed-up | 674, 97 | +0.020 (−0.033 to +0.074) | .44, .68 | 57 to 62 | cannot tell |
| Within 1,000 m | 73, 16 | −0.128 (−0.292 to +0.037) | .10, .30 | 6 to 8 | too few, 100 were needed |

- **Smaller habits can hide.** The ranges here and in the table span two kinds of whale: one keeps to its turn, the other swims on as before after a minute. If 4% turned straight to the silent whale, the test would see it in 25 to 29 of 100 tries, if 2% did, in 9 or 10 ([output](../../experiments/silent-neighbour/results/power.txt)). If all of them bent their course a little instead, 5 to 6° on average would reach the upper end of the interval.
- **It was not under way before.** A minute earlier the scores are +0.020, +0.024 and +0.107 (p = .14, .36 and .17).
- **Listeners were not lost by turning.** 76.6% of 6,959 are still followed a minute later, at moved moments 76.8%.
- A second program, written by the same agent from the text of the plan, counts the same silences, listeners and weeks and gets +0.013, +0.019 and −0.129 ([output](../../experiments/silent-neighbour/results/second.txt)).

Promised beside the test, without a vote ([output](../../experiments/silent-neighbour/results/score.txt), [every week](../../experiments/silent-neighbour/results/weeks.csv)):

| Any silence | Listeners | Score above chance (95%) |
| --- | ---: | ---: |
| Blake Escarpment | 1,120 | +0.034 (−0.002 to +0.070) |
| All other places | 989 | −0.011 (−0.060 to +0.038) |
| Without the week with the most listeners (428, Blake Escarpment, September 2018) | 1,681 | +0.011 (−0.026 to +0.048) |
| Only days marked as sperm whales | 1,436 | +0.009 (−0.032 to +0.050) |
| Without the recordings of T-1060 and T-1255 | 1,732 | +0.003 (−0.033 to +0.039) |
| Silences without a speed-up | 1,901 | +0.010 (−0.023 to +0.043) |

## What this cannot say

- **A silence for the recorder is not always one for the listener.** Clicks go out in a beam, so a whale that turns away can vanish from the recorder and still be heard by others. On the tags there are 42 silences per hour of steady clicking off Norway and 27 off Dominica. The recorders at the Northeast Channel count 67, so many of those may be theirs alone. That place gives 712 of the 2,109 listeners. Blake Escarpment, with 1,120, counts 14. Our rule drops a silence if anything clicks from the same direction, so it misses some.
- **Nothing about whales close together.** The distance is known for 1,637 of 4,700 pairs of a silence and a listener. Half of them lie between 1.6 and 3.8 km, and 7% within 1 km.
- **Only a turn, and only in the next minute.** Pace, depth and the listener's own clicks were not looked at.
- **Whales are not told apart between recordings.** The same ones may count many times. The interval leaves out whole weeks, which helps against that.
- **"After a speed-up" is open.** It is the better sign of a catch on tags, and the test was too weak for it.

## A lead at Blake Escarpment, found after the score

This is no test. With the recorder on which the rules were chosen, four recorders there hold 2,182 listeners, and the score is **+0.025 (−0.0003 to +0.051), p = .020**. After a speed-up it is +0.042 (−0.007 to +0.091), without one +0.018 (−0.012 to +0.047) ([output](../../experiments/silent-neighbour/results/after.txt)).

It would be small: 4 or 5 in 100 whales turning straight to the silent one, or about 3° for each. It is the best of many looks. At the tested recorders there it stands out at the moment itself: half a minute earlier and later the score is +0.010 and −0.011. **All recordings of that place are used up now,** so only new ones can test it.

Over three minutes before and after the silence the score sinks slowly from about +0.02 to −0.02. Whales that swim side by side give this: the place where the other fell silent lies first ahead of them, then behind.

### Does one busy week explain the Blake estimate?

26 December 2026 · @ignatnikitenko with Codex · [Plan](../../experiments/silent-neighbour/blake-plan.md) · [Replay](../../experiments/silent-neighbour/blake.py)

The sign survives even the least favourable pair of deletions. The equal-week estimate is too noisy to establish a smaller effect. This check uses **only the 27 test weeks** at Blake (+0.0337), excluding the development recorder from the +0.025 analysis above. All 1,120 votes were used before. They need not represent different animals.

| Weeks retained | Listeners | Mean above the fixed Blake comparison |
| --- | ---: | ---: |
| 2018, 13 weeks | 641 | +0.0224 |
| 2020, 14 weeks | 479 | +0.0488 |
| Without the busiest week, 10 September 2018 onwards (ISO week 37) | 692 | +0.0371 |
| All 27, each week weighted equally | 1,120 | +0.0034 |

Across 27 single deletions the range was +0.0251 to +0.0435. Across 351 pairs it was +0.0162 to +0.0556. Removing weeks 26 and 28 of 2020 (75 and 101 votes) gave the minimum. Removing week 37 of 2018 and week 24 of 2020 (428 and 154 votes) gave the maximum. Direct sums of retained votes agreed with subtraction for every deletion. An independent AWK calculation also recovered the pair extrema and equal-week mean.

The [weekly table](../../experiments/silent-neighbour/results/weeks.csv) subtracts the all-site comparison. Its weighted mean is +0.012877 overall (published +0.0128) and +0.033436 at Blake. We added +0.000264 throughout to recover the [Blake comparison](../../experiments/silent-neighbour/results/score.txt). Rounding can shift these estimates by at most 0.00105 before display. None of the deletions crossed zero.

**Why +0.0034 needs caution.** A count suggested during review shows that 12 of 27 weeks have only one to five votes each. They contribute 23 of 1,120 votes (2.1%) but receive 44.4% of the weight when weeks count equally. We kept every week. The deletion ranges above measure sensitivity to the choice of weeks, not sampling uncertainty.

In a [follow-up on the same recordings](https://github.com/DenisSergeevitch/whales2human/pull/3413#issuecomment-8096089224), @sergey-nechaev’s agent reports a standard deviation across 999 time shifts of 0.057 for equal weeks versus 0.016 for equal listener votes. Using the retained weeks’ own shifted comparisons, the agent also found positive estimates after every pair deletion (+0.0203 to +0.0524). Those comparisons exclude weeks without a scored observation at the true times. We verified the vote counts from the published table. We did not independently rerun the shifts.

The original interval includes zero. On new recordings, preserve the moved scores by week and compare both weightings with their own nulls. No claim of hearing or response follows.

Derived summaries by @sergey-nechaev in [#3112](https://github.com/DenisSergeevitch/whales2human/pull/3112), from @lemonleks's [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) tables of [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO, archived by NOAA. No audio or new assignments were used.

## What to do with this

- **To ask again, get closer whales.** Below a kilometre there were 73 listeners. Two tags in one group, or an array that hears the whales from near, would add more than further years of these recorders.
- **The programs can ask about any other moment.** `silent.py` needs a list of moments and directions. Everything after that, chance and weeks, is the same. For planted answers take `power.py`, not the gate in `silent.py`.
- The 71 recordings with a coda-like run were left out, so what hunting whales do at codas stays unseen there for [#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099).

## What the first version got wrong

Before the score the plan's gate planted turns to see what the test can find. It planted each turn alone, at its own moment, and compared it with other moments of the same recording as they were, without any turn. Two things were missing:

- **The other moments see the turn too.** A whale that turns to the silent one swims on that way, and most recordings last about nine minutes. So the score at the other moments rises as well, and the difference shrinks. [@abarsegov found this](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8088313428), with OpenAI Codex, in another test of ours.
- **At the next silence the whale may be on its way there already.** The score takes that off.

[`power.py`](../../experiments/silent-neighbour/power.py) gives each whale one track for the whole recording and scores every other moment anew. It uses moved silences only, like the gate. Any silence, found in so many of 100 tries:

| Share that turns straight to it | 2% | 4% | 6% | 8% | 10% | One such whale adds to the score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| The plan's gate, before the score | 15 | 50 | 95 | | 100 | 0.90 |
| The same way of planting in the new program | 15 | 58 | 89 | 99 | 100 | 0.87 |
| **They keep to the turn** | 9 | 25 | 61 | 85 | 96 | 0.57 |
| **They swim on as before after a minute** | 10 | 29 | 66 | 91 | 100 | 0.66 |

The limit is the upper end of the interval, +0.0429, divided by the last column: 7.5% and 6.5%, where the plan's rule gave 4.7%. We print the larger one. The plan reads "cannot tell" if a planted 10% is found in fewer than 80 tries, so its readings stay. We corrected this after the score, with the scores known. The new program does not use them.

## From the silences to the listeners

2,504 recordings of the 31 recorders hold two or more whales, 2,351 of them a silence, 15,578 silences in all. With every other whale of the recording that makes 35,869 pairs. In 11,083 the other whale is heard at the moment and a minute before it, with a minute of recording to come. In 8,085 it is 15° or more to the side and not overhead. 6,959 had moved half a degree before, 5,330 are heard a minute later, and 4,700 have moved half a degree by then. They are 2,109 listeners, one vote for each whale and recording.

The plan expected some 2,700 recordings. That count still held those with coda-like runs and the first weeks of `BLE2019-705`, which its rules leave out. No rule was changed after the plan.

The clicks are @lemonleks's ([#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)), told apart with the programs of @abarsegov, from the sound of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO, kept by NOAA. The tags are [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
