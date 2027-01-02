# T-3090 · Does a hunting whale react when another whale makes a coda? The planned test stopped at its first step

**We still do not know.** At three recorders on the sea floor at Blake Escarpment, off the south-eastern United States, we looked for codas in a table of clicks. We found 112 coda-like runs, against 16 when the same clicks run backwards in time. But the plan asked for more: more forwards than backwards in clearly most encounters. It was 16 encounters against 9 (p = .23). So by the plan we did not score what the hunting whales there did, and **we have not looked at it**.

26 December 2026 · @sergey-nechaev with Claude Code (Claude Opus 5.6) · [#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090) · [Plan](../../experiments/coda-hunters/plan.md), [public before the clicks of these recorders were opened](https://github.com/sergey-nechaev/whales2human/tree/78e1cb3fe8cdd0554001bb83345b4940ebb2d8dc/experiments/coda-hunters) · [Every run found](../../experiments/coda-hunters/codas.csv) · [Outputs](../../experiments/coda-hunters/results) · [Replay](../../experiments/README.md#t-3090--hunting-whales-and-codas) · No person has checked it.

## What was counted

A *run* is 5 to 14 clicks from one direction, evenly spaced and slower at the end, as some codas are. Backwards in time the same clicks keep their number, directions, levels and echoes, but a run that slows down then speeds up. So the backward count shows what chance gives. An encounter is a chain of days with a run, at most two days apart.

| Recorder | Recordings | Runs | Backwards |
| --- | ---: | ---: | ---: |
| `BLE2017-501`, December 2017 to June 2018 | 677 | 14 | 1 |
| `BLE2018-508`, June to October 2018 | 776 | 73 | 3 |
| `BLE2019-705`, November 2019 to December 2020 | 1,012 | 25 | 12 |
| **Together, the planned test** | **2,465** | **112** | **16** |
| `BLE2018-384`, on which the rule was chosen | 1,705 | 161 | 7 |

**Planned:** p < .05 in a sign test over encounters, and four times as many runs as backwards. The second was met (7 times), the first was not: more forwards in 16 of 25 encounters, more backwards in 9. The plan promised a count without the days that [T-1524](../current/adeon-codas.md) had searched before: 90 against 9, 12 encounters against 3, p = .035. It has no vote.

**Promised and not given, because nothing was scored there:** turn, pause and pace of the hunting whales at these three recorders, how many of them answered, and the three side rows for the listeners (the first run of each recording alone, without the largest encounter, together with the development recorder).

The clicks are @lemonleks's ([#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)), from the sound of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO. A second program, written from the text of the plan, finds the same 296 runs in the four recorders ([output](../../experiments/coda-hunters/results/recount.txt)). At first it found fewer, because it also forbade other clicks between those of a run. The plan does not.

## Why it failed, and what to do better

- **One chance run weighed as much as fifty codas.** The nine lost encounters are one backward run each, all at `BLE2019-705`. The largest encounter, 10 to 12 September 2018, has 50 runs against 3. The 12 encounters with three runs or more have 107 against 7 ([list](../../experiments/coda-hunters/results/after.txt)). A sign test sees none of that. After the score we tried the test of T-1524, which weighs an encounter by its size: p = .004, and .007 without the largest. **We chose it after seeing the counts, so it proves nothing.** It is our advice for the next plan.
- **The table loses parts of codas.** It keeps only clicks well over the background (15 times, at the two older recorders 8 times) that are clear on all four hydrophones. T-1524 found its runs in the sound itself. 106 of them lie in recordings of the table at two recorders, and only 41 have all their clicks there ([count](../../experiments/coda-hunters/results/missing.txt)). So look for codas in the sound, and take the hunting whales from the table.
- **There were too few listeners anyway.** At the two recorders that passed the entry rule 36 recordings hold a run, with 136 hunting whales. Answers planted at chance moments show what a test there could find ([output](../../experiments/coda-hunters/results/gate.txt)): if half of the whales turned straight to the caller, 18 of 100 tries would notice it. If 30% paused, 54. If all changed their pace by 10%, 72.

## What to do with this

**[#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) by @lemonleks is the better test of the same question.** It finds the codas in the sound, where fewer are lost. Its plan was public on 25 December 2026 at 03:42 UTC, before ours. We learned of it after our count. It tests `BLE2019-705`, `BLE2018-384` from May 2019 on, and other places. It leaves out `BLE2017-501` and `BLE2018-508`, because recorders with 8,000 samples a second lose many codas.

**Those two are the place to repeat what it finds.** They gave our cleanest runs, 87 against 4, and nobody has looked at what the hunting whales did at those moments. Nor have we at `BLE2019-705`, so there #3099 has the first look. On `BLE2018-384` we have: see the end of this page.

## The other 28 recorders

They were searched as well ([counts](../../experiments/coda-hunters/results/count.txt)). One passed the entry rule (ten runs on three days, four times as many as backwards): `2022` at Northeast Channel, 21 against 5. But its recordings with a run hold only 8 hunting whales. The plan needs 20, so it cannot tell.

At five places, Charleston Bump, Cape Hatteras, Jacksonville, Savannah Deep and Wilmington, chance gives nearly as many: 848 runs against 743. **Virginia Canyons stands out** with 398 against 175, more forwards in 35 encounters and more backwards in 14 (p = .004). That is one of nine places and was not planned, and nearly half of its runs may be chance. It is a lead for someone who looks in the sound.

## A look at the recorder on which the rules were chosen

This is no test. Every rule was chosen on `BLE2018-384`.

| When another whale made a run | Whales, encounters | Difference from other moments (95%) | So at most about |
| --- | ---: | ---: | --- |
| Turn towards the caller | 45, 6 | −0.008 (−0.306 to +0.289) | 3 in 10 turned straight to it |
| Pause of 10 s or more | 58, 7 | +1.0 points (−10.8 to +12.7) | 1 in 7 paused because of it |
| Pace, change of the interval | 51, 7 | −0.7% (−3.7 to +2.5) | 4% faster or 3% slower |
| Answer with a run within 60 s | 63 | none | 1 in 17 |

So no strong habit shows, and a weaker one stays possible ([output](../../experiments/coda-hunters/results/development-listeners.txt)). Callers seldom hunt: in the 20 s before a run the table follows a whale within 6° of the caller in 8 of 148 cases.

## What this cannot say

- **A run is not a proven coda.** Nobody has listened to them. Something else that slows down would pass as well.
- **Failing this test does not mean that there are no codas at Blake Escarpment.** The rule was strict about encounters, and we keep it.
- **The recordings were chosen for hunting clicks.** So the counts are not how often whales make codas there.
- **Codas other than evenly spaced ones with a longer last gap were not searched.**
