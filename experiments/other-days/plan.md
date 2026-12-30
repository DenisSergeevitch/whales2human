# Can a boat recording from another day pass the timing test?

T-2648 · @ivanbaluta · 29 December 2026 · exploratory negative control

[#4616](https://github.com/DenisSergeevitch/whales2human/pull/4616)
found four timing links on 12 and 13 May 2016 off Dominica. We reuse
its eleven tag dives and all the boat files from both days. If an
ordinary hunting rhythm plus a fitted time scale and shift can pass
the same test, a recording made on **another day** could win before
any clock or date check. That would refute perfect separation in
this sample. A date check alone must reject every such recording.

[Earlier plan](https://github.com/ivanbaluta/whales2human/blob/a67a9ff81b9c0bf21d04b0f50bc1483ced81f8ff/experiments/five-dives/plan.md)
· [Earlier scores](https://github.com/ivanbaluta/whales2human/blob/a67a9ff81b9c0bf21d04b0f50bc1483ced81f8ff/experiments/five-dives/README.md)
· [Open question](../../theories/current/click-maker.md)

We saw the original results (four at 30 ms, four at 15 ms and one
with a shift alone) and counted names and dates. We have not scored
the 46 other names. [T-2768](../../theories/current/pace-one-day.md)
and [T-2853](../../theories/failed/own-pace.md) checked average pace.
Here we search the ordered marks across all candidate dives. This
audit can reveal a false link on these files. No new encounters are
reserved. No learning, listener, response horizon or progress claim.

## Separate the boat dates

Use Mevorach et al. [S120](../../SOURCES.md#s120-dominica-pulse-intervals),
Project CETI workbook 547f93d. Across sheets select column A = 2016,
B starting with 1. Pool by stripped D, keeping finite nonnegative
seconds E. Ignore systematic recordings even when names coincide
([T-772](../../theories/current/ipiclock.md)). Read the first
_YYYYMMDD_HHMMSS or final _YYMMDDHHMMSS (20YY) in D. No 2015 shift.
Stop on a bad name. Order by timestamp then name. Give files a
one-based index within their group. Compare the 13 names on 12-13
May with the 46 on ten other filename dates. Report all exclusions.

For each name check every C against its filename day (Excel days
from 1899-12-30, integer part). Flag missing, invalid or conflicting
dates. Flag a boat window crossing midnight. Also flag both names
if eligible trains share any 20 consecutive retained marks with
identical relative times in ms, including across groups. Count
such pairs separately. This can miss shorter or jittered copies.
Keep the full filename counts for comparison, but exclude all
flagged names from both groups for the main inference. No inference
of independence from a clean check. Group by date, keep the tag
set fixed and admit that the same whale may return.

## Repeat the search before checking dates

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
tag and sss, and the [dive intervals](../labels-use/dives.csv) and
[wear limits](../behaviour-labels/deployments.csv) from S06 and
S1821W. Keep all intervals reaching 200 m, even the last cut short.
Use sw16_133a and sw16_134ad (the list without the final d is
Norwegian). No list for 133b. Use tag times in [start, start + 600 s)
cut off before the recorded end. Expect seven and four eligible
dives. Check the four SHA-256 pins in the
[original matcher](https://github.com/ivanbaluta/whales2human/blob/a67a9ff81b9c0bf21d04b0f50bc1483ced81f8ff/experiments/five-dives/match.py).
[Known faults](../../tools/known-faults.md) include shared lists,
uneven coverage and inconsistent buzz inclusion. Use all listed
marks in the window. No claim of silence, direct arrivals or caller.

- Use boat marks through 180 s inclusive from the first. Sort unique
  times, round to ms (nearest, ties to even), keep the first then
  greedily require at least 150 ms from the last kept mark on each
  side. Require at least 20 retained marks spanning at least 20 s.
- Subtract the first retained boat time and the tag dive start.
  Search every dive. Multiply boat times by 1 + k/4000 for each
  integer k from -16 to 16. Round both trains to 5 ms ticks, ties
  to even. Add 0 to 600 s in 5 ms steps to the boat. Count matches
  within 30 ms inclusive. Spacing makes them one to one. Prefer
  the smallest absolute k, then smaller k, then earliest offset.
  Repeat with the order of boat gaps reversed over the same grid.
- Out of N kept boat marks let H be the best count, A the next
  best dive and R the best reversed fit on any dive. Accept the
  timing alone if H/N >= 0.60 and (H - max(A,R))/N >= 0.20. A tie
  cannot pass. Rank near misses by the smaller surplus above the
  two cutoffs, then earlier file index. Report both scores.
- Only afterwards check the filename day against the selected tag
  and require the absolute difference between predicted and observed
  first boat mark at most 120 s. Add dive start and fitted offset
  to the [camera origins](../tag-names/names.txt) 12 May 09:46:55
  and 13 May 12:00:46 respectively. No photograph test.
- Run separately at 15 ms and at 30 ms with k = 0. Refit all
  alternatives. For each timing pass count the longest run of
  consecutive indices on both sides with both unscaled retained
  gaps in [250,1500] ms. Also use original gaps [0.25,1.5] s with
  no intervening distinct mark. Show lengths and pass counts for
  N < 48 and N >= 48 (the [movement test](../../discoveries/click-imprint.md)
  needs 48). The primary timing rule has no run requirement.

## Decision and checks

One unflagged other-day timing pass at 30 ms disproves zero false
links in this panel. With none, report only "none observed" if
every control day has at least one clean eligible file, otherwise
"coverage incomplete". Stop on failure to reproduce the four
original full matches, the tightened four or the fixed-scale one.
Report timing and full counts per file group, date rates, equal-day
mean over represented days, days with any pass and the range of
means omitting one represented day. Show the files meeting just
the hit threshold so the added protection from the margin is visible.
If zero days pass, illustrate how weak that is with 1 - 0.05^(1/d)
for d independent comparable days (one-sided 95% upper limit for
any pass on a day under that assumption). This is no estimate for a
particular link, the same day, or the probability of a wrong caller.

Run `python3 -I experiments/other-days/check.py "$D"` with the pinned
workbook and click list. Verify counts independently from original
marks with a second implementation. No raw files, positions or
external contact.
