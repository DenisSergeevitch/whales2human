# T-39 · Which records could test a five-second turn?

**The same dive number can point to incompatible measurements.** On
four of six Azores deployment dates, at least one 30-second mean exceeds
the assigned maximum. This occurs in [12 of 56 comparisons](#a-shared-number-fails-a-physical-check).
A depth-only match also picks the wrong date for 7 June.

**No new encounter could be scored.** Two males carried tags off Kaikōura
on 2 March 2013. Their overlapping attachment times do not establish when
a fourth click from one reached the other. The inspected public table
also lacks continuous body orientation.

[Plan](../../experiments/paired-records/plan.md) · [Commands](../../experiments/paired-records/) · [Source credits](../../SOURCES.md#s-pair-records-deployment-inventories)

This exploratory inventory follows the [fourth-click result](fourth-turn.md).
The [signed-turn](https://github.com/DenisSergeevitch/whales2human/pull/309),
[regional-rhythm](https://github.com/DenisSergeevitch/whales2human/pull/329)
and [third-click](https://github.com/DenisSergeevitch/whales2human/pull/341)
tests used overlapping days. None of those observations was replayed.
[PR 147](https://github.com/DenisSergeevitch/whales2human/pull/147)
describes a metadata screen. [PR 300](https://github.com/DenisSergeevitch/whales2human/pull/300)
already counted separate releases and examined other pairs. The new
checks compare identifiers across releases and test the time support
of named deployments. A second representation cannot establish replication.
[PR 621](https://github.com/DenisSergeevitch/whales2human/pull/621) uses
one-minute Azores segments for a prediction. The clock checks in
[PR 996](https://github.com/DenisSergeevitch/whales2human/pull/996) use
a Gulf sample. Here we test the link between two Azores releases.

## Two instruments on different animals

Guerra et al. [§§2.1, 3.1 and Table 1](https://doi.org/10.1016/j.dsr.2017.08.012)
document six different mature males, with photo identification.
The instruments recorded 96 kHz audio and 50 Hz depth and orientation,
the latter two reduced to 5 Hz for analysis. The 061a and 061b attachments began at 16:24 and 17:09 and lasted
6.8 and 6.4 hours. Their nominal intersection is 363 minutes
(17:09–23:12 on the paper clock). Rounding limits that estimate.
This is separate from the 2007 array in
[PR 406](https://github.com/DenisSergeevitch/whales2human/pull/406).
It is also separate from sw15_061 in Dominica. The table of clicks
[already known to the project](https://github.com/DenisSergeevitch/whales2human/pull/429)
includes the 2013 deployments. No claim of a newly released recording.

| Tag | Study inventory count | Marked times in clall | Gaps over 5 s | Longest gap |
| --- | ---: | ---: | ---: | ---: |
| pm13_061a | 15,348 | 30,064 | 184 | 2,457 s |
| pm13_061b | 11,932 | 22,397 | 136 | 2,053 s |

The two counts differ and neither counts encounters. For 061b the
inventory duration is 17,519 s, while the first and last marks occur at
5,496.663 and 22,891.825 s. Using that duration as the last recording
timestamp would exclude existing marks. The two time origins or inclusion
rules need to be reconciled.
If elapsed time began at attachment, the first-to-last mark ranges
would overlap for 229.067 minutes. At 2,699 and 2,701 s relative start
differences the range is 229.084 and 229.051 minutes. This is only a
clock diagnostic. A minute of start uncertainty either way expands this
range to 228.067–230.067 min. It does not measure coverage, distance,
receipt or clock accuracy. No sound or movement is inferred in the gaps.
The three columns give elapsed time, tag and depth at a mark. They lack
independently assigned coda arrivals and the continuous heading and
pitch the field instruments recorded. Interpolating through B's next
click could use a future observation and select for continued clicking.

## How false partners enter a join

[Pérez-Jorge et al.](https://doi.org/10.1594/PANGAEA.964726) report 17,089
segments from 12 tags. [Silva et al.](https://doi.org/10.1594/PANGAEA.968456)
report 84 dives with one timestamp per ID on 11 IDs. Across the 132
possible combinations, joining on Spec ID yields ten matches. Six
disagree in **both** date and location. Adding year still leaves two
such disagreements among six matches. In 2018 ID 3 shares all three
dive numbers across two different dates. Numbering is local.

Group by the **start date and both coordinates as published in the event
headers**, without releasing locations. Check the field table by date
separately. Time differences are first segment stamp minus the other
file's tagging field. Dive numbers are local to the source.

| Date | Segments ID | Dives ID | Oliveira Table 3 by date | Difference in s | Shared dive numbers |
| --- | ---: | ---: | --- | ---: | ---: |
| 2018-10-19 | 11 | 3 | sw18_292a | −20 | 3/3 |
| 2019-03-29 | 12 | 4 | sw19_088a | +138 | 17/17 |
| 2019-05-17 | 5 | 5 | sw19_137a | −5,887 | 4/5 |
| 2019-06-07 | 6 | 6 | sw19_158a | +4 | 5/5 |
| 2019-06-09 | 7 | 7 | sw19_160a | +73 | 19/19 |
| 2019-06-12 | 8 | 8 | sw19_163a | +7 | 8/8 |

[The field inventory](https://doi.org/10.3389/fmars.2022.914397)
lists one deployment on each of these dates within its sample.
Treat these as possible repeated deployments until the custodians can
map the files. This screen cannot rule out deployments spanning dates.
The segment file alone has 9,618 rows at 30 s on 5,033 distinct event
and time keys. Of these keys 4,585 occur twice. Neither archive supplies
four attributed arrivals or a five-second attitude series.

### A shared number fails a physical check

The initial audit counted 56 of 57 dive numbers in both tables. That
overlap is a poor guide to identity. Compare the deepest 30 s **mean**
from the segment file to the whole-dive **maximum** (DMD) with the same
number. A mean cannot exceed the maximum of the same samples on the
same scale. It does here in 12 of 56 comparisons, by over 10 m in ten
and over 100 m in four. For the deployment starting 29 March 2019,
dive 17, segment index 8900 (30 March at 05:14) averages 1,358.290 m.
Dive index 16 gives a maximum of 965.33 m, a 392.96 m discrepancy.
Differences in sampling, processing, boundaries and numbering all need
checking. This rules out a literal join under the stated assumptions.
It does not establish an error in either original study.

### Could the May difference reflect selection?

On 17 May 2019 segment index 1740 is stamped 14:30. Dive indices 22–26
all carry 16:08:07. All 219 earlier rows (seven dive numbers across four
resolutions) report zero buzzes. Their largest mean depth is 253.774 m.
The first 30 s row of the first dive with any marked buzz is at 16:09,
53 s after that shared stamp. This is the start of the retained dive
segments, not the time of the buzz. This retrospective selection uses
later information. Never apply it to the recipient forecast. Selection
could explain the apparent 5,887 s gap. Do not shift a clock by it.

As an exploratory check, take each listed DMD in ascending dive-number
order. Minimize mean absolute depth difference against a subsequence of
the largest 30 s means in ascending local dive-number order, allowing
skips only in the segment file. Repeat for every long enough deployment,
without using dates to score. Compare the candidate defined by date and
site with the best other date. Depth errors below are in metres.

| Start | Eligible series | Same date | Best other | Other date | Reverse DMD on same date |
| --- | ---: | ---: | ---: | --- | ---: |
| 2018-10-19 | 11 | 1.990 | 17.616 | 2019-03-29 | 11.846 |
| 2019-03-29 | 3 | 12.638 | 199.489 | 2019-06-09 | 97.582 |
| 2019-05-17 | 9 | 3.903 | 42.866 | 2019-03-29 | 80.273 |
| 2019-06-07 | 9 | 10.971 | 8.247 | 2019-06-09 | 92.222 |
| 2019-06-09 | 2 | 27.224 | 109.824 | 2019-03-29 | 62.062 |
| 2019-06-12 | 7 | 7.814 | 24.980 | 2019-06-09 | 85.161 |

For May, DMD numbers 2, 3, 5, 6, 8 align with segment dives 10, 12,
13, 15, 17 within the date at all four resolutions. Enumeration confirms
the 30 s fit. Yet June 7 prefers June 9 at every resolution. The same
date wins on 5/6 at 30 and 60 s, dropping to 2/6 at 180 and 300 s,
when even May prefers March. Coarser means smooth peaks, longer series
permit more matches and these are reused records. This exercise tests
a linkage shortcut. It gives no validated identities or independent trials.

## Four more same-day labels

[Burslem et al., Table 3](https://doi.org/10.1002/ece3.72472) and
[OSF Field files](https://doi.org/10.17605/OSF.IO/BUH2X) compared with the
Marques click file. Dates below are decoded from deployment names.
The units in the CSV are image measurements and individual gliding
estimates. For example, three images with group UAV22_201b_1 belong to
ind sw22_201a in the field file. A filename suffix cannot assign a whale.

| Date | Candidate IDs | Individual glide estimates | Exact click IDs |
| --- | --- | --- | --- |
| 2021-08-18 | sw21_230a/b | both | a only |
| 2021-08-20 | sw21_232a/b | b | neither |
| 2022-07-20 | sw22_201a/b | both | neither |
| 2022-08-22 | sw22_234a/b | a | neither |

These are leads. The different coverage years alone can explain missing
IDs. There is no evidence here for aligned starts or a received prefix.
The separate sw21_215a/b pair is already in PRs 300 and 429.

## What would enable the test?

For the two Kaikōura tags or a new pair, obtain a permitted extract of
individually assigned social clicks with receiver times and acoustic path
uncertainty, pre-existing clock anchors and drift bounds, valid sensor
intervals and tag-to-body calibration. Verify proximity or signal reception
on B's recorder. Require calibrated, gap-marked heading and pitch from
10 seconds before to 5 seconds after click four. The outcome requires
follow-up. Every prediction, including eligibility and control, must be
unchanged after truncating the input at click four. Use a past-only control
with an earlier completed cue. A common dive or simultaneous prey response
could still explain a gain. Zero eligible encounters leave both MAE and
the biological effect undefined. No discovery or progress change.
