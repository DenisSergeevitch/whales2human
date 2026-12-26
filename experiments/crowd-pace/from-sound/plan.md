# Does a crowd by itself shorten the measured click interval off Virginia to Florida? Plan

Written 2026-12-25 05:19 UTC, before any two recordings were added together.

**Known when this was written.** The published slope ([discoveries/crowd-pace.md](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/crowd-pace.md), #2564, @abarsegov): off Virginia to Florida the interval between clicks is 2.3% shorter for each doubling of the whales in the same recording (98.33%: 1.2 to 3.6), with even tracks only 2.6% (1.3 to 4.0). The two recorders used here give 1.8% on their own. Unknown: what the author's finder does to the interval of one and the same whale when others are added. No mix of any kind has been measured, also not in development.

**Question.** A whale recorded alone has a known interval. Its sound is added to recordings with 0, 1, 2 to 3 and 4 to 7 other whales. The whale stays the same, so every change comes from the measuring. How large is the change for each doubling of the company?

## Recordings

- Blake Escarpment, recorders AMAR384 (2018 to 2019) and AMAR705 (2019 to 2020), four channels at 16 kHz: 3,958 of the 8,459 whales, and most of the full recordings of the 16 kHz seasons. Not tested: the seasons 2017 to 2018 at 8 kHz, and 8 or more others (3 recordings here).
- Every hour has two recordings of nine minutes and one of five. Only the nine-minute ones are used (not minute 26 of AMAR384, not minute 19 of AMAR705), so that a whale has the same time in every group.
- 25 development recordings of each recorder (dev-384.txt, dev-705.txt) are left out of the sample. They served for writing the programs, unmixed.
- **Lone whales**, 120 for each recorder: the only whale of its recording in atlantic.csv.gz and even (unevenness below 0.10 in atlantic-even.csv.gz). Sorted by interval, every k-th from a random start, so the whole range is there in its natural share, the slow ones too.
- **Hosts**, 40 for each group and recorder: recordings with 1, 2 to 3, 4 to 7 whales in the table, drawn at random. **Without whales**, 40: from 150 files drawn at random among those not in the table, the 40 whose noise in the first 45 s is nearest to 40 evenly spaced quantiles of the noise of the 120 hosts with whales.
- Seed 20261225 with the number of the recorder (pick.py, jobs.py).

## Unmixed first

The author's programs (lander.detect, lander.usable, far.calibrate, far.tracks, pace.one; experiments/adeon, unchanged, SHA-256 in frozen-sha256.txt) measure every recording as it is. The calibration of the array is not published. It is made by the author's rule from all recordings of that recorder in my hands. With 25 recordings it was not steady (halves differ by 2 to 26 degrees in the vertical), and 38 of 50 development recordings had the published number of whales. **To go on:** the total number of whales within 5% of the published one and a median difference of the interval below 1%, for each recorder. If not, the reason is found first.

A lone whale is used if my unmixed run finds exactly one whale, even, and still finds it when every click is made 3 dB weaker. Reason: adding a recording of the same noise doubles the noise. A whale that this alone removes can say nothing about company. A recording without whales in which my run finds one is dropped.

## Mixing

Samples are added channel by channel, levels as recorded, same recorder and deployment, over the common length. Noise adds up, and the whales of the host lose as much as the planted one. Host and lone recording may differ by at most 3 dB in noise (median of the author's noise by second). Every lone whale gets the same number of hosts in each of the four groups, up to 10, the least used first. The finder then measures the sum with the calibration of the unmixed run.

**Whose track is it?** At least half of a track's clicks are, within 2 ms, clicks in the 3 degree beam of the planted whale before mixing: planted. At least half are clicks in the beam of a host's whale: that whale. Otherwise: no whale.

## The numbers

- **Main number.** The author's slope (crowd.slope: logarithm of the interval on log2 of 1 + others, centred within each recorder) over the tracks of planted whales and of no whale, minus the same slope for a perfect finder on the same mixes (every planted whale found, with its own interval). The subtraction takes out the chance of the draw. The hosts' own whales are left out of the main number: their intervals carry the real effect, if there is one. Others are counted as the finder counts them in the mix, as on the page.
- The same with the others of the host as counted before mixing.
- The same with even tracks only: an uneven track is neither whale nor company.
- **a)** Planted whales that are found: interval in the mix against the whale's own. **b)** Which planted whales are found, with their known intervals; and the tracks of no whale. The three add up to the main number in this order.
- By group: share found (faster half, slower half, 0.8 s and over), interval against alone (median, over 2% off, over 10% off), uneven tracks, tracks of no whale.
- Without a vote: groups weighted as on the page (2,442, 1,808, 2,260, 1,650 whales); each recorder alone; every track of the mixes with the hosts' own whales, against the same whales before mixing; one lone whale or one host left out.
- **Interval:** lone whales and hosts both drawn anew, 4,000 times, within recorder and group, 98.33% as on the page.

**How many and why.** On made-up numbers (fake.py: 160 whales, 10 hosts a group, one in 13 planted whales lost at random) the 98.33% interval of the main number is about 0.45% to each side, so a bias of 0.5% for each doubling can just be told from 0. A bias of 2.3% put in comes out as 2.3%.

## Verdict, from the main number (first line that fits)

1. **It does not:** the whole interval is above -0.6%, half of the smallest value the page allows (1.2%).
2. **The crowd explains the effect:** the whole interval is below 0, the bias is at least half of 2.3%, and page minus bias (both errors taken together) reaches 0.
3. **A part of it:** the whole interval is below 0, and not 2.
4. **Undecided:** everything else.

The same rule for even tracks against 2.6% (1.3 to 4.0), limit -0.65%, stands beside it.

**One run.** One repair is allowed, for a fault of a program or a rule that cannot be carried out, and is reported. Everything added after the first score is called exploratory.

**What it cannot show.** Anything on the other recorders and on 2017 to 2018, on whales that no recording shows alone, on the real reason of the page's slope if the crowd does not explain it, or on whether whales match each other's tempo.

## Note of 2026-12-25 05:26 UTC, still before any mix

- Made-up noise of the recording's own colour was added to the first 34 lone whales of AMAR384 that had arrived (noisy.py; no other recording, no interval looked at). With as much noise as the recording has, the finder still found 16 of 34, and 21 of 34 passed the rule "3 dB weaker". So about a quarter of the whales used will be missing in every group. Nothing in the plan is changed.
- mix.py was tried on made-up whales with known clicks (madeup.py). Tracks went to the right whale.

## Amendment of 2026-12-25 05:44 UTC, still before any mix

Both unmixed checks of AMAR384 were passed (305 recordings: 618 whales, published 607; median difference of the interval 0.27%). Of its 120 lone whales 60 could be used, with 1,396 mixes. On made-up numbers (fake.py, power.py) that gives a main number good to about 1.2% to each side, which cannot tell 0.5% from 0. No mix has been measured. Changed:

1. **Lone whales:** all that fit the rule instead of 120 for each recorder: 228 and 167 candidates (more.py). The hosts stay as drawn.
2. **Hosts for each whale:** every host within 3 dB instead of at most 10. A whale needs at least three in each group. Each whale counts the same in each of the four groups: a mix has the weight 1 / (hosts of that whale in that group).
3. **Interval:** main number plus and minus 2.394 spreads (98.33%), where the spread is the larger of two: lone whales drawn anew, hosts drawn anew (2,000 times each, within recorder and group). Reason: drawing both at once counts the chance of a single mix about three times. On made-up numbers its spread is about 1.7 times the true one, the larger of the two is about right (power.txt: 96.7 to 100% inside where 98.3% is wanted). The interval with both drawn at once, the rule of the first plan, and its verdict stand beside every number.
4. **How it is run:** sound is held in portions of at most 1.5 GB for each recorder, hosts in order of noise, each file deleted after use and fetched again when needed (driver.py). This changes no number.

With 210 whales and about 11,000 mixes the main number is then good to about 0.35% to each side.

## Note of 2026-12-25 05:59 UTC, mixes running, none looked at or scored

Both recorders passed the check before mixing: AMAR384 722 whales, published 715, median difference 0.11%; AMAR705 657, published 660, 0.25%. Usable lone whales: 112 and 75, with 3,869 and 2,895 mixes, fewer than hoped, so the interval will be somewhat wider than 0.35%.

One reading more, without a vote (angle.py): whales of one real recording can lie closer in direction than whales brought together by lot, and close whales are easier to mix up. The mixes are weighted within each group so that the direction from the planted whale to the nearest whale of the host (under 10, 10 to 20, 20 to 40, over 40 degrees) is spread as between whales of one recording in pace-development.csv for these two recorders. Whales closer than the finder can part are in neither.

Added 06:00 UTC, still nothing scored: a count of the published directions shows how much this matters. Of the whales with one other, 31% have it within 10 degrees, with 2 to 3 others 38%, with 4 to 7 others 43% (814, 1,413 and 1,017 whales); by lot 5, 14 and 28% on evenly spread made-up directions. So the same verdict rule is applied to this reading too. The planned main number keeps the verdict. If the two verdicts differ, the first sentence of the post names both.

## Repair of 2026-12-25 06:13 UTC, before any score or look at a mix

A critic found it in the published table: pick.py took the hosts by the number of others of a whale, not by the whales of the recording. So the hosts hold 2, 3 to 4 and 5 to 8 whales and not 1, 2 to 3 and 4 to 7 as the plan says, and no mix has one other whale. This is the one repair the plan allows.

1. hosts1.py draws 40 recordings for each recorder with exactly one whale in the table, even or not, nine minutes, no development recording, seed 20261225, number of the recorder, 3. A recording drawn may also be a lone whale of the sample; it is never added to itself.
2. jobs2.py puts all hosts into the groups of the plan by their whales in the table: 0, 1, 2 to 3, 4 to 7. Three hosts have 8 and stay in the last group (called 4-8). The rule "at least three hosts in each group" is applied to these groups.
3. Mixes already measured are kept, the missing ones are measured the same way (driver2.py; calibration of the unmixed run, unchanged).
4. score2.py and angle2.py are score.py and angle.py with these groups and files; nothing else differs.

## Note of 2026-12-25 06:19 UTC, still before any score or look at a mix

The critic tested the plan and the scoring program on made-up numbers. score3.py and angle3.py replace score2.py and angle2.py. The main number, its decomposition, the groups and the limits of the verdict stay. Changed or added:

1. **Interval that carries the verdict.** The larger of the two spreads is too small when lone whales and hosts both differ in how hard they are hit (92 to 98% inside where 98.3% is wanted, with days that differ too 82 to 88%). Now: spread = root of (lone whales, whole days drawn anew)^2 + (hosts, whole days drawn anew)^2 - (mixes drawn one by one)^2, never less than the largest single one. The two intervals planned before, with their verdicts, stay beside it.
2. **A fault put right:** the reading "every track of the mixes" had tempo and company swapped. Its values on made-up numbers now equal the critic's own program.
3. **More readings without a vote:** tracks on the finder's count against known intervals on the count before mixing (a planted whale that makes further tracks changes the count of both slopes otherwise); tracks of no whale with the weight 1 / (1 + whales of the host), as each is one of several in its recording; without mixes of two recordings of the same day; directions with whales under 6 degrees apart from those of 6 to 10.
4. **c) Counting, without a vote.** Whales of one recording are alike in tempo on the page, and a faster whale is easier to find. Both together give fast whales more counted company without any crowd effect. No mix can show this, because whales are brought together by lot. The critic measures it by stretching the click tables (as the author's thin.py did for the Gulf of Mexico).
5. **For the text:** the page's own slope on these two recorders stands beside 2.3%. If the verdict is "the crowd explains the effect", the post says "can explain" and gives what is left.

Added 06:24 UTC, still before any score or look at a mix, after the critic had tested score3.py on 360 made-up worlds for each of four cases: the days of the hosts are drawn over all groups of a recorder together, because one day often gives hosts to several groups. The truth is then inside in 99, 98, 98 and 95% (nobody differs; whales and hosts differ; days differ too; only host days differ) where 98.3% is wanted; the larger of two spreads gives 80 and 75% in the last two. The critic corrected the counting route from about -0.4% to -0.14% for each doubling on these two recorders (programs slow.py, slow_read.py).

# After the score: an exploratory test with crowds of known whales

Written 2026-12-25 06:54 UTC, after the planned score (06:51 UTC) and before any such crowd was measured.

**Why.** The planned main number is -2.25% (-3.71 to -0.79), by the rule "the crowd explains the effect". All of it comes from tracks of no whale (-2.85%). About three quarters of these (1,249 of 1,701) come back in the same host at the same interval with other planted whales (after1.py, after2.py). So most of them belong to the host: whales of its own that the unmixed run had not counted. They bring in the hosts' own tempo, which the plan wanted to keep out. Without them the number is -0.03% (-0.84 to +0.78); with the weight of one among the whales of its recording, registered before the score, it is -0.24% (-1.06 to +0.58). The planned number does not answer the question.

**Test.** Crowds made only of whales recorded alone, so that nobody in them has a tempo of his own company.
- Whales: every recording of the sample in which my unmixed run finds exactly one whale, even (218 and 151). No limit on loudness.
- The click tables of 1, 2, 3 or 4, 5 to 8 of them are put together (others: 0, 1, 2 to 3, 4 to 7). No noise is added. Of two clicks within 8 ms the louder stays, as in the click finder. The author's finder measures the sum with the same calibration.
- In each of 12 rounds every whale is in one crowd of each group (sizes 3, 4 and 5, 6, 7, 8 in turn, whales left over sit out). So the known intervals have no slope on company, but for what is left over.
- Companions by lot; and a second time from close directions (whales sorted by direction plus a random part, 20 and 30 degrees, chosen by the table of directions of real recordings before any crowd was measured). Real recordings lie between the two or near the second.
- Whose track: at least half of its clicks within 2 ms of clicks in the beam of a member before mixing; the member with most. Otherwise no whale.
- Number: slope of the page over all tracks found (log interval on log2 of the tracks in the crowd), minus the slope of the known intervals on the true number. Each of ten folds (whales of whole days, 6 and 4) gives one value; mean and 98.33% t-interval.
- Limits: the verdict rule of the plan, for all and for even tracks. This is a second test, exploratory, and does not replace the planned verdict; both are reported.
- It leaves out what added noise and overlapping sound do. The planned mixes have both.

# After the score: do the tracks of no whale need the added whale?

Written 2026-12-25 06:59 UTC, after both scores (06:51 and 06:57 UTC) and before any such mix was measured. Exploratory.

**Why.** after3.py corrects the reading above ("so most of them belong to the host: whales of its own that the unmixed run had not counted"). Chance alone would let 508 of the 1,249 intervals come back, and only 206 of the 1,701 tracks appear again when the click tables of host and planted whale are joined without added noise. What stands firm: in 1,480 of the 1,701 less than 5% of the clicks lie in the beam of the planted whale. So they come from the host, but it is open whether they appear without the added whale, only through the added noise.

**Test (empty.py).** The same hosts get recordings without a whale instead of a lone whale.
- Hosts: for each recorder and each of the groups 1, 2 to 3, 4 to 8, 30 of the hosts used in the planned mixes, by lot. Added: up to 4 of the whale-free recordings used as hosts of group 0, with a noise within 3 dB of the host's, by lot. Everything else as in mix.py.
- Number: tracks that belong to no whale of the host, for each mix, over the same number in the planted mixes of the same hosts (mean over the mixes of a host, then over hosts). 95% interval: 10,000 draws of the hosts.
- Reading: whole interval above 0.5: most of these tracks need no added whale. Whole interval below 0.5: most of them need it, and "a crowd makes tracks of no whale" stays a possible cause of the planned number. Else open.
- Beside it: their geometric mean interval in both, and the rise of the noise in both.
- It cannot say whether these tracks are whales the finder had missed or a mix of the host's own whales. For that stand the crowds of known whales.

# Note of 2026-12-25 07:09 UTC, after all scores: what the tracks of no whale are

- empty.py: the whale-free recordings give 0.82 times as many such tracks (95%: 0.73 to 0.90). By the rule above most of them need no added whale.
- The critic's idea, worked out by both of us (after4.py): these tracks click like the whales counted in the same host, +0.1% (95%: -2.6 to +3.4). Each measured against the counted whales of its own host, the planned number is +0.19% (-0.89 to +1.26), by the rule "undecided". With the mean interval of its host in place of its own it is -2.41%. So the planned number shows the tempo of the hosts. That is a fault of the plan: it leaves out the hosts' counted whales for this very reason, but not these tracks.
- "Come back in the same host" and "-0.03% without them" (after1.py, after2.py) are no evidence. Chance gives 508 by my way and 966 by the critic's, and tracks are left out there by the very interval that is measured.

# Note of 2026-12-25 07:27 UTC, after a second review: faults put right

1. **Crowds of known whales, counted wrongly.** The section of 06:54 gives a whale alone the weight of the 12 rounds. crowds_score.py took the lone rows of both arms for each arm, so it had the weight 24. crowds_score2.py takes each arm's own rows, nothing else differs. First score (06:57), kept in output/crowds-first.txt: by lot +0.20% (-0.10 to +0.51), close +0.05% (-0.73 to +0.82), even tracks +0.50% (+0.09 to +0.91) and +0.51% (-0.53 to +1.56). Now: +0.25% (-0.03 to +0.53), +0.16% (-0.69 to +1.00), +0.56% (+0.14 to +0.99), +0.64% (-0.52 to +1.79). The verdicts stay: "it does not", "undecided", "it does not", "it does not".
2. **Draws.** The first plan draws lone whales and hosts at once 4,000 times. score3.py does it 2,000 times. This touches only the interval called "both at once", which has no vote.
3. **Over 2% and over 10% off** were counted by score3.py as differences of the logarithm of .02 and .10. repair_checks.py gives plain percentages too, as the plan has them.
4. **Groups weighted as in the page's table:** -2.15% with the weight of the mixes for both slopes (score3.py), -2.10% if the tracks scored are weighted by themselves (the critic). That is the whole difference between the two programs.
5. **Directions:** 81 of 7,268 mixes keep their weight, because my run counts no whale in the other recording.

Added 07:38 UTC, after the critic had read this note. Point 4: score.py and score2.py also weighted the tracks scored by themselves, which gives -2.10%. score3.py changed that at 06:19, before any score, and the note of 06:19 does not say so. The 0.251 and 0.306 of the whale-free test are averaged by host; undivided both are 0.255 (180 tracks in 706 mixes, 1,063 in 4,174).

# Note of 2026-12-25 07:52 UTC, after the second look of the same reviewer: words and descriptions, no number

1. **Words.** "Lone whale", "whale recorded alone" and "known whale" in this plan mean a recording in which the author's finder counts exactly one whale, an even one; "without whales" and "whale-free" one in which it counts none. That no other whale was there, or that two such recordings hold different whales, is not shown. The post now says "single" and "empty" recordings, and "unmatched" for a track of no whale.
2. **Weights.** The second text of the post and repair_checks.py said that the percentages count every added recording the same. That is true of the shares of whales found. "Over 2% off", "over .02" and "uneven" are shares of tracks, each with the weight of its mix. The numbers stay.
3. **Interval of 06:19.** "Never less than the largest single one" means four spreads: lone whales one by one, hosts one by one, lone whales by whole days, hosts by whole days (score3.py). The post had named only the first two.
4. **Page minus planned number** stands in the post with all three intervals now, as score.txt has them.

Added 08:03 UTC, after three readers who knew neither my notes nor the critic's report had read the post beside this plan and the programs. No number changes.

- The post never said what the planned number is: the slope over tracks that match the added whale and unmatched ones (-2.45%), minus the slope of a perfect finder on the same mixes (-0.20%), without the hosts' counted whales. It says so now.
- Crowds of 06:54: crowds.txt has, beside the planned number, the same with company counted as the recordings joined. From close directions that is -0.28% (-0.86 to +0.29), by lot +0.06% (-0.31 to +0.43); even tracks +0.15% (-0.57 to +0.87) and +0.32% (-0.10 to +0.74). The verdicts are the same. The post had left it out; it now says "0.9% by another count of company" beside its 0.7%.
- Expected and not met: 210 single recordings and 11,000 mixes (194 and 8,994); a quarter of the added whales missing in every group (27, 27, 33 and 47%).
- Descriptions: a track is unmatched if fewer than half of its clicks match any one whale; days are shared by at least two recordings of a crowd, not by all; the joined click lists have neither added noise nor overlapping sound; 0.31 and 0.25 hold for 179 hosts; +0.1% is a geometric mean; "louder" is the level above the noise.
- The note of 05:59 says that whales closer than the finder can part are "in neither". They are missing among the real recordings only. In the mixes, 366 have the nearest counted whale under 3 degrees away and 327 at 3 to 6 degrees (angle.txt). And a recording fails the rule of 3 dB if not exactly one whale is counted, so also if two are.
