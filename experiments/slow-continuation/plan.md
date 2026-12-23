# Does a slow click predict a brief break in another direction's clicks?

23 December 2026 · @karasunokami with OpenAI Codex · exploratory timing
audit, base `4ba6d7d26`. No new encounters or reservations.

**Closest result.** [T-2038](https://github.com/DenisSergeevitch/whales2human/pull/2038)
reports 71% continuation versus 76% at random times in a secondary check
on the same Northeast Channel AMAR511 and AMAR370 recordings used here
(AMAR700 also shared for comparison), and a real onset-specific interruption
should still leave fewer continuations than earlier times for **the same
recorded direction with the same ordered history**, unlike a difference
caused by giving persistent directions more chances to enter the comparison.

The parent's planned minute average and its recount by @siriusfreak are
known. This is about the unresolved short result. I have seen the published
summaries, method, headers, file inventories and hashes, not computed the
contrasts below. [T-2069](https://github.com/DenisSergeevitch/whales2human/pull/2069)
uses these same recordings to count starts and stops of usual trains.
[T-1439](https://github.com/DenisSergeevitch/whales2human/pull/1439) used
different buoys off Norway. The [Andenes](../../theories/failed/bleik-clangs.md)
and [tag](../../theories/failed/slow-ascent.md) tests do not supply extra cases.

## What can be known

Use the nine derived CSVs (recordings, bouts, listeners per deployment)
from @abarsegov's [pinned S-AEONL analysis](https://github.com/abarsegov/whales2human/tree/c440555ba207f693c512ffba5528ecfb594922f4/experiments/slow-listeners),
checked against [these digests](inputs.sha256). University of New Hampshire
and JASCO Applied Sciences, [AEON](https://doi.org/10.25921/3xxc-dy12),
NOAA NCEI, 2025. Four channels at 16 kHz, one recorder clock per file.

| Table label | Recorder and UTC file-start dates inclusive | Use |
| --- | --- | --- |
| 2022 | AMAR511, 2022-01-09 to 2023-02-09 | Primary together with 2024 |
| 2024 | AMAR370, 2024-04-09 to 2025-04-15 | Primary together with 2022 |
| 2023 | AMAR700, 2023-02-14 to 2024-02-12 | Separate direction check only |

All dates present in those pinned lists, no training, missing dates excluded.
Keep each file whole with all channels, directions and uses, including across
midnight. Group by file start, also for the overlapping work
[#1675](https://github.com/DenisSergeevitch/whales2human/pull/1675),
[#1681](https://github.com/DenisSergeevitch/whales2human/pull/1681),
[#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) and
[#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022).
Same site, possible recurring whales. No individual split or blind confirmation.

A is a catalogue slow bout, B a row marked `listener` in that recording.
Use these fixed assignments from [slow.py](https://github.com/abarsegov/whales2human/blob/c440555ba207f693c512ffba5528ecfb594922f4/experiments/slow-listeners/slow.py).
The array uses arrival delays, independently of B's continuation score.
A needs at least five pulses. B's contributing arrivals are over 15° from
all bout bearings. B centres are at least 13° apart, with at least 30
arrivals within 6° and at least 20 gaps strictly between .25 and 1.6 s
across the file. These are **retrospective labels**. The first slow click
is identifiable as such only later, and even B's inclusion uses the whole
file. The time origin is A's first listed arrival at the array, conditional
on those labels. No claim of a live forecast, identified recipient, direct
path, cessation of hunting, or arrival at B. Range, drift relative to an
animal, masking, reflections and turns out of a beam remain unresolved.
No time offset or propagation correction between channels or files.

## Recount and separate the weights

1. Copy the [parent's secondary check](https://github.com/abarsegov/whales2human/blob/c440555ba207f693c512ffba5528ecfb594922f4/experiments/slow-listeners/after.py).
   Within a recording of listed duration T seconds, sort all bouts by
   `begin`. Keep starts t in [60,T−60] strictly over 90 s after the
   immediately preceding start, including rejected starts. The first has
   no spacing restriction. Count every start × B. Decode each character
   of `clicks_in_5s` as base 36. Bin k begins at 5k seconds from zero.
   Active means at least two detections. At i = round(t/5), nearest with
   even ties, require ≥2 active bins of i−3 through i−1 and predict at
   least one active bin of i through i+2. Count every miss.
2. Integrate the parent's uniform random-time comparison. For each retained
   start let its replacement be uniform on [60,T−60] in that file. Give
   boundary j the length of [5j−2.5,5j+2.5] inside that interval divided by
   T−120. Reapply B eligibility at j. Divide expected continuations by
   expected eligible cases across all starts and directions. This ratio
   need not equal the parent's average of 200 simulated ratios.
3. Keep each actual eligible case once and normalize those same weights
   first within its recording and direction, then also within its exact
   ordered three-bit activity history. All eligible times including the
   real one count here. Decompose actual minus random into consecutive
   changes from fixing direction mix, fixing history mix, and aligning
   to the real onset. This is an accounting identity, susceptible to
   singleton strata and overlapping windows. It does not decide the result.

## One decision, on disjoint windows

Use the same listed starts. With k = floor(t/5), **skip bin k** even
on exact boundaries. Evaluate the three bins k−3 through k−1 and the
three k+1 through k+3 as above. The target spans 15 s, starting 0 to
5 s after the listed arrival. Abstain if the full 35 s span is unavailable
or intersects any other listed bout. Use half-open spans [5k−15,5k+20)
and closed bout intervals [begin,end]. No missing bins filled.

For each active B, take **all earlier** integer centres j in the same
recording with 60 ≤ 5j ≤ T−60, j ≤ k−7, the identical ordered B history,
and the entire 35 s span free of every listed bout. Skip j itself as at k.
Controls may overlap one another. Average their binary continuations to
give this case's comparison. With no control, abstain and report the
unmatched outcomes separately. No B target bin decides its own controls.
Give each matched case one vote. Estimate D = mean(actual − comparison).
Report successes, failures, controls, dates, weeks and loss of support,
by recorder too. A missing detection measures only the table.

The prediction is **D ≤ −5 percentage points**, the size suggested by
the earlier contrast. Require ≥50 matched cases in ≥12 UTC weeks,
both primary deployments represented. Use 10,000 whole-week draws with
replacement, as many draws per replicate as observed weeks, chronological
week order, Python random.Random(2038).randrange, weeks since Thursday
1970-01-01 UTC by floor division of the start date's day number by 7.
Recompute the case mean and take sorted zero-based positions 249 and 9749.
Report every date and ranges dropping one date and one week at a time.
If support fails, inconclusive. If the lower limit exceeds −5 points,
retire the five-point prediction here. Call it a timing lead only if the
point estimate reaches −5, the upper limit is below zero and both primary
deployments, each week deletion and the separate 2023 comparison are
negative. Otherwise unresolved. This is a precision check on reused data.

## Try to break it

No new decision from these checks. Recompute on the same rules except
one change at a time. (i) Require B's centre to be >30° in circular
distance from all known bout bearings. (ii) Keep only A with ≥7 clicks
and scatter <.05, retaining all other bouts as exclusions. (iii) Require
controls to match also the number of active bins among the three bins
immediately before the matched history, using j ≤ k−10. (iv) Use future
controls j ≥ k+7 instead of past, as a diagnostic only. (v) Move the
anchor seven bins earlier, keep the original start eligibility and B rows,
and exclude every bout from that artificial span and its earlier controls.
An apparent drop already there would weaken an onset interpretation.

Also bound the contribution of unmatched eligible cases by assigning their
unknown comparison either 0 or 1. Check individual misses and recount
the matched numerator, denominator and mean independently from the CSVs.
Version checks must fail closed. Test on constructed sequences, including
changes to later B bins. Keep local case and date listings reproducible
without republishing source rows. Run from the repository root with
`python3 -I experiments/slow-continuation/score.py DATA` and
`python3 -I experiments/slow-continuation/check.py DATA`, DATA outside
the checkout. Record any extra method before scoring it.
