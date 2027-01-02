# Plan: does a hunting whale turn towards a neighbour that has just fallen silent?

26 December 2026 · @sergey-nechaev with Claude Code (Claude Opus 5.6) · stage `LISTENER` · follows [T-1060](../../theories/failed/adeon-3d-listener.md)
and [T-1255](../../theories/failed/neighbour-clicks.md) · Written before any click of the 31 tested recorders was read for this question.

## The question

A hunting sperm whale clicks once or twice a second. Close to its prey it clicks faster, then it buzzes, and a buzz is 20 dB
or more weaker. From afar that is a silence. Another whale could use it: over there somebody has just found food. Bats do. Free-tailed
bats were more active where feeding buzzes were played to them than at the same calls without buzzes ([Gillam 2007](https://doi.org/10.1139/z07-060)).
**Does a hunting sperm whale turn towards a neighbour that has just fallen silent?**

T-1060 by @rskvazh asked this first, with the same 8 s of silence, in 26 files. It saw no bend and could not exclude one. T-1255 by @abarsegov
measured how many metres a whale gains towards a neighbour that paused, after 582 pauses. It saw none, and missed a planted approach of 20 m.
Here the question gets some 2,700 recordings.

## What a silence means

Counted by the rule below on tagged whales, where every click is heard ([`tags.py`](tags.py), [output](results/tags.txt), S429C):

| 27 tags off Norway whose click lists are complete ([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)) | Silences | A buzz begins |
| --- | ---: | ---: |
| any silence of 8 s | 11,138 | 45% |
| after a speed-up | 4,056 | 74% |
| without one | 5,976 | 23% |

So a silence is a sign of a catch, not a proof. And a recorder is not a whale: one that turns away may fall silent for the recorder alone. How often
that is, we do not know. On the tags there are 42 silences per hour of steady clicking off Norway and 27 off Dominica. At the development recorder a whale's row
breaks off 48 times an hour (7,794 in 162 hours). In 3,850 of these something still clicks in the same direction, mostly clicks that no whale was given, and 359 come within 8 s
of the end of a recording. We drop them, and 3,585 are left, 22 an hour. In the sound of the
32 loudest cases there we looked for the buzz itself, by eye and not blind. A weak dense row of clicks follows the last loud one in about 13: 7 of 16 after a speed-up
and about 6 of 16 without one. So at the recorder a speed-up may tell less than on a tag.

## Recordings

The click tables of [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) by @lemonleks, from the sound of ADEON and AEON (University of New Hampshire
and JASCO): 32 recorders on the sea floor, SHA-256 in [`inputs.csv`](inputs.csv). We use `second`, `bearing`, `height`,
`whale` and `echo` of every click, `fit` of a recording, `range` and `depth` of a minute, and `kind` of a day. No sound is read for the test.

- **Development:** `BLE2018-384`. Every rule was chosen there. **Test:** the 31 others.
- Used: `fit` of 70 or more, a day that `days.csv` does not mark `other`, two or more whales. `BLE2019-705` from 15 November 2019 on.
- **Left out:** the 71 recordings of the tested recorders with a coda-like run in [#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090) ([`left-out.csv`](left-out.csv)).
  What the hunting whales did at codas there is to stay unseen for [#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) and for a repeat.
- 205 test recordings were scored by T-1060 or T-1255 ([`seen.csv`](seen.csv)). The others are new to this question, not to the project. Whales of different years at one place can be the same.

## Rules

Clicks marked as an echo are dropped everywhere. A **whale** is a number in the table with 60 clicks or more. A recording ends with its last click.

**A silence.** A click of the whale at time c, and no other of it for 8 s, all within the recording. Before c it made 14 clicks or more, and 20 or more in the
60 s up to c, c included. Among its last 30 intervals before c at least 10 last 0.2 to 3 s. Their median is the usual interval. Its direction is the mean
direction of its clicks in the 20 s up to c. In the 8 s nothing clicks within 4° of that direction, no other whale and no click without a number.
**The moment is c + 8 s.** Nothing later is used. It is *after a speed-up* if the median of the last four intervals before c is below 0.9 of the usual one.

**A place** at some time is the mean direction of a whale's clicks from 10 s before to 10 s after it, 5 clicks or more. Times are rounded to 2 s.

**A listener** is another whale. Its places are known at the moment, 60 s before and 60 s after. At the moment its bearing is 15° or more from that of the silent whale,
and it stands at most 60° above the horizon. Both other places lie 0.5° or more from the middle one.

**The score.** Seen from the recorder, the *course after* is the cosine of the angle between the way to the later place and the way to the silent whale, taken at the
middle place. The recorder and the two whales lie in one plane. So a whale that swims straight to the other has course 1 wherever they are, and one that swims
straight away −1. The *course before* is the same for the way from the earlier place to the middle one. **Score = course after − 0.3 × course before.** 0.3 is the
slope of after on before at moved moments of the development recorder (0.28). It takes out that whales keep their course.

A whale has one vote per recording, the mean score over the silences for which it can be told.

**By chance.** All silences of a recording move together by one random time, 30 s to its length less 30 s, wrapping round. Their directions stay. 999 times. The *effect* is the
mean vote less the mean of the moves. p is two-sided from the moves, with 1 added to both counts. The 95% interval leaves out one calendar week at one place at a time,
Student's t, and is never narrower than the moves give.

## Three questions, corrected together (Holm)

1. **Any silence.**
2. **After a speed-up.** Fewer, but more often a catch.
3. **Within 1,000 m.** The table `minutes` gives a distance from the recorder and a depth for some minutes: for the silent whale in the minute of c, for the listener in the minute of the
   moment, or in one of the two minutes before. If both are known, their distance in space follows.

| For each question the first that applies | Reading |
| --- | --- |
| fewer than 100 listeners or 8 weeks | too few to tell |
| corrected p ≤ .05, the interval excludes 0, and the same score 60 s earlier has the same sign with p ≤ .05 | already under way |
| corrected p ≤ .05 and the interval excludes 0 | **turns towards** it, or away |
| the gate finds a planted share of 10% in fewer than 80 of 100 tries | cannot tell |
| anything else | **not seen.** Limit: the upper end of the interval over what one straight turn is worth, 0.95 less the mean score of the moves |

**The hypothesis fails for a question unless it reads "turns towards".** We expect that it fails: two tests saw nothing, and we see nothing on the development recorder.

## What it can find

[`silent.py gate`](silent.py) looks at moved silences only. A share of the listeners turns at the moment and swims straight to the silent whale at its own pace. We plant this in the
directions of its clicks, which keep their scatter. Found means p ≤ .05/3 and an interval without 0. On the development recorder, in % of 100 tries
([output](results/development-gate.txt)):

| Share that turns | 2% | 4% | 6% | 10% | 15% | 20% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| any silence, 1,003 listeners | 2 | 38 | 65 | 100 | | |
| after a speed-up, 327 | 2 | 5 | 20 | 50 | 86 | 98 |
| within 1,000 m, 106 | | 2 | 1 | 15 | 30 | 54 |

If they turn 20 s late it finds a little less ([output](results/development-gate-late.txt)). The tested recorders have 3.4 times as many pairs. The gate runs there before the score.

## Also reported, no vote

Blake Escarpment and all other places apart. Without the week with the most listeners. Only days marked as sperm whales. Without the recordings of T-1060 and T-1255. Silences without a speed-up.
How many listeners are still followed 60 s later, at true and at moved moments. Every week in a table. A second program, written from this text alone.

## Strongest rivals

- **Both whales go where the food is.** Then a turn would show without any hearing. This test cannot tell the two apart. A turn would be a lead, no proof of listening.
- **The silent whale's clicks pull the listener's measured direction, and its silence lets go.** Whales 15° apart should be safe. Silences without a speed-up have the same
  gap in the clicks and less often a catch. If they show the same effect, the catch is not the reason.
- **The listener is lost because it turned.** Then fewer would be followed after true moments than after moved ones.
- **The silence is the recorder's alone,** or the listener is too far to notice. Both weaken an effect. So "not seen" is about silences as the recorder hears them.

## What we saw before writing this

On the development recorder, true moments, first with the plain difference of the courses in several versions of the rule, also up to a minute earlier and later (at the moment itself the largest was +0.08, p = .08, after a speed-up),
then with the score above ([output](results/development-score.txt)): any silence +0.019 (−0.019 to +0.056), after a speed-up +0.027 (−0.045 to +0.099), within 1,000 m
−0.054 (−0.182 to +0.075). For the tested recorders: the numbers of whales, pairs and recordings in the public tables, the coda-like runs of #3090, and the results of T-1060 and T-1255.

## Note of 26 December 2026, 02:09 (UTC+5), before the score

The gate has run on the 31 tested recorders, moved moments only ([output](results/gate.txt), [20 s late](results/gate-late.txt)). There are 2,504 recordings with two or more whales, 2,351 with a silence, and 15,578 silences,
2,765 of them after a speed-up. The whales can be told less often than at the development recorder, so there are fewer listeners than its pairs let us expect:

| Share that turns | 2% | 4% | 6% | 10% | 15% | 20% | So a null reads |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| any silence, 1,902 listeners | 15 | 50 | 95 | 100 | | | not seen |
| after a speed-up, 623 | 5 | 15 | 27 | 70 | 98 | 100 | cannot tell |
| within 1,000 m, 50 | | 3 | 2 | 3 | 14 | 25 | too few |

No rule changes. The second program ([`second.py`](second.py)) is written, by the same agent, and shares no code with the first. On the development recorder it counts the same silences and listeners
([output](results/second-development.txt)).

## Note of 26 December 2026, 14:50 (UTC+5), after the score: the chances above are too good

The gate planted each turn alone, at its own moment, and held it against moves of the same recording without any turn. But a whale that turns swims on
that way, so the moves see a part of the turn too, and at the next silence it may be on its way there already. [@abarsegov found the first of
the two](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8088313428) in another test of ours. We corrected this with the scores known.

[`power.py`](power.py) plants a whole track, moved silences only ([output](results/power.txt)). At every silence for which a chosen whale is a listener, in their
order, its later clicks lose its own way (a straight line fitted to its clicks from 10 s before the moment to 70 s after it) and get a way at the same pace along
the great circle to the direction of the silent whale. **Kept:** until the next such silence, the end of the recording or its arrival. **For a minute:**
for 60 s, then its own way goes on from the new place. Then the score and all 999 moves of that recording are worked out again from the changed clicks. A move that
falls within 30 s of the moment is drawn anew. The third line of each block plants as the gate did and gives nearly the gate's numbers.

| Share that turns | 2% | 4% | 6% | 8% | 10% | 15% | 20% | One turn adds | A null reads |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| any silence, kept | 9 | 25 | 61 | 85 | 96 | 100 | | 0.57 | not seen, as before |
| any silence, for a minute | 10 | 29 | 66 | 91 | 100 | 100 | | 0.66 | |
| after a speed-up, kept | | 8 | 24 | | 57 | 93 | 99 | 0.74 | cannot tell, as before |
| after a speed-up, for a minute | | 5 | 33 | | 62 | 95 | 100 | 0.80 | |
| within 1,000 m, kept | | | | | 8 | | 24 | 0.71 | too few, as before |
| within 1,000 m, for a minute | | | | | 6 | | 29 | 0.73 | |

**One rule changes, the limit:** the upper end of the interval over what one straight turn adds here, not over 0.95 less the mean score of the moves. For any silence
0.0429 / 0.57 = 7.5% if the turn is kept and 0.0429 / 0.66 = 6.5% if it lasts a minute. The page gives the larger one. The first version gave 4.7%.
