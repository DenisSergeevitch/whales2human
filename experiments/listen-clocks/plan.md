# Can the two LISTEN arrays share a clock for T-1916?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory audit

[**T-1916**](../../theories/current/turn-forecast.md) found incompatible
pairs in the GC14 beaked whale product. On those same encounters, a
surplus of matching seven-click sequences in real over reversed order
**after discarding the pairings**, with compatible arrival delays, would
distinguish recoverable timing from merely pairing nearby directions.
Even a match cannot undo selection into that product.

The [turn forecast](../turn-audit/forecast.md) needs relative timing
error at most 1 s. On a two-minute grid, the unexpected turn of A
inferred from search clicks in the last minute up to t should reduce
squared error for B's change of course over [t+5,t+125), beyond B's
movement already under way, pace, depth, A's history and the course
of other whales excluding both. Only information available at t counts.
See also [T-2229](../../theories/current/unseen-turns.md) on shared course
and [T-3329](../../theories/failed/reversal-transfer.md) on prior turns.
We test the clock prerequisite only. No forecast, test split, power to
detect behaviour or Listener check here. Even perfect timing without
three separately tracked sperm whales gives zero eligible comparisons.

## What has been seen

- [S1916G](../../SOURCES.md#s1916g-listen-tracking-arrays), including
  T-1916's counts and 772 m baseline. No new CSV results examined.
  Keep all views of each deployment together across midnight. All GC14
  dates (September 2021 to March 2022) are reused. MR03 (July 2022 to
  February 2023) is metadata only. No partial dates, other campaigns or
  reserved sets enter. Neither the [fault list](../../tools/known-faults.md)
  nor [encounter register](../../tools/encounter-register.md) lists these
  recordings. This certifies no independence.
- Already read NOAA's raw ISO record, GCS listing, map fields including
  quality and access, GC14 product documentation and
  [Pérez-Carballo et al. 2026, MPL #678 v1.2](https://doi.org/10.25923/6jdg-jw85).
  The report gives different MR durations in Table 1 and §4.2.
  [The MR lead](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7948536532)
  and [existing request](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8012997210)
  already identify missing calibration. [#1991](https://github.com/DenisSergeevitch/whales2human/pull/1991)
  examines other campaigns. No contact or order.
- Compare NOAA map layers 0 and 1, project LISTEN, four channels, suffixes
  01 and 02 at GC14 and MR03. Intersect sampling ranges and separately
  quality ranges (half-open, no time offset), count populated metadata
  and audio paths. Compare MR with §4.2's 221 days, Table 1's smaller
  recorded total and the loss account in §2.2. Report ceilings only.
  Check the raw ISO ordering statement and all public bucket keys under
  listen/ for headers, waveforms or clock logs. Without verified direct
  pulses, sample indices, channel map, drift and gaps, abstain on raw clocks.

## Frozen pulse test

1. Use the complete [pinned CSV](../turn-audit/gulf.py). Parse each time
   separately as month/day/year UTC with integer milliseconds. Drop exact
   duplicates within each receiver, ignoring row, species, position and ID.
   Sort each receiver by UTC date. Enumerate all runs of seven consecutive
   distinct timestamps within one date with all six gaps in [100,1000] ms,
   screening out very close returns and long breaks. Skips are forbidden.
2. Compare **all** GC01 and GC02 runs of the same date, without a lag
   window. For GC01 gap x and GC02 gap y require
   1000 |x−y| ≤ 2000 + 15 x for every gap. This working tolerance allows
   2 ms for four rounded timestamps plus 1.5% for differential range
   change (roughly two opposite 10 m/s radial speeds at 1400 m/s).
   Repeat from scratch reversing just the six GC02 gaps, keeping both
   start times and the same rhythm. This control can still match steady
   trains. It cannot reproduce every artefact of the original selection.
3. Accept only runs each having exactly one partner and mutually so.
   In increasing GC01 start order retain a pair only if none of its
   seven timestamps on either side was used there earlier. Count windows,
   no partner, ambiguous or nonreciprocal, discarded overlaps and retained
   matches by date and direction. Primary diagnostic is more retained
   forward than reversed pairs overall and after removing any one date.
   Otherwise no robust surplus. Give the range across deletions. The dates
   share equipment and runs cluster, so no independent-trial p-value.
4. For each retained pair use GC02 minus GC01 **first** time d in ms.
   With common direct pulses, paths as in T-1916 and its conservative
   ±560 ms allowance including rounding, the relative clock term lies in
   [d−560,d+560]. Count pairs with this entire interval within ±1000 ms
   for both orders. For forward matches check how many first pulses
   were actually paired in the CSV. Intersect all forward bounds by date
   under a constant daily offset. Report empty intersections as failures,
   missing dates as unsupported. No trimming, extrapolation or fitting a
   drift to rescue bad matches. Recount retained pairs and offsets by a
   second implementation. Run with Python 3, from this directory,
   `python3 -I audit.py INPUT_DIR` and `python3 -I check.py INPUT_DIR`.
   No raw offset is identified by rounded, possibly corrected detection
   times alone. Echoes, clipping, missed detections and chance matches
   are unresolved even for a unique run.

## 27 December 2026, after the seven-click result

The first pass gave 212 vs 12, 143 starts already linked, and one empty
daily intersection on 9 January. Freeze this additional challenge before
reading eighth gaps. Keep every selected run, including the impossible
match. For each, compare the next distinct gap on each receiver on that
date, only if both exist and both pass [100,1000] ms. Use the same
integer tolerance and report missing or out-of-range separately from
misses. The reverse-order matches retain the chronologically next gaps
too. For a second control on identical forward opportunities replace the
next GC02 gap with the first GC02 gap of the matched run. Both controls
can succeed for steady rhythms. Report the forward subset with **none**
of its seven aligned pairs on the same published row separately.
Report date totals and delete-one-date differences in hits against the
second control. The next pulse may belong to another window or have
affected uniqueness, so this is a continuity diagnostic, no holdout.
It cannot rehabilitate the daily failures.
