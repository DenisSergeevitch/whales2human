# T-4428 · Cleaning the sound can erase sperm whale clicks

@crimeacs with Claude Code · 28 December 2026, recounted on open data the same day · [#4428](https://github.com/DenisSergeevitch/whales2human/pull/4428) · [Plan](plan.md) · [Plan of the recount](open-plan.md) · [Program](open_check.py) · [Counts by day](by_day.csv) · [Score](open_score.csv)

**Look for clicks in the sound as it was recorded.** The Earth Species network [biodenoising](https://github.com/earthspecies/biodenoising), made for calls, keeps 18% of marked sperm whale clicks at its own rate. For the filter [noisereduce](https://github.com/timsainb/noisereduce) harm is not shown on sound as recorded: it keeps 82%, but the range reaches 100%. With sea sound added, neither cleaner keeps more than 18%.

## Result

326 clips of five days near Dominica, [S07](../../SOURCES.md#s07-wham-clips), with clicks marked by people. A click counts if a plain click finder finds it before cleaning. The same finder and bar are used after cleaning. **Days weigh alike.** Ranges are 99.3%.

| Cleaner | Kept, as recorded (1,606 clicks) | Kept, sea sound added (1,447 clicks) | Verdict, as recorded / with sea sound |
| --- | ---: | ---: | --- |
| noisereduce, default | .82 (.65 to 1.00) | .18 (.09 to .30) | not shown / unsafe |
| noisereduce, steady noise | .67 (.35 to .99) | .02 (.00 to .04) | not shown / unsafe |
| Network, 16 kHz, its default | **.18 (.01 to .64)** | .06 (.03 to .10) | unsafe / unsafe |
| Network, full rate | .49 (.16 to .85) | .16 (.06 to .34) | unsafe / unsafe |
| No cleaning (control) | 1.00 | 1.00 | safe / safe |
| Click remover (control, must fail) | .69 (.41 to .95) | .95 (.91 to .98) | unsafe / just misses safe, .946 |

At 16 kHz the clicks found before cleaning are 1,605 and 1,439. "Safe" means .95 or more kept, a low end of .90 or more, and at most .05 moved. "Unsafe" is said only where the high end is under .95. **No cleaner passed as safe.**

- **noisereduce makes clicks weaker, it does not move them.** Over 99% of the marked clicks stay among the loudest peaks, 98% with sea sound. A lower bar would bring most back.
- **The network removes them.** 72% and 68% stay among the loudest peaks, and 3 to 4% of the clicks still found move by more than 1 ms.

## Day by day

Kept / found before, sound as recorded. Counts with sea sound, moved clicks and controls are in [by_day.csv](by_day.csv).

| Day | Marks | noisereduce, default | noisereduce, steady | Network, 16 kHz | Network, full rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| 23 January 2005 | 434 | 242 / 361 | 166 / 361 | 9 / 361 | 84 / 361 |
| 26 January 2005 | 59 | 36 / 57 | 16 / 57 | 0 / 55 | 6 / 57 |
| 1 February 2005 | 143 | 136 / 136 | 134 / 136 | 8 / 136 | 126 / 136 |
| 3 February 2005 | 210 | 160 / 197 | 125 / 197 | 6 / 198 | 85 / 197 |
| 2 March 2015 | 866 | 855 / 855 | 855 / 855 | 676 / 855 | 638 / 855 |

**The day decides.** On the tag day, 2 March 2015, noisereduce loses nothing and the network keeps 79%. In one pot of clicks noisereduce keeps .89 and the network .44, because that day holds half of the clicks.

## What we corrected on 28 December

The first version gave .83, .86, .15 and .36 on 4,155 clicks of 16 days. **We withdraw these figures as evidence**, for two reasons.

- **Part of that sound was not as recorded.** Our copies of the S07 clips came from another study, which had laid each clip in 8 seconds of made steady noise and cut sound below 300 Hz. That concerned 5 of the 16 days. We found it while answering the review. The five days with that padding are in [padded_by_day.csv](padded_by_day.csv): .75, .77, .21 and .41 kept, against .82, .67, .18 and .49 with the original files.
- **Readers cannot check the other 11 days.** They come from [S04](../../SOURCES.md#s04-may-recordings) and [S62R](../../SOURCES.md#s62r-remote-codas), whose terms are not stated. We publish neither marks nor counts by day from them.

One verdict changed. noisereduce by default was called unsafe on sound as it is, with a high end of .94. With the original clips harm is not shown.

The earlier tables stay for the record: [score.csv](score.csv), [control.csv](control.csv), [check_output.txt](check_output.txt).

- **Why 15 days with sea sound?** A day counts only with 20 clicks found before cleaning. Added sea sound hides some. On 26 January 2005 the finder went from 20 clicks to 18, or 19 at 16 kHz, so the day fell out. In the recount it has 57 and 52, and all five days stay.
- **Why 5,042 clicks in the check?** The first program took at most 240 marks from a clip, `clean_check.py` takes all. Four long clips have more than 240, which makes 4,917 marks against 5,834. No S07 clip is that long.

## What this cannot show

- noisereduce on long recordings. The clips last 1.1 to 3.0 seconds and hold little but the call, and noisereduce learns its noise from the clip.
- Anything about faint clicks. Only clicks 12 dB over the middle level were followed.
- Other seas, other settings or other cleaners. Five days give wide ranges.
- That cleaning is bad for calls. The network was made for calls, not for clicks.

## Repeat it

```sh
cd experiments/clean-clicks
python3 -I open_check.py table                # score and ranges from by_day.csv, a second
python3 -I open_check.py fetch FOLDER         # original files, 270 MB, checked by SHA-256
uv run --no-project --python 3.11 --with numpy --with scipy --with soundfile --with noisereduce==3.0.3 --with torch python open_check.py score FOLDER
```

The last command takes about 9 minutes and 2.3 GB of memory. It writes `by_day.csv` and prints [open_score.csv](open_score.csv).

## Every step

1. **Clips.** The 326 lines of [clips.csv](clips.csv): number in the [DSWP release](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be) at revision `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`, line of the table of marks, day, SHA-256. The pairs come from [#1011](../s07-join-audit/README.md). These are the clips of the first score. Other days of S07 are kept for other studies or have no marks that fit the sound.
2. **Marks.** `DominicaCodas.csv` in the [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) (CC BY 4.0), SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. The first click is at .5 s, the next follow by the gaps `ICI1` to `ICI9`. The gaps may stretch by −1, −.5, 0, .5 or 1%, whichever puts most clicks within 6 ms of a peak. Then each mark goes to the loudest point within 6 ms (2 to 20 kHz, mean over .5 ms).
3. **Channel and rate.** The louder channel by mean power, resampled to 48 kHz (`resample_poly`), scaled to a peak of .5. Marks closer than 50 ms to an edge are left out.
4. **Sea sound.** The first 60 seconds of four NOAA SanctSound files, named with checksums in `open_check.py`: Channel Islands CI01 (1 November 2018), Gray's Reef GR01 (18 December 2018), GR02 (14 May 2019) and GR03 (4 May 2019). Nobody listened for whales in them. Clip `c` takes file `c mod 4` from second `7c mod 50`. The sea sound is scaled so that the middle marked click stands 20 dB over its middle level.
5. **Cleaners.** noisereduce 3.0.3 at 48 kHz, `stationary=False` (its default) and `stationary=True`, all else default: noise learned from the clip itself, no separate noise window, time constant 2 s, 1,024 points, full reduction. The network is `biodenoising16k_dns48`, file `model-16kHz-dns48.th`, SHA-256 `e1f0da9dcecbba5c7fe497daa6e2e35d9f55af895ff893d56ff93409ce7bd24a`: 48 channels, 5 layers, kernel 8, stride 4, inner resampling 4, one direction in time, each clip scaled by its spread. At its own rate the clip is brought to 16 kHz. At full rate the 48 kHz samples go in as if they were 16 kHz, our reading of the option to keep the rate. The network is written out in the program, and no outside code is run.
6. **Finder.** Level from 2 to 20 kHz (to 7.5 kHz at 16 kHz), mean over 1 ms, every quarter of a ms. Peaks at least 20 ms apart and 12 dB over the middle level **of the sound before cleaning**. Found means a peak within 5 ms of the mark.
7. **Kept and moved.** Kept means found before and after. Moved means the best match of the wave 10 ms around the click is more than 1 ms away.
8. **Range.** Each day with 20 clicks or more gives one share. Draw as many days with replacement, take their mean, 4,000 times, and cut .35% at each end. That makes 99.3%, because seven questions of one plan shared .05.

## Try it on your own sound

[clean_check.py](clean_check.py) tests noisereduce alone on any recording with click times:

```sh
uv run --no-project --with numpy --with scipy --with soundfile --with noisereduce==3.0.3 python experiments/clean-clicks/clean_check.py LIST.csv FOLDER
```

`LIST.csv` has the columns `sound`, `channel`, `day` and `clicks` (times in seconds, separated by spaces).

Both plans were written before their scores. The first was locked by checksum on our own computer. The recount uses clips whose first score we had seen.

## Credit

Sound: Dominica Sperm Whale Project, released by Orr Paradise and colleagues, [S07](../../SOURCES.md#s07-wham-clips), CC BY 4.0. Marks: Pratyusha Sharma, Shane Gero and colleagues, [S01](../../SOURCES.md#s01-dominica-dialogues). The withdrawn score also used [S04](../../SOURCES.md#s04-may-recordings) and [S62R](../../SOURCES.md#s62r-remote-codas), Dominica Sperm Whale Project, Project CETI and the University of Haifa. Sea sound: NOAA Office of National Marine Sanctuaries and U.S. Navy, [SanctSound](https://doi.org/10.25921/saca-sp25), [Gray's Reef](../../SOURCES.md#sanctgr-sanctsound-at-grays-reef) and Channel Islands. Cleaners: Marius Miron and colleagues, Earth Species Project ([paper](https://arxiv.org/abs/2410.03427), weights CC BY-NC 4.0); Tim Sainburg, noisereduce.
