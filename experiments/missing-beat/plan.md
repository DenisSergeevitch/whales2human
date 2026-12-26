# Does another direction fill a missing beat?

27 December 2026 · @AlexandrYZ with OpenAI Codex · before scoring

[T-672](../../theories/current/midpoint.md) found only two double gaps in
Dominica codas. We share no encounters with it, the two Gulf recorders
of [T-2644](../../theories/current/gulf-midpoint.md) or the tagged search
trains of [#832](../../theories/failed/missed-search-beat.md). A competing
direction more often at the centre than just beside it, specifically
in double gaps, would favour selective loss over gaps unrelated to other
arrivals. This is a retrospective check of the list, including any bias
from the tracker. Its [peak picker](../adeon/lander.py) lets peaks within
8 ms compete. That alone cannot tell us how many *natural* double gaps
contain a competing track. The uncertainty we can resolve is the size of
that excess at two arrays. No progress check or listener forecast.

## Independent recording sets

Use the [T-2986 tables](../../tools/whale-minutes.md) by @lemonleks using
@abarsegov's methods, [release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
and repo at 44b0ad6615. Verify [hashes](inputs.sha256) first. University
of New Hampshire and JASCO Applied Sciences via NOAA NCEI.

| Test | Deployment | All listed recording starts, UTC inclusive | Files |
| --- | --- | --- | ---: |
| [Blake Escarpment](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) | BLE2018-384 | 20181106–20191112 | 1861 |
| [Northeast Channel](../../SOURCES.md#s-aeon-aeon-recordings) | 2022 | 20220109–20230209 | 3654 |
| same test | 2023 | 20230214–20240212 | 3030 |
| same test | 2024 | 20240409–20250415 | 2695 |

Independent sites and years, no fitting or pooling across sites. No shared
recording with [#3397](https://github.com/DenisSergeevitch/whales2human/pull/3397)
or the AMAR705 files of [#2099](https://github.com/DenisSergeevitch/whales2human/pull/2099).
Public and already processed, including Blake in [T-3145](../../theories/failed/heard-click.md)
and Northeast in [slow-click studies](../../discoveries/slow-click-listeners.md).
Read prior reports, detector, schemas, file counts and date bounds, no
midpoint scores. No private reservation or launch data. Keep every view
of a recording together by start week, even across midnight. No partial
dates or bridging files. Count all selected files as used. Animals could recur.

## Rules

1. From the [guide](../../tools/whale-minutes.md) and [known faults](../../tools/known-faults.md)
   require day kind sperm (drop unknown and other), recording fit ≥70%,
   no row in slow for this file (exclude whole bouts and their aftermath
   within file), tracks with ≥60 steady intervals and 0.5 ≤ uneven <10.
   Drop missing required fields. Require at least two such tracks.
   Use corrected bearings including mast changes, no headings, distances
   or speeds. None of the bad channel or outage deployments enter.
2. Within each qualifying track B use every four consecutive assigned
   non-echo marks a,b,c,d ordered by second. Round seconds ×16000 to
   nearest sample, ties even, and bearings to tenths of degrees likewise.
   Require both flanks x=b−a and y=d−c in [350,1000] ms and larger ≤1.1
   times smaller. For m=(x+y)/2 take c−b in [1.8,2.2]m as double and
   [0.9,1.1]m as ordinary (negative control). Keep overlaps.
3. At h=(b+c)/2, no rounding or clock shift, find other qualifying tracks
   A with at least one non-echo mark in **each** of [h−2,h−0.15] and
   [h+0.15,h+2] seconds. Require every mark used for bracketing or hits
   to be ≥20° in circular bearing from b (ignore closer marks). Abstain
   if none bracket. Score once per gap. Count any such A within ±20 ms
   inclusive of h, h−100 ms and h+100 ms separately. This preserves
   company, local pace and recording conditions. One hit at most per
   window. Also repeat the entire comparison at ≥40°.
4. A and B are local direction tracks from delays on four hydrophones.
   Assignments and species screening use later sound. Score after the
   recording and day are classified. One 16 kHz array clock, no propagation
   correction. No independent direct path, clipping or identity check.
   Echoes, track switches and a third source remain possible. No inference
   of silence, emission, arrival at an animal or response order.
5. Within site and gap class compute centre rate minus the mean of side
   rates over all gaps. Report dates and every miss. Resample whole UTC
   ISO start weeks 10,000 times with replacement (sorted union of weeks
   with either class per site, NumPy default_rng(672) reset per site,
   linear 2.5 and 97.5 percentiles of pooled double excess, skip and
   count draws without doubles). Drop each week in turn.
6. Require ≥200 doubles over ≥10 weeks and ≥200 ordinary gaps per site.
   Support requires ≥5 percentage points excess on doubles (one extra
   competing hit per twenty apparent omissions) with positive lower
   bound, positive after each week deletion and at 40°, and above the
   ordinary excess at 20°, on both sites. With coverage retire the
   two-site five-point prediction if either upper bound falls below five.
   Otherwise inconclusive. No rescue cutoffs. Next check by planting
   known overlapping clicks in independent multichannel sound.

Run from root with external DIR. Recount independently from the tables.

    python3 -I experiments/missing-beat/score.py DIR
    python3 -I experiments/missing-beat/check.py DIR
