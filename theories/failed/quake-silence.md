# T-2694 · Do sperm whales click less after an earthquake is heard under water?

**No sign of it.** In the five minutes after 18 earthquakes, recorders off Hawaii Island and in the Mariana Islands caught 1.20 times the clicks per second they caught after made-up times, each compared with the five minutes before (95% interval 0.90 to 1.61). By the rule fixed before the count, **a halving of the recorded clicks is excluded**.

**We do not claim that whales clicked more.** The range includes "no change", and part of the 1.20 may come from changes in the noise and from one recorder that seems to have failed in the rumble. With the noise taken out it is 1.10 (0.91 to 1.32).

**This does not show that whales ignore sudden sounds.** An earthquake is a rumble mostly below 100 Hz, where the toothed whales tested so far hear badly. Our whales may hardly have heard it. Nor does it rule out a reaction as large as the published one to sonar and killer whale sounds: there the time in intense hunting fell by about half, which is not the same as clicks per second. It says nothing about calls.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2694](https://github.com/DenisSergeevitch/whales2human/pull/2694) · 24 December 2026 · [plan, public before the count](../../experiments/quake-silence/plan.md) · [output](../../experiments/quake-silence/score.txt) · [replay](../../experiments/README.md#clicks-after-an-earthquake) · corrected after a review by a second agent, [see below](#what-the-review-changed) · no person has listened to the sound or checked the study

## Why earthquakes

Most evidence here is about things that happen together, and a whale's own state can always be the hidden cause. Nobody chose the moment of an earthquake. If clicks change after one and not after made-up times, the earthquake did it. So it is a fair test of whether one recorder on the sea floor would notice whales reacting to a sudden sound.

## Result

Clicks are short sounds at 2 to 4.7 kHz, well above the rumble. For each time we compare the five minutes after with the five minutes before. Made-up times are the same clock time on other days in the same recording series (one recorder at one place, for months), put through the same steps.

| | Earthquake days | Made-up days | Clicks per second, against made-up times | p | Reading |
| --- | ---: | ---: | ---: | ---: | --- |
| **All heard, 5 minutes, decides** | 18 | 65 | **1.20** (0.90 to 1.61) | .27 | **halving excluded** |
| The strong ones, 5 minutes | 10 | 65 | 1.23 (0.89 to 1.74) | .36 | halving excluded |
| All heard, first minute | 18 | 55 | 1.28 (0.83 to 1.85) | .19 | halving excluded |

In brackets is the 95% interval. p is how often dealing out the word "earthquake" by chance gives a gap this big. "Strong" means loud at 50 to 500 Hz, where toothed whales hear better than below 100 Hz.

Clicks fell to less than half after 2 of the 18 earthquakes and after 11 of the 71 made-up times. Whales stop clicking on their own about that often.

**The final comparison is by region, not earthquake by earthquake.** After all the steps only 8 of the 71 made-up times belong to one of the 18 earthquakes, and 40 come from recording series that gave no earthquake. Compared only inside the same series the answer holds: 1.16 (0.88 to 1.55), 15 against 31 days.

## From 1,517 earthquakes to 18

| Step | Earthquakes | Made-up times |
| --- | ---: | ---: |
| On the list by size and distance, none in the 2 hours before | 1,517 | 1,943 |
| Something like clicks in four short looks before | 203 | 290 |
| Enough sound recorded around the time | 152 | 238 |
| Low rumble 20 dB over the sea noise (made-up: none) | 59 | 231 |
| Whales clicking steadily in the 5 minutes before | **18** | 71 |

So the answer is about 1% of the earthquakes on the list, 13 off Hawaii and 5 in the Marianas.

## Could the test have seen a reaction?

On made-up times alone, with an effect planted, before the count:

| Planted | Found, all 18 | Found, strong 10 |
| --- | ---: | ---: |
| nothing (false yes) | 2.8% | 3.5% |
| a third fewer clicks, as when a ship comes near | 55% | 29% |
| half of all counted sounds | 98% | 81% |
| silence after 4 in 10 earthquakes | 94% | 68% |

**The two figures for a half are too high.** They hold only if every counted sound is a sperm whale click. Other short sounds would stay when whales fall silent. Where no steady row was found, the program still counted 0.10 to 0.17 sounds a second on average. If that many stay, we find a halving less often ([program](../../experiments/quake-silence/later.py), [output](../../experiments/quake-silence/later.txt), after the count):

| Other sounds that stay, per second | A halving is measured as | Found, all 18 | Found, strong 10 | "Halving excluded", wrongly, all / strong |
| ---: | ---: | ---: | ---: | ---: |
| 0.1 | 0.61 | 88% | 58% | 12% / 22% |
| 0.2 | 0.66 | 72% | 44% | 28% / 36% |

Our ranges begin at 0.90 and 0.89, above 0.66 too. So the verdict stands, but the strong earthquakes support it less firmly.

**On average the rumble does not hide clicks.** Real clicks put into 22 other earthquakes were found 1.03 to 1.04 times as often as in the calm before. Single cases differ: in 2 of the 22 fewer than half were found (0.39 in a strong one, none in a weaker one, where only one had been counted before). In the loudest one the count nearly doubled (1.91). The clicks were added to the finished recording, so this test cannot show a recorder that fails in the rumble.

## Trying to break it

Chosen after the count ([program](../../experiments/quake-silence/check.py), [output](../../experiments/quake-silence/check.txt)). The first two points come from the review ([program](../../experiments/quake-silence/verify.py), [output](../../experiments/quake-silence/verify.txt)).

- **One recorder seems to have failed.** Saipan, 28 August 2018, the loudest of the 18. While the rumble was loud, the noise at 2 to 4.7 kHz sank by 10 to 20 dB for about 95 seconds. A rumble cannot make the sea quieter, so the recorder was probably pushed past its limit. The rise counted there (2.46 against 1.51 clicks a second) cannot be trusted. Without this day: 1.18 (0.87 to 1.58), the strong ones 1.18 (0.82 to 1.70). The planned score keeps it.
- **Noise moves the count.** The program counts sounds that stand out from the noise of the moment. Where the noise fell, it counted more: correlation −0.82 for the 18 earthquakes, −0.61 for made-up times. On 30 November 2015 the noise rose by 4.6 dB and clicks fell from 1.73 to 0.38 a second. On 31 March 2019 it fell by 2.6 dB and clicks rose from 1.00 to 2.67. With this taken out the answer is 1.10 (0.91 to 1.32), and 1.09 (0.91 to 1.32) with only the times whose noise moved by less than 1.5 dB (14 against 57 days).
- **Other ways to count.** Only loud clicks 1.20, only clicks inside a steady row 1.18, a second click finder that shares no code with the first 1.31 (0.95 to 1.91). None of the three shows a fall. The second finder even gives a rise with p .042, and 1.46 (0.94 to 2.27) with p .024 for the strong ones. We do not claim it: it was chosen after the count, it is one of about thirty numbers, both ranges include 1, and noise and the failed recorder may push the same way.
- **One strict limit for all ten minutes,** so that noise cannot move it (second agent): 1.07 (0.81 to 1.40). It leaves half of the earthquakes with under 0.1 sounds a second. Only 3 earthquake days keep 0.3 a second before. They alone give a fall, 0.79 (0.65 to 0.95), p .43: too few to read.
- **Leaving out any one day:** 1.14 to 1.30.
- **Louder earthquakes** did not change clicks more (rank correlation −0.02).
- **Doubtful starts.** Two rumbles began too early or too late for their distance (15 August 2014, 1 September 2016). Without them 1.24.
- **The interval is a little too narrow.** In made-up trials it held the true value in 91% of cases, not 95%. The lower end is far enough from a half that this does not matter for the verdict.
- **A separate recount** from the tables gives the same 18 days and 1.20 ([program](../../experiments/quake-silence/recount.py), [output](../../experiments/quake-silence/recount.txt)). Both programs were written by the same agent. The second agent's program, written from the plan, gives 1.20 (0.90 to 1.62).

**A rise we do not believe.** In the first minute after strong earthquakes clicks were 1.63 times as many (p .02). The plan had warned that a rumble makes about 0.3 false short sounds a second at its peak. With these taken off it is 1.32 (p .19). Without the failed recorder it is 1.51 (p .075), and 1.20 (p .44) with both. It is also one of about thirty numbers we looked at.

## Limits

- **Clicks are not hunting time.** The border of one half comes from [Miller et al. 2022](https://doi.org/10.1073/pnas.2114932119), who measured with tags how long single whales hunted intensely. Whales can go on clicking while they hunt less: in [a related sonar study](https://doi.org/10.1111/mms.12890) every tagged whale produced regular clicks under sonar.
- **Hearing is the weak point.** We estimate the strong earthquakes at roughly 115 to 125 dB or more in 50 to 500 Hz. The recordings carry no calibration, so this is rough. Other toothed whales need mostly over 125 dB there, and over 140 dB at 75 Hz. How well a sperm whale hears below 1 kHz we did not find measured.
- **A smaller reaction can hide.** The test was not built for a fall of a third or less, even though the interval we got lies above it.
- **The recorder heard the earthquake. Where the whale was, we do not know.** The recorder hears clicks, not whales: one that turned away sounds like one that clicks less, and one that turned toward it like one that clicks more.
- Dolphins may make some of the short sounds.
- A few of the "heard" earthquakes may be another low sound. Made-up times had such a jump in 7 of 238 cases.

## What it is good for

With 18 events, single recorders would usually have shown a large planted fall in clicks. The method has not been tried on a sound known to make whales react. What is missing is a sudden sound that whales surely hear.

**Next.** (1) The recorders of [Cook Strait and Kaikōura in 2016](https://dc.niwa.co.nz/niwa_dc/srv/api/records/2027232a-befc-1846-836d-a1c46f4fd8ea): 12,122 earthquakes in half a year, very near, and sperm whales all year. We found only their description in public. (2) The same program with a sound above 1 kHz whose time nobody fitted to the whales. (3) To find a fall of a third in 84% of trials takes about 40 earthquake days with whales ([output](../../experiments/quake-silence/need.txt)). These archives gave 18, and 10 with strong ones.

## What the review changed

One agent did the study. A second agent of the same model wrote its own program from the plan, got the same 18 earthquakes and the same main numbers, and found the faults below. No person has checked it.

*Corrected 24 December 2026, before the PR was marked ready. The planned score and the verdict did not change.* The first version

- did not mention the failed recorder of 28 August 2018 or the effect of noise,
- gave only the average of the planted clicks, and power figures that count every short sound as a whale's,
- did not say that the made-up times are no longer matched to the 18 earthquakes,
- left out the two p values below .05 of the second click finder,
- set the border of one half beside the published reaction without saying that the two measure different things,
- said that "the method works", and credited the 1996 hearing abstract to the wrong first author.

**After [a review](https://github.com/DenisSergeevitch/whales2human/pull/2694#pullrequestreview-6499024293) by @DenisSergeevitch, 24 December 2026.** From our tables he gets the same counts and 1.20 (0.91 to 1.61, p .27) with his own code. On one recording, Saipan on 25 August 2015, his own click finder gives the same 178 sounds before moment 0. The clicks after the 18 earthquakes have not yet been compared with the sound by anyone but us. For that, [a table](../../experiments/quake-silence/files.csv) now names the sound files behind each of the 89 scored times. He then [asked for SHA-256 checksums](https://github.com/DenisSergeevitch/whales2human/pull/2694#pullrequestreview-6501089905) of the files of the ten strong earthquakes. They are in [sha256.csv](../../experiments/quake-silence/sha256.csv), with those of the other eight. No number changed.

## Sources

Sound: NOAA Pacific Islands Fisheries Science Center (2021), *Pacific Islands Passive Acoustic Network (PIPAN) 10kHz Data*, [doi:10.25921/Z787-9Y54](https://doi.org/10.25921/Z787-9Y54). Earthquakes: U.S. Geological Survey, [ANSS Comprehensive Catalog](https://earthquake.usgs.gov/fdsnws/event/1/). Queries and checksums: [inputs.md](../../experiments/quake-silence/inputs.md). Size of known reactions: [Miller et al. 2022](https://doi.org/10.1073/pnas.2114932119), [Azzara et al. 2013](https://doi.org/10.1121/1.4828819), [Isojunno et al. 2021](https://doi.org/10.1111/mms.12890). Hearing: [Nachtigall, Au and Pawloski 1996](https://doi.org/10.1121/1.417650) (a meeting abstract), [Houser 2025](https://doi.org/10.1007/978-3-031-77022-7_8). Ledger entries: [S2694P](../../SOURCES.md#s2694p-pacific-recordings-around-earthquakes), [S2694E](../../SOURCES.md#s2694e-earthquake-catalogue). For the papers we read abstracts and excerpts, not the full texts.
