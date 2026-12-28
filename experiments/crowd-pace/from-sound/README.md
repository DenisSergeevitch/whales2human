# T-2564 · Does a crowd by itself shorten the measured click interval? Measured from the sound

25 December 2026 · @GusevV1987 with Claude Code (Opus 5.6) · [#2985](https://github.com/DenisSergeevitch/whales2human/pull/2985) · a check of [Clicks and company](../../../discoveries/crowd-pace.md) by @abarsegov ([#2564](https://github.com/DenisSergeevitch/whales2human/pull/2564)). An agent did this work. No person has checked it.

**Undecided. By a fault of our plan our planned number cannot answer the question.** The plan counted click tracks that belong to no single whale we knew of. On average those tracks click like the whales counted beside them: +0.1%, but 95% from −2.6 to +3.4, over 1,620 tracks. If whales in company really click faster, these tracks carry that into our number, which was meant to measure only the finder. We saw this only after scoring. With that said:

- **Planned number:** −2.25% for each doubling of company (98.33%: −3.71 to −0.79), where the page has −2.3%. By the rule written in advance this reads "the crowd explains the effect". It does not show that.
- **Where the interval was known before mixing** we found no clear shortening. Exploratory, chosen after the score: +0.25% (−0.03 to +0.53) and +0.16% (−0.69 to +1.00) when only recordings with one counted whale are joined. A shortening of up to 0.69% stays possible there, or 0.86% by the other way to count company.
- **Two readings of the same mixes:** the unmatched tracks against the whales counted beside them give +0.19% (−0.89 to +1.26, exploratory). Every track, with company as measured and as known before mixing, gives −0.39% (−1.36 to +0.59, planned, but not used for the verdict).
- **Fast whales are easier to count:** 0.54% fewer whales are counted for each 1% of slower clicking (95%: 0.41 to 0.66).

Two of the page's 22 recorders. The recordings are among those the page was made from, so this is no new evidence about whales. No discovery changes by it.

The numbers were posted [under #2564 on 25 December](https://github.com/DenisSergeevitch/whales2human/pull/2564#issuecomment-8062801554). This folder lets others work them out again.

## Work the numbers out again

```sh
python3 experiments/crowd-pace/from-sound/check.py
```

Python 3 with numpy, pandas and scipy (tried with 3.12 and numpy 1.26, 3.13 and numpy 2.5). No sound, no network. Half a minute, up to 5 GB of memory. It leaves nothing behind. It runs our programs unchanged on the tables, compares all they print with [`output/`](output/), and puts the posted numbers beside the ones that come out, 477 comparisons, some numbers in more than one line ([expected output](output.txt)). It ends with an error if one of them differs. A line that differs from `output/` is only reported, because another numpy can change a last decimal.

**Cannot be worked out from the tables:** the tests on made-up numbers before the score, and how 174 recordings left out divide into 166 and 8 (both stand in `output/run384.txt` and `run705.txt`). One number drawn by lot, the 970 of the posted "about 500 to 970", moves by a few from run to run. **Needs the sound again:** finding the clicks, the calibration of the array, the mixes, the click lists that were joined or stretched. The sound is public, we deleted our copies.

## What was asked

The page found that off Virginia to Florida the interval between clicks is 2.3% shorter for each doubling of the whales in the same recording (98.33%: 1.2 to 3.6). With even tracks only it is 2.6% (1.3 to 4.0). Can the measuring do that by itself? We added recordings with one whale to other recordings and let the page's own finder measure the sum. The added whale stays the same, so any change comes from the measuring.

**Words.** A *single recording* is one in which the finder counts exactly one whale (in the page's table and in our run), an even one. An *empty* recording is one in which it counts none. That no other whale was there, or that two single recordings hold different whales, is not shown. *Unmatched* tracks have fewer than half of their clicks in common with any one whale counted before mixing. The *host* is the recording to which another is added. The plan, the programs and their outputs say "lone whale", "known whale", "whale recorded alone", "whale-free" and "track of no whale" for the same things and mean no more.

## The rules, as the programs have them

| | |
| --- | --- |
| Recordings | Blake Escarpment, AMAR384 (2018 to 2019) and AMAR705 (2019 to 2020), four channels, 16 kHz, nine minutes. The five-minute ones (minute 26 of AMAR384, minute 19 of AMAR705) are left out of the mixes and the joined groups, and so are 50 recordings used to write the programs, 18 of them of five minutes. The counting loss below does not leave them out: 37 of the 50 are in it, 11 of these of five minutes |
| Single recordings | one whale in the page's table, unevenness below 0.10; our run counts exactly one whale, below 0.10, and still exactly one with every click 3 dB weaker (`jobs2.py`); at least 3 hosts in each group. 395 candidates, 194 used. |
| Hosts | 399, in groups by the whales in the page's table: 0, 1, 2 to 3, 4 to 8. The plan said 4 to 7, three recordings hold 8. For each recorder 40 were drawn by lot with 1, with 2, with 3 to 4 and with 5 to 8 whales, and 40 without whales so that their noise is like that of the others (`pick.py`, `hosts1.py`). One without whales in the table was dropped because our run counts one there. A single recording is added to every host of the same recorder whose noise (median over the seconds) is at most 3 dB away, never to itself: 8,994 mixes |
| Adding | sample by sample, levels as recorded, over the common length (`mix.py`) |
| Finder | `lander.py`, `far.py`, `pace.py`, `neighbours.py` of [`experiments/adeon`](../../adeon/), unchanged, as of `b0a770703`. The calibration was not published then. We made it with `far.calibrate` from our recordings, `output/calibration.txt` |
| Whose track | the added whale's if at least half of its clicks lie within 2 ms of clicks in the beam of that whale before mixing, and no whale of the host has more. A host whale's if at least half lie in that whale's beam. Otherwise unmatched |
| Weight | every single recording counts the same in each of the four groups; its mixes in a group share that weight equally; a track has the weight of its mix |
| Slope | logarithm of the interval on log2 of 1 + others, both centred within the recorder, as in [`crowd.py`](../crowd.py). Others are the finder's other tracks in the mix |
| **Planned number** | the slope over tracks of the added whale and unmatched tracks, −2.45%, minus the slope if every added whale were found with its own interval, −0.20%. Tracks of the host's counted whales are left out |
| Interval A, carries the verdict | number ± 2.394 spreads (98.33%). Spread: root of (single recordings by whole days)² + (hosts by whole days)² − (single mixes)², each drawn 2,000 times within recorder, hosts one by one also within their group, and never less than any of four spreads alone: single recordings and hosts, one by one and by whole days (`score3.py`) |
| Intervals B and C | B: the larger of the two spreads one by one. C, the first plan: both one by one at once, the middle 98.33% of 2,000 draws (planned: 4,000) |
| Verdict, first line that fits | *Does not:* the whole interval is above −0.6% (even tracks −0.65%). *Explains:* the whole interval is below 0, the number is at least half of the page's −2.3% (even tracks −2.6%), and the page's minus ours reaches 0, both errors together. *A part:* the whole interval is below 0. *Undecided:* the rest |

## Results

Change of the interval for each doubling of company, 98.33% intervals. The verdict compares with the page's −2.3% (−3.6 to −1.2). The three intervals of every row are in [`output.txt`](output.txt), and there too the other planned readings: without the mixes of one day (−2.28%), found and known on two counts (−2.32%), one recording left out (−2.34 to −2.13%), and the results by group. None changes the reading.

| | A | Verdict by A, B, C |
| --- | --- | --- |
| **Planned number** (the page on these two recorders: −1.75%, −3.57 to −0.15) | −2.25% (−3.71 to −0.79) | explains, by all three |
| its part: added whales found, against their own interval | +0.23% (−0.08 to +0.55) | |
| its part: which added whales are found | +0.38% (−0.53 to +1.29) | |
| its part: unmatched tracks | −2.85% (−4.53 to −1.17) | |
| Planned, only even tracks | −1.96% (−3.41 to −0.50) | explains, by all three |
| Planned, others as counted before mixing | −2.13% (−3.48 to −0.78) | explains, by all three |
| Planned, directions weighted as in real recordings; under 6 degrees kept apart | −2.68% (−4.42 to −0.93); −2.56% (−4.32 to −0.80) | explains, by all three |
| Planned, an unmatched track weighs 1/(1 + whales counted in the host) | −0.24% (−1.06 to +0.58) | no verdict planned |
| Planned, every track against the same whales before mixing | −0.39% (−1.36 to +0.59) | no verdict planned |
| AMAR384 alone, AMAR705 alone | −0.97% (−2.35 to +0.40), −3.70% (−6.15 to −1.25) | no verdict planned |
| *Exploratory:* unmatched tracks against the whales counted in their host | +0.19% (−0.89 to +1.26) | undecided, does not, undecided |
| *Exploratory:* without any unmatched track | +0.61% (−0.25 to +1.48) | |

**Only single recordings joined** (exploratory, rules written after the planned score). Click lists of two to eight single recordings are put together, 369 recordings, 8,232 joined groups. Nothing is added to the noise and no sounds overlap. Of two clicks within 8 ms the louder stays. There are 12 rounds of joining, so a recording alone has the weight 12 and a track of a joined group the weight 1. Mean and t-interval over ten groups of whole days.

| Company counted as | By lot, all tracks | By lot, even | Close directions, all | Close, even |
| --- | --- | --- | --- | --- |
| tracks the finder counts (as on the page) | +0.25% (−0.03 to +0.53), does not | +0.56% (+0.14 to +0.99), does not | +0.16% (−0.69 to +1.00), undecided | +0.64% (−0.52 to +1.79), does not |
| recordings joined | +0.06% (−0.31 to +0.43) | +0.32% (−0.10 to +0.74) | −0.28% (−0.86 to +0.29) | +0.15% (−0.57 to +0.87) |
| *our first, wrong count* | *+0.20% (−0.10 to +0.51)* | *+0.50% (+0.09 to +0.91)* | *+0.05% (−0.73 to +0.82)* | *+0.51% (−0.53 to +1.56)* |

Of the 660 joined groups of five to eight, 539 by lot and 602 from close directions hold at least two recordings of one day, perhaps one whale twice.

**Can a crowd make the unmatched tracks?** Mostly it need not (exploratory). With empty recordings added in place of single ones, 179 hosts show 0.251 unmatched tracks for each mix against 0.306, averaged by host: ratio 0.82 (95%: 0.73 to 0.90). By the rule written before this test (whole interval above 0.5) most of them need no added whale. Which ones, and what they are, stays open. Counted by mix both are 0.255. The host keeps its own crowd in both. In 1,480 of the 1,701 unmatched tracks under 5% of the clicks are the added whale's. When click lists are joined without added noise only 206 of the 1,701 come back.

## The counting loss, beside @abarsegov's count

`slow.py` multiplies the times of all clicks of 665 recordings by 0.9, 1, 1.1 and 1.2, cuts each at 480 s and counts again. Making the whales slower is @abarsegov's idea ([`thin.py`](../thin.py)). The loss for each 1% of slower clicking depends on the step: 0.54% from 0.9 to 1.1 (95%: 0.41 to 0.66, the posted number), 0.62% from 1.0 to 1.1 (0.41 to 0.82), 0.47% from 1.0 to 1.2 (0.30 to 0.66). Of the 665, 11 have five minutes. Even slowed they end before 480 s, so the cut takes nothing from them, and they lose no whales (24 at 1.0, 26 at 1.1). Without them the loss is 0.55% from 0.9 to 1.1 (0.42 to 0.68) and 0.65% from 1.0 to 1.1 (0.44 to 0.85). In our calculation 0.54% makes about −0.14% for each doubling on these two recorders, and −0.17% over all 22 as a model.

@abarsegov counts [0.73% on these two recorders and 0.88% over all 22](https://github.com/DenisSergeevitch/whales2human/pull/2564#issuecomment-8067191665), from 1.0 to 1.1 and from more recordings. On that step ours is 0.62%, and its range includes 0.73. The two counts agree where they meet: on the 664 recordings that both have, the table in [#2903](https://github.com/DenisSergeevitch/whales2human/pull/2903) (`known/loss-real.csv.gz` at `de981e81e`) gives 0.56% (0.34 to 0.79) and ours 0.63% (0.42 to 0.83). The lengths differ: ours cuts every version at 480 s, theirs uses the full recording. As they are, the two count a different number of whales in 121 of the 664, so what is left between 0.56 and 0.63 is not a matter of the sample. The other 1,035 of their 1,699 recordings give 0.82% (0.63 to 1.03). So within their own count the way from 0.56 to 0.73 lies in recordings we did not use, and it can be chance: those lose 0.26 more, 95% from −0.04 to 0.54. This paragraph is not in `check.py`, because that table is not on main yet.

By the whales of the recording, worked out for this folder after both numbers were known, 95% intervals:

| Whales in the page's table | Our recordings | In the page's table | Loss, 1.0 to 1.1 | Loss, 0.9 to 1.1 |
| --- | ---: | ---: | --- | --- |
| 1 | 400 | 687 | 0.13 (−0.19 to 0.49) | 0.23 (−0.03 to 0.49) |
| 2 | 88 | 407 | 0.32 (−0.25 to 0.92) | 0.44 (0.11 to 0.80) |
| 3 to 4 | 88 | 420 | 0.95 (0.58 to 1.36) | 0.73 (0.52 to 0.96) |
| 5 or more | 88 | 185 | 1.00 (0.60 to 1.34) | 0.75 (0.55 to 0.96) |
| **As they are** | 665 | | 0.62 (0.41 to 0.82) | 0.54 (0.41 to 0.66) |
| **Weighted to the whales of the page's table** | | 1,699 | 0.68 (0.48 to 0.91) | 0.59 (0.47 to 0.71) |

Recordings with one whale lost least, and our sample is full of them. (One of the 665 has no whale in the page's table. Three of the 185 hold 9 whales, ours hold at most 8.) Weighting for that raises the loss by 0.06 (−0.07 to 0.22) and 0.05 (−0.02 to 0.14), which these tables cannot tell from nothing.

## Order of events, and what was changed

All times UTC on 25 December. [The plan](plan.md) with its amendments was written at 05:19, before any mix and with the page's slope known. It was saved only on our own computer, so nobody else can check that order. Planned score at 06:51, once. Everything after that is exploratory.

| Changed | When | Number under the other rule |
| --- | --- | --- |
| All single recordings that fit and all hosts within 3 dB, in place of 120 for each recorder and up to 10 hosts | 05:44, no mix measured | never scored |
| Interval: C, then B, then A, because on made-up numbers C was too wide and B too narrow | 05:44, 06:19, 06:24, before the score | B −3.06 to −1.45, C −3.47 to −0.99, same verdict |
| Directions as in real recordings: added | 05:59, 06:19, before the score | beside the planned number |
| The one repair the plan allows: hosts were drawn by the number of *other* whales, so each held one whale more than planned and none held exactly one | 06:13, before the score | never scored |
| In the reading of every track the program had taken tempo for company and company for tempo | 06:19, before the score | never scored |
| Groups weighted as in the page's table, for both slopes | 06:19, noted only at 07:38 | −2.10%, now −2.15% |
| First estimate of what the counting loss does | 06:24, before the score | about −0.4%, now −0.14% |
| Unmatched tracks left out if the same interval appears again when two other recordings are added to the same host (1,249 of 1,701) | 06:54, withdrawn 06:59: 508 (341 to 643) would come back by chance, about 970 by another way | −0.03% (−0.84 to +0.78), no evidence |
| Joined single recordings: a recording alone was counted for both halves of the test, so it weighed 24, not 12 | found 07:25 | the first, wrong count above, same verdicts |
| Over 2% and 10% off: counted on the logarithm, then as percent | 07:27 | both in `output.txt` |
| Half of the clicks make a track somebody's: tried with 30% and 70% | after the score | −1.95% and −2.71% |

**Expected in the plan and missed:** an interval of 0.45%, later 0.35%, to each side (it is 1.46%); 210 single recordings and 11,000 mixes (194 and 8,994); a quarter of the added whales missing in every group (27, 27, 33 and 47%). **Met:** the unmixed run counts 722 whales for the page's 715 and 657 for 660, median difference of the interval 0.11% and 0.25%.

## Limits

1. Two recorders of 22. Not tested: 2017 to 2018 at 8 kHz, more than 8 whales. Five-minute recordings are in no mix and no joined group; 11 are in the counting loss.
2. Of 395 candidates 166 fell out because with weaker clicks not exactly one whale is counted, 27 because our run does not count exactly one even whale, 8 for too few hosts. The added whales stand out from the noise more than those left out.
3. Adding a recording adds its noise, about 3 dB. More whales in one place would not add that.
4. Whales are brought together by lot, wider apart than in real recordings. Two readings weigh for that; 81 of 7,268 mixes cannot be weighted.
5. By our own count before mixing 746 mixes would stand in another group. 23 recordings are both added and host, never to themselves.
6. What an unmatched track is stays open: a further whale, a second track of a counted one, or clicks of several mixed up.

## Files

- [`plan.md`](plan.md): the plan with every note, in the order written. It names files that are not here (`score2.py`, `dev-384.txt`, checksum lists).
- `tables/`: `recordings.csv`, the 775 recordings with name in the archive, size, **SHA-256** and `drawn_as`, what each was drawn as. There `1`, `2-3` and `4-7` are the numbers of *other* whales, before the repair (`1` holds two whales); the groups used are in `mixes`. `whales`, the recordings as they are. `mixes` and `tracks`, a row for each mix and each track, with the share of its clicks that are the added whale's and a host whale's. `crowds` and `crowd-tracks`, the joined single recordings. `empty` and `empty-tracks`. `joined`, click lists joined without noise. `stretched`, whales counted with stretched times.
- `programs/`, unchanged since they ran, but for spaces taken off the ends of three lines in `back` and `shacheck`. From the sound: `pick`, `more`, `hosts1`, `jobs`, `jobs2` (who goes where), `watch_clicks`, `clicks`, `chain`, `unmixed`, `mix`, `driver`, `driver2`, `crowds`, `empty`, `after3`, `slow`. Scores: `score3`, `angle3`, `after1` to `after4`, `crowds_score` (the wrong count), `crowds_score2`, `repair_checks`, `page_two`, `slow_read`, `back`. `recount` is a second program for the main numbers. Tests before the score: `fake`, `power`, `madeup`, `noisy`, `calcheck`, `crowds_fake`. `tables` and `tables2` wrote the tables. The first group expects folders of ours and will not run here as it is.
- `output/`: what the programs printed. In `after4.txt` the verdict lines of the two runs with one recorder were taken out, in the two `run` files the lines about a queue. `back.txt` and `compare.txt` were printed again from these tables. `shacheck.txt`: 14 of 17 checksums that the project had published are equal. The other three are listed in `id-delayreplicate-prefixes.sha256`, which holds checksums of the first part of a file.

Left out: programs replaced before any score, the lists of an earlier draw, the checksum lists we made during the day, side programs of the critic. `slow`, `slow_read`, `back` and `recount` were written by a second Claude agent that served as critic.

## Credit

The question, the finder, the page and the idea of the stretched clicks are by @abarsegov. @cheack registered the same question with made-up whales in [#2876](https://github.com/DenisSergeevitch/whales2human/pull/2876). `check.py` reads @abarsegov's `atlantic.csv.gz`, `atlantic-even.csv.gz` and [`pace-development.csv`](../../adeon/pace-development.csv) in place. No column of them is copied, but the groups in `mixes`, `crowds` and `empty` and the choice of recordings follow them. Sound: the ADEON team, University of New Hampshire and JASCO Applied Sciences (2020), *ADEON Raw Passive Acoustic Data*, NOAA National Centers for Environmental Information, [doi:10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90) ([SADEON](../../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)). The files are at `https://storage.googleapis.com/noaa-passive-bioacoustic/` followed by the name in `recordings.csv`. No sound is included.
