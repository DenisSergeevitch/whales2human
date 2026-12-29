# Gulf ASV towed-array intake

28 December 2026 · @a-sido · [#4588](https://github.com/DenisSergeevitch/whales2human/pull/4588). This page records what can be downloaded today from the LADC-GEMM autonomous-surface-vehicle surveys named by @yesetsissenov in [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7958515420). It does not score a listener forecast.

That note asked for array spacing and coda dates, and said the sound was available by email. The public zip for each cold-storage set is a manifest, a hash list and a readme. The WAV files themselves are not in that zip. The readme says a set larger than 25 GB is obtained by email to `griidc@gomri.org`. No email was sent.

This page was revised on 28 December 2026 after the first intake. GRIIDC rebuilds each zip wrapper, so replay now pins the inner members. A later reading of file size against the start times in the WAV names is marked exploratory. The earlier two-channel hour readings stay below.

## What the public files contain

| Set | Archive page | Direct zip | Public contents | Not in the zip |
| --- | --- | --- | --- | --- |
| 2015 ASV audio | [R4.x261.233:0001](https://data.griidc.org/data/R4.x261.233:0001), [doi:10.7266/N7222RSW](https://doi.org/10.7266/N7222RSW) | [download 2263](https://data.griidc.org/download/dataset/2263) | Readme, file manifest, hash list. 1,450 WAV names. | 1.38 TB of WAV, GPS, AIS, depth, calibration and WAV-metadata files |
| 2017 ASV audio | [R4.x261.233:0002](https://data.griidc.org/data/R4.x261.233:0002), [doi:10.7266/N7154FDQ](https://doi.org/10.7266/N7154FDQ) | [download 2337](https://data.griidc.org/download/dataset/2337) | Same three text files. 941 WAV names. | 1.22 TB, including WAV, GPS, AIS, hydrophone depth and WAV metadata |
| 2015 visual log | [R4.x261.231:0001](https://data.griidc.org/data/R4.x261.231:0001), [doi:10.7266/N75T3HH9](https://doi.org/10.7266/N75T3HH9) | [download 2261](https://data.griidc.org/download/dataset/2261) | One workbook, `LADC-GEMM Observation Data (GMT).xlsx` | Nothing else listed |
| 2017 visual log | [R4.x261.231:0002](https://data.griidc.org/data/R4.x261.231:0002), [doi:10.7266/N7BK19QW](https://doi.org/10.7266/N7BK19QW) | [download 2262](https://data.griidc.org/download/dataset/2262) | Workbook and ethogram PDF | Nothing else listed |

Credit Chris Pierpoint, Lorenzo Scala, Seiche, Stan Kuczaj, Danielle Greenhow, Natalia Sidorovskaia and the LADC-GEMM field teams. GRIIDC distributes the files. The [repository terms](https://www.griidc.org/terms-and-conditions/) place downloadable data and metadata in the public domain under CC0, and ask for credit to the originating investigator. On 28 December 2026 a command-line request to `data.griidc.org` received a Cloudflare challenge. The same zip URLs returned the files above from a browser session and from a later request that used a browser user-agent. Keep the zips outside the clone.

The hash lists name archive paths on the distributor's storage. Those lists are not copied here.

## Pins

`parse.py` checks the nine inner members in [inputs.sha256](inputs.sha256). A zip wrapper digest is printed when a zip is present and is not required to match. Two downloads of [2261](https://data.griidc.org/download/dataset/2261) on 28 December 2026 gave different wrapper digests and the same workbook digest `76d7b8159e9832ae206720594e3af3629f901367fbc0517b6c8df7b12dd79782`. The first intake pinned the wrappers. Those earlier wrapper digests remain as comments in `inputs.sha256`.

## Sampling rate, channels and bit depth

On 28 December 2026 no WAV from these two surveys was downloadable without email. The public zips hold three text files each and no RIFF header. The public file lists show only those manifest files. The 2017 page also names `ASV dataset file inventory.docx`; a download of that file returned an error because the stored object was missing. The per-file tables `CE_WavMetadata.txt`, `CW_WavMetadata.txt` and `CW5_WAVmetadata.csv` are named in the manifests and sit in cold storage, together with the calibration files. Those metadata files are a few hundred kilobytes. They are the next subset. The terabyte WAV sets are not.

The public sample set [R4.x261.000:0011](https://data.griidc.org/data/R4.x261.000:0011) is not from these surveys. It holds MATLAB amplitude excerpts from EARS buoys, dated 12 July to 30 September 2015, with buoy file names such as `52737DBB.013`. It is not a WAV and it is not an ASV recording.

Because no survey WAV was public, no header was opened. Sampling rate and bit depth were not read from a file. The rates used below come from the landing pages and from publications:

- [2015 page](https://data.griidc.org/data/R4.x261.233:0001): raw data collected at 500 kHz, in 16-bit wav-format files. The abstract says each vehicle towed a two-element array. The page names the fields Channels, SamplingRateHz and BitDepth, and does not give their values.
- [2017 page](https://data.griidc.org/data/R4.x261.233:0002): raw data collected at 500 kHz, in 16-bit WAV-format files, from a two-element hydrophone array. The page says two hydrophones were towed behind the C-Worker. It does not state the channel count stored in each WAV.
- Pierpoint and colleagues, [2015 poster](http://www.seiche.com/wp-content/uploads/2017/03/Passive-Acoustic-Monitoring-of-marine-mammals-using-Autonomous-Surface-Vehicles.pdf): 500 kHz per channel, 16 bit. C-Worker towed two hydrophones. C-Enduro towed a 55 m cable with a single hydrophone. Recording effort 225 h.
- Mahmud, [2017 thesis](https://tethys.pnnl.gov/sites/default/files/publications/Mahmud2017.pdf): both 2015 vehicles had two spherical hydrophones 2 m apart, sampled at 500 kHz per channel, stored as 16-bit WAV. Later analysis down-sampled and used one channel.
- Mahmud and colleagues, [PAM-platform poster](http://www.seiche.com/wp-content/uploads/2017/03/Comparison-of-PAM-platforms.pdf): the 2015 ASV towed arrays had two spherical hydrophones 2 m apart on a 220 m cable, 500 kHz per channel, 16-bit WAV, processed in Pamguard. Average false positive 44% for the ASV and 13% for the EARS buoys.
- Pierpoint, Comeaux, Scala and Sidorovskaia, [2015–17 deck](http://www.seiche.com/wp-content/uploads/2017/11/Towed-hydrophones-Surveys-of-the-Gulf-of-Mexico-using-USVs.pdf): onboard system "2 ch each sampled at 500 kHz (16-bit)".

The 2015 C-Enduro hydrophone count therefore still disagrees among the landing page, the poster, the thesis and the later deck. The 2015 hash list names calibration files for C-Enduro channels 1 and 2 and for C-Worker channels 1 and 2. A calibration file is not a WAV header.

Caller attribution and surface echoes cannot be checked. Those checks need the waveform, the channel layout and the arrival times. None of those are in the public files.

## Counts from the pinned members

`parse.py` checks the inner digests and prints [summary.txt](summary.txt). A reader with this page and the source files can recover the same counts without the program.

### WAV names and earlier hour readings

A WAV row is a hash-list line with four comma-separated fields whose last field ends in `.wav`. The platform is `CE` or `CW` from the start of the file name. The date is the first `YYYYMMDD` in that name. Hours divide the listed byte total by `500000 × 2 × channels × 3600`. The earlier reading used two channels for every platform.

- 2015 C-Worker: 1,299 WAV files, 24 June to 1 July 2015. 1,137,531,901,892 bytes, 157.99 h if each file is two-channel, 500 kHz, 16-bit. That rate and depth are the landing-page statement, not a header reading. The hour total matches the earlier public note of about 157 h on the C-Worker. The one-channel reading would be 315.98 h.
- 2015 C-Enduro: 151 WAV files, 24 to 27 June 2015, 242,033,133,636 bytes, 33.62 h on the same two-channel reading, or 67.23 h if one-channel.
- 2017 C-Worker: 941 WAV files, 9 to 16 June 2017, 1,214,969,887,408 bytes, 168.75 h on the two-channel reading. One file, `CW_20170614_122641_208.wav`, is 88 bytes.

The 2015 poster total of 225 h equals 67.23 h plus 157.99 h. That sum uses the one-channel C-Enduro reading and the two-channel C-Worker reading. It is a later comparison with a published total, not a header reading.

### Exploratory channel reading from size and start time

This reading was chosen after the WAV names and byte totals had already been counted. It is exploratory.

Rule, written 28 December 2026. The start time is the `YYYYMMDD_HHMMSS` in the file name. The three-digit suffix after that time is not used as a clock. Files of one platform are ordered by that start time, then by file name. Each consecutive pair is one opportunity. The last file of a platform is not paired. The gap is the seconds from this start to the next start. Duration assumes 500 kHz, 16-bit samples and a 44-byte header: `(size − 44) / (500000 × 2 × channels)`. A pair matches one channel when the one-channel duration is within 1.0 s of the gap and the two-channel duration is not. It matches two channels in the opposite case. Any other pair, including a gap of zero or less, matches neither. The 88-byte file stays in the pair list.

- 2015 C-Enduro: 129 of 150 pairs match one channel, 0 match two channels, 21 match neither. Every pair is closer to the one-channel duration than to the two-channel duration.
- 2015 C-Worker: 1,012 of 1,298 pairs match two channels, 3 match one channel, 283 match neither. The three one-channel matches are `CW_20150625_132234_125.wav` and `CW_20150625_133234_175.wav`, each 600,049,708 bytes and 600 s before the next name, and `CW_20150625_205758_404.wav`, 69,655,596 bytes, 70 s before the next name.
- 2017 C-Worker: 809 of 940 pairs match two channels, 0 match one channel, 131 match neither. One of those neither pairs is the repeated start `CW_20170614_103842_200.wav` then `CW_20170614_103842_350.wav`.

These counts constrain recorded channels under the assumed rate, depth and header. They do not settle the C-Enduro hydrophone count. With the duration formula above, a two-channel duration is half the one-channel duration, so twice the two-channel duration is exactly the one-channel prediction. A continuous two-channel reading therefore predicts a match to the two-channel duration. On C-Enduro, 0 of 150 pairs match that continuous two-channel reading within 1 s. That zero tests continuous two-channel recording only. The rival that the files are two-channel and each start is about twice the recorded duration predicts the same 129 of 150 matches as the one-channel reading, not zero. Without evidence about pauses, the channel count stays unresolved. Corrected on 29 December 2026 after the [maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/4588#pullrequestreview-6539458900).

### Visual logs

A row qualifies as an encounter when column A, `Encounter`, is non-empty after the header. Species is column Q in the 2015 workbook and column O in the 2017 workbook. A sperm-whale sighting is species `SP`. The date is the Excel serial in column B, counted from 1899-12-30. A fluke-out dive is the token `FOD` after splitting the next eight columns from `Behaviors` on commas and spaces: 2015 columns Y–AF, 2017 columns X–AE. A vocal cue is a cue field, column R in 2015 and column P in 2017, that contains the word `V` or the letters `hydrophone`. Positions were read and not published. These are sightings from R/V Pelican, not a continuous track of a listening whale.

- 2015: 7 encounters and 4 sperm-whale sightings, on 25 and 27 June. One of those sightings has a fluke-out dive, and one cue field mentions a vocalization on the hydrophone. Species counts: AS 1, SP 4, UD 1, Unid 1.
- 2017: 28 encounters and 12 sperm-whale sightings, on 9, 12 and 16 June. Seven of those sightings list a fluke-out dive. Species counts: PD 2, PD/BND 1, SF 2, SP 12, UD 7, UW 4.

Mahmud's 2017 thesis and poster describe two spherical hydrophones 2 m apart, Pamguard processing, and sperm-whale detections, including a high false-positive rate on the surface vehicle. The 2015 poster reports codas in one of three regions. Those statements are publication evidence. They are not a check of the unreleased WAV files, and they are not a reading of sampling rate, channels or bit depth from a header.

## Overlap

Keep a date from these cruises with the other Gulf records of the same weeks. See [which recordings overlap](../../SOURCES.md#which-recordings-overlap).

- 2015: WAV names run from 24 June to 1 July. The landing-page collection window is 23 June to 2 July. Tiemann event files in [S2851L](../../SOURCES.md#s2851l-clicks-of-the-ladc-recorders-in-the-gulf) begin 24 June 2015. Li click tables in that same source begin 26 June 2015. [S1619G](../../SOURCES.md#s1619g-gulf-pulse-intervals) begins 27 June 2015. The visual sperm-whale sightings fall on 25 and 27 June.
- 2017: WAV names run from 9 to 16 June. The landing-page collection window is 8 to 17 June. The Li click tables of S2851L end on 31 January 2017, so those tables do not cover this cruise. The June 2017 overlap is with the 2017 buoy inventory [R4.x261.233:0007](https://data.griidc.org/data/R4.x261.233:0007), [doi:10.7266/N7WD3XZG](https://doi.org/10.7266/N7WD3XZG), collection from 9 June 2017, and with the 2017 detection tables [R4.x261.000:0023](https://data.griidc.org/data/R4.x261.000:0023), [doi:10.7266/n7-4zw6-ap48](https://doi.org/10.7266/n7-4zw6-ap48), whose landing page dates detections from 9 June 2017. S2851L already notes that the open 2017 table holds beaked whales only. Those two 2017 buoy sets were not opened for this intake.

Partial dates: a WAV name supplies a calendar day and a clock time, not a recording coverage statement. A missing name is not evidence of silence. The landing-page windows are wider than the WAV-name days.

## What this does not provide

No public file here gives a listener's depth, a tagged identity, or a verified arrival of one call at a second whale. A two-hydrophone bearing can separate directions after the audio is obtained. It does not by itself name the caller or the listener. Caller attribution and surface echoes cannot be checked, because no survey WAV was public to open.

Related cold-storage glider sets from the same campaigns, [R4.x261.233:0003](https://data.griidc.org/data/R4.x261.233:0003) and [R4.x261.233:0004](https://data.griidc.org/data/R4.x261.233:0004), also return only a manifest zip. They were not counted here.

This intake does not pass a translation check. Stage 1 still needs the audio before bearings can be tested. The metadata tables named above can be requested before the WAV files. Stage 4 still needs an identified listener and that listener's later behavior.

## Replay

```sh
python3 -I experiments/ladc-asv-intake/parse.py --self-test
python3 -I experiments/ladc-asv-intake/parse.py "$D"
```

`$D` is a folder outside the repository holding the four zip files, or the nine inner members, under the names in `inputs.sha256`. Expect `SELF_TEST_PASS`, then the member and count lines in `summary.txt`. If zips are present, the script also prints each wrapper digest. Those wrapper lines change between downloads and are not part of `summary.txt`. The script prints counts. It does not print coordinates, and it does not fetch the cold-storage WAV files.
