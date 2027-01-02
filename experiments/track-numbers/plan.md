# Does track number still join pace to depth after a recorder is recalibrated?

2026-12-27 · Performed by: @weals-theater (with OpenAI Codex)

[The review of T-2991](https://github.com/DenisSergeevitch/whales2human/pull/2991#pullrequestreview-6510843617)
asks to repeat the check after [T-2968](../adeon/lander-moved.md) and
[T-2986](../../tools/whale-minutes.md). T-2991 asks whether a track
going up has a different click interval than a track going down at the
same depth. We audit its [later check](../adeon-updown-pace/after.py),
which replaces the depths, retaining the original pace at the same file
and number. A depth correction could move a track without changing its
number, or finding the tracks again could change their order. If the
same number points far away but a different number uniquely preserves
the direction on the same minutes, do not assume that number is a key.

All Blake Escarpment recordings are reused from T-2991. No new listener,
animal identification, prediction deadline, train/test split or progress
check. We read T-2991's scores including the older checks, source code,
headers, example file keys and [the review about label stability](https://github.com/DenisSergeevitch/whales2human/pull/2991#issuecomment-8071926359).
The day table was also used for T-3774. We have not counted joins, checked
bearings or computed the new pace contrasts. The [ten pins](inputs.sha256)
are at [f3593cc7](https://github.com/DenisSergeevitch/whales2human/tree/f3593cc741d624427769a9f2f5d539c6aba4f3fb/experiments).
The two updated inputs differ from those T-2991 originally used for the
side check. We ask about applying that code to the current releases.

## Test before scoring

1. Identify a recording by filename without a final `.flac`. Use the
   integer `whale` only *within* that file and processing run.
   The old and new bearing lists are `moves-together/range-fix/development-whales.csv`
   and `lander-moved/tables/development-whales.csv`. [hour.py](../moves-together/hour.py)
   writes a circular mean bearing per track. [The two generators](../lander-moved/rescore.sh)
   use the same track list for minute depths and that summary in the new
   release. [The retracker](../lander-moved/follow.py) calls [lander.whales](../adeon/lander.py)
   again, ordering components by support. [heading.read](../adeon/heading.py)
   and [pace_after.ranged](../adeon/pace_after.py) number the retained
   tracks locally. Check uniqueness and that the scored AMAR384 keys
   exist in their own bearing list. Stop on failure.
2. Compare all old and new bearings in each AMAR384 recording. Do not
   choose by pace, depth, direction of dive, or by rank. Use
   [verticals.json](../lander-moved/verticals.json), old `season` and
   new in date order as in [moved.py](../lander-moved/moved.py): through
   2019-09-30, through 2019-10-27, through 2019-11-04, and later.
   For each unit vertical u, horizontal axes are normalized u cross
   (1,0,0) and u cross that first axis. This follows the corrected
   `follow.py` with one reference axis even in November.
3. For an old circular mean b, take the horizontal unit ray
   h = first axis times cos b plus second times sin b. Allow any
   elevation from −60° to +60° (a broad sensitivity range, not a
   measurement). Project h ± tan(60°) u onto the two new horizontal axes.
   Between them the projected vectors trace a line segment. Take the
   shorter arc between their directions. If the segment contains the
   origin allow all directions. Cost is the shortest angular distance
   from the new mean bearing to this arc, zero inside it. This is a
   check of **summary compatibility**. Tracks can move, split or disappear,
   and a mean need not correspond to one physical ray.
4. Make edges for cost ≤10°. Retain only edges for which **both** ends
   have just one edge, then require at least two common minute numbers
   with depth in the old and new `first-minutes.csv` tables. Do not
   resolve ties after that restriction. Use every track in the bearing
   lists as possible competition, even one without a pace or depth.
5. Primary denominator: AMAR384 tracks entering the updated literal
   check, with at least two new depth rows and a pace by unchanged
   number, before excluding days. Count those with same-number cost
   **over 45°** but a retained old partner of a different number with
   an available pace. Expect at least one on each of two or more dates.
   Fewer fails this expectation. None would not establish stable IDs.
   Show an example, files, dates, numbers without a retained partner,
   and how many cases come in reciprocal swaps (i→j and j→i both
   counted). Report the count by day and its range omitting one date.
6. Check unaffected Savannah Deep and Wilmington by comparing the same
   number in both bearing lists with no frame change, all common keys,
   reporting missing keys too. Rotate every new AMAR384 bearing by 90°
   as a decoy. Repeat the main edge search and count separately with
   5° and 15° edges, and with ±75° elevation at 10°. As a check outside
   the matching rule, compare absolute differences in `pace` of the
   bearing lists on primary cases where all three entries exist, old
   number versus old partner against the same new track. Report medians
   and wins, ties and losses. This pace is standardized separately and
   uses steady intervals. It is not the raw outcome. No threshold is fit.

## Consequence for the coefficient

Repeat the [T-2991 point estimate and 4,000 day interval](../adeon-updown-pace/plan.md#method-in-full).
Use `season-minutes`, `first-minutes`, `vertical-minutes` from
`adeon/corrected` and the two `pace-ranged` files. For rows with a
pace and two or more depth minutes use mean depth, its floor in 50 m
bands, and the least squares slope of depth on minute. From 18 m/min
inclusive classify down, through −18 inclusive up, otherwise level.
Compute classifications in integer tenths. Regress log pace in seconds
on band indicators, mean depth in km, level and up, centering every column
and outcome within station_day. The coefficient of up is the contrast.
Use the linked plan's column order, pivot tolerance 1e−9 of own diagonal,
SplitMix64 seed 20261225 anew per fit, sorted days drawn with replacement,
and order statistics k from each end with k = successful draws // 40.
Report any failures. Compare intervals to ±0.10. Do not rescore the
parent's full decision rule or call these new biological tests.

* Original inputs. Stop if count, classes or estimate rounded to four
  decimal places differ from 1,622, 625 down, 169 up, 828 level, +0.0022.
* Substitute the new `first-minutes` and use unchanged numbers, as in
  T-2991's later check. Repeat leaving out only the days marked `other`
  in T-2986, by BLE recorder suffix and day after `ble` as in `after.py`.
  Keep unknown and absent days. [T-3035](../which-animal/README.md)
  motivates this retrospective check. Other seasons retain their own keys.
* With that exclusion compare unchanged and matched paces on exactly
  the same updated depth rows. Require both paces and a retained edge
  at AMAR384. Other seasons unaltered. This holds file selection,
  movement classes, depths and day margins fixed. Also score once without
  AMAR384, and give point estimates on the matched AMAR384 rows alone.
  Compare the main count with an independent implementation.

All credits and archive terms remain with [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences and NOAA NCEI. Tables
by @abarsegov, day decisions by @lemonleks, pace model by @apodgaiko.
No original audio, external rows or private data. A verified repair needs
pace computed on the same new tracks, ideally with click membership.
