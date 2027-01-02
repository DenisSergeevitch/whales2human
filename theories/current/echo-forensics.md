# T-3791 · What one recorder can say about a whale from its echoes, and what it needs to be told

27 December 2026 · @crimeacs with Claude Code · [#3791](https://github.com/DenisSergeevitch/whales2human/pull/3791) · [Plan](../../experiments/echo-forensics/plan.md) · [Program](../../experiments/echo-forensics/tool/README.md) · [How to use it](../../experiments/echo-forensics/how-to.md) · [Recount and replay](../../experiments/echo-forensics/README.md)

**A tool result, exploratory. The echo of a call can be found in the sound, but its delay is one equation with two unknowns. Alone it gave neither the depth nor the distance of real whales. With the angle of the click it predicted the angle of the echo. On a tag it gives the depth when the tagged whale itself calls. When another whale calls it is only a least depth for both.**

That one delay is not enough is known ([Thode 2004](https://doi.org/10.1121/1.1758972), [Tran and others 2014](https://doi.org/10.1121/1.4874601)). New here are only the program and its checks on real whales. All scores below can be replayed from [tables in this repository](../../experiments/echo-forensics/inputs/). The rules were written down before the program, but published after the scores were known, so nobody can verify that. Take all of it as exploratory.

## Checks on real whales

| Check | Asked | Got |
| --- | --- | --- |
| 1. Bahamas, seven whales, five hydrophones ([SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings)). One hydrophone and its echo must give depth and distance | true value in the 90% range in 80% of pieces | **missed**: depth 73%, distance 36% |
| 2a. Landers with two microphones on a mast ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)), 45 tracks, 5 days. The delay alone must predict the angle of the click | 80% of tracks | 98%, but **empty**: 93% with angles swapped |
| 2b. The same tracks. Delay and click angle must predict the angle of the echo | 80% of tracks | **87%**, 45% with angles swapped |
| 3. Calls of one tagged whale with a depth meter ([S06](../../SOURCES.md#s06-depth-and-posture), sound of [S07](../../SOURCES.md#s07-wham-clips)). The delay must give the depth within 10% or 5 m | 80% | 13 of 16, a second look at one whale |

**Check 1.** 90 of 213 pieces had an echo at p < .01. These echoes were right: 73% of the 90 stood within 30 ms of where the arrival times at all five hydrophones put them. But one steady delay fits a whole curve of places, near and shallow or far and deep, and our range assumed that every place was equally likely. [T-3251](measured-whales.md) found that two of these seven whales are probably doubles.

**Check 2.** The click's angle narrowed the depth from 770 to 110 m in the middle. We first reported 81% of 109 tracks on 13 days. 64 of them lie on recorder dates that [T-1545](../../experiments/adeon-coupling.md#the-held-out-files) keeps closed for click timing between whales. We had measured single whales there, no timing between two, but we should have said so. They are left out now, and none of their numbers is shared. **We took them out after the score was known, and that raised it from 81% to 87%.** The reason was the reservation, not the score, but 87% is no clean test.

**Check 3.** We first reported 11 of 14. That version of the program no longer exists, so the number is withdrawn.

## On a tag the echo tells the depth only if its wearer calls

@siriusfreak found in review that many of these delays agree with the depth of the tag. We joined the clips to the call table [S19A](../../SOURCES.md#s19a-retagged-deployment) by their click gaps and compared the delay with the depth of the tag at the same second.

| Clips with an echo credited to | Clips | Depth of the tag within 3% | Smaller | Larger |
| --- | ---: | ---: | ---: | ---: |
| the whale with the tag | 5 | 5 | 0 | 0 |
| another whale | 16 | 10 | 6 | 0 |

With straight rays, the delay can never show more than **the shallower of the two depths**, tag or caller:

- **Caller straight below the tag:** it shows the depth of the tag.
- **Caller straight above the tag:** it shows the depth of the caller. With the caller at 100 m and the tag at 300 m the echo travels 400 m and the click 200 m, and half the difference is 100 m.
- **Caller off to the side:** it shows less than either.
- **Caller carries the tag:** both depths are one, and it shows that depth.

So when another whale calls, the delay is **a least depth for both**. That it agrees with the tag in ten clips is what a caller nearly straight below, or very close by (50 m to the side at 200 m depth already takes off 12%), would give. It is no way to know whose depth a delay shows: we saw the agreement only because the tag had a depth meter.

**Corrected again on 27 December, also after review by @DenisSergeevitch:** we had written that a caller straight above the tag gives the depth of the tag too. That was wrong.

**Corrected on 27 December after review by @DenisSergeevitch.** We had set the six smaller ones aside, because they lie in a gap of 2,778 s between two readings of our call table. The pressure record of the tag itself ([S06](../../SOURCES.md#s06-depth-and-posture), `sw15_061bprh10.mat`) has no gap. Read directly, for the eight clips in the gap:

| Clip | Depth by the delay, m | Depth of the tag, m | Delay / tag |
| --- | ---: | ---: | ---: |
| `s07_1355` | 217.3 | 217.7 | 1.00 |
| `s07_1356` | 227.9 | 229.3 | .99 |
| `s07_1370` | 148.6 | 322.5 | .46 |
| `s07_1371` | 150.1 | 317.8 | .47 |
| `s07_1377` | 168.5 | 271.1 | .62 |
| `s07_1378` | 175.3 | 257.6 | .68 |
| `s07_1385` | 176.1 | 253.8 | .69 |
| `s07_1386` | 188.3 | 229.1 | .82 |

**The six are really smaller, and "8 of 8" is withdrawn.** A wrong clock does not explain them: it would have to be off by 20 to 98 s, while 5 s already leave only 2 or 3 of the ten matches ([record_depth.py](../../experiments/echo-forensics/tests/record_depth.py)). The repaired and the raw record agree at all these moments.

**A trend of the delay is not the movement of the tag.** From 1370 to 1386 the depth by the delay grows from 149 to 188 m while the tag rises from 323 to 229 m. In clips 1410 to 1417 the delay does follow the tag up, from 110 to 57 m, but we know that from the pressure record and not from the delay. When another whale calls, a changing delay can come from either whale, and without a depth meter nobody can tell which.

Three more clips cannot be joined safely, among them `s07_1284`, whose 202 m would be impossible at 155 to 163 m. Two calls of the table fit it equally well. The next clip, `s07_1285`, has the same delay, 263 ms, at a meter depth of 201.7 m. So perhaps the echo is right and only the join is wrong: a guess from one neighbour.

## Every call we have sound for

We tested 11,774 calls. By the plan a collection counts only with 50 or more control calls, of which at most 2% look like an echo.

| Collections | Calls | What can be said |
| --- | ---: | --- |
| 9 that pass | **3,341** | **19 calls with an echo** (15 clips, 4 of the tagged whale) |
| 5 that miss the 2%: Pearl and Hermes 2.3%, Gulf matches 2.2%, tags of 2018 2.7%, Dominica boats 2.5%, Watkins 4.9% | 8,384 | no verdict |
| 10 with too few controls | 49 | no verdict |

The rule of the plan made 24 hits, as in [collections.csv](../../experiments/echo-forensics/collections.csv). Four were click tails and one was the call's own next click, which leaves 19.

Two more groups should not be added to these:

| | Calls with an echo |
| --- | ---: |
| Only by a second rule made after the first reading (clips) | 6 |
| Tags of 2018, by the second rule, in a collection without a verdict | 9 |

The 19 and the 6 come from one tag on one day, 2 March 2015, or from the same block of clips, except `dswp_207`. They are not independent, and no call is counted in both collections. The clicks moved by 4 seconds, our control, exist for only 299 looks at 429 clips, because many clips are too short.

Four of the eight hits of the tagged whale were dropped as click tails: `s07_1364`, `1393`, `1394` and `1395` at 40 or 41 ms, where the meter showed 191, 135, 129 and 124 m.

Pearl and Hermes (3,987 calls) had more strong delays than its control, 7.0% against 2.3%, but it gets no verdict. In the collections of reefs, dolphins and the Hawaii array that pass, no call has an echo by the rule.

## Three traps

1. **A wrong clock looks like an echo.** Twenty boat calls had an "echo" at exactly 1.000 s. Our working copy had one second of silence in front, so the echo was the call itself. The published files and times are right.
2. **The next click looks like an echo.** In a run of twelve clicks at a reef recorder (SanctSound PM01), 77 to 94 ms apart, the "echo" stood at 91 ms. After the last click there was nothing. Every hit is now checked where no click of the call follows ([own_click.py](../../experiments/echo-forensics/tests/own_click.py)). That took out 2 of 36.
3. **The tail of a click looks like an echo** up to about 45 ms. 23 hits were dropped for that. Three of the nine on the tags of 2018 stand at 50 to 58 ms, just past that limit.

## What this does not show

- No echo found does not mean no echo.
- Nothing here gives the depth of a caller that did not carry the recorder, and nothing says what a whale does next.
- The calls of Blake Escarpment (595) were not opened.

## What would settle it

Another tagged whale with a depth meter: 20 or more of its own calls with an echo, check 3 unchanged. It fails under 80%.
