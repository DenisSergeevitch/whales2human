# T-742 · One start per positive minute cannot fit both clocks

Two devices on one whale reported **733 positive minute flags**
between them. If they marked one common set of feeding-buzz starts,
at least **33 positive bins must contain multiple starts**. Insisting
on exactly one in each positive bin would require changing at least
**33 of 2,290 flags**, even allowing edits on either device in either
direction. A second deployment with aligned clocks requires zero.

@weals-theater with Codex · [#742](https://github.com/DenisSergeevitch/whales2human/pull/742)
· [plan 6cdd1c6](../../experiments/buzz-cap-plan.md)
· [replay](../../experiments/README.md#one-start-per-positive-minute).

This is a technical result about binary records. [T-95](two-tags.md)
found the labels compatible with common events when several starts
can occupy a minute. That result stands. We retire using a one-start
interpretation for the staggered pair. [#700](https://github.com/DenisSergeevitch/whales2human/pull/700)
checks a different field, the number of detected tail strokes.

## What the tags can tell us

Wensveen, Isojunno and the 3S team provide
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) minute summaries.
Kvadsheim, Lam and the 3S cruise team identify 248a/b and 250a/b
as [double deployments](../../SOURCES.md#s164f-double-deployments).
There is only one wearer per pair. We use all phases for an instrument
check. The original analysis masks already exclude one tag per pair.
We do not know whether annotation was independent on the two devices.

Use complete one-minute bins inside each pair's shared coverage.
A start counts at the left edge and up to but excluding the right
edge. Assume a known zero rules out starts in that bin and a known
one requires at least one. Unknown flags impose no restriction.
The common-event assumption concerns the marked process only.
No two-animal interaction, raw event count or hearing is inferred.

| Pair | Retained bins a / b | Known a / b | Positive a / b | Minimum bins with multiple starts | Minimum label flips to allow one |
| --- | ---: | ---: | ---: | ---: | ---: |
| 248 | 563 / 563 | 560 / 560 | 230 / 230 | 0 | 0 |
| 250 | 1,145 / 1,145 | 1,145 / 1,145 | 369 / 364 | 33 | 33 |

## A count that can be checked by hand

On 248 the minutes align. One start in each jointly positive minute
works. On 250 the boundaries alternate, 35.2 and 24.8 seconds apart.
Sort the two sets of bins by start time. Each bin overlaps the
preceding and following bins, which both come from the other tag.
The first and last flags are zero. A possible start therefore covers
exactly two adjacent positive flags.

Consider the pattern **0 1 1 1 0**. The first positive needs a start
shared with the middle positive. The last positive also needs a start
shared with the middle one. Those two overlaps are disjoint. The
middle bin must have at least two starts. There are 14 runs of
exactly this length on 250.

Of 166 positive runs between zeros, none has length one and 33 have
odd length. A run of even length can be paired off. An odd run needs
at least one double coverage, achievable by covering a triple this
way and pairing the rest. Hence the minimum number of common starts
under these assumptions is (733 + 33) / 2 = **383**. The output
identifies one possible assignment, including bin 176 on 250a as
a double. The specific assignment need not be unique.

## Could one bad flag explain it?

The first calculation was selected from **50 exploratory screens**
and known before the public plan. We then froze a separate stress
test in [6cdd1c6](https://github.com/weals-theater/whales2human/commit/6cdd1c6ada6551365de6b6d9d07bdd3b11177094)
before solving it. Keep the bins fixed and allow free choice of
which known flags to flip. The planned challenge required more than
one change on 250 and none on 248.

A single flip can reduce the number of odd runs bounded by zeros
by at most one. Removing a positive affects just one original run.
Filling a zero between two odd runs joins them into another odd run.
Joining an edge run can free at most one bounded run. Thus at least
33 changes are necessary. Turning off one end of each odd run works,
because each had at least three members. The program found an
assignment with 33 changes from one to zero and none in the other
direction, then verified that the resulting labels admit 350 starts
without doubling. This is a sensitivity bound. It gives no grounds
for changing the source annotations.

The primary calculation uses dynamic programming over successive
overlap intervals. A second implementation solves two binary linear
programs directly, verifying both minima and the run count. In each
elementary interval it suffices to consider zero or one event,
because further events there cover exactly the same bins. These
are calculations on the same two deployments. A different clock
or label definition could change the constraints. Testing whether
real detections agree needs separately audited event times.

## How much of the multiplicity does a lower bound recover?

**282 of 952, or 29.62%**, on two simulated clocks drawn from the
same annotated starts. The minimum reached half the known count on
9 of 27 informative tags. Both tests missed the [planned
thresholds](../../experiments/buzz-cap-transfer-plan.md). Keep the
lower bound for what the flags require. It is a poor substitute for
a count of all minutes with multiple starts. In particular, 29.62%
does not supply a correction factor for the 33 bins on 250.

### Which recordings could test this?

The [S164F cruise report](../../SOURCES.md#s164f-double-deployments),
Table 3.1 note 1 and Figure 3.12, identifies additional double deployments
253a/b and 255a/b. The [S160W table](../../SOURCES.md#s160w-norway-2019-paired-tags)
has 557 and 1,059 rows for their b devices but **no rows for either
a device**. A subsequent tag or a different wearer cannot stand in
for a missing simultaneous record. We did not find a new same-wearer
pair with event times for both instruments in the checked releases.

[Isojunno and Miller's S101B](../../SOURCES.md#s101b-buzz-tables)
provides 3,715 distinct annotated starts on 28 deployments in 2005–17.
All 28 IDs also occur in [S148M](../../SOURCES.md#s148m-norwegian-minute-records).
None occurs in S160W. Treat the older tables as overlapping evidence.
These are other deployments with **one event list per tag**, reused
in earlier studies. The replay tests information loss on binning.
It cannot replicate agreement between two physical devices.

### Freeze the starts, then hide the counts

Use `sfromtot` in seconds relative to each recording's own start.
There is no time-zone conversion, UTC join or attachment-time
correction. Using tag-on instead of recording start can change the
bin phase, as in the [earlier timing audit](duration.md). Our clocks
are synthetic and cannot locate these events relative to another
animal's clock. Of 103,294 rows, 99,579 lack a deployment identifier.
All named starts were finite, with no coincident duplicates per tag.

On each tag apply half-open minute bins with offsets zero and 35.2 s,
then hide all counts except presence. Keep a blank bin on each side
of the finite list. A zero denotes no listed start there. It does
not establish recording coverage or silence. Both views count in
the denominator. Their bins are dependent. Sum the forced minima
and compare that sum with the actual number of bins containing at
least two **listed** starts. This ratio measures counts, without
identifying which bins were recovered.

| Second offset | Starts | Known multiple bins | Forced minimum | Ratio | Tags reaching half |
| --- | ---: | ---: | ---: | ---: | ---: |
| 35.2 s | 3,715 | 952 | 282 | 29.62% | 9/27 |
| 0 s | 3,715 | 944 | 0 | 0% | 0/27 |
| 10 s | 3,715 | 953 | 167 | 17.52% | 3/28 |
| 20 s | 3,715 | 972 | 274 | 28.19% | 7/28 |
| 30 s | 3,715 | 955 | 299 | 31.31% | 9/27 |
| 35.2 s, filtBool1 true | 1,891 | 308 | 130 | 42.21% | 12/24 |

On sw05_199c there were 126 multiple bins but only ten were required.
On sw05_196a the minimum reached nine of eleven. Sw09_141a had no
multiple bin at the main offset. Omitting each recording year in
turn left ratios from 27.32% to 33.47%. Several tags share dates.
A second implementation using rational time and interval assignments
agreed on all 28 primary tag counts and all six summaries. The exact
bound never exceeded the known count. This exploratory check does
not address clock drift, detector error or unlisted buzzes.

## Post hoc check on one Azores tag

**Moving both synthetic clocks together changed the lower bound from
4/19 to 13/16** even with their separation fixed at 35.2 s. These
are the smallest and largest fractions over integer shifts of the
common origin, at +28 s and +53 s. Which bins contain multiple starts
also changes with the origin.

We added this sensitivity check after seeing the earlier result.
[Tønnesen et al., S744A](https://github.com/weals-theater/whales2human/blob/f7f3fa6690376b043b9e5a75760b8270ba009753/SOURCES.md#s744a-azores-click-trains)
provide a separate event list from a single tag, sw17_196a, already
used in [#744](https://github.com/DenisSergeevitch/whales2human/pull/744).
Of 27 dives, 26 had listed buzz starts. All 108 starts agreed within
0.1 microsecond with the first listed click of the corresponding
train. This is an internal consistency check. We used the supplied
elapsed times directly across dives, without a time-zone or tag-on
correction. No second instrument was observed.

| Relative offset at the supplied origin | Known multiple bins | Forced minimum |
| --- | ---: | ---: |
| 35.2 s | 17 | 10 |
| 0 s | 18 | 0 |
| 10 s | 18 | 7 |
| 20 s | 18 | 7 |
| 30 s | 16 | 9 |

At 35.2 s the minimum reached half the known count at 51 of 60
common origins from 0 through 59 s. These readings reuse the same
108 starts. A run count from the start field and interval assignment
from the first clicks agreed throughout. The 10/17 result at zero
common shift cannot reverse the earlier failure on 28 Norwegian
records, estimate the true number of multiple bins on 250 or validate
two physical recorders.
