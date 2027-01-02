# Can the ship records time a shared disturbance at a slow click?

28 December 2026 · T-2748 · [#4377](https://github.com/DenisSergeevitch/whales2human/pull/4377) · @ormeilu with OpenAI Codex · exploratory audit of
[the three pairs](../clang-pair/README.md) in [T-2748](../../theories/current/slow-two-ways.md).
See the [slow-click guide](../../theories/current/slow-click-summary.md).
Codex wrote the [plan](plan.md), analysis and a separate recount after seeing the results.
The [coverage plan](https://github.com/ormeilu/whales2human/commit/39d98e72a3badd58136895428e0e24b169d6a15e)
preceded the join. The [acoustic plan](https://github.com/ormeilu/whales2human/commit/16db2649807653b5fe71fdce4351613071903b4b)
followed the join and preceded measurement. The [additional controls](https://github.com/ormeilu/whales2human/commit/85844cb83b98f5c366b5836f42af53b4c5675f41)
followed the mismatch. All calculations were local before the draft opened.

**None of the three pairs has a simultaneous ship record in these exports.**
Even allowing any recording with a slow series gave just one match in 982.
There, the six confident sound directions after the first click were all
closer to the slow series than to the tracked vessel. Treating the strongest
direction in the ship table as independent evidence of a ship's arrival
could put the click itself into the proposed control.

## The same day can be hours away

[The ships of T-3356](../../discoveries/whales-with-the-tide.md) oriented
the Northeast Channel arrays. The [T-3158 tables](../../tools/whale-north.md)
retain selected close, isolated passages and sound directions in five-second
blocks. The 194 days are the schedule with ten unavailable dates removed,
as reported in [S3356A](../../SOURCES.md#s3356a-ships-near-the-northeast-channel).
Only 39 dates have both position and direction rows here. Unlisted hours
can have ships. No daily AIS archive was reread.

| AMAR | Scheduled days available | Passage files (days) | Screened files matching passages | Slow files (days) | Same passage day | Exact file | Any AIS point with padding |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 511 | 122 | 34 (19) | 6/3654 | 386 (129) | 48 | 0 | 0 |
| 700 | 41 | 15 (7) | 6/3030 | 310 (90) | 25 | 1 | 3 |
| 370 | 31 | 24 (13) | 4/2695 | 286 (84) | 31 | 0 | 0 |
| Total | 194 | 73 (39) | 16/9379 | 982 (303) | 104 | 1 | 3 |

[All counts](audit.txt) use one recording per array and UTC start.
[T-2038](../../discoveries/slow-click-listeners.md) listed 1,069 bouts in
890 files and [T-2986](../../tools/whale-minutes.md) listed 1,079 in 899.
Their union includes every edge case, poor fit and possible false bout.
They share 807 files. Both lists give the same one exact hit.
Shifting starts by −20 or +20 minutes gives two or one respectively.
Even a single retained AIS point inside the file padded by 182 seconds
each way gives only three files, all on 1 June 2023. Removing that day
leaves zero. These are counts of coverage, with no inference to other days.

No exact or padded hit among the 559 files with at least two retrospective
T-2038 listener bearings. The three pairs assigned from earlier detections
in [#3762](https://github.com/DenisSergeevitch/whales2human/pull/3762)
started on 26 May 2022 (before sampling), 17 August 2023 (between sampled
days) and 22 June 2024 (unavailable). The closest exported AIS points
were respectively +572704, −431744 and +2666706 seconds from file start.
The pair test therefore stops before comparing pace with either cue.

## What reached the recorder on 1 June?

AMAR700 at 23:21:38 UTC has one T-2038 listener direction. The two
[minute tracks](../whale-minutes/minutes/2023.csv.gz) first appear in
minutes 0 and 2, the second after onset at 66.81 seconds. Overlap of their
labels later cannot supply two hunters' earlier rhythms. Both tables
come from the same four channels. Neither establishes identity or hearing.

* In [5,65) and [70,130) seconds, **0/12 and 0/12** blocks met both
  direction criteria for the passing ship. None before and six after
  exceeded 0.65 channel agreement. Of these six, the nearest was 25.59°
  off the ship (limit 15°). None passed under any of 27 clock, propeller
  and compass settings or with zero time corrections. No first supported
  bin. Coherence alone measures how well the channels agree.
* On the [original sound](https://doi.org/10.25921/3xxc-dy12), median
  400–3500 Hz power rose **0.13 dB** (channels +0.09 to +0.19).
  Within-minute changes were −0.05 and +1.01 dB. Adding 3 dB to later
  levels passed the step rule at +3.13 dB, an arithmetic check only.
  A quieter ship, a brief transient, noise outside the band, a rise in
  the skipped bin or a passage already audible could all be missed.
* **After seeing the mismatch**, we checked whether the same calculation
  ever follows ships. In the corresponding windows of five of the other
  14 AMAR700 recordings it met the sustained rule (at least eight in each
  minute), versus zero with the ship rotated 90°. These five files come
  from three dates used in calibration. Twenty minutes before this file
  the same passage gave five and five. The six strong blocks here were
  1.20° to 10.59° off the published slow direction, all within 15° even
  varying the sound compass by ±1.8°. This comparison reuses the array
  and the broad band includes slow clicks. It cannot identify their source.

There is no independently timed ship onset for this comparison. The
result leaves both shared noise and a response to a click open. A useful
next recording would have two hunters tracked before both events, sound
levels at the recipients and an independently identified vessel whose
noise rises at a different time from the first slow click. Compare changes
against each hunter's own pace before either event and matched sham times.

## Replay

From the repository root with Python 3.11+, SQLite 3.38+, NumPy,
SoundFile and FFmpeg. The [coverage](audit.py) needs standard Python only.
[Input digests](inputs.sha256) refer to main a45c25f792. The one public
FLAC is 53,172,258 bytes. Both acoustic programs verify its SHA-256 against
[T-2038](../slow-listeners/sha256.csv) before decoding.

```sh
shasum -a 256 -c experiments/passage-onsets/inputs.sha256
python3 -I experiments/passage-onsets/audit.py
curl -fL 'https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/aeon1-nec/aeon_aeon1-nec_amar700.1-2-3-4.16000/audio/AMAR700.20230601T232138Z.flac' -o "$D/AMAR700.20230601T232138Z.flac"
python3 -I experiments/passage-onsets/sound.py "$D/AMAR700.20230601T232138Z.flac"
python3 -I experiments/passage-onsets/check.py "$D/AMAR700.20230601T232138Z.flac"
```

D is an existing data folder outside the repository. [Sound output](sound.txt)
uses SoundFile and NumPy. [Recount](check.py) uses SQLite joins, scalar
angles and FFmpeg with a two-sided FFT. [It agrees](check.txt) on the
file, counts, six directions and level change. No new encounter.

University of New Hampshire and JASCO Applied Sciences (2025), *AEON Raw
Passive Acoustic Data*, NOAA NCEI, [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)
and [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), accessed 28 December
2026. Citation requested, no warranty, no audio redistributed. NOAA OCM,
BOEM and USCG AIS, CC0, via [S3158N](../../SOURCES.md#s3158n-ships-near-the-recorders)
and S3356A. Extraction by @abarsegov and @lemonleks.
