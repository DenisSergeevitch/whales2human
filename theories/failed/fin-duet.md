# T-2754 · Do singing fin whales time their notes to each other? Undecided, and the cause of a small link is unknown

**The planned test is undecided.** Male fin whales sing one low note about every 15 to 35 seconds, for hours. We asked whether a listener sings his next note earlier or later when a neighbour's note reaches him. His next note moved by up to 0.12 s, depending on where in his interval the other note fell. That is more than chance (p = .001) but less than the 0.15 s our plan asks for a yes.

**We do not know what makes this small link.** Two causes together would give the same planned result: a small reaction of about 0.15 s, and notes lost by the automatic finder. Only one check speaks against a reaction as the whole cause, and we chose it after the score. Between singers 12 to 40 km apart the link is stronger at the moment the other whale *sings* (0.19 s) than when the note *arrives* 8 to 27 s later (0.11 s). Nobody can react to a note he has not heard yet.

**How large a reaction could hide here?** We asked this after the score too. If all singers shifted each next note by up to 0.3 s, 1 to 2% of an interval, the link would have been stronger than the real one in 94 to 99% of made-up worlds. The planned rule itself said yes in only 15 of 30 such worlds. A smaller shift, or one that differs from whale to whale, stays possible.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2754](https://github.com/DenisSergeevitch/whales2human/pull/2754) · 24 December 2026, [corrected on 25 December](#changed-after-review) · new track · [plan, public before the score](../../experiments/fin-duet/plan.md) · [score](../../experiments/fin-duet/score.txt) · nobody here has listened to the sounds

## The planned test

US Navy recorders on the sea floor off Kauai place each note, so we know who sang, where, and when the note reached the other singer. The table is by Guazzo (2025), [S2754F](../../SOURCES.md#s2754f-fin-whale-notes-off-kauai), described by [Helble and others (2025)](https://doi.org/10.3389/fmars.2025.1642598).

For each interval we compare its length with the singer's usual one, and ask whether the difference depends on where in the interval the neighbour's note arrived. The "pull" is the largest shift, in seconds. For chance, each singer's track is moved in time by its own random amount, 999 times.

The usual length is the middle value of nearby intervals **before and after**. So this test describes the song. It is not a forecast from what was known when the note arrived. It also shrinks a real shift to about two thirds, because the intervals around are shifted too.

| | Seen | Needed for yes | Needed for no |
| --- | ---: | ---: | ---: |
| Pull | 0.124 s | 0.15 or more | |
| p of the pull | .001 | .01 or less | above .01 |
| Upper bound of the pull | 0.176 s | | below 0.20 |
| p without the day that carries most (28 January 2023; pull 0.108 s) | .003 | .05 or less | |
| p of the second look, pair by pair | .001 | | above .05 |

With the link cut the pull is 0.035 s in the middle world and 0.091 s at the 99% point. The fourth condition for a yes, against lost notes, was not run by the program because the pull was too small. It would have failed: worlds with twice the measured loss pull as hard in 21% of cases.

**How much data.** 9,803 cases from 9,217 different intervals. An interval counts once for each neighbour heard in it. That is about one in nine of the 83,015 usable intervals. They come from 133 of 313 tracks, in 104 pairs on 46 days. With the link cut about 10,170 cases were due. Twelve of the 116 pairs that overlap gave no usable case.

**A track is not a whale.** It is one whale singing without a gap over 40 minutes. The same whale may have several, and Helble and others say they do not know how often one comes back.

The mean shift by sixth of the interval was -0.07, -0.14, -0.08, +0.10, +0.07 and +0.15 s. A note heard early goes with a slightly shorter interval, one heard late with a slightly longer one.

**Second look.** In the 2 to 14 s after an arrival, the notes of single pairs fall less evenly than chance (p = .001). Our measure of unevenness is 1,428, against 1,061 on average with the link cut. It is not a number of notes; [the formula is below](#a-rule-missing-from-the-plan). Over all pairs, 1,999 notes came 4 to 6 s after an arrival where 2,247 were due. One whale counted as two, or notes lost by the finder, can do this as well as whales in step. We did not test it further.

### Planned rows that do not decide

| Row | Cases | Pull | p |
| --- | ---: | ---: | ---: |
| Singers 3 to 6 km apart | 3,483 | 0.152 s | .015 |
| 6 to 12 km | 1,370 | 0.188 s | .10 |
| 12 to 40 km | 4,956 | 0.109 s | .05 |
| Note arrives one interval later | 9,605 | 0.029 s | .74 |
| Note arrived one interval earlier | 10,065 | 0.029 s | .60 |
| Season 2017-2018 | 2,610 | 0.194 s | .01 |
| 2018-2019 | 216 | 0.223 s | .61 |
| 2019-2020 | 1,374 | 0.103 s | .36 |
| 2020-2021 | 411 | 0.069 s | .82 |
| 2021-2022 | 3,281 | 0.168 s | .005 |
| 2022-2023 | 1,911 | 0.239 s | .035 |

Every row reads "undecided" under the rule. The two mirror rows, with notes one interval too late or too early, show nothing. On their own they would favour a reaction.

## Checks chosen after the score

None of these changes the verdict. "Lost as measured" means that the made-up finder misses notes near another whale's note as often as the real one seems to.

**1. Time turned round.** A reaction runs forward only. Lost notes have no direction: a note is lost if it is close to another, before or after. We [wrote down the reading](../../experiments/fin-duet/after.py) before looking at the real backward value, after 60 made-up worlds of each kind ([their output](../../experiments/fin-duet/after-60.txt), made again on 25 December).

| | Forward | Backward | Difference | Worlds that pull as hard as the real tracks | Worlds with a difference as small |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Real tracks** | **0.124 s** | **0.097 s** | **+0.026 s** | | |
| No link | 0.038 | 0.040 | 0.00 | 0.3% | 85% |
| Notes lost as measured | 0.055 | 0.054 | 0.00 | 1.8% | 74% |
| Twice that loss | 0.092 | 0.093 | 0.00 | 21% | 69% |
| 3 times | 0.142 | 0.137 | 0.00 | 60% | 62% |
| Reaction up to 0.2 s | 0.123 | 0.046 | +0.08 | 50% | 8% |
| Reaction up to 0.3 s | 0.186 | 0.056 | +0.13 | 99% | 1% |
| **Reaction up to 0.15 s, and notes lost as measured** | 0.115 | 0.063 | +0.05 | **39%** | **27%** |
| **Reaction up to 0.15 s, and twice that loss** | 0.152 | 0.109 | +0.04 | **70%** | **37%** |
| Each whale has its own favourite place, up to 1 s | 0.091 | 0.049 | +0.04 | 24% | 43% |

By its own reading this check is open. The last three rows come from the review. They show why it cannot rule out a small reaction hidden under lost notes.

**2. Another travel time for the sound.** We gave the sound 12 different travel times, in three groups of distance. Close singers show about the same pull whatever the travel time, because it is only a few seconds. Far ones tell more:

| Singers 12 to 40 km apart | Pull when the other sings | Pull when it arrives | Worlds as strong as the real one when he sings |
| --- | ---: | ---: | ---: |
| **Real tracks** | **0.186 s** | **0.109 s** | |
| Notes lost as measured | 0.059 | 0.062 | 0% |
| Twice that loss | 0.091 | 0.082 | 2% |
| 3 times | 0.119 | 0.115 | 15% |
| Reaction up to 0.2 s | 0.051 | 0.126 | 0% |
| Reaction up to 0.15 s, and notes lost as measured | 0.065 | 0.102 | 0% |
| Reaction up to 0.15 s, and twice that loss | 0.079 | 0.123 | 1% |
| Own favourite place, up to 1 s | 0.070 | 0.118 | 0% |

So something links the two songs before the sound can arrive. Notes that meet at a recorder between the whales are a possible, unproven reason. A smaller reaction beside it is not excluded.

We picked this cell among 36 after seeing them all, so its size is flattered. The choice among the 12 travel times does not explain it: with the link cut, the strongest of the 12 passes 0.148 s in only 1% of worlds (p = .005). It is 0.160 s without the pair that carries most and 0.159 s without such a day.

**3. Who carries it.** Without any one pair the pull of the planned test stays between 0.108 and 0.132 s, and without any one track at 0.108 s or more. Without the five pairs that carry most it is 0.083 s. Of 69 pairs with 30 cases or more, 51 lean the way of the others. So the link is broad and not the work of one odd pair.

## Earlier work

| Study | Whales | What they say |
| --- | --- | --- |
| [McDonald, Hildebrand and Webb (1995)](https://doi.org/10.1121/1.413565) | Three fin whales some kilometres apart, Northeast Pacific | They took turns. In 467 calls "there are only six occasions when a whale called twice without an intervening countercall" |
| [Soule and Wilcock (2013)](https://doi.org/10.1121/1.4774275) | Tracks in the same region | A pattern of 24 and 13 s is suggested to be two whales travelling together |
| [Wiggins and Hildebrand (2020)](https://doi.org/10.1111/mms.12680) | Two fin whales off Alaska, another call type (40 Hz) | A call "does not seem to be in response to the arrival of a call from the other animal" |
| [Zhu and Wen (2024)](https://doi.org/10.1121/10.0025776) | Near Wake Island | Two note types come from two whales, and one type always leads |
| [Helble and others (2025)](https://doi.org/10.3389/fmars.2025.1642598) | The singers used here | Whales singing at the same time "did not seem to alter their song pattern based on the other's notes" |

So taking turns has been reported for fin whales elsewhere. Our result is about singers off Kauai only. The plan left out the 1995 and 2020 papers. It stays as it was, and we name the gap here. We read 1995, 2020 and 2025 as extracts through a page reader, 2013 and 2024 as abstracts.

A sister test at the same place, on [minke whales](../current/boing-answer.md), was undecided too.

## Who checked it

- A [second program](../../experiments/fin-duet/check.py) by the same agent and a [third](../../experiments/fin-duet/check2.py) by a reviewing agent of the same model, both written from the text of the plan, give the same 9,803 cases and the same pull ([output](../../experiments/fin-duet/check.txt)). The third also gives the same chance level and upper bound.
- On the pull request [@siriusfreak reports](https://github.com/DenisSergeevitch/whales2human/pull/2754#issuecomment-8048457461) a separate count from a fresh download: the same cases, the same pull, the same verdict.
- We know of no person who has checked the reading by hand.

## Limits

- The finder is automatic. The open table lacks track numbers and note types, so we rebuilt the tracks: 313 of the 331 published.
- Our model of lost notes is simple. The true pattern of loss between two singers is unknown, and that is the main gap.
- Slower answers were not tested: a change of pattern, a pause, or falling silent when another comes near.
- This is another species. It says nothing direct about sperm whales.

**What would settle it:** the sound itself, or the finder's list of notes at each single recorder, for the far pairs. Then one can see which notes were missed because two met. Another cut-off on this table would not help.

## Changed after review

25 December 2026. The verdict and all planned numbers are the same. An agent of the same model reviewed the study, and @DenisSergeevitch and @siriusfreak commented on the pull request.

- **Title and reading.** The first version said "a small link that no reaction explains" and "we do not read it as a reaction". That was too strong, as @DenisSergeevitch wrote. He also missed worlds with a reaction and lost notes together. The reviewing agent ran them, and they give the planned result and the time-reversal result.
- **The 0.3 s** stood in the title like a result of the plan. It comes from worlds run after the score (@DenisSergeevitch). The range is now 94 to 99%: any direction of the shift, without and with lost notes.
- **Usual length.** The page now says that it uses later intervals (@siriusfreak, @DenisSergeevitch).
- **Counts.** 9,803 are cases, not intervals, and one in nine, not one in eight. Tracks were called singers.
- **Earlier work** and the rule below were missing. So were the commands for the made-up trials and the output of the second program on the real tracks (@DenisSergeevitch).

### A rule missing from the plan

The plan names the second look but not its formula, which stood only in the [program](../../experiments/fin-duet/duet.py) (public with the plan). For each listener and neighbour, count the listener's notes in six steps of 2 s, from 2 to 14 s after an arrival. The due counts have the shape found in the moved tables and the same total. The measure is the sum of (seen - due)² / due over all steps and pairs. Three constants: listener and neighbour with fewer than 20 such notes are left out; 0.5 is added to each step of the summed moved counts; arrivals less than 14 s before the end of the listener's track are left out. The verdict does not depend on this, because the p of the pull alone blocks a "no".

## Replay

Python 3.11 or later with numpy. `fetch` reads the table through OBIS. Its checksum is in [inputs.sha256](../../experiments/fin-duet/inputs.sha256). Fixed seeds, no manual steps. All commands and expected results are in the [experiments guide](../../experiments/README.md#fin-whales-and-a-neighbours-note): 2 minutes for the score, about an hour for all checks, and about 90 minutes more for the [made-up trials](../../experiments/fin-duet/made-up.txt) of the plan.
