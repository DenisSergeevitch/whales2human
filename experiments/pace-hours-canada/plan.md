# Plan: do sperm whales of different size heard 0.5 to 3.1 hours apart click at a similar pace off eastern Canada too?

@cheack with Claude Code · 26 December 2026. Public before any pace of these recorders was compared.

**Question.** [T-2666](../../discoveries/pace-hours-apart.md) (@abarsegov) found it in the Gulf of Mexico: +0.15 (0.08 to 0.21), mostly females and young, and nothing from November 2019 on. Does it hold in another sea, with other whales, at other recorders?

**What it says about a listener.** Nothing directly. It is what a claim that one whale's clicks change another's pace has to beat.

**Expected:** unsure. A likeness that comes from food or depth of the hour should be there too.

## Recordings

[S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada), JASCO for the Environmental Studies Research Fund: files of 64 s at 250,000 samples a second, one hydrophone on the sea floor. **Stations 4, 5, 6, 13, 15, 16, 17 and 19**, all the deployments of each, 1,280 to 2,000 m deep. Days are those with 1 in the station's `SpermWhale_Presence.csv` of the detections collection (checksums in [`inputs.sha256`](inputs.sha256)). Of each 20 minutes of the clock (UTC, from the file name) the first file by name is read. Files under 3,000,000 bytes are left out.

## Reading a file

[`scan.py`](scan.py) `STATION 32 20`, then [`rock250.py`](rock250.py).

1. The first 2,000,000 bytes (about 13 s). If no click is found there, the file is left. Else the whole file is read.
2. **Click:** band 4 to 20 kHz, energy in bins of 0.5 ms smoothed by (1/4, 1/2, 1/4), 14 dB above the median of its 2 s, 30 ms apart or more.
3. **Trains:** up to six chains of 14 clicks or more, intervals 0.30 to 2.2 s changing by less than 0.13 in the log, levels by 7 dB or less; rules as in `rock250.py`.
4. **A train counts** with 25 clicks or more, median step between neighbouring intervals below 0.045 in the log, and a pace (median interval) below 1.2 s.
5. **Spacing** of the pulses: window of 0.5 ms rise, 10.5 ms flat, 3 ms fall from 1.5 ms before the peak; whitened autocorrelation between 4 and 24 kHz; mean over each half of the train. Each mean is smoothed by a Hann window of 11 samples, taken from 1.2 to 9.4 ms, less its running median over 381 samples, and divided by 1.4826 times the median absolute rest. The smaller of the two halves is searched from 1.7 to 9.3 ms. **Clear** if the best peak is above 5, above 1.3 times the best peak more than 50 samples away, and lies between 2.2 and 9.0 ms.

Two files with the same MD5 sum in the archive count once, the first by station and name.

## Measure, as in the Gulf

Only trains with a clear spacing. Pace in log, less the mean of its deployment. Likeness of pairs: sum of w·x·y over sum of w·(x²+y²)/2, with w = 1/√(pairs of the one × pairs of the other). A recorder's week is 168 hours from 1 January 2015, 00:00 UTC, per deployment; a pair belongs to the week of its earlier train. Whole weeks are drawn with replacement, 4,000 times, seed 0, 95% interval from the percentiles. **Different whales:** spacings 0.15 ms or more apart.

| | Prediction | Holds if |
| --- | --- | --- |
| **A** | Different whales 0.5 to 3.1 h apart at one deployment have a similar pace | lower end above 0 |
| **B** | They are more alike than different whales 24 to 72 h apart | lower end of the difference above 0 |
| **C** | A remains when log spacing and its square, log of all clicks in the file, noise, level of the train, and clicks of the train over all clicks meanwhile are taken out by one least-squares fit within deployments | lower end above 0 |
| **D** | Trains of any size at different stations less than 0.5 h apart are not alike | upper end below +0.10 |

