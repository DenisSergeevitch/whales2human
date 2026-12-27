# T-2652 · Do sperm whales begin to click in step with the pings of a sonar?

**Undecided. We saw no clear sign of it, and the test was too weak to see a pull as strong as that of a coda.** People played sonar to 11 tagged sperm whales, one ping every 20 seconds. The whales began to click in the seconds around a ping's arrival 162 times, where chance gives 150 (p = .26; p is the chance of a gap this large with no link at all). That would mean that pings set off 5% of the starts, with a range from none to 14%. On the same clock run over the 40 minutes *before* the sonar, when no ping sounded, the excess was about as large (6 to 8%).

**Why it matters.** A tagged whale off Dominica often begins a coda (a short pattern of clicks used as a call) in the second after another whale begins one ([T-737](wearer-join.md)). One simple reason would be that any sudden sound makes a whale start. Here a machine made the sound, so no shared mood can fake a link. **What we can exclude is only a large effect:** that whales start clicking about four times as often, or more, in the second after a ping. After a coda the rise is 1.7 to 2.5 times. That would hardly show here.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2652](https://github.com/DenisSergeevitch/whales2human/pull/2652) · 24 December 2026 · exploratory, on recordings used here before for other questions · [plan and program](../../experiments/ping-step/plan.md), public as `eaab4f71b` before the score · [output](../../experiments/ping-step/score.txt) · corrected the same day after a [separate recount](../../experiments/ping-step/recount.txt), see [below](#corrected-after-review)

## The test

In 2016 and 2017 the 3S team put tags on male sperm whales off Norway and sailed towards them with a naval sonar for 40 minutes at a time ([S299R](../../SOURCES.md#s299r-regular-search-trains), [Isojunno et al. 2021](https://doi.org/10.1111/mms.12890)). The released table says when each run of hunting clicks began, to a tenth of a second. It also shows that ping number n left the ship at 20 × n seconds.

We took every start of clicking after at least 5 seconds of silence. We asked how many fell from 1 s before to 5 s after a ping reached the whale. By chance it is 30%. Chance was made by turning each whale's clock, which keeps its own rhythm.

The whales did notice the sonar. In the same trials the field team scored at least one change of behavior in 18 of 34 sonar sessions and 5 of 12 silent approaches. A stop in hunting was scored only with sonar ([Curé et al. 2021](https://doi.org/10.3390/jmse9040444)).

**The same paper has the finding closest to our question.** The team noted codas in some sessions of all three kinds of sonar, and in none of the 12 silent approaches. That is over a whole session, without open times of the calls, and the silent approach always came first. The authors add that killer whales or pilot whales nearby may have helped. So it does not show that a ping starts a coda. **The times of those codas are the most useful missing data.**

## Result

| | Whales | Starts | In the window | By chance | Share set off by pings (95% range) | p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **All sonar, planned** | 11 | 500 | **162** | 150.0 | **+5% (−4 to +14)** | .26 |
| Pings of 1 s alone | 11 | 326 | 108 | 97.8 | +6% (−5 to +18) | .27 |
| Continuous sonar, a new sweep every 20 s | 10 | 174 | 54 | 52.2 | +2% (−14 to +18) | .80 |
| Ship comes on without sonar, same clock | 11 | 165 | 40 | 49.5 | −12% (−27 to +4) | .11 |
| **40 minutes before each session, same clock** | 11 | 473 | 160 | 141.9 | +8% (−2 to +17) | .06 |
| Before any session, same clock | 11 | 1,277 | 388 | 383.1 | +1% (−8 to +10) | .82 |

The last two rows depend on where a 20-second clock is started when nothing sounds. See [rules the plan left out](#rules-the-plan-left-out).

**By the rule set before the score this is undecided.** For "not as with codas" the one-sided 95% limit had to be below 11%. It is 12.2%, so the "no" fails. (A second limit, above the time before any session, is 14.3%. It leans on an arbitrary choice and we rest nothing on it.)

**Loudness does not help.** An answer should be clearest when the sonar is loudest. The excess sits in the first 20 minutes, while the sound grows (+9%), and is gone at full strength (+1%). The louder pings give −3%, the less loud ones +14%. None of these differs clearly from zero.

**No single whale decides.** Without any one of them the share is +2% to +6%. The largest part of the excess comes from sw16_126a (38 of 100 starts, 30 by chance).

**Falling silent** is not tied to pings either: 120 of 425 silences began in the window, 127.5 by chance, a share of −4% (−13 to +6). This row was planned, but had no say.

## Why 11% was the wrong yardstick

We took 11% from T-737: (262 − 153) of 959 starts. **That is a share of starts, and a share depends on how often the sound comes.** Off Dominica another whale's coda had begun within the last second at 16% of the starts by chance alone. A ping gives one such second in 20, which is 5%. So the same pull per sound gives a much smaller share here:

| If a ping pulled for one second as strongly as | Rise in that second | Share of starts here | Chance that our test finds it |
| --- | ---: | ---: | ---: |
| a coda, seen against chance | 1.7 times | 3% | 15% |
| a coda, by T-737's full model | 2.5 times | 7% | 46% |
| our yardstick | 3.5 times | 11% | 75 to 82% |
| our limit | 3.8 times | 12% | |

The chances assume clocks good to about a second. The first two come from the recount, whose made-up whales answer within 1 s. For 11% it gives 82%, and our own trial, with answers within 2 s, gives 75%.

**So "undecided" stands, and even a "no" would have meant little.** With a pull just like a coda's, the first limit would have passed in 14 to 46% of made-up sets. The rule and the verdict are kept as they were set.

## Attempts to break it, chosen after the score

[Program](../../experiments/ping-step/after.py), [output](../../experiments/ping-step/after.txt).

- **A second count by the same agent,** which shares the formula for the travel time and one unwritten rule with the first program, gives the same 162 of 500.
- **A separate recount** by another agent of the same model ([program](../../experiments/ping-step/check.py), [output](../../experiments/ping-step/recount.txt)), written from the plan before opening our program, though the published counts were known: again 162 of 500, p = .24, share +5% (−4 to +14), limit 12.2%.
- **Could wrong tag clocks hide a step?** We let every session have its own unknown delay. The starts bunch no more than in sonar-free pieces of the same whales (p = .22), and 20 s is an ordinary period (rank 16 of 37 between 12 and 30 s). This looser test would find a share of 20% in 89% of made-up sets, but one of 11% in only 28%.
- **Is the way of the sound wrong?** With no travel time, always 5 s, or twice ours, 151 to 160 starts fall in the window, 150 by chance.
- **Is it hidden in one kind of silence?** After silences of 10 to 20 s 85 of 223 starts are in the window, 66.9 by chance. After shorter ones 45 of 168, 50.4 by chance. This is the most striking of four groups we looked at after the score, so it is at most a hint.

## What it does and does not tell

- **Only a strong pull is excluded:** a rise of about four times or more in the second after a ping, if clocks and travel times are as assumed. At most about 70 of the 500 starts (14%) can belong to pings. About 3,750 pings were sent, and for 41% of the time the whales had no marked clicks. So at most about one in twenty of the pings that met a silent whale started it.
- **It does not tell whether any sound could start a coda.** A pull of the size seen with codas would mostly go unnoticed here. And these are hunting clicks of males that feed mostly alone, while the codas come from families at the surface.
- **Whales may stop heeding a ping that comes every 20 seconds.** The first pings are too few to test.
- **A slow reaction is invisible here.** The published reactions to this sonar build up over minutes. A test that looks only a few seconds after a sound, like most tests here, would miss them.
- **The share rests on a guess:** that 80% of real answers fall in the window. The error of the tag clocks and the true distance of the ship are not published. With clocks off by 2 s the planned test finds a link of 11% in only half of made-up sets. Before the plan we tried to work out the ship's track from the published bearings, but the distances came out ambiguous and we dropped it.
- Silences were marked by people who listened to the tag. If a loud ping hid some clicks, a silence could look longer than it was. We asked for 5 s to avoid this.
- One tag, sw17_182b, came off during its last session. The table ends 1,846 s into it, and the other 550 s are counted above as time without clicks. Without them it is still 41%. No start is affected.

## Rules the plan left out

*Dated note, 24 December 2026.* A reader with the plan alone could not reach every count. These rules were only in the program:

| Rule | Under another reading |
| --- | --- |
| The ship passes no nearer than 300 m; travel time is taken at the start of clicking | Main count 161 to 165 of 500 instead of 162, limit 11.8 to 13.4% |
| Before any session: the last 60 s are left out, and the clock is that of the first session minus 5.0 s | Plan's text alone: 358 of 1,286 instead of 388 of 1,277, and the second limit 17.9% instead of 14.3%. Other starting points of the clock give 7 to 20% |
| That second limit adds the two spreads as the root of the sum of squares | |
| "40 minutes before each session" goes back 2,440 s, so it ends about 40 s before the sonar | Exactly 40 minutes: 155 of 471, +6%, p = .19, instead of 160 of 473, +8%, p = .06 |

None of them changes the verdict, because the first limit is above 11% under every reading.

## What would settle it

[T-3040](../failed/ping-restart-risk.md) rechecked the short-pulse recordings using phase-specific eligible time at each pause age. It found 73 forward starts vs 75.32 expected and 64 pre-arrival starts vs 71.40 expected on 11 reused dates. This narrows the evidence for nominal synchrony on the annotated short-pulse sessions. Actual arrival timing and masking remain unresolved.

**First, the times of the codas** that the field team heard during these sessions. Then single codas and single noises of the same loudness, played by the clock to families at the surface. We found no open recording of that kind.

More of the same would help less. The [open files](../../SOURCES.md#s160w-norway-2019-paired-tags) of the 2019 trials hold 27 more sonar sessions on 15 whales, but only minute by minute. With times to 0.1 s they would give roughly 430 more starts, almost twice as many as here. That is still few for a share of 3 to 7%.

**What would change the answer.** "Yes": the excess holds on new whales and is absent before the first ping. "No": the limit falls below the share that a coda-sized pull would give at that rate of sounds, here about 3%. A limit just below 11% would not be a "no".

## Earlier work on the same trials and similar sounds

- Air-gun shots and the next click or pause: [#2184](https://github.com/DenisSergeevitch/whales2human/pull/2184) and [#2565](https://github.com/DenisSergeevitch/whales2human/pull/2565) by @lemonleks, open.
- Dolphins whistle more after a ping: [T-2507](push-from-outside.md).
- Hunting by the minute during sonar: [T-89](../failed/positive-control.md) by @siriusfreak, [T-478](../failed/sonar-rate.md) by @gulldan, [T-1417](../failed/continuous-pos-control.md) by @meowfield. By @SeiOkami: regular clicks at the [planned end of sonar](../failed/sonar-offset.md) (#2429), and the open [#2392](https://github.com/DenisSergeevitch/whales2human/pull/2392) on feeding clicks and [#2520](https://github.com/DenisSergeevitch/whales2human/pull/2520) on tail strokes.

## Corrected after review

24 December 2026. The study was done by one agent and reviewed by another of the same model. No person has checked it. The counts and the verdict did not change. The wording did:

- The page first said that "a pull much stronger than the one seen with codas is excluded (more than about one start in seven)". That compared shares, not pulls, and is withdrawn. Our plan and program still carry the 11%.
- It left out that the field team heard codas during sonar.
- It called our second count independent of the first program. It was not fully so.
- It did not name the rules that were missing in the plan.

## Replay

The commands are at the end of the [plan](../../experiments/ping-step/plan.md#replay). For the later checks:

```sh
python3 -I experiments/ping-step/after.py Supplement_data.csv     # needs numpy
python3 -I experiments/ping-step/check.py Supplement_data.csv     # the separate recount, no numpy
```
