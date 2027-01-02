# T-64 · Three seconds can decide whether enough of the birth was filmed

**The public clocks leave the test open.** The [turn test](../../theories/current/birth-listeners.md)
needs at least 15 coda bout starts with enough film on both sides. On the
approximate [T-237 clock](../newborn-contact-plan.md#clocks-and-test), 14
fit. Moving the audio starts three seconds later gives 15. Both counts
assume perfect tracking. Neither clock has been verified.

@ormeilu with Codex · 27 December 2026 · [#3694](https://github.com/DenisSergeevitch/whales2human/pull/3694) · [Plan](plan.md) ·
[Original study #64](https://github.com/DenisSergeevitch/whales2human/pull/64).
Exploratory audit of one previously used encounter on 8 July 2023.
Codex inspected the public metadata, wrote both checks and independently
recounted the starts. The [plan commit](https://github.com/ormeilu/whales2human/commit/f3405d9917da86bb03b03169d04a4ceb631d61ec)
preceded the local calculations, which preceded the draft PR.
No movement scored. All 17 recordings and all 17 clips belong to that day.

## The case that changes the count

In CETI23-279 an annotated bout starts 571.806455 s into the file.
The assumed origin is 320 s before delivery, so that puts the onset at
+251.806455 s. Clip 11 starts at +229.924 s by its filename. The onset
falls **21.882455 s** inside the clip. This clears the original 20 s
margin but misses the [revised margin](../birth-listeners-plan.md#r2-arrival-time-and-timing-uncertainty-replaces-the-sentence-on-acoustic-travel-in-the-prediction-time-row)
of 23⅓ s, which allows 1 s for alignment and ⅔ s for sound travel on
each side. Add 3 s to all nine origins and this case alone changes.
This example was selected after counting to show the ambiguity.

## How much room is there?

We read the [Haifa annotations](../../SOURCES.md#s05-birth-encounter)
and the [CETI Explorer clip list](../../SOURCES.md#s3694e-birth-explorer).
We used the 17 filename times and listed durations, preserving interruptions
and overlaps. We did not open the [S64D](../../SOURCES.md#s64d-birth-drone-tracks)
tracks. Of 5,731 marked codas, 119 follow another marked start by at least
10 s in the same file. Files 277–283 contain 44. T-237 also places 285
and 292 near potential film coverage, adding eight. The other 67 have no
origin in this calculation. No assumption of silence between marks.

Of these 52, 18 fall in a clip before any margins on the nominal clock.
We drop both members of any pair of starts closer than 23⅓ s within a
file and require that much space on each side inside one clip. We count
a start only once. The last three columns vary each recording origin by
up to a minute in either direction, without changing its rate. This tests
the range used in T-237. The actual error is unknown.

| Recording | Starts | In clip | With margins | Fits at some shift | Fits at every shift | Best count at one shift per file |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 277 | 12 | 2 | 2 | 2 | 0 | 2 |
| 278 | 16 | 0 | 0 | 0 | 0 | 0 |
| 279 | 9 | 9 | 6 | 9 | 1 | 8 |
| 280 | 2 | 2 | 2 | 2 | 1 | 2 |
| 281–282 | 0 | 0 | 0 | 0 | 0 | 0 |
| 283 | 5 | 5 | 4 | 5 | 2 | 5 |
| 285 | 7 | 0 | 0 | 0 | 0 | 0 |
| 292 | 1 | 0 | 0 | 1 | 0 | 1 |
| Total | 52 | 18 | 14 | 19 | 4 | 18 |

Only four starts keep enough film throughout. In 279 all nine can fit
individually but at most eight fit together. Without 279 even the most
generous guarded total falls to ten. File 292 can contribute one start
in the late clip only if the origin moves at least 55.902 s later.
Restricting the count to 277–283 lowers the best total to 17.
These are conditional ceilings. We ignore cross-file conflicts, allow
either clip at overlaps, and assume five or more identifiable whales
and no missing frames. The animal and orientation screens can only
remove cases. Dropping the sole date leaves no data.

* With the unguarded 20 s margin the nominal count is 15, with five
  stable and at most 19 together. Expanding clip edges by a second and
  allowing the best separated subset leaves all totals unchanged for
  both margins.
* After the first calculation we checked the displayed minute labels
  [separately](plan.md#27-december-after-the-filename-calculation).
  Filename minus displayed start ranges from −7.984 to +2.052 s.
  Using the labels gives 12 guarded starts at nominal origins, or 14
  allowing 3 s extra at both ends. The maximum stays 18. These public
  fields cannot stand in for per-frame aligned times.

## Can a shared sound settle the offset?

No, for the seven movies packaged with [Aluma et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC13022504/).
Supplements 6 and 7 have no audio stream. In 2, 3, 4, 5 and 8 each
track repeats a single packet payload throughout (650, 954, 1,089,
2,523 and 4,081 packets respectively). FFmpeg 9.1 decoded 19,017,840 channel
samples across the five tracks. Every sample was zero.
This describes the movie exports only. The original hydrophone recorded
sound. The Explorer videos were not tested for sound.

Table S1 places delivery at 11:45:45 local time. That fixes a reference
for the video labels but gives no matching sample index in the hydrophone
recording. The 10:53 and 15:29 endpoint problem in [T-64](../../theories/current/birth-listeners.md)
remains. Require recorder timestamps and a separate check, such as a
logged engine start identifiable on both clocks, with drift bounded.
Recount on actual aligned frame intervals before looking at turns.

A single distant hydrophone gives no independent caller identity, echo
check or arrival time at a named neighbour. A gap in annotations may
reflect turning away from the receiver. The intended comparison of
post-onset turning with earlier and group motion and rotated starts
therefore remains unscored. The same limitation prevents identifying
a particular neighbour's approach after another whale's call here
([T-1711](../../theories/current/next-approach.md)). No listener finding
or evidence against a response follows.

## Replay

From the repository root, use an external directory and Python 3.10+
(standard library, tested with 3.15.3). The second check needs ffprobe
and ffmpeg on PATH, network access and a little temporary disk space.

```sh
D=$(mktemp -d)
curl -fsSL https://www.projectceti.org/whalebirth -o "$D/web"
curl -fsSL https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx -o "$D/birth.xlsx"
python3 -I experiments/birth-coverage/check.py "$D"
python3 -I experiments/birth-coverage/sound.py "$D"
```

[check.py](check.py) verifies the workbook and metadata digests. The
first “all nine” line should read `14 19 4 18`. Counts use exact rational
boundaries. Printed shifts are rounded. A separate local export via
openpyxl 3.1.5 matched the [S05 CSV checksum](../../SOURCES.md#s05-birth-encounter)
and [original counter](../birth_onsets.py). Direct placement at all shift
boundaries and midpoints reproduced the filename counts per file.
[sound.py](sound.py) checks S3 ETags and reads the container index and
audio packets by range. It reports payload counts and hashes, then checks
decoded samples. No manual matching or source media in this tree.
