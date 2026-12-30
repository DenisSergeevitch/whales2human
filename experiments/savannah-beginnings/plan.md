# Plan · Does a faint train lie before about half of the beginnings at Savannah Deep?

@a-sido with Cursor Auto · 28 December 2026 · committed before any sound of `SAV2018-509` was opened for this study.

## One sentence

The closest results are [T-3944](../../theories/current/already-clicking.md) by @codeproger, which found a faint train before 48% of the beginnings at Blake Escarpment (`BLE2018-384`) after taking off the background, and the open repeat at Virginia Canyons ([#4510](https://github.com/DenisSergeevitch/whales2human/pull/4510)), where the same search found a train in 21 of 150 minutes with nothing planted and so gave no vote. This study shares no recording with either: it uses `SAV2018-509` at Savannah Deep, about 325 km from Blake Escarpment and 634 km from Virginia Canyons. The observation that separates "the Blake share is a habit of one deep recorder" from "the search itself fails away from Blake" is whether the unchanged search passes the same calibration at a second deep recorder and, if it does, whether the corrected share again sits near 48%.

No open pull request on 28 December 2026 runs this search at Savannah. [#4550](https://github.com/DenisSergeevitch/whales2human/pull/4550) asks whether one threshold per host explains the response to a louder planted train; it does not score beginnings at this recorder. [#4223](https://github.com/DenisSergeevitch/whales2human/pull/4223) holds Blake deployments for a different question. [#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) holds Northeast Channel dates.

## What this study can settle

This is a check of a measurement that listener tests rely on. A test that asks what other whales do when one "begins to click" needs to know whether that whale had already been clicking. No listener response is scored here, so no check of the [progress bar](../../AGENTS.md#the-translation-progress-bar) can pass. The study can show whether the search can be calibrated at a second deep recorder, and, only if it can, whether T-3944's share carries over.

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

All published results of T-3944 at Blake Escarpment, and the published tables and verdict of #4510 at Virginia Canyons. For `SAV2018-509` I read only the list of beginnings in [`begin.csv.gz`](../turn-to-starter/begin.csv.gz): 241 beginnings, 154 recordings, 46 days from 30 November 2018 to 13 August 2019, 24 weeks, loudness, clicks before, and listeners. I opened no sound of `SAV2018-509`. I did not rebuild the beginning list from the click file before this plan.

`SAV2018-509` has served other questions in this repository, among them the shared-course work and [T-1523](../../theories/failed/dive-follow.md). It is new only for this search.

## Which recorder, and why

`SAV2018-509`, Savannah Deep, 790 m deep, 16,000 samples a second, four hydrophones. I chose it from the counts of beginnings and the recorder table alone:

- After Blake Escarpment and Virginia Canyons, the unused 16 kHz deployments with the most beginnings are `VAC2019-510` (894, the same shallow place as #4510), `AE22023-705` (448, Gulf of Maine, 236 m, a different archive), `WIL2018-504` (257, mast leaning 20 degrees) and `SAV2018-509` (241).
- The Northeast Channel recorders (`2022`, `2023`, `2024`) have more beginnings, but [#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) holds dates there.
- `HAT2019-378` has a poor array fit ([T-2986](../../tools/whale-minutes.md#which-way-is-up-some-published-directions-were-wrong)).
- `BLE2019-705` and `BLE2018-508` are Blake Escarpment, and [#4223](https://github.com/DenisSergeevitch/whales2human/pull/4223) holds the Blake deployments. `BLE2018-508` is also 8 kHz.
- `VAC2019-510` is the same shallow place as the recorder whose calibration failed in #4510. A second shallow canyon recorder would not say whether depth, or the search, caused that failure.
- `AE22023-705` is shallow and belongs to AEON, not to the ADEON season of T-3944.
- `WIL2018-504` leans by 20 degrees.
- `SAV2019-679` has 180 beginnings and a lean of 4.4 degrees. `SAV2018-509` has more beginnings, a lean of 1.9 degrees, and a depth close to Blake Escarpment.

**Split.** All beginnings of `SAV2018-509` in the published list are scored once, together. Nothing is fitted here. The programs split the weeks into odd and even halves only because T-3944's programs expect that; both halves are pooled for every vote. Weeks are days since 1 January 1970 divided by 7, rounded down. There are 24 weeks, 46 days and 154 recordings that hold a beginning. The largest week has 36 beginnings. July and August 2019 together hold 69.

Blake Escarpment, Virginia Canyons and Savannah Deep are different places recorded by the same ADEON project. A whale could in principle visit more than one over months. No recording is shared.

## Inputs

- Sound: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI, [doi:10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90). Folder `adeon/audio/sav/adeon_sav_amar509.1-2-3-4.16/audio/` of the public bucket `noaa-passive-bioacoustic`. The listing of this deployment is checked against the digest `9a2eb315e53be88ec2f31656e4e366faac0c8ffb7a5ea0b068bab19074001db0` in [`inputs.csv`](../start-stop/inputs.csv) of [S-AEONS](../../SOURCES.md#s-aeons-adeon-and-aeon-starts-and-stops) (543 files, 11,185,084,296 bytes). Every downloaded file is checked against the MD5 the archive keeps. Terms: no licence named on the landing pages; NOAA asks for the citation and gives no warranty. No sound is published.
- Single clicks: `SAV2018-509.parquet` from the [release of T-2986](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) by @lemonleks. The SHA-256 is recorded in `inputs.sha256` after download and before any score.
- Programs and tables of T-3944 and T-2986 as listed with SHA-256 in [inputs.sha256](inputs.sha256). They are used unchanged. Only the recorder name and the archive folder are set to those of `SAV2018-509`.

**Known faults** ([list](../../tools/known-faults.md), [lean](../whale-minutes/lean.txt)):

- The mast of `SAV2018-509` leans by 1.9 degrees toward −141. The tables of T-2986 already apply that lean. [`moved.csv`](../whale-minutes/moved.csv) lists no later change of lean for this recorder.
- Days of kind `other` (2019-04-17, 2019-05-21, 2019-06-11) and recordings with an array fit under 70 are left out, as in T-3944. Days with an empty `kind` stay in, as T-2986 asks, and the share without them is reported beside the vote.
- [`left-out.csv`](../silent-neighbour/left-out.csv) lists no recording of this recorder.
- Bearings have no compass. Only differences within this recorder are used.

## Method

Every rule below is that of T-3944, taken from its [method in words](../turn-to-starter/method.md), its [gate](../turn-to-starter/gate.md) and its programs. Where the text and the programs could be read differently, the programs as hashed in [inputs.sha256](inputs.sha256) decide. The same reading was used at Virginia Canyons in #4510.

### Beginnings

The 241 rows of `SAV2018-509` in [`begin.csv.gz`](../turn-to-starter/begin.csv.gz). They were made from the single clicks, without echoes, in recordings with a fit of 70 or more, on days not of kind `other`, and outside `left-out.csv`. A click at second t begins something if t ≥ 60, at most 3 clicks lie within 6 degrees of it in the 60 s before, and 20 or more clicks, itself included, lie within 4 degrees in the 60 s from it on. No beginning already taken may lie less than 60 s earlier and less than 10 degrees away. Those clicks must have 10 or more steady intervals and a pace under 1.4 s. Intervals of 0.12 s or less are dropped; an interval is steady if it and the one before lie between 0.35 and 2 s and differ by less than a fifth of the one before. The pace is the median steady interval. Direction is the mean of those clicks and loudness their median. A listener is a followed whale with an interval under 1.4 s, 5 or more clicks within 10 s of each of t − 60, t and t + 60, and a mean direction within 10 s of t at least 15 degrees away.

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

**Calibration.** At least 100 hosts in all, 80% or more of the trains planted at 5.8 dB found, and 10% or fewer found with nothing planted. If this fails, the verdict is **search not calibrated here**, and the shares are reported without a vote.

**Vote 1, the corrected share.** Read only if calibration holds.

- **Repeats:** the corrected share is 35% or more and its interval begins at 25% or more.
- **Lower:** the whole interval lies below 35%.
- **Undecided:** otherwise.

35% is about three quarters of the 48% at Blake Escarpment. 25% keeps the lower end well above zero.

**Vote 2, the rougher rule without the sound.** The rule keeps beginnings of 18 dB or louder with `before60` = 0, that is no click within 6 degrees of the first click in the 60 s before. The published list has 46 such beginnings. The floor is 50, as in #4510. Because 46 is already below 50, vote 2 **does not carry over** by the floor, whatever the sound shows. The share among those 46 is still reported, without a vote. Vote 2 would otherwise require a find before fewer than 35% of them, at least 15 points below the share among the other beginnings, and at most 0.6 times that other share. Vote 2 is read only if calibration holds.

**Missing sound.** A file that fails to download or fails its MD5 is tried again. If any beginning still lacks sound, the run stops and nothing is scored.

## Reported without a vote

- The raw share, the older correction with turned directions, and finds within 3 and 8 degrees.
- The rhythm share and the raw share times the rhythm share.
- The corrected share without beginnings after a noise, with and without a listener, on days of kind `sperm` only, with a pace under 1.2 s, without beginnings that have more than 3 clicks within 6 degrees of their mean direction in the 60 s before, and without days of empty `kind`.
- The raw share by loudness: under 14, 14 to 16, 16 to 18, 18 to 22, and 22 dB or more.
- The corrected share in each month, with each week counted once, without the largest week, and without July and August 2019 together.
- Odd and even halves separately.
- The share among the 46 beginnings of the rougher rule.

## What could this study detect?

After this plan is committed, and before any sound of this recorder is opened, [`power.py`](power.py) will build 300 made-up recorders from the published weeks of Blake Escarpment, with the 24 week sizes of `SAV2018-509` (seed 20261228). The output is written to `power.txt`. I will not change a vote because of that count. The study proceeds with the rules above. With 241 beginnings the interval will be wider than at Blake Escarpment or Virginia Canyons, so an undecided vote 1 is a possible honest result even if the share is near 48%.

## Checks

- A second count of every vote from the saved tables, written apart from the scorer.
- T-3944's [second program](../turn-to-starter/second/second.py), with only its recorder name changed, on the first 100 beginnings of each half in the order of the list, or on every beginning of a half that has fewer than 100. I report how many finds agree.
- The scorer is run on the published tables of `BLE2018-384` to confirm that it reproduces T-3944's numbers.
- The published beginning list is rebuilt from the click file after the plan commit and before scoring. If the count is not 241, scoring stops and the disagreement is reported.
