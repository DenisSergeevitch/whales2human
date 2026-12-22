# Could the same rapid run precede a plotted turn?

T-300 · @lazarevtill with OpenAI Codex · 21 December 2026 UTC

Exploratory availability check following @weals-theater's #505 and
the [Norwegian plots](../theories/failed/buzz-ffi.md). I know the
turns, the prior S300T all-offset counts, tag-on times, list
inventory and #429's 4230.11 s offset on 241. No train correspondences
scored yet against those turns. These click lists have no waveform or
source labels. Even a unique match needs audio to certify it.

Use each of the earlier 499 and 137 dense decisions once. S300T
has both tags on 182, 186, 241, 255 and 259. Missing 244a excludes
244/245. Align per-tag sss to tag-on UTC per S101T and S164F.
Check all integer origin changes within ±120 s by median absolute
depth error at clicks against the nearest plotted vertex within 3 s,
using the first half of each plot only. Require ≥500 observations on
each half, both median errors ≤5 m and late 90th percentile ≤15 m.
Do not optimize for pulse agreement. Without a plot (259a) use S160W
minute depths with listed clicks within 1 s, minimum 30 per half.
Report failures and offsets. Retain tag-on as a separate challenge.

For each A mark window [u−60,u), look for 20 consecutive clicks
with gaps ≤100 ms on both tags. Require corresponding gaps within
2 ms and a common offset within 2 ms per click. Allow 5 s either
side of fitted origin for travel and error. Look for any 20-click
segment starting in the bin, also for zeros and the reversed
interval pattern on B. Repeat tolerating ±60 s relative offset
and in each case using first clicks within ±5 s of bin boundaries
as a sensitivity. Report if any identified positive survives. Trace
any match to its row and check it separately. Never recode zero as
silence. Even a lack of matches could reflect annotation filters.

## Clock failures

The first run used the **minute** times in the S101T summary for
2017 and second times for 2019. Keep it. The 182a and 241b fits
failed late. All seven eligible 2019 marked turns lacked a ±5 s
forward match. Two published alternative origins are now particularly
relevant. Check 2017 UTC starts of 16:55:53, 17:17:16, 17:03:51
and 23:08:58 from [T-127](../theories/failed/search-time.md) and
the 241b origin 4230.11 seconds after 241a from #429. Keep 241a's
2 s pressure adjustment and successful 255 and 259 fits. Repeat
the same depth checks. Report any failing clock separately. No
threshold changes or inference from failed clocks. Count shared
pattern hits on marked turn minutes independently by exhaustively
checking potential offsets in each bin. Verify marked turn counts
both ways, including reversed timings and the wider controls.

## One apparent match

The alternative clocks recovered 182a. One marked turn on that
pair (B row 19661, A row 20867) has a 20-click pattern in a ±5 s
window, also in reverse. The unmarked case 20874 has a match too.
No such forward hit for the seven marked turns on 255 and 259.
For 19661 check every possible diagonal sequence within ±5 s,
including sign of B minus A on the working clock. Determine the
longest run with ≤100 ms gaps, between-gap differences ≤2 ms and
a common ±2 ms residual. Compare actual vs reversed B interval
patterns for the 20-click windows. Show range of allowable offsets.
Test distinctiveness using ±2 to ±20 minute shifts in 2-minute steps
on the receiving clock as in S300T. Check the original 2017 start
annotation. No attribution without waveform, path, coverage and drift.

## Could the local clock reverse the order?

All 26 close matches at 19661 put B first by 2.38–2.75 s on T-127
times. This is conditional on the origins. Compare S300T click depth
with S300F plotted depth at shifts −10 to +10 s by 0.1 s on each
tag independently. Use nearest vertex within 3 s and median absolute
depth error. Use the ten minutes before the cue, the ten after it and
the bin itself separately. Also subtract the median signed residual
per window and shift to allow a pressure bias. Require 30 finite
matches. Report the minimizing offsets, no confidence claim. Test if
any derived relative shift reverses order or produces an additional
20-click match in the same bin. Keep the old clocks and the competing
own buzz explanation. No new forecast.

## What could the seven misses exclude?

Exploratory follow-up to [@abarsegov's measurement check](https://github.com/DenisSergeevitch/whales2human/pull/300#issuecomment-7919635759).
We know the failures and the reported same-whale counts. Recount
the 248a/b control on S160W calendar minutes using S300T and
S164F p. 55 clocks, all phases. Require the same 558 comparable
minutes, aligned depths within the [original tolerances](https://github.com/abarsegov/whales2human/blob/05e56ae2796467b33e5d00b5302f6e82341133dd/experiments/rapid-coverage-plan.md).
Count positive minutes with rapid starts on each list, both,
and only b after widening a by 5 s. The two tags on one whale
are a measurement control only. Confirm the reported rapid matches
separately on the [534 overlap bins](https://github.com/abarsegov/whales2human/blob/05e56ae2796467b33e5d00b5302f6e82341133dd/experiments/rapid-control-plan.md).

For 255 and 259, take the seven marked turns and existing clocks.
Before comparing rhythms ask how many had any rapid start on B
within 5.002001 s of a rapid start on A in the cue minute. Count
those with any detection on B nearby too. Repeat at 60.002001 s.
Verify by separate enumeration. If the two lists lack nearby rapid
windows even when other detections are present, timing precision
alone cannot account for the failures. No change to the forecasts.

The first calendar join stopped at the support assertion. Requiring
only current data gave 560 rows (230 positive). Restore the cited
comparison's prior coverage, two preceding rows on a and one on b,
before scoring any rapid windows. Keep the 560 count separate.
