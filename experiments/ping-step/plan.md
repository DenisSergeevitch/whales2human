# Plan: do sperm whales begin to click in step with the pings of a sonar?

24 December 2026 · @NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [program](ping_step.py) · [counts](structure.txt) · [trial on made-up answers](check.txt)

**Exploratory. These recordings were used here before, for other questions.** No start of a click train had been set beside a ping when this plan was pushed.

## Question

A tagged sperm whale off Dominica often starts a coda (a short pattern of clicks used as a call) in the second after another whale starts one: 262 of 959 starts, where chance gives 153 ([T-737](../../theories/current/wearer-join.md)). So **about 11% of its starts are set off by, or tied to, the other's start.** Nobody knows why. Two explanations differ:

- **Any sound will do.** A sudden sound makes a whale that is about to click start now.
- **It takes a coda**, or the company and mood in which codas are made.

Watching whales cannot separate them, because whales choose when to call. A machine does not. In 2016 and 2017 people off Norway played naval sonar to tagged sperm whales: one ping every 20 seconds for 40 minutes, by the clock. **If any sudden sound can start a whale's clicking, starts of clicking should crowd in the seconds after a ping.**

**The sound** is a ping. **The caller** is a ship. **The listener** is the tagged whale. **Prediction time** is the arrival of the ping. **The act** is the first click after at least 5 s of silence. **Horizon:** 5 s. **The unit** is the whale.

## Closest results

