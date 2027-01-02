# T02 · Moving the file cuts left the same three distant projections

**No timing forecast qualified at the 240 file boundaries.**
When we joined consecutive half-minutes and checked the central
20 seconds, the three pairs that passed the history screen had
projected gaps of **236.5, 284.5 and 422 ms**. The forecast
requires 10–100 ms. All three histories ended before the join.
We got exactly those pairs even with the wrong second half. These
three had to come back, because their marks end before the join. No
other pair passed.

[Original study](guadeloupe.md) · [Plan before joining](../../experiments/guadeloupe-remaining-plan.md)
· [Replay](../../experiments/README.md#guadeloupe-file-cuts)
· [Rows and counts](#rows-and-counts-for-each-file-and-join) ·
[Le Gall, Ponchart and Menut, IFREMER, S188G](../../SOURCES.md#s188g-guadeloupe-echoes).

## Why the file cuts matter

In [PR 188](https://github.com/DenisSergeevitch/whales2human/pull/188)
@vezmenov found that all 27 recent history pairs in 25 sampled
minutes shared a mark. Each one-minute analysis restarts a filter,
skips the first second and can cut off a four-pulse history. We
asked if these boundaries explain the absence of opportunities.

This is **one recorder on one day** during a vessel noise trial.
A sign-reversed delayed copy is a candidate reflection. A series
of similar delays can also arise from one source, including
equipment. No pulse has a verified caller or listener. Recutting
the audio adds no encounters.

## The original files, analyzed individually

We saw these results before this submission. Every tenth file
reproduced the first study. The other 216 minutes changed the
answer about **disjoint histories**. Fourteen candidate pairs used
distinct marks. Eight failed the required separation in reflection
delays. Six passed, all too far apart in projected time.

| Individual files | Retained marks | Regular fours | Recent pairs | Share a mark | Lag failure | Pass | Within 10–100 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original 25 | 1,159 | 74 | 27 | 27 | 0 | 0 | 0 |
| Other 216 | 10,262 | 475 | 107 | 93 | 8 | 6 | 0 |

A mark comprises an early peak and its matched later peak. To
avoid competing assignments we use the full initial match graph
when counting alternatives. Among all 241 files the detector
found 204,005 candidate peaks and 12,783 inverted short matches.
It rejected 719 with multiple later peaks, 343 with a shared later
peak and 300 whose earlier peak also served as a reflection.
Adjacent histories can still reuse marks.

## The test recorded before joining

[The public plan](https://github.com/GusevV1987/whales2human/blob/dcc696b45786a1d77f20d290bfe4a76d2bb77443/experiments/guadeloupe-remaining-plan.md)
fixed the split, the time window, the echo checks and a deliberately
misplaced join. Sort files by their stated UTC minute on 9 March
2025. Join the last half of file i to the first half of i+1.
Look for B's fourth pulse at 20 ≤ t < 40 seconds in each shifted
minute. Earlier pulses may precede that interval. A single
qualifying approach would refute zero coverage under this convention.

| Joins | Windows | Eligible fourth pulses | Recent pairs | Share a mark | Pass | Within 10–100 ms | After edge exclusion |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Both files outside original 25 | 192 | 131 | 26 | 23 | 3 | 0 | 0 |
| Touch an original file | 48 | 37 | 12 | 12 | 0 | 0 | 0 |
| All consecutive | 240 | 168 | 38 | 35 | 3 | 0 | 0 |
| Same 230 left halves as control | 230 | 168 | 38 | 35 | 3 | 0 | 0 |
| Wrong neighbors, i+11 | 230 | 154 | 36 | 33 | 3 | 0 | 0 |

The first two rows partition the third. The last two compare
identical left halves. We never add these counts together.
The 240 windows had 535 regular histories before the central
time restriction. The detector's positive short and inverted
long controls each had zero eligible fourth pulses in the central
interval. Across the 216 original omitted minutes those controls
had one and zero regular histories respectively. The original 25
had none. Over the whole minute, one of the 240 joins (13:38 with
13:39) and one of the 230 wrong neighbors (13:28 with 13:39) also
hold one positive history, outside the central interval. None of
them holds a long one.

For two qualifying four-pulse histories take the latest valid A
available when B ends. At B4 plus 60 ms project the two next
arrivals with each path's median interval. If close, move B by
10 ms away from A. [Original comparators](../../experiments/guadeloupe-plan.md#forecast-if-separation-succeeds)
include B's median, B's last gap and moving toward A. The
half-cycle decoy gives the same direction as moving toward A
on eligible cases. With **zero eligible forecasts** there is no
error comparison, no scored return and no minute to drop for
a sensitivity of the score.

## An example another person can locate

| Left file in UTC | B4 in original samples | B4 in joined samples | Projected B minus A |
| --- | ---: | ---: | ---: |
| 14:37 | 13,073,952 | 5,393,952 | +236.5 ms |
| 14:37 | 13,141,856 | 5,461,856 | +284.5 ms |
| 14:41 | 14,775,328 | 7,095,328 | +422 ms |

All sample indices are zero-based at 256 kHz. These three pairs
were already in the individual files. None crossed the cut in its
history, matched delay or follow-up interval. Removing any selected
pair with one of its 16 peak centers within 110 ms of the cut
keeps all three. This exclusion uses the histories only, with no
replacement. It cannot remove every later consequence of a filter
transient. The other three original pairs lay outside these central
windows. Removing any one window still leaves zero close approaches.

## Rows and counts for each file and join

[The review](https://github.com/DenisSergeevitch/whales2human/pull/447#pullrequestreview-6453443502)
asked for these. The plan had said that no per-event rows would be
committed. They were made on 25 December 2026 by reading the ZIP
([S188G](../../SOURCES.md#s188g-guadeloupe-echoes)) again piece by
piece with the unchanged detector. The archive still has the pinned
size. Every recording has the size and the CRC-32 given in the ZIP's own
directory, and the 25 files of PR 188 have the SHA-256 listed there. The
plan requires the SHA-256 of the whole ZIP before decoding. **This recount
decoded the recordings without that check**, and we have not computed that
SHA-256 again. For the other 216 files the SHA-256 values are
new, so there was no earlier one to compare with. Every total on this
page came out the same. This recount is exploratory: we had read the
totals first.
[What the columns mean](../../experiments/README.md#guadeloupe-file-cuts).

- [All 241 files](../../experiments/guadeloupe-members.tsv): SHA-256,
  byte range in the ZIP and sample counter. The 25 files of PR 188
  have the values listed there.
- [Counts per file](../../experiments/guadeloupe-file-counts.tsv) and
  [per join](../../experiments/guadeloupe-join-counts.tsv), the 230
  wrong neighbors included.
- [The 14 separate pairs](../../experiments/guadeloupe-pairs.tsv): the
  eight mark starts and lags, both median periods, the projected gap
  and the reason for passing or failing.

| File, UTC | A4 | B4 | Lag separation, ms | Projected B minus A, ms | History screen |
| --- | ---: | ---: | ---: | ---: | --- |
| 13:53 | 3,538,464 | 3,650,656 | 2.80 | +386.75 | fails, lags too close |
| 13:53 | 3,650,656 | 3,677,600 | 2.80 | +170.50 | fails, lags too close |
| 13:53 | 3,677,600 | 3,778,656 | 2.80 | +349.25 | fails, lags too close |
| 13:53 | 3,778,656 | 3,814,560 | 2.77 | +196.50 | fails, lags too close |
| 13:53 | 3,814,560 | 3,898,016 | 2.77 | +269.75 | fails, lags too close |
| 13:53 | 3,898,016 | 3,947,488 | 2.73 | +249.50 | fails, lags too close |
| 13:55 | 9,550,944 | 9,638,688 | 6.31 | +797.00 | pass |
| 13:55 | 9,638,688 | 9,680,800 | 6.31 | −273.00 | pass |
| 14:25 | 8,731,936 | 8,734,624 | 1.35 | −138.00 | fails, lags too close |
| 14:25 | 8,861,344 | 8,903,456 | 12.18 | +656.25 | pass |
| 14:37 | 13,013,728 | 13,073,952 | 5.76 | +236.50 | pass |
| 14:37 | 13,073,952 | 13,141,856 | 5.71 | +284.50 | pass |
| 14:41 | 14,762,272 | 14,775,328 | 4.84 | +422.00 | pass |
| 15:41 | 9,600,096 | 9,631,456 | 1.99 | +152.50 | fails, lags too close |

A4 and B4 are the starts of the last marks, in samples at 256 kHz from
zero at the start of the file. The lag separation is the distance between
the two ranges of delays. It must be at least 4 ms. "Pass" means that the
pair passed the history screen. It then still needed a projected gap of
10–100 ms. No pair had one, also not among the eight that failed: the
smallest is 138 ms. The rows are not independent. They come from six
stretches of sound, each in a different minute, and the 14 pairs use only
60 different marks. The six that pass come from four minutes. That the
other 235 files hold no separate pair still rests on the full run.

## Rules that only the program settled

A rebuild from the two plans alone, on 25 December, found three rules
that the plans leave open: what "fourth-order" means for the filter, what
the 12–54 ms limit is measured on, and what happens at the end of a minute.
The results on this page use the program's choice. We then counted all 241
files with one rule at a time the other way. The last line departs from the plan,
which uses the full list of matches:

| Reading | Matches | Retained | Regular fours | Recent pairs | Share a mark | Lag failure | Pass | Within 10–100 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| As in the program | 12,783 | 11,421 | 549 | 134 | 120 | 8 | 6 | 0 |
| Filter of fourth order in all, not eighth | 12,976 | 11,872 | 660 | 172 | 152 | 13 | 7 | 0 |
| 12–54 ms between block centers | 12,937 | 11,567 | 548 | 134 | 120 | 8 | 6 | 0 |
| Last 4 ms kept | 12,783 | 11,421 | 549 | 134 | 120 | 8 | 6 | 0 |
| 240 joins, as in the program | 12,797 | 11,435 | 168 | 38 | 35 | 0 | 3 | 0 |
| 240 joins, filter of fourth order in all | 12,993 | 11,891 | 194 | 35 | 33 | 0 | 2 | 0 |
| Not in the plan: exclusions one after another | 12,783 | 11,510 | 555 | 130 | 115 | 9 | 6 | 0 |

The joins were counted the other way for the filter only. In them,
regular fours are those that end at 20–40 s. **No reading
gives a pair that passes at 10–100 ms, so the forecast stays untested.**
The filter matters most. With fourth order in all, the pass at 14:41 is
lost and two appear, at 14:42 (+251 ms) and 14:51 (+1,238 ms). One pair
at 13:53 is then 92 ms apart. It fails because its lags are only 2.81 ms
apart, where 4 ms are required. Keeping the last 4 ms adds 18 candidate
peaks (204,023) and no match.

These counts were added later, after the results were known. The original
rules and limits for a match, a history and a qualifying pair did not
move. One of the added counts did change on the way. For the last 4 ms we
first counted only the candidate peaks. After 71 files we widened this to
all counts, and counted those 71 files again.

## A second time check, found after the plan

After the plan, [@vezmenov pointed out a sample counter](https://github.com/DenisSergeevitch/whales2human/pull/447#issuecomment-7900007979)
in the RIFF comments. We [parsed the chunks](../../experiments/guadeloupe_sequence.py)
independently. The first and last values were 11,702,272,000 and
15,388,672,000. All 240 adjacent differences were 15,360,000
samples, matching the decoded minute length. All 230 control
differences were 168,960,000 samples. We found no counter jump.
This cannot exclude hidden padding, clock drift or lost packets.

@GusevV1987 used Codex to design and implement the check and Grok
to reconstruct it from the samples separately. Claude made the
tables of rows and counts and counted the other readings. Another Claude
agent found the 14 pairs again with its own detector, written from the
plans, and ran it on 90 of the 241 files. File boundaries under
this convention did not supply a way to test the forecast. The next
useful observation would be two independently localized click trains
with overlapping coverage and a verified common clock.
