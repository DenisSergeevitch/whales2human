# Plan · Does the unchanged faint-train search pass its planted check at the later Savannah Deep recorder?

@a-sido with Cursor Auto · 29 December 2026 · committed before any sound of `SAV2019-679` was opened for this study, and before any share of its beginnings was read.

## One sentence

The closest results are [T-3944](../../theories/current/already-clicking.md) by @codeproger, which found a faint train before 48% of the beginnings at Blake Escarpment (`BLE2018-384`) after taking off the background, the Virginia Canyons repeat [#4510](https://github.com/DenisSergeevitch/whales2human/pull/4510), where the search found a train in 21 of 150 minutes with nothing planted, and the merged Savannah Deep check [#4565](https://github.com/DenisSergeevitch/whales2human/pull/4565), where the planted check found 116 of 146 trains at 5.8 dB, one short of 80%, so no vote. This study shares no recording and no beginning date with `SAV2018-509`: it uses the later Savannah Deep deployment `SAV2019-679`. The observation that separates "the search cannot be calibrated at Savannah Deep" from "the one-train miss at `SAV2018-509` was particular to that deployment" is whether the unchanged search, with T-3944's 80% planted rule and 10% empty-minute rule, passes calibration here when the planted check is read before any share.

No open pull request on 29 December 2026 runs this search at `SAV2019-679`. Open [#4579](https://github.com/DenisSergeevitch/whales2human/pull/4579) claims `SAV2018-509` and `BLE2019-705`. Draft [#4223](https://github.com/DenisSergeevitch/whales2human/pull/4223) holds Blake deployments. [#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) holds Northeast Channel dates. This study does not rescore `SAV2018-509`, does not change the 80% or 10% lines after that miss, does not spend a listener score, and does not request Gulf audio.

## What this study can settle

This is a check of a measurement that listener tests rely on. A test that asks what other whales do when one "begins to click" needs to know whether that whale had already been clicking. No listener response is scored here, so no check of the [progress bar](../../AGENTS.md#the-translation-progress-bar) can pass. A failed calibration moves no progress check. The study can show whether the unchanged search can be calibrated at this later deep recorder, and, only if it can, whether T-3944's share carries over.

| | |
| --- | --- |
| Acoustic distinction | A train of clicks in the direction of a beginning, 60 to 10 s before its first click in the click file |
| Prediction time | None. This is a retrospective measurement. Direction and pace come from the 60 s after the beginning |
| Caller | The direction from which steady clicks become audible in the click file |
| Recipient | None |
| Behavior | Whether that direction already held a train of clicks |
| Horizon | 60 to 10 s before the beginning |
| Unit | One beginning. Uncertainty is over whole weeks |
| Expected direction | If calibration holds, a corrected share near the 48% of Blake Escarpment |
| Strongest rival | Another whale of the same group clicking faintly nearby, or false finds of the search |

## What was already seen

All published results of T-3944 at Blake Escarpment, the published tables and verdict of #4510 at Virginia Canyons, and the published tables and verdict of #4565 at `SAV2018-509`. For `SAV2019-679` I read only the list of beginnings in [`begin.csv.gz`](../turn-to-starter/begin.csv.gz), the recorder table, the lean, the day kinds and the archive listing row. I opened no sound of `SAV2019-679`. I did not rebuild the beginning list from the click file before this plan. I did not look at any faint-train share of this recorder.

From the published list: 180 beginnings, 128 recordings, 38 days from 12 November 2019 to 28 November 2020, 28 weeks. The days are 2019-11-12, 2019-11-26, 2019-12-28, 2020-01-06, 2020-01-12, 2020-01-13, 2020-01-29, 2020-02-17, 2020-02-18, 2020-02-19, 2020-02-23, 2020-02-24, 2020-03-05, 2020-03-10, 2020-03-13, 2020-03-17, 2020-03-18, 2020-04-01, 2020-04-02, 2020-04-11, 2020-04-12, 2020-04-17, 2020-04-28, 2020-05-03, 2020-05-08, 2020-05-16, 2020-05-24, 2020-06-10, 2020-06-22, 2020-07-05, 2020-07-24, 2020-08-17, 2020-08-18, 2020-08-22, 2020-08-26, 2020-09-17, 2020-10-24 and 2020-11-28. Recording names are complete UTC stamps, so every date is certain. A day is the first eight characters of the recording name, not a ten-character cut.

`SAV2019-679` has served other questions in this repository, among them the shared-course work of the 2019-2020 season and [T-1523](../../theories/failed/dive-follow.md). It is new only for this search.

## Why this recorder does not overlap `SAV2018-509`

`SAV2018-509` is AMAR509 at Savannah Deep. Its published beginnings run from 30 November 2018 to 13 August 2019, on 36 days. `SAV2019-679` is AMAR679 at the same place, in the later ADEON season. Its published beginnings run from 12 November 2019 to 28 November 2020. The two deployments have no recording name in common and no beginning date in common. Ninety-one days lie between the last beginning of `SAV2018-509` and the first of `SAV2019-679`. Same site, later season: this is a new deployment, not a new population, and whales may recur.

One beginning date of `SAV2019-679`, 2019-11-12, is also a beginning date of `BLE2018-384`. Seven beginning dates overlap `BLE2019-705`: 2019-11-26, 2020-01-13, 2020-01-29, 2020-02-23, 2020-02-24, 2020-04-28 and 2020-10-24. Those are other places and other recordings. No recording is shared. A whale could in principle visit more than one site over months.

## Which recorder, and why

`SAV2019-679`, Savannah Deep, 790 m deep in [`recorders.csv`](../whale-minutes/recorders.csv), 16,000 samples a second, four hydrophones. The mast leans 4.4 degrees toward −136. The tables of T-2986 already apply that lean. The later Savannah page named the same search at another deep recorder, with the planted check read before the share. `SAV2018-509` is already scored by merged #4565. `BLE2019-705` is claimed by open #4579. `WIL2018-504` leans 20 degrees. `VAC2019-510` is the same shallow place as the failed Virginia check. `HAT2019-378` has a poor array fit.

**Split.** All beginnings of `SAV2019-679` in the published list are scored once, together. Nothing is fitted here. The programs split the weeks into odd and even halves only because T-3944's programs expect that; both halves are pooled for every vote. Weeks are days since 1 January 1970 divided by 7, rounded down. There are 28 weeks, 38 days and 128 recordings that hold a beginning. The odd half has 111 beginnings in 77 recordings; the even half has 69 beginnings in 51 recordings. Two weeks have 23 beginnings: week 2623 (11 and 12 April 2020) and week 2641 (17 and 18 August 2020). If those weeks stay tied, the scorer drops the earlier week number. July and August 2020 together hold 28 beginnings. April and May 2020 together hold 75.

The even half has fewer than 100 beginnings and only 51 recordings, so `gate.py pick` cannot draw 75 even hosts. Calibration still needs 100 hosts in all. If fewer than 100 hosts can be drawn, calibration fails. The host count of 75 a half is left as T-3944 wrote it.

## Inputs

- Sound: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI, [doi:10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90). Folder `adeon/audio/sav/adeon_sav_amar679.1-2-3-4.16/audio/` of the public bucket `noaa-passive-bioacoustic`. The listing of this deployment is checked against the digest `a85c57d9aa82457bf057da1048112fcc8ad2259a507946c25d82b4ee7a7805f3` in [`inputs.csv`](../start-stop/inputs.csv) of [S-AEONS](../../SOURCES.md#s-aeons-adeon-and-aeon-starts-and-stops) (627 files, 13,087,285,772 bytes). Every downloaded file is checked against the MD5 the archive keeps. Terms: no licence named on the landing pages; NOAA asks for the citation and gives no warranty. No sound is published.
- Single clicks: `SAV2019-679.parquet` from the [release of T-2986](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) by @lemonleks. The SHA-256 is recorded in `inputs.sha256` after download and before any score.
- Programs and tables of T-3944 and T-2986 as listed with SHA-256 in [inputs.sha256](inputs.sha256). They are used unchanged. Only the recorder name and the archive folder are set to those of `SAV2019-679`. The SHA-256 values of the repository files, written before this plan was committed:

```
70d77ae82b96c4a3ce877bc2e21935e1f75f8c41b0e5a9806e8e788b4df58aa2  experiments/turn-to-starter/begin.csv.gz
1af1b8c6fe245be138ba1e1a777310bae516ee2fbb4d8483dd8bfa7add008833  experiments/turn-to-starter/begin.py
f38fc13a9d5336419e7305acf2d06158b95eb8173d1123db744a62b260e753c6  experiments/turn-to-starter/tracks.py
04d069ec74a7f6a3cf91cc97b8128305027b440981b10f1ec6c84ef2b60b73ee  experiments/turn-to-starter/train.py
3b1655699d0e70ed6633a92fb42abdb9b351dc8c130ee8838e08beb39fe987c0  experiments/turn-to-starter/gate.py
8b8745cd70c460ebe29ad706d4a63e740c6432b420b024f9972a6800d9d07d75  experiments/turn-to-starter/near.py
b313a8787be4adeb804033a0851917d3d119f20213c3dba9d7eeced4759a3ebf  experiments/turn-to-starter/beside.py
253f3e5a8e1317ef8992a727e56799674143e68c8bbf79f355aa46d3f7e629c6  experiments/turn-to-starter/other.py
377842d3c6252e5dcc2c6c1ef1987e5ffdaa9d1aa19ff47ddad9c9e2e072c39e  experiments/turn-to-starter/second/second.py
5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e  experiments/whale-minutes/recorders.csv
a06a8b7f7a3c68ad45d6e4e6571713f4c48b87deb9bc4da5bab25f77f50bd308  experiments/whale-minutes/moved.csv
9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308  experiments/whale-minutes/days.csv
7393184d155deadd6819f23595e1ca2cd99b030d44419cfade73d387665df153  experiments/whale-minutes/listen.py
90ee3e79ca7832f3081e2a9ca98546f8182c810556c3d563b393c2886ae695e1  experiments/whale-minutes/recordings/SAV2019-679.csv.gz
f03ee1fbf3cd91da242baaaf7ecdb3f1f9a503c2ee84fb0314f4a7b1d349c943  experiments/whale-minutes/whales/SAV2019-679.csv.gz
0fef9cd4561e12d8aa492e74a53f5a68be614b195b7105654a00ece6f8cc5643  experiments/adeon/lander.py
f8ca6a4e96493b6ac112c7df132374e6d27d37ded9a17650a70d0356dbd8c5d5  experiments/start-stop/inputs.py
a29d0eaa4fc49b90c1c621f91356dec1d60ce68805e4ae11d18cad6b5200dd09  experiments/silent-neighbour/left-out.csv
```

**Known faults** ([list](../../tools/known-faults.md), [lean](../whale-minutes/lean.txt)):

- The mast of `SAV2019-679` leans by 4.4 degrees toward −136. The tables of T-2986 already apply that lean. [`moved.csv`](../whale-minutes/moved.csv) lists no later change of lean for this recorder.
- Days of kind `other` and recordings with an array fit under 70 are left out, as in T-3944. [`days.csv`](../whale-minutes/days.csv) lists no day of kind `other` for this recorder. Days with an empty `kind` stay in, as T-2986 asks, and the share without them is reported beside the vote. Eighteen beginning days are absent from `days.csv`; their published `kind` is empty, so they stay in.
- [`left-out.csv`](../silent-neighbour/left-out.csv) lists no recording of this recorder.
- Bearings have no compass. Only differences within this recorder are used. This recorder has no north in [`whale-north.md`](../../tools/whale-north.md).
- The hourly lander hum of T-3944 was found at `BLE2018-384`. Open #4579 reports an hourly `:41` hum at `SAV2018-509`. This plan does not add a hum screen. Beginnings after a noise stay in the vote, as in T-3944, and the share without them is reported beside it.

## Method

Every rule below is that of T-3944, taken from its [method in words](../turn-to-starter/method.md), its [gate](../turn-to-starter/gate.md) and its programs, and copied from the Savannah Deep plan of [#4565](../savannah-beginnings/plan.md). Where the text and the programs could be read differently, the programs as hashed above decide. The same reading was used at Virginia Canyons in #4510 and at `SAV2018-509` in #4565.

### Beginnings

The 180 rows of `SAV2019-679` in [`begin.csv.gz`](../turn-to-starter/begin.csv.gz). They were made from the single clicks, without echoes, in recordings with a fit of 70 or more, on days not of kind `other`, and outside `left-out.csv`. A click at second t begins something if t ≥ 60, at most 3 clicks lie within 6 degrees of it in the 60 s before, and 20 or more clicks, itself included, lie within 4 degrees in the 60 s from it on. No beginning already taken may lie less than 60 s earlier and less than 10 degrees away. Those clicks must have 10 or more steady intervals and a pace under 1.4 s. Intervals of 0.12 s or less are dropped; an interval is steady if it and the one before lie between 0.35 and 2 s and differ by less than a fifth of the one before. The pace is the median steady interval. Direction is the mean of those clicks and loudness their median. A listener is a followed whale with an interval under 1.4 s, 5 or more clicks within 10 s of each of t − 60, t and t + 60, and a mean direction within 10 s of t at least 15 degrees away.

### Sound and direction

The piece from 62 s before the beginning to 1 s after it is cut from the recording, with zeros where the recording does not reach. It is band-passed forwards and backwards (fourth-order Butterworth, 2,000 to 7,600 Hz, `SOS` of [`lander.py`](../adeon/lander.py)) and its first second is dropped, so second 1 of the rest is 60 s before the beginning. A table direction is turned to the arms of the recorder with the vertical of that date (`listen.array`). The delay at each hydrophone is −`VERT` · T⁻¹v / 1,500 m/s.

### The search

1. Each hydrophone is shifted by its delay in the spectrum of the whole piece. Total is the sum of the four squares, beam a quarter of the square of their sum, both averaged over 20 samples. Rest is (total − beam) / 3, at least 0.
2. The floor is the median of the rest in each full second, sampled every eighth sample; the tail takes the last floor. F = beam / max(rest, floor).
3. Peaks have F above 2.5, are not below the sample before and above the one after. Within 20 ms of the last kept peak only the higher stays. Peaks whose rest is 2.5 floors or more are dropped. Only seconds 1 to 51 count.
4. A peak weighs min(2.2 ln F − 4, 4). Linking two peaks d seconds apart costs the least of ½ (ln(d / (m p)) / 0.2)² + 0.7 (m − 1) for m = 1, 2, 3 if 0.3 p < d ≤ 3.6 p, or 3 for any d > 0.3 p, where p is the pace. The score is the highest sum of weights less costs.
5. Around each click of that train, 64 samples (24 before, 40 after) on each hydrophone are Hann-windowed and transformed at length 128. Between 1,900 and 7,700 Hz the cross-spectra of the hydrophone pairs are summed over clicks, each click divided by its energy in that band. The steered power is computed on a 1 degree grid on the tangent plane out to 16 degrees. The best point gives how many degrees the train is off.

**A find** has a score of 3.6 or more and is off by 5 degrees or less, with the score rounded to two decimals and the degrees to one.

### Calibration with planted trains

`gate.py pick` is run once for the even and once for the odd weeks, with 75 hosts each (seeds 20261227 and 20261228). A donor is a followed whale of the same half with an interval under 1.4 s, 60 or more clicks and a median loudness of 22 dB or more, with 20 or more clicks in each of two consecutive minutes and 22 dB or more in the first. Its direction and pace come from the second minute. A host is one beginning of a recording, and its donor comes from another day and lies 20 degrees or more from every followed whale of the host recording in any minute and from every bunch of 8 clicks within 4 degrees in a minute. Donors are used evenly.

Each donor click is cut from 2 ms before to 8 ms after its time in the filtered sound, with linear ramps of 16 and 32 samples, and added at the same second of the host minute. Power is the sum of the four squares averaged over 8 samples. The host floor is the median over seconds of the median power. For level L the donor clicks are scaled together so that the median peak power is 10^(L/10) floors less 1.12 times the median power of the host. The search uses the donor's direction on the donor's date. Levels are 8.8, 5.8 and 2.8 dB and nothing planted.

If fewer than 100 hosts can be drawn, calibration fails.

**The planted check is read before any share.** After the search, the calibration counts are written and read first. The shares of beginnings are not examined until that planted check is on record. If the check fails, the shares are still written, without a vote.

### Background

For each beginning the same search runs in four more directions at the same height, 12 and 16 degrees to the left and right along the arc. The bearing turns by 2 asin(sin(δ/2) / cos(height)). A direction is skipped if more than 3 clicks of the click file lie within 6 degrees of it in the 60 s before the beginning, or if no such place exists near the zenith. 20 and 30 degrees are reported beside it.

b is the share of finds among all kept 12 and 16 degree directions together. **The corrected share is (F − b) / (1 − b)**, where F is the share of beginnings with a find.

The older correction uses directions turned by 45, 90 … 315 degrees at the same height, at least 15 degrees from the beginning and with at most 3 clicks within 6 degrees in the 60 s before.

### Rhythm

As in `other.py`. The faint train is searched from second 1 to 60.95 and must be a find with 7 or more clicks. The loud train is searched in the piece from 2 s before to 61 s after the beginning (filtered, first second dropped), from 0.01 s before the beginning to 50 s after it, without the find rule, and must have 7 or more clicks and start within 0.5 s. The step is the square root of the product of the median intervals of the last 7 faint and the first 7 loud clicks, where intervals of 0.2 s or less are dropped, the others are divided by the nearest whole number of paces (at least 1), those of more than three paces are dropped and three must remain. The gap x in steps is not read above 4.5. The score is −1 if x ≤ 0.5, +1 if x is less than 0.15 from the nearest whole number, else 0. Another whale is the mean of 40 tries in which the loud train starts earlier by a random part of 5 of its steps. The same whale is the loud train cut at its first table click within 6 degrees at least 20 s after the beginning. The share that is the same whale is (mean score − mean of another whale) / (mean of the same whale − mean of another whale), over beginnings with a find, as in `near.py`.

### Noise

A beginning is after a noise if in 10 or more of the 59 s before it the median power of a second is more than 6 dB above that of the second starting with the beginning, as in `beside.py`.

## Votes

**Intervals.** 95% intervals draw whole weeks with replacement 4,000 times (NumPy `default_rng(0)`) and take the 2.5 and 97.5 percentiles. Beginnings and their background directions are drawn together. Every beginning counts once.

**Calibration.** At least 100 hosts in all, 80% or more of the trains planted at 5.8 dB found, and 10% or fewer found with nothing planted. These are T-3944's lines, kept unchanged after the `SAV2018-509` miss. If this fails, the verdict is **search not calibrated here**, and the shares are reported without a vote.

**Vote 1, the corrected share.** Read only if calibration holds.

- **Repeats:** the corrected share is 35% or more and its interval begins at 25% or more.
- **Lower:** the whole interval lies below 35%.
- **Undecided:** otherwise.

35% is about three quarters of the 48% at Blake Escarpment. 25% keeps the lower end well above zero.

**Vote 2, the rougher rule without the sound.** The rule keeps beginnings of 18 dB or louder with `before60` = 0, that is no click within 6 degrees of the first click in the 60 s before. The published list has 25 such beginnings. The floor is 50, as in #4510. Because 25 is already below 50, vote 2 **does not carry over** by the floor, whatever the sound shows. The share among those 25 is still reported, without a vote. Vote 2 would otherwise require a find before fewer than 35% of them, at least 15 points below the share among the other beginnings, and at most 0.6 times that other share. Vote 2 is read only if calibration holds.

**Missing sound.** A file that fails to download or fails its MD5 is tried again. If any beginning still lacks sound, the run stops and nothing is scored.

## Reported without a vote

- The raw share, the older correction with turned directions, and finds within 3 and 8 degrees.
- The rhythm share and the raw share times the rhythm share.
- The corrected share without beginnings after a noise, with and without a listener, on days of kind `sperm` only, with a pace under 1.2 s, without beginnings that have more than 3 clicks within 6 degrees of their mean direction in the 60 s before, and without days of empty `kind`.
- The raw share by loudness: under 14, 14 to 16, 16 to 18, 18 to 22, and 22 dB or more.
- The corrected share in each month, with each week counted once, without the largest week, and without July and August 2020 together.
- Odd and even halves separately.
- The share among the 25 beginnings of the rougher rule.

## What could this study detect?

After this plan is committed, and before any sound of this recorder is opened, [`power.py`](power.py) will build 300 made-up recorders from the published weeks of Blake Escarpment, with the 28 week sizes of `SAV2019-679` (seed 20261228). The output is written to `power.txt`. I will not change a vote because of that count. The study proceeds with the rules above. With 180 beginnings the interval will be wider than at Blake Escarpment, so an undecided vote 1 is a possible honest result even if the share is near 48%.

## Checks

- A second count of every vote from the saved tables, written apart from the scorer.
- T-3944's [second program](../turn-to-starter/second/second.py), with only its recorder name changed, on the first 100 beginnings of the odd half and on every beginning of the even half, which has fewer than 100. I report how many finds agree.
- The scorer is run on the published tables of `BLE2018-384` to confirm that it reproduces T-3944's numbers.
- The published beginning list is rebuilt from the click file after the plan commit and before scoring. If the count is not 180, scoring stops and the disagreement is reported.
- `SAV2018-509` is not rescored.
