# Do two successive roles complete one familiar click pattern?

2026-12-27 · @dKosarevsky with Codex · exploratory annotation audit.
[#658](../../theories/failed/row-splice.md) tested whether two rows
on one tag reconstruct the same event on another. [#694](../../theories/current/spliced.md)
assigned masked continuations and [#1297](../../theories/failed/join-opening-match.md)
tested matching openings on overlapping Dominica recordings.
Here ask whether two consecutive whole rows from different roles
form a familiar longer rhythm, **including the gap at the switch**,
more often than replacing the second row's shape at its actual
start. This can rule out particular completions in the tables.
No evidence of two identified callers, intended truncation or
hearing. Saw those studies, #791, #3679 and #3825, not this
comparison. No new or reserved sample.

## Reference library

As in [#791](../../theories/current/arrows.md), use Sharma et al.
[S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv
only for 2005–12 inclusive, all units. Verify SHA-256 from
[inputs](../inputs.sha256), disjoint codaNUM2018 and dates
from S19A. Parse day/month/year replacing hyphens by slashes
and Hebrew March and May by 03 and 05. No inference from row
order. Use nClicks 4 to 10, exactly the first n−1 ICI fields
positive, each at least 10 ms and remaining fields blank or
zero. Include ten as a marked length, possibly capped per
[#2127](../../SOURCES.md#s01-dominica-dialogues). Repeat below
ten. Use only interval vectors with their dates.

## Observations

Use [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
All excerpts, one tag per date in [register](../../tools/encounters.csv)
order. 2014 Apr 16/24/29 = 106a/114b/119b. 2015 Mar 2/19/26/31
= 061b/078a/085a/090b, Apr 1/7/10 = 091b/097a/100b. 2016 Apr
12/24 = 103a/115b and May 12/13 = 133a/134a. Combine Mar 31
and Apr 1, also May 12 and 13 as two adjacent-day groups.
No pooling of other tags, S01 or movement views. No split by
raw date spelling. Avoid the known clock gaps on 091a/078c
and 133b's missing focal flag. Use local Whale numbers only
within Tag, REC and Bout. No Focal, wearer identity, IPI or
cross-tag clock inference. All groups reused, no fitting.

Sort by TsTo in seconds then CSV line (header one). Keep every
mark in sequence. For quality control flag both rows of any
different-role pair in that group with any reconstructed clicks
less than 1 ms apart (TsTo plus cumulative positive ICI1–40).
Also flag ties in onset, [#2524's echo pairs](../../theories/current/second-voice.md)
at zero-based data indices 899–902, 3783–3786, 3798–3799.
Treat zero or missing ICI as padding. The screen uses full marks
retrospectively, never to skip to another onset. Repeat without
the click and echo screen, still dropping ties. Missing clicks,
echoes, resets and contradictory wearer labels remain possible.

These are #3672's screens and history rules. In view of the
[known faults](../../tools/known-faults.md), also omit the
whole of 061b (possible pooled label and incomplete clicks)
and separately omit 119b, 090b and 091b together (conflicting
wearer credits). No waveform, direct path, attachment, clock
error or independent caller guarantee. A and B denote marks
on one recording clock. Do not equate missing marks with silence.


[S04](../../SOURCES.md#s04-may-recordings). Verify the 27 May 2018
sheets in [inputs](../inputs.sha256), plus sw140b 19, 21, 26 in
[sensor-shape](../sensor-shape.sha256) for duplicate screening
only. Read first sheet, skip header, size in column 1, Focal in
column 2 and nonblank click times in seconds from column 5 onward
(sorted). Use worksheet row numbers starting at one. Days 140 and
143 are May 20 and 23, same date across tags. Keep clips separate,
two date summaries, possibly one encounter. Exclude entire sheets
with nonbinary or blank Focal, also uncertain 140b 27 and 143a 8
per [#33](../../SOURCES.md#s04-may-recordings). Include those two
in sensitivity only. Flag size mismatches and fewer than two times.
As in [#493](../may-join-plan.md), flag any focal 1 mark matching a
focal 1 on another tag that day, comparing all 30 sheets with
valid sizes, same click count and every successive gap within
2 ms inclusive. Use both directions of Focal 0/1 as labels,
never interpreting a blank as 0. Focal may reflect loudness,
0 pools callers, clips can miss codas. No IPI or level assignment.

## Whole-row test

For both collections use seconds rounded to nearest microsecond
(half even) for each timestamp and input gap before accumulation.
For S19A require the same count rule as S01 with 40 ICI fields
and at least two clicks. For May use sorted worksheet times,
require each gap >=10 ms. Use #3679's additional May echo flag
on both roles for equal counts with all gaps within 2 ms and
starts at most one second apart. Shared clicks and ties as in
S19A. For May apply cross-view and echo interval tests on exact
sheet times as in [#493](../may_join.py). The light screen
retains count, gap and tie rules only. No deletion before
forming pairs. Never pool collections.

Within each block sort by start then source line. At each change
of role between adjacent rows A and B require valid unflagged
rows, A finished strictly before B and the bridge from last A
click to first B click in [10 ms,1 s]. Require combined count
4–10 for the S01 comparison, no enforced maximum for secondary
internal references below. Include all marked clicks from each
row. No requirement about third rows in primary. Repeat excluding
any third row spanning or touching any part of the joined span
(closed first-to-last intervals). Count overlaps, exclusions,
lengths and groups. Repeat by requiring bridge >150 ms, a
stress only. Conditional on a B start, the prefix, bridge and
eligible reference continuations are available given the row
boundary retrospectively. B count and shape are outcomes.
Do not claim a real-time decision that A stopped.

A match needs one reference row of exactly the combined count
on **each of at least two different dates**, all corresponding
gaps including the bridge within ±25% of the reference value
(inclusive, scale as in #1297). Count once per pair. Report
also one-date hits. Diagnose where matches disappear by testing
A's gaps alone given total, then adding bridge, and separately
testing both interiors while freeing the bridge entirely. As a
tempo sensitivity allow a single positive scale on all reference
gaps per row (largest observed/reference ratio at most 5/3 of
smallest). Compare same-role neighbours under identical rules.
As a positive control split each eligible individual row of
4–10 clicks after floor(n/2) and rejoin without altering time.
Report recognition by length, especially lengths seen in pairs.

For each eligible change, substitute B's internal gaps from
every other unflagged row of B's role and count in the block,
leaving A, bridge and B count fixed. Report mean match fraction
per opportunity vs real on the same supported set. Repeat
restricting donors to those ending before A. Report pooled
counts and mean paired difference first within date group then
equally over groups, range omitting each group. No iid tests.

## Longer patterns and limits

Separately replace the capped library with the unflagged S19A
rows of >=4 clicks from all other date groups (all S19A for
May), allowing longer combined lengths. Require two different
reference groups. Check both the complete bridge and free-bridge
conditions. No same-day templates. For both libraries include
the count with any same-length references and flag unsupported
sizes. Check key counts by independent enumeration.

Require >=5 S19A groups with >=5 donor-supported pairs each,
>=5 full hits on >=3 groups, at least five percentage points
over substitution with positive gain on each omission and
positive earlier-donor gain, plus two May dates with positive
gain for a timing candidate. Otherwise no candidate. Report
when even the best case cannot qualify. No inference about
unmarked attempts, single clicks, silence or other possible
meanings. Replay from root with python3 -I
experiments/finish-for-me/run.py DATA where DATA contains S01,
S19A and S04 in the pinned manifest layout.

## 2026-12-27 · After primary scoring

S01 matches were 0/177 and 0/24. Two 5+5 pairs passed after
rescaling, two other pairs passed with the bridge free.
None of the 201 joins had fewer than seven clicks. To see
what this can exclude, keep the same pairs and library.

- For each row meeting the interior rule, its possible bridge
  is [.75,1.25] times its reference bridge. Find the closest
  bridge to the actual one in the intersection for any two
  reference rows on distinct dates. Also require a *common*
  multiplier across two dates for the scaled test. Each row
  allows [max(observed/reference)/1.25,
  min(observed/reference)/.75]. Choose the feasible multiplier
  closest to 1. Count scaled matches among the same substitutions.
  Report recognition of A and B as intact patterns in their own
  right, plus the same-length positive controls. No claims about
  clock error or travel distance.
- For each join permit one extra mark (remove each observed
  click in turn with at least two left per role) or one missed
  interior click (split any one observed gap into two parts
  of >=10 ms, including the bridge). For a split, intersect
  both reference gap tolerances with the observed total and
  the minimum gap. Require the same edit position and same
  split for two reference dates. Keep fixed labels and all
  other times. Check each option separately for allowed
  combined lengths 4–10 after editing. No retesting screens.
- Measure the minimum symmetric relative tolerance for any
  same-length S01 example on two dates, i.e. for each date
  minimize max |observed/reference−1| over rows, then take
  the second smallest date minimum. Report best case per
  source. Count shortest row and joined lengths. Individual
  examples and these challenges remain descriptive.

## 2026-12-27 · Can the table test the familiar five?

The switches below the cap have no 2+3 or 3+2 partition.
In three cases deleting a mark produced a match. Both scaled
matches used two intact fives. Try one deliberately weaker
reading using the original 219 and 37 changes before the cap:
A plus just the first k clicks of B may complete a five,
even if B keeps going. Require k=5−length(A)>=1 and at least
k clicks in B. Keep every observed gap including the bridge.
Compare to the S01 two-date rule. Report k, whether B ends
there and same-count donor expectation as before. For k=1
only timing can contribute. Report whether the three
deletion hits share the same unordered input types (S19A guy_coda_type).
These are descriptions of annotation limits, no new candidate.

## 2026-12-27 · After the prefix-only count

There were 12/22 and 1/9 four-plus-one hits. B continued
in every case. The B-shape control is invariant to a single
click. To check the only remaining cue, replace the bridge
on each four-click A by every other bridge in the original
uncapped switch sample within its block and ordered roles.
Report paired observed vs expected counts, also matching B
count and separately A count, and restricting to earlier
bridges (donor B starts before query A). Give the number of
four-click A prefixes that admit any fifth click under the
two-date rule. For each hit count whether A alone and B alone
also match as complete calls, and switches with bridge >150 ms.
No search for a different threshold or comparison set.