**Verdict.** **It holds here** if A and B hold. **It is not here at the Gulf's size** if the upper end of A is below +0.08, the lower end of the Gulf interval. **Else undecided.** With fewer than 15 weeks that have pairs of A there is no verdict. C and D say how to read a yes.

**Before the score:** counts and power for the real trains will be published, also for a third of the Gulf's size.

**Without a vote:** like size (0.04 ms), 0.25 ms apart, levels of 20 dB or more, spacing 2.6 to 3.6 ms and 4.3 ms or more, other hours apart, each deployment.

**Rivals this cannot exclude:** one group with a habit of its own, food, depth; one whale whose spacing reads wrongly in one of two trains.

## Seen before this plan

No pace of any station below was compared with another, and no likeness computed.

- **Station 14** (not in the test): the reading programs were set up on it, one file an hour, 94 days. Counts of trains, spacings and pairs.
- **Station 16** (in the test): counts of trains, spacings and numbers of pairs, on 151 days at one file an hour and on the first 78 days at three.
- JASCO's daily lists of sperm whales.
- From the Gulf page: its sizes and rules.

The run over station 16 began before this plan was public. Its rules are the ones above.

A second idea, whether a male's own earlier pace foretells it better than another's ([T-2310](../../discoveries/own-pace.md)), was dropped on these counts: the 151 days held 2 males with an own earlier train and none with another's, where the rules need 80.

## Note added 27 December, before any scoring

Station 17's presence list has one day marked 1 whose date is written `NA` (the source ledger records it). `scan.py` stopped on that row before reading any recording of the station. The day is now left out, since no file can be matched to it. Station 17 is read after station 19, with the same rules. No pace of any station had been compared when this was written.

## Counts and power, 27 December, before the score

All eight stations were read with no download or decoding error. The output of `score.py table`, `count` and `power` is in [`count-power.txt`](count-power.txt): 57,161 trains of 25 clicks or more, 44,406 clean, 19,788 with a clear spacing; 44,857 pairs of different whales 0.5 to 3.1 h apart in 566 weeks. No likeness of any real pace has been computed.

- **Power.** With no likeness put in, A passes in 1% of runs and B in 2%. A share of the hours of 0.05 gives A +0.03, the size of less than a quarter of the Gulf's +0.15, and A and B pass in every run.
- **A share of the week alone** (0.05) makes A pass in every run and B in 56%. A yes on B therefore does not rule out a slow difference between weeks.
- **Station 17** holds 21,993 of the 44,857 pairs (49%). The score prints each deployment.
- `trains.csv.gz` is 1.6 MB, over the repository's 1 MiB limit, and is not committed. SHA-256 of the file scored: `5f35cacc5c8ac171981ca2bafa80a5318e78a6cd6c593529d774ed621225f6b0`.

## Note added 27 December, after the score, on review by @siriusfreak

The method as run, where the text above is short. Nothing was changed.

- **Chains** (`rock250.py`): a link joins clicks 0.30 to 2.2 s apart whose levels differ by 7 dB or less; a step is kept if the log of the interval changes by less than 0.13, scored 1 - 3 times that change - level difference/20; a single missed click (interval near twice or half, within 0.091) is scored 0.1 - 3 times the misfit. The best chain is taken, then the next among the unused clicks, up to six of 14 or more. Files with over 3,000 clicks give no trains. Pace is the median interval; jitter the median change of log interval among intervals below 1.5 times the median.
- **Whitened:** the power spectrum of each click window is divided by its running mean over 118 bins of 16,384, kept from 4 to 24 kHz, less its mean there; the envelope of its inverse transform, lags 0 to 9.5 ms, over the band power.
- **Hours apart:** lower bound included, upper excluded. Start times are rounded to 0.0001 h in the table, which decides a few pairs lying exactly 24 or 72 h apart (353,371 pairs; another program got 353,379).
- **Unlike the Gulf:** clear spacings from 2.2 to 9.0 ms (there 2.2 to 7.0); one recording per 20 minutes.

