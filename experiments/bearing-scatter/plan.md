# Do bearings scatter just after a click from another direction?

29 December 2026 · @AlexandrYZ with OpenAI Codex · before scoring

A click can be lost near a stronger one. Can a **retained** click also
look out of line because of the tail of the first sound? That would
complicate attempts to read a turn from clicks. [T-1877](../../theories/failed/bearing-loss.md)
tested loss with proximity in angle. We exclude its three AMAR705 dates
and share no recordings with that decision table. Here a larger deviation
just **after** another track than on nearby isolated clicks, with less
excess **before** it, would distinguish a trailing disturbance from a
generally noisy stretch. [T-2229](../../theories/current/unseen-turns.md)
studied longer turns on overlapping deployments. This audit measures
scatter around a track, with no known true bearing.

## Two independent tests

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences via NOAA NCEI.
Use the public [T-2986](../../tools/whale-minutes.md) recording, day, whale
and slow tables and [single clicks](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
by @lemonleks using @abarsegov's methods. Check [versions](inputs.sha256).
Only metadata, prior studies, detector code and file hashes inspected.
Exploratory reuse of processed recordings. No fitting, private batches,
launch dates or prior scores of this contrast.

| Array | All listed UTC starts | Selection |
| --- | --- | --- |
| Savannah Deep, SAV2018-509 | 543 files, 2018-11-14 to 2019-09-30 | all |
| Blake Escarpment, BLE2019-705 | 1,784 files, 2019-10-28 to 2020-12-01 | from 2019-11-14, except 2020-01-26, 03-22 and 07-06 |

The Blake cut clears the last BLE2018-384 file in [#3580](https://github.com/DenisSergeevitch/whales2human/pull/3580).
Savannah is a different station from that array even on the same dates.
Group all views by start date, dropping files that reach the next UTC
day (start plus listed seconds ≥ midnight). No partial dates, combining
files or assuming different animals. Both lists count as used.

## One comparison per eligible centre

1. Use [T-2986 screens](../../tools/whale-minutes.md#use-it). Require
   day kind sperm, recording fit ≥70, no slow row in file, ≥2 tracks with
   steady ≥60 and 0.5 ≤ uneven <10. Missing fails. For each such B take
   all consecutive triples of its non-echo clicks in time order. Require
   each adjacent gap in [350,1000] ms. Use 16 kHz samples rounded from
   seconds and tenths of degrees and dB rounded from bearing and loud
   times ten (nearest, ties even). No clock shifts. Use signed angular
   differences in [−180°,180°). Require flanks within 5° of each other.
2. Reference is the midpoint of the shorter arc between flanks. Score
   absolute circular deviation of the middle click from that reference.
   At file end, find the nearest non-echo click on any other qualifying
   track A within 100 ms of the centre, ties earlier then lower track
   number. If absent the centre is a possible control. If present require
   8–25 ms absolute lag and A at least 20° from the reference. The
   [picker](../adeon/lander.py) lets peaks inside 8 ms compete. Test
   the next 17 ms for residual scatter beyond that exclusion. Count A
   first as exposed, A second as a separate reverse-order check.
3. For each exposed or reverse centre take the closest control in time
   on the same B in that file within 10 s and within 3 dB of the centre's
   reported level, earlier on ties. Allow reuse and overlapping triples.
   Otherwise abstain. This holds track, local conditions and received
   level roughly fixed. Repeat from scratch requiring track loud ≥20 dB
   for both roles per [known faults](../../tools/known-faults.md).
4. By site average paired differences (exposed minus control, degrees)
   within each UTC date then equally over contributing dates. Use the
   same weighting for the component means. Bootstrap sorted whole dates
   10,000 times with replacement, NumPy default_rng(509) reset per site,
   linear 2.5 and 97.5 percentiles of means. Omit each date in turn.
   Compare forward and reverse gains on dates with both, equally weighted.
5. Require ≥100 forward matches on ≥5 dates at each site. The prediction
   is ≥0.2° extra scatter at **each** site (two reporting increments).
   With coverage retire if either upper bound is below 0.2°. Support
   requires both means ≥0.2°, positive lower bounds and all omissions,
   positive forward minus reverse on ≥5 shared dates in aggregate at
   each site and positive loud-subset means at both. Otherwise unresolved.

Use only within-file angles from the same tracking run. No compass,
range, speed, depth or inter-array timing needed. Four-channel delays
separate directions independently of the lag test, but tracks use later
sound and already select for consistent bearings. Echo flags cannot
exclude multipath, split sources, clipping or missed weaker clicks.
Same clock at the recorder, no bounds on emission times or travel to
another whale. A and B identify tracks only. No inference about hearing,
movement, absence, causation or translation. No progress check at stake.

Run from the root with external DIR containing both Parquets. Report
all exclusions, matches and misses, then independently reconstruct them.
A decisive follow-up needs known source directions and delays in mixed
four-channel sound, including clicks that the tracker drops.

    python3 -I experiments/bearing-scatter/score.py DIR
    python3 -I experiments/bearing-scatter/check.py DIR
