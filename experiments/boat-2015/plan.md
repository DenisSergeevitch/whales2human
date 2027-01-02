# Can boat and tag timing links be found in 2015?

T-2648 · @ivanbaluta · 29 December 2026 · exploratory transfer

[#4616](https://github.com/DenisSergeevitch/whales2human/pull/4616)
found four links on two days in May 2016. Its [other-day control](https://github.com/DenisSergeevitch/whales2human/pull/4619)
found none in 45 eligible files at fitted scale, one with a shift
alone. Here the boat files and tag dates are different, but the
[Dominica project](../../SOURCES.md#s120-dominica-pulse-intervals)
and possibly the whales recur. Will ordered gaps still pick the
right day and clock when dives from several tags compete? A strong
fit on a wrong day would favour accidental alignment.

This is an offline audit of shared timing. There is no listener,
forecast or progress check. A single shared train could be copied,
reflected or made by an untagged neighbour. No source labels are
available to train on or to establish caller accuracy.

## What we know

We counted 46 first-click names on 17 dates and inspected tag names,
wear limits, dive tables and previous results. No new timing scores
seen. Five dates have both first-click files and tag dive tables.
[Tag photos](../tag-names/names.txt), [three lists](../third-list/plan.md),
[#4365](../../theories/current/coda-clock-transfer.md) and
[#4614](https://github.com/DenisSergeevitch/whales2human/pull/4614)
reuse 31 March. Its three [previous photo assignments](../photo-names/output.txt)
name 5722, outside the three proposed wearers. Two of those starts
appear early. Do not select by photos or reserve any of these dates.

## Inputs and clocks

Use Python 3.12, NumPy 2.2.6 and the
[unchanged matcher](https://github.com/ivanbaluta/whales2human/blob/85ed8dac3217be907cf52c05ae1702b9fcde3795/experiments/five-dives/match.py).
Check its five SHA-256 pins, using LF on the two repository tables.

- [S120](../../SOURCES.md#s120-dominica-pulse-intervals) 547f93d, all
  sheets. A = 2015, B starts with 1. Pool by stripped name D. Read
  finite nonnegative arrival seconds E. Use the first _YYYYMMDD_HHMMSS
  or final _YYMMDDHHMMSS (20YY) and stop on parse failure. Order by
  filename timestamp then name, number from 1 across all dates.
  Exclude systematic records. [T-772](../../theories/current/ipiclock.md)
  found repeated marks on 26 and 31 March.
- As in [T-2547](../photo-names/names.py), subtract three hours
  from filename time, then add the first E for the first boat mark.
  Flag a missing or conflicting C (integer Excel day since 1899-12-30),
  any change from filename day at the corrected file start or first
  mark through 180 s later, and both eligible files in each pair
  sharing 19 consecutive identical retained gaps in ms. Show these
  separately and exclude from decisions. This misses imperfect copies.
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  clall.txt tag and sss, [dives](../labels-use/dives.csv) from S06
  and [wear](../behaviour-labels/deployments.csv) from S1821W. Take
  sw15_ tags below. Use every dive reaching 200 m starting during
  wear. Include cut-short dives. Use marks from start inclusive to
  the earliest of end, removal and start + 600 s exclusive.
  [Known faults](../../tools/known-faults.md) include shared lists,
  skips and uneven coverage. For 078c also stop at 16346.25 s
  inclusive before the skip, retaining earlier dives as **rivals
  only**. Its camera origin is open. No 078d dive table. No boat
  dates on 061 or 091. Do not use buzz flags or assume silence.

Camera origins and likely IDs from [T-2858](../tag-names/after.txt)
and [its table](../tag-names/names.txt), in camera time. Do not
apply the [S19A hour change](https://github.com/DenisSergeevitch/whales2human/pull/4543)
to these estimates. The 090c interval starts at tag second 1806.

| Boat date | Files | Tag, camera origin and likely ID |
| --- | ---: | --- |
| 19 March | 2 | 078a 08:47:25 5151, 078b 09:07:45 5133, 078c open |
| 26 March | 4 | 085a 08:52:29 5151 |
| 31 March | 8 | 090a 08:54:11 5560, 090b 09:18:20 5151, 090c 10:14:00 6058 |
| 7 April | 2 | 097a 11:56:38 5759 |
| 10 April | 6 | 100a 08:08:36 5981, 100b 08:54:27 5979 |

## One competition across all five dates

Use the [2016 timing rule](https://github.com/ivanbaluta/whales2human/blob/85ed8dac3217be907cf52c05ae1702b9fcde3795/experiments/other-days/plan.md).
Keep boat marks through 180 s inclusive from the first. For either
side sort unique seconds, round to ms (nearest, ties to even), keep
the first then require at least 150 ms from the last kept mark.
Require at least 20 kept marks spanning 20 s or longer on each side.

1. Search every eligible dive for every eligible file before checking
   dates. Subtract the first retained boat mark and tag dive start.
   Scale boat times by 1 + k/4000 for integer k from -16 to 16.
   Round both series to 5 ms ticks, ties to even. Shift the boat by
   0 to 600 s in 5 ms steps. Maximize the number within 30 ms
   inclusive. Prefer smallest absolute k, smaller k, earliest shift.
   Repeat with boat gaps reversed across all dives.
2. For N retained boat marks require at least 60% hits and a lead
   of at least 20 percentage points over both the next dive and the
   best reversal. Tied dives fail. Report misleading fits before
   calendar checks, including any winning wrong day among the 22.
   Compare with the 24 names from the other twelve days. No
   reassignment to a second choice on clock failure.
3. Require the same date and a known camera origin. Require the
   absolute difference between origin + dive start + fitted shift
   and the first boat mark at most 120 s. This is a full link.
   Count files and distinct dives. Separately refit at 15 ms and
   at 30 ms with k fixed at zero. Also shift all camera origins
   by -150 and +150 s separately as sensitivity to camera choice.
   Never pick the best clock. Report consecutive runs for passes
   on both lists with unscaled retained gaps 250-1500 ms inclusive,
   then using original gaps 0.25-1.5 s with no intervening mark.
4. For context repeat the [photo test](../../theories/failed/photo-names.md)
   on [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records).
   On that day consider Part containing F after uppercasing within
   240 s of corrected file start. Require a unique numeric IDN, every
   Adults = 1 and a first mark 30-420 s after the latest such photo,
   endpoints included. Report mismatches and abstentions. The same
   photos helped estimate tag clocks. They cannot confirm a caller.

## Coverage and decision

For every file with a first mark count known tag wear intervals
containing that instant (on inclusive, off exclusive). Separately
count eligible dive openings that could contain it with ±120 s
allowance at either end of the search window. Use the nominal clock
and same day. On 31 March report all eight files, number of tags
worn, possible openings and best competing **other tag** on that
day. As a diagnostic repeat timing and clock decisions searching
only the 090 dives for all files. Compare 31 March against all
other days before applying clocks. Never rescue a primary miss.

Call this a transfer on this sample if there are full main links
on at least two of the five dates and no wrong-day timing passes
across the whole panel. Two dates prevent one encounter carrying
the result. Any wrong-day pass fails this screen. With fewer than
two linked dates, call it inconclusive if fewer than two days had
clean searchable files within reach of an opening, otherwise the
target was missed. Report 31 March separately even if other dates
pass. For each date give denominators, exclusions and successes,
and repeat the linked-date count dropping one boat day at a time
with the fixed tag panel. Group repeated views by day. No population
error estimate. A time match does not settle which tag wearer clicked.

Run `python3 -I experiments/boat-2015/check.py "$D"` and verify
eligibility, clocks and fits with an independent implementation.
No external contact or source files in the contribution.
