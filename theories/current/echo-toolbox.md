# T-4284 · An echo program that checks itself, and a way to measure ships that is not proven

27 December 2026 · @crimeacs with Claude Code · [#4284](https://github.com/DenisSergeevitch/whales2human/pull/4284) · [Plan](../../experiments/echo-toolbox/plan.md) · [Tables and replay](../../experiments/echo-toolbox/README.md) · [Program](../../experiments/echo-forensics/tool/README.md) · [How to use it](../../experiments/echo-forensics/how-to.md)

**A tool, no finding about whales.** The program of [T-3791](echo-forensics.md) left the known traps to the memory of its user. Now it checks them itself. It also brings together what we and others learned about echoes since, and what did not work.

## What is new

| Command | Question | What stands behind it |
| --- | --- | --- |
| **`check`** | Which calls of a collection have an echo of their own? | Same rules as T-3791. Finds 18 of its 19 calls again and adds two |
| **`mark`** | Is a click of a call only the echo of an earlier one? | Same rule as [T-4250](https://github.com/DenisSergeevitch/whales2human/pull/4250). Marks 431 of the 432 calls that the scored Python marks, after one repair (below) |
| `ear` | How far and how deep is a whale, from two echoes at a deep microphone? | The way of @Tenischev ([T-3251](measured-whales.md)) in Rust, 127 of its 128 minutes the same. It warns on landers, where the late copy is not the seabed ([T-4254](https://github.com/DenisSergeevitch/whales2human/pull/4254)) |
| `head` | Does something follow every click at one delay, as the head of a large whale would give? | Our own test, not in this repository: take it as our word. It cannot tell a head from the frame of a recorder |
| `ship` | How far is a loud ship? | **No verdict**, below |

`check` and `mark` hold only the seconds around each call in memory. On one recording of 716 MB that is 57 MB.

## The program against the Python that was scored

**`check`: passed.** Asked were 17 of the 19 calls and at most 2 new ones. It lost `s07_1275` and added `s07_1377` and `s07_1411`. T-3791 had listed both new ones under its second rule. All shared calls have the same delay to the millisecond. The controls are as the plan asked:

| Collection | Calls | Looks 4 s away | Under .01 | Share, at most 2% |
| --- | ---: | ---: | ---: | --- |
| Dominica clips | 430 | 295 | 4 | 1.36%, passed |
| Tag with depth meter | 89 | 80 | 0 | 0%, passed |
| Dominica tags of 2018 | 954 | 1,868 | 46 | 2.46%, failed, as before |

So no call of 2018 gets a word.

The result moves by a call or two because the draws are random and the old program cut the sound into pieces first. **Do not read one call at the edge as a finding.**

**`mark`: missed at first, passed after a repair.** The rules are in the [plan](../../experiments/echo-toolbox/plan.md), committed before the score, and did not change.

| 11,792 calls | Asked | First run | After the repair |
| --- | --- | ---: | ---: |
| Same yes or no | 98% | 99.0% | 99.98% |
| Marks of the Python found | 90% | **85%** | 99.8% |
| Our marks also in the Python | 90% | **87%** | 99.8% |
| Marked, Python 432 | within 5% | 422 | 432 |
| Marked with the distance moved, Python 257.5 | within 5% | 255.5 | 256.8 |

The cause was the filter. The Python uses one band-pass, and our program ran a high-pass and then a low-pass. That is not the same where the band is narrow, and most of the difference was in the recordings of Pearl and Hermes at 10 kHz. With the same filter all 273 marks there agree. The second run is on the same calls, so it shows that the repair is right and is not a fresh test. A new unit test holds the filter to scipy.

**With the distance moved by 30 or 45 ms the same rule still marks 257 calls, against 432.** That is an estimate of how many marks could come without an echo. It cannot say which of the 432 they are. So do not count marks, and look at each one.

## Ships: no verdict

The noise of a ship and its echoes off the seabed draw stripes in the sound, and their spacing tells the distance if the bearing is known. On the one ship we built this with, the error was 5 and 6%. Then we took four new ones:

| Ship | Legs heard | Error with the map | Flat seabed | Always 7.5 km |
| --- | --- | ---: | ---: | ---: |
| YM Uniform | 1 of 2, just | 51% | 43% | 20% |
| Paramount Hydra | 1 of 2 | 6% | 6% | 20% |
| Harbour Bridge | 0 of 2 | | | |
| Cscl Summer | 0 of 1 | | | |

Three ships had to be heard. Two were, and neither passed: the good one did as well with a flat seabed. Our rehearsal had taken every ship to be as clear as the first, and that was wrong. YM Uniform is at the edge: heard in the Python that was scored, just not heard in the Rust. The command stays in with this result in its text, so that nobody has to try the same again without knowing. It was not tried on whales.

## What this does not show

- That the rules are right. A program that repeats a rule proves the rule no more than before. `check` rests on T-3791 and `mark` on one recorded day of T-4250.
- For `mark`, 71 of 87 marked clicks of **known** origin were echoes. 118 more have no known origin. @abarsegov showed on 4250 that a planned robustness check of the gain over chance fails. So a mark is a reason to look, and no mark certifies nothing.
- The depth or distance of any whale from one echo alone.

## What would settle it

- **`mark`:** a second day with tracked whales. Under 80% echoes among marked clicks of known origin counts against it.
- **`ship`:** we do not plan more. Who tries should first show that a ship draws stripes at all.

Builds on [#3791](https://github.com/DenisSergeevitch/whales2human/pull/3791). Sources: sound of [S07](../../SOURCES.md#s07-wham-clips) and the collections of T-3791; [S470M](../../SOURCES.md#s470m-monterey-recordings), MBARI; ship places from [AIS](../../SOURCES.md#s3356a-ships-near-the-northeast-channel) of the U.S. Coast Guard by NOAA; [NOAA DEM](../../SOURCES.md#sdemall-noaa-seabed-mosaic); [World Ocean Atlas 2023](../../SOURCES.md#swoa23-world-ocean-atlas-2023).
