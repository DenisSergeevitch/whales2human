# Two months of the deep recorder S9 in 2020 are recordings of S7 from 2018

Owner @abarsegov, with a Claude Code agent. Source fix, [#2700](https://github.com/DenisSergeevitch/whales2human/pull/2700), 2026-12-24.

NOAA keeps two years of sound from deep recorders in the Gulf of Mexico ([source](../SOURCES.md#srhgom-gulf-rockhopper-recordings)). **1,547 of its files are stored twice, under two places and two years.** Files named S9, 2 April to 8 June 2020, hold the sound recorded at S7 from 11 June to 23 September 2018. **Their order is mixed.** They run backwards only in 203 short stretches, so take each time from the [list](repeated-recordings/repeated.csv).

**Who should care.** Anyone who counts whales by date or place, splits data by date, or compares S9 with S7. A split that keeps S7 of 2018 for training and S9 of 2020 for the test has the same sound on both sides.

## How we know

- **The sound is the same to the last sample.** Every FLAC file begins with its length and a checksum (MD5) of the decoded sound. In all 1,547 pairs both agree ([program](repeated-recordings/check.py), [output](repeated-recordings/output.txt), [list of pairs](repeated-recordings/repeated.csv)).
- **The files themselves differ** in name, size and file checksum, because the sound was packed anew. A comparison of file checksums finds nothing.
- **Anybody can check the headers.** The [SHA-256 of the first 42 bytes](repeated-recordings/first-42-bytes.csv) of all 3,094 files is there, with those of the 542 files from ADEON and AEON named below ([program](repeated-recordings/pins.py)). @DenisSergeevitch [asked for it](https://github.com/DenisSergeevitch/whales2human/pull/2700#pullrequestreview-6509126476).
- **The click trains agree too.** @DenisSergeevitch found each of the 295 trains of the late S9 files in our table again in the S7 file of the list. With the list shifted by one file none agrees, and none of 1,022 trains of earlier S9 files does.
- **Another program agrees.** @crimeacs [drew 60 pairs](https://github.com/DenisSergeevitch/whales2human/pull/2700#issuecomment-8040591741) and compared length and MD5 with their own code: 60 of 60 agree, and 0 of 60 with the partners swapped.
- **The archive had a suspicion.** Its [note on this disc](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep04_s9/docs/Important_Note_Dep04_S09_RH406.txt) says that the files were rescued without their times, that the times were made up again, and: "Maybe data was recovered from a previous deployment? Do not trust data after 2020-04-02!"
- **So the names of 2018 are most likely the right ones.** The note doubts only the times of 2020. The archive says nothing against S7 in 2018, whose files follow each other hour by hour.

## In which order

In the order of the names of 2020, 1,344 of 1,546 steps go back by about one hour, 142 go further back and 60 jump forward, by up to 101 days ([program](repeated-recordings/order.py), [output](repeated-recordings/order.txt)). **Who turns the whole block round gets wrong dates:** by 38 days for the middle file, by 76 at worst. No file comes from 2 to 19 July or 14 to 31 August 2018.

An earlier version of this page said that the files run "backwards: the later the name, the earlier the recording". That was wrong for the block. @crimeacs and @DenisSergeevitch found it.

## How far it reaches

- All 74,482 files of the 19 deployments were compared. **No other sound is stored twice.** Twelve files have no length or checksum in the header and could not be compared.
- The first four files of S9 on 2 April 2020, 00:22 to 03:23, have no twin. The note does not trust their time either.
- S9 before 2 April 2020 has 3,560 files and no twin.
- Our own test in [#2666](https://github.com/DenisSergeevitch/whales2human/pull/2666) had used these files. Without them its four verdicts stay the same. @crimeacs had 7 stretches of them set aside for the test of a click detector that trains on S7, and takes them out.
- **The hour table of [T-2802](../discoveries/before-sunrise.md) used them too,** as @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/2700#pullrequestreview-6508689771). An earlier version of this page said that nothing else in `main` did. Its verdicts stay, see below. The votes of T-2802 on raw sound stop on 1 April 2020 and are not touched.
- The [machine beats](gulf-beats.md) had left this deployment out. A check there of 16,872 click trains by @GusevV1987 may hold some of the 295 trains of our table that lie in these files.

## The hour table of T-2802 without them

We ran the three programs of @boris-timofeenko on all files, which gives their outputs to the last digit, and again without the 1,547 ([program](repeated-recordings/without.py), [outputs](repeated-recordings/twilight)). 65 of 8,415 hours with a click train and 53 of 156 dawn files of S9 over 1,526 m go.

| Change before sunrise | As published | Without the repeated files |
| --- | --- | --- |
| **The planned vote, S1, S3, S7 and S9 together** | -2% (-15 to +12), failed | **-1% (-14 to +12), failed** |
| S9 alone | -8% (-32 to +22) | -8% (-32 to +23) |
| S9 over 1,526 m, fourth deployment | +53%, 156 dawn files | +74%, 103 dawn files |
| 1,375 m and deeper, before sunrise | +12% (-3 to +28) | +13% (-2 to +29) |
| 1,375 m and deeper, after sunset | -2% (-18 to +16) | 0% (-16 to +17) |
| S6 less the others | -34 points (-50 to -15) | -34 points (-51 to -15) |

Three outputs of T-2802 hold these files: [deep.txt](twilight/results/deep.txt), [places.txt](twilight/results/places.txt) and [slope.txt](twilight/results/slope.txt). We leave them as they are.

## The landers off the east coast

Many findings of this project rest on two other archives of NOAA, [ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../SOURCES.md#s-aeon-aeon-recordings). We compared all their recordings, 3,674,458 FLAC and 791,035 WAV files in 179 folders ([program](repeated-recordings/east.py), [output with the count of every folder](repeated-recordings/east-coast.txt), [list](repeated-recordings/east-coast.csv)). **We found no recording there that passes for another place or time.**

| Compared | How | Left out | Same sound under another name |
| --- | --- | ---: | --- |
| FLAC with FLAC | length and MD5 of all samples, from the header | 0 | none, apart from files without any sound |
| WAV with WAV | length and the first 960 bytes of samples, as WAV has no checksum | 1 | none, apart from two calibration files |
| WAV with FLAC | MD5 of all samples, **only 1,792 WAV files**, 64 spread evenly over each of 28 folders | the other 789,243 | none |

**So the last row is a sample.** A run of copies as long as that of S9 would be met in every folder, a run of fewer than 900 files could be missed in the largest. It also shows that the method works: 681 of these WAV files, in 14 folders, have a FLAC file of the same name beside them, and all 681 have its checksum.

What came up on the way:

- **265,001 recordings lie in one folder twice, as WAV and as FLAC.** Whoever reads all files of such a folder counts them twice. No table on `main` does.
- **14 folders of AEON hold WAV only,** among them all three of AMAR511 at AEON1, January 2022 to February 2023. Whoever asks for FLAC gets an empty list there.
- **49 recordings lie in two folders under one name,** so place and time are right: AMAR493 (32, 22 June to 9 July 2018) and AMAR507 (17, 1 and 2 April 2018), both at CHB. Our own tables hold six of them, each once.
- **444 files hold no sound,** all at 512 kHz. In 439 every sample is 0: 430 of AMAR504 at WIL, November 2018 to October 2019, and nine of AMAR509 at AEON4. **They are not silence of whales.** [T-2222](../theories/current/adeon-wideband-ipi.md), the one analysis on `main` whose tables name files at 512 kHz, uses none of them.
- **In the other five every sample is 192.** We decoded all five: 29,694,976 samples each, 58 seconds, 122,324 bytes. That is why files of two places and dates share one checksum. No recording was copied.

| Every sample is 192 | |
| --- | --- |
| AMAR371 at WIL | `AMAR371.20210105T013002Z.flac`, `AMAR371.20210107T023002Z.flac`, `AMAR371.20210107T024002Z.flac` |
| AMAR501 at AEON5 | `AMAR501.20210715T124140Z.flac`, `AMAR501.20210715T124740Z.flac` |

The check finds only sound that is the same to the last sample. A copy at another sampling rate, cut elsewhere, or one hydrophone taken out of a file with four would escape it.

**Ten more collections** were looked through by @NikitaZhidkov in [T-2829](../theories/failed/stored-twice.md), 1.37 million files by their sizes. None has such a stretch. Two of them, PIPAN at 200 kHz and ESRF at 250 kHz, "cannot be told" by the plan there.

**Corrected on 25 December 2026.** The first version of this section spoke of all files but had compared the FLAC files only, came without its program, called all 444 files alike and dated the 17 recordings of AMAR507 to 2 April. @DenisSergeevitch asked for the program and found the five files and the date. The second reading of all FLAC files gave the same length and checksum for every one.

## What to do

Leave out `80670GOMEX04_197K_S09_RH406_` from `20200402` on. Whoever needs the true time of such a file finds it in the [list](repeated-recordings/repeated.csv). For other archives of FLAC files the same program takes any folder of the bucket, and [`east.py`](repeated-recordings/east.py) reads WAV too:

```sh
cd experiments/repeated-recordings
python3 check.py boem/audio/boem_ngomexpam/rockhopper/ > output.txt
```

It needs Python 3.11 and nothing else, reads 42 bytes of each file and took six minutes. We have not written to the archive.

[All experiments](README.md) · [Source](../SOURCES.md#srhgom-gulf-rockhopper-recordings)
