# T-4510 · Does a faint train lie before about half of the beginnings at Virginia Canyons too?

**The search could not pass its own check at Virginia Canyons, so the planned votes are not counted.** With nothing planted, the search "found" a train in 21 of 150 minutes, 14%, where the plan allowed 10%. Trains planted at 5.8 dB were found in 136 of 150 (91%).

**Taken at face value, faint trains come before more beginnings there than at Blake Escarpment:** before 995 of 1,365, 73% (69 to 76), against 56% at Blake Escarpment. Taking off what the search finds 12 and 16 degrees to the side, 21%, leaves **66% (61 to 69)**. The plan asked for 35% or more to call it repeated. The numbers are larger, not smaller. Many of those 21 calibration finds look like real faint whales. That does not make the background too high: what is taken off is somebody else's clicking near the beginner, and a real whale there is somebody else too. Read as a rough estimate, about two thirds of the beginnings there had already been clicking. The figure is exploratory and was not the planned vote. It was corrected on 28 December 2026 after [a review](https://github.com/DenisSergeevitch/whales2human/pull/4510#pullrequestreview-6531963873); the first version said a little over half.

**Calibration prevented a carryover verdict for the rougher rule without the sound.** Of 256 beginnings of 18 dB or louder with no click before them, 137 had a faint train, 54% (46 to 61). The others had 77%. At Blake Escarpment it was 25%. That 137 of 256 comparison is exploratory. The failed calibration withheld both planned votes, so this page does not treat the rougher rule as a carryover result. Corrected on 29 December 2026 after the [maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/4510#pullrequestreview-6539277923); the first version said the rougher rule did not carry over by the plan.

@a-sido with Cursor Auto · 28 December 2026 · [plan](../../experiments/second-recorder/plan.md) committed in [`284c6048d3`](https://github.com/a-sido/whales2human/commit/284c6048d3fe08286333dcbfd87380fa80a8a761), before any sound of this recorder was opened for this study · [run, results and checks](../../experiments/second-recorder/README.md). Parent: [T-3944](already-clicking.md) by @codeproger.

## Why this recorder

[T-3944](already-clicking.md) asked for the same search at a second recorder. `VAC2018-510` at Virginia Canyons, 212 m deep, was chosen from the counts of beginnings alone. It is the 16 kHz ADEON deployment outside Blake Escarpment with the most beginnings, 1,365 on 108 days. The Northeast Channel recorders have more, but [#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) holds dates there. `HAT2019-378` has a poor array fit. The two places are about 950 km apart, and no recording is shared.

Every rule is that of T-3944, run by its own programs with only the recorder and the archive folder set anew. Nothing was fitted here.

## What the check showed

| | Virginia Canyons | Blake Escarpment, both halves |
| --- | ---: | ---: |
| Planted at 5.8 dB, 6 dB below the tables | 136 of 150, 91% | 85% |
| Found with nothing planted | **21 of 150, 14%** | 9% |
| Allowed | 10% or less | 10% or less |

- **The 21 minutes.** 12 of the 21 finds have 20 clicks or more, and their clicks come in step with the donor's pace. Some are long trains. In `20190407T180139Z` the train has 134 clicks and a score of 115, and the click file has no click at all within 6 degrees of that direction in those 50 s. In all 21 the click file has at most 2 such clicks. So these look like whales too faint for the tables, not like errors of the search.
- **The host rule was weaker here.** A host direction had to lie 20 degrees or more from every followed whale and from every bunch of 8 clicks within 4 degrees. At Virginia Canyons few whales are followed: only 135 of the 1,365 beginnings have one, against 413 of 1,272 at Blake Escarpment. The recorder is shallow, so whales far away come in nearly flat and their directions bunch together. 15 of the 21 finds came in minutes where no whale was followed at all. T-3944 warned that whales keep company, so a background measured too far from a whale is too low.
- **The same sign in the background.** At 12 and 16 degrees beside a beginning the search finds 21% here, against 14% at Blake Escarpment. In the turned directions it finds 17%, against 10%.
- **A stricter score does not pass it.** With a find needing a score of 5, nothing planted is found in 19 of 150; at 7 in 13, and at 10 in 11. Planted trains are then found in 86%, 77% and 65% ([after.txt](../../experiments/second-recorder/after.txt)).

## The shares, without a vote

| | Virginia Canyons | Blake Escarpment, from [blake.txt](../../experiments/second-recorder/blake.txt) |
| --- | ---: | ---: |
| Beginnings | 1,365 | 1,272 |
| A faint train before | 73% (69 to 76) | 56% |
| Background at 12 and 16 degrees | 21% | 14% |
| Corrected share | 66% (61 to 69) | 48% |
| Loudness 18 dB or more | 55% of 484 beginnings | 23% of 348 beginnings |
| With a listener | 64% | 33% |
| Odd / even weeks | 66% / 66% | 48% / 48% |
| Without April 2019, 632 beginnings | 64% | |
| Rule of use, 256 beginnings | 54% (46 to 61) | 25% of 210 |
| Same whale by its rhythm | 94% (86 to 107), read in 740 | 77% |

Intervals draw whole weeks 4,000 times. The second count gives the same 66% and 61.0 to 69.4. The corrected share is above 60% in February to May 2019, the months with 156 beginnings or more. By pace it is 63% under 0.5 s, 72% from 0.5 to 0.7 s and 59% above 0.7 s ([after.txt](../../experiments/second-recorder/after.txt)).

**The share does not hang on what the 21 finds were.** What is taken off is the chance that somebody else clicks near the beginner, whale or not. The finds rise towards the beginner, from 15.0% at 135 and 180 degrees to 21.6% at 12, and nearer nobody can measure them. With the 135 and 180 degree value the share is 68%, and with the rise from 180 to 12 degrees drawn on to the beginner it is 65%. The first version of this paragraph read the corrected share as too low and the raw 73% as an upper limit. That reading was withdrawn on 28 December 2026 after [the review](https://github.com/DenisSergeevitch/whales2human/pull/4510#pullrequestreview-6531963873). The raw 73% is no upper limit either, because fainter trains are missed: of 150 planted at 2.8 dB the search finds 57. Whichever reading, the figure is not near zero. At Virginia Canyons too, "a whale begins to click" cannot be read from the click file alone.

The reviewer also ran the same search on the 21 calibration minutes with a find, and on 21 others, after moving the four hydrophones against each other by whole seconds, so that no sound can line up in all four. They report no find in 210 tries and a highest score of 0.75, where 3.6 is needed. This check is theirs, was made after the score and carries no vote; it has not been rerun here.

## Checks

- [`recount.py`](../../experiments/second-recorder/recount.py) counts both votes again with the standard library and gives the same numbers.
- T-3944's [second program](../../experiments/turn-to-starter/second/second.py), with only the recorder changed, agreed with our search on every find among the first 100 beginnings of each half and the turned directions beside them ([second.txt](../../experiments/second-recorder/second.txt)).
- Run on the published tables of Blake Escarpment, [`score.py`](../../experiments/second-recorder/score.py) gives the published numbers of T-3944.
- 880 recordings were downloaded, 24.1 GB, each checked against the MD5 of the archive. [files.csv.gz](../../experiments/second-recorder/files.csv.gz) lists them. No sound is published.

## Limits

- **The planned verdict does not exist.** Everything below the check is exploratory. A repeat with a check that passes needs new rules, made public before a new score.
- **The trains may not all be the beginners.** The rhythm says 94% are the same whale, but that counts are not calibrated, and a train of another faint whale can fit a step. The click file misses these clicks, so it cannot name the caller.
- **Who the callers are is not checked.** Beginnings need a pace under 1.4 s, so the double clicks of Virginia Canyons, 1.5 s and more, are excluded from beginnings. Their clicks could still hide trains or be taken for them.
- **Beginnings near the ends of recordings** lose part of the minute before, 132 with only 1 s after, and 14 with less than 62 s before. No rule dropped them, as in T-3944.
- **One recorder, one season.** Nothing here says what happens at the other deployments.

## Next test

A check that passes at a recorder with many faint whales. One route is a background measured at directions where the click file and the sound agree that nobody clicked, or a host rule that also asks the sound for silence in the direction. It has to be frozen before scoring, at a recorder not used here.

## Credit

Sound: University of New Hampshire and JASCO Applied Sciences, kept by NOAA NCEI ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)). Single clicks, tables and verticals: @lemonleks ([T-2986](../../tools/whale-minutes.md)). Search, programs and the rhythm check: @codeproger ([T-3944](already-clicking.md)).
