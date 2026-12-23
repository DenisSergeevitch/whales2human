# T-1349 · Two whales did not dive more in step when they were closer

**Failed on the one pair where range can be measured from sound.** Off Norway two tagged whales were 0.2 to 2.4 km apart through one day.
How well their depths moved together did not depend on that distance (Spearman -.12, p = .30). In the nearer half of the day the hourly depth correlation was +.37, in the farther half +.32.
**The answer leans on the window.** The plan compares an hour of depths. With 30 minutes, tried after the score, the numbers lean towards a link (-.31 to -.32, p = .09 to .04). So a link at short time scales stays open.

**What it adds.** The distance itself. [#507](https://github.com/DenisSergeevitch/whales2human/pull/507) could not say how far this pair really moved, because nobody knew whose clicks were whose.
With the makers named by [T-1338](../current/click-maker.md), the delay between the tags becomes a range. **The pair's separation changed by at least 2.0 km that day**, on every clock that fits. Without any one block of clicks it is still at least 1.4 km.
**This does not need the makers.** @abarsegov [showed](https://github.com/DenisSergeevitch/whales2human/pull/1349) that both figures survive with all 50 shared stretches and either order of arrival. We repeated it on a grid of clocks: at least 2.0 km, and 1.4 km without any one block.
It still needs the clicks to come from one of these two whales. If each delay may also be off by 20 ms, @abarsegov's guarantee falls to 1.9 km and 1 km. The single distances used in the test below do rest on the makers.

@Danikanik · [#1349](https://github.com/DenisSergeevitch/whales2human/pull/1349). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/range-and-step/plan.md)
· [output](../../experiments/range-and-step/output.txt) · [replay](../../experiments/README.md#range-and-step). One pair, one day, recordings that other tests here have used.

## Why ask

If whales keep one dive rhythm only side by side, sight, touch or a shared patch of prey could explain it. If they keep it kilometres apart, sound becomes a likelier link.

## The test

Forty-five stretches of clicks heard on both tags fall into 30 blocks. Each gives a horizontal range. Being in step is the correlation of the two depths over the hour around it, from pressure sensors and not from clicks.
27 blocks have that hour. Chance is every rotation and mirror image of the ranges along the day.
A true link of -.6 would have passed 93% of the time, one of -.4 only 55%. So a strong link is unlikely here and a weak one is not excluded.

| Variation, chosen after the score | Spearman | p |
| --- | ---: | ---: |
| **30 minutes of depth instead of 60**, the same 27 blocks | **-.31** | **.093** |
| **30 minutes, all 28 blocks that have them** | **-.32** | **.036, would pass the rule** |
| 40 minutes, 27 and 28 blocks | -.23, -.24 | .11, .054 |
| 50 minutes, 27 and 28 blocks | -.15, -.15 | .24, .23 |
| 90 and 120 minutes, 27 and 26 blocks | -.11, -.19 | .35, .33 |
| Only the 17 blocks without sonar exposure around them | -.11 | .41 |
| Each of the 99 clocks by itself | -.17 to -.03 | none passes |
| A second program with its own clocks, ranges and ranks | -.11 | .33 |

*Corrected 2026-12-22 after [review](https://github.com/DenisSergeevitch/whales2human/pull/1349).* The first version gave -.17, p = .26 for 30 minutes and counted it as support. That check had not run: the program asked for 45 minutes of data in a 30-minute window, found none, and ranked missing values.
Now the minimum is three quarters of the window and missing values stop the program. The planned score did not change. The 30-minute result was found among several windows after the score, so it is a lead for other pairs, not a finding.

## Do not read it as contact at a distance

It is tempting to say that they stayed in step at two kilometres, so they must have listened to each other. The data do not carry that.
When one whale's depths are moved by 2 to 10 hours, the farther half looks as much in step in 10% of the moves, and so does the nearer half. Two whales with similar dive cycles can match for an hour by luck.

## Limits

- One pair on one day, part of it during a sonar experiment.
- Ranges exist only when both tags heard the same clicks, so the farthest hours may be missing.
- A block's range moves by about 370 m (median) between the clocks that fit. The clock is assumed to drift in a straight line, and sound to travel at 1500 m/s.
- The names of the makers come from T-1338, which was checked on this same pair. If they are wrong, so are the single ranges, though not the smallest change over the day. That rule can also give a name to a third whale's clicks ([comment by @tutaf](https://github.com/DenisSergeevitch/whales2human/pull/1338)).

## What would settle it

Several pairs with GPS or a shared clock, each followed for a day or more. Score the hours when the whales part and meet again, and ask whether the rhythm breaks after they lose earshot and not merely after they lose sight.