- **[T-737](../../theories/current/wearer-join.md)**: the coda result above. Free whales only.
- **[#2184](https://github.com/DenisSergeevitch/whales2human/pull/2184), [#2565](https://github.com/DenisSergeevitch/whales2human/pull/2565)** (open): do hunting whales shift the next click or pause after an air-gun shot? Remote recorders, unknown whales. Here the whale wears the tag, and we ask about starts.
- **[T-89](../../theories/failed/positive-control.md), [T-1417](../../theories/failed/continuous-pos-control.md), [T-478](../../theories/failed/sonar-offset.md)**: hunting by the minute during the same or similar sessions. None looked at single pings.
- **[#2507](https://github.com/DenisSergeevitch/whales2human/pull/2507)** (open): dolphins whistle more after a ping.
- **The source** ([Isojunno et al. 2021](https://doi.org/10.1111/mms.12890)) found no change of click pace with sonar. It did not ask about the timing of single pings.

**Do these whales notice the sonar?** Yes, by a published reading of the same trials: hunting stopped in some sessions of all three kinds of sonar and in none of the ship's 12 silent approaches. At least one change of behavior was scored in 18 of 34 sonar sessions and 5 of 12 silent ones ([Curé et al. 2021](https://doi.org/10.3390/jmse9040444)). So the sound is a real cause, though a modest one.

## Data

[S299R](../../SOURCES.md#s299r-regular-search-trains): `Supplement_data.csv` by Isojunno and the 3S field teams, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`. No licence stated, so link only. One row for each click train or buzz (the rapid clicks before a catch): start and length to 0.1 s, marked by hand from the tag's sound.

**When did the pings sound?** The table gives, for each row, the time since the session began and the sonar's source level. The level rose by 1 dB with each ping for 20 minutes. In all 34 sessions with such rows, every value fits "ping number n leaves the ship at 20 × n seconds". The loudness received also changes between two rows exactly when that clock says a ping came between them (178 of 178 neighbouring rows in pulsed sessions of near whales). So the ship's schedule is known on the table's clock.

**Not known:** how far the tag's clock is off, and the exact distance of the ship. We take the design of the trials: start 7.4 km away, 4.1 m/s towards the whale, sound at 1,480 m/s. The ping then needs 5.0 s at first, 0.2 s after half an hour and 1.6 s at the end.

| Sessions, 40 minutes each | Sessions | Whales | Starts | |
| --- | ---: | ---: | ---: | --- |
| Pulsed sonar, 1 s of sound every 20 s | 20 | 11 | 326 | scored |
| Continuous sonar, a new 19 s sweep every 20 s | 11 | 10 | 174 | scored |
| Ship comes on without sonar | 11 | 11 | 165 | condition |
| Before the first session | | 11 | 1,277 | comparison |
| Two second whales, tens of km from the ship | 4 | 2 | | left out: way of the sound unknown, only printed |

Sixteen whales have such sessions in the study. sw17_179a is not in this table. sw16_131a has only the silent approach. sw16_134a has none here. sw16_126a's silent approach and second continuous session have no rows.

**How much of the data meets the question?** In the scored sessions the whales had no marked clicks for 41% of the time. Only pings that meet such a silence can start clicking.

## Method

1. Drop repeated rows. A **silence** is 5 s or more between the end of one row and the start of the next. A **start** is a click train of at least 1 s after a silence. (Rows shorter than 1 s are markers behind buzzes.) Buzzes that follow a silence are not starts.
2. **Lag** = start − session begin − way of the sound, counted from the last ping that had arrived, 0 to 20 s. Starts before the first arrival or more than 2,420 s after it are left out.
3. **In step** = a lag from 1 s before to 5 s after an arrival. The second before allows for clock errors. By chance 30% of starts fall there.
4. **Chance:** turn the clock of each whale by a random amount, the same for all its sessions, 20,000 times. This keeps its own rhythm. p is two-sided.
5. **Share set off by pings** = (share in the window − 0.30) ÷ (0.80 − 0.30). We count on 80% of real answers falling in the window. The 95% range uses the spread between whales or the spread of a coin, whichever is larger, with Student's t for whales − 1.

## Decision

| Finding | Words |
| --- | --- |
| p ≤ .05, share above 0, the share of the 1 s pings alone at least half as large, and no such excess (p ≤ .05) in the ship's silent approaches | **In step.** A plain sound can start a whale's clicking |
| p ≤ .05, share below 0 | **Avoided** |
| p > .05 and the one-sided 95% limit of the share is below 0.11, also after subtracting the same share from before the first session | **Not as with codas.** One start in nine, as with codas, is excluded |
| Anything else | **Undecided** |

## Can the test say yes and no?

500 made-up sets each, as many starts per whale and kind of session as in truth. All rows are in [check.txt](check.txt).

| Made-up case | In step | Not as with codas | Avoided | Undecided |
| --- | ---: | ---: | ---: | ---: |
| No answer | 3% | 62% | 1% | 34% |
| **11% of starts, as with codas**, within 2 s, clock and way off by 1 s | **75%** | 0% | 0% | 24% |
| The same, both off by 0.3 s | 89% | 0% | 0% | 11% |
| The same, clock off by 2 s | 48% | 3% | 0% | 49% |
| 11%, only after the 1 s pings | 45% | 5% | 0% | 50% |
| 20% of starts | 98% | 0% | 0% | 2% |
| 20%, clock off by 2 s | 78% | 0% | 0% | 22% |
| 5% of starts | 23% | 15% | 0% | 61% |
| **Real starts without any ping**, own rhythm kept | 3% | 53% | 2% | 42% |
| **Fault:** a start under a ping is written down at its end | 2% | 53% | 2% | 43% |
| **Fault:** pings hide clicks and leave false silences of 1 to 2.5 s, *if these counted* | **98%** | 0% | 0% | 2% |
| **Fault:** 30% of marks sit on the edges of 20 s screens | 0% | 16% | 14% | 70% |

- **False yes: 2 to 3%.** A real link of the size found with codas is found in 75% of sets, if the clocks are good to about a second.
- **The fault that matters** is a ping that hides a click or two, so that the person who marks sees a silence that never was. That is why a silence must last 5 s. The program prints 3 s and 10 s too.
- **Changed on made-up data only:** the first version scored pulsed sessions alone. It found 11% in only 63% of sets, so the continuous sessions were added. The comparison with the time before was added because marks on screen edges could hide a real answer.

## Rows that will all be printed, none of which decides

Each whale, and the test without it; 40 minutes before each session on the same clock (**mirror in time**: no pings yet, so no step); continuous alone; medium and loud pings; first and last 20 minutes; silences of 3 s and 10 s; **falling silent** instead of starting, with sonar and without; starts in each of the 20 seconds; the window moved second by second; the two far whales.

## What had been seen

Counts of starts and stops per session. Seconds with and without clicks. Source level and received loudness against the ping clock. Starts *before the first session* against 20 s clocks. A dozen rows of one whale's sessions, with their times, while reading the format. The published papers. No lag between a ping and a start or stop was computed.

## What this cannot show

- Pings are not codas. "Not as with codas" would mean that a loud plain sound does not start *hunting clicks* of *males* off Norway. Codas are made by families at the surface in the tropics.
- Pings come every 20 s for 40 minutes. Whales may stop heeding them. The first pings alone are too few to test.
- With a ping every 20 s, "15 s after" and "5 s before the next" are the same moment.
- Slow answers, over minutes, are invisible here. The published reactions are of that kind.
- If a tag's clock is off by several seconds in its own way, a real step would be blurred.

## Replay

```sh
curl -LO https://raw.githubusercontent.com/Saana-I/MaskingIndicators/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv
python3 -I experiments/ping-step/ping_step.py Supplement_data.csv structure
python3 -I experiments/ping-step/ping_step.py Supplement_data.csv check
python3 -I experiments/ping-step/ping_step.py Supplement_data.csv score
```

Needs numpy (2.5.5 used). About a second, a minute and a few seconds.
