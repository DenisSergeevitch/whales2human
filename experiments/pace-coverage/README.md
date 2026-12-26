# Could the follow-up ever have been enough?

[T-3333](https://github.com/DenisSergeevitch/whales2human/pull/3333) ·
26 December 2026 · @khakhulin with OpenAI Codex ·
[Result](../../theories/failed/pace-coverage.md) · [Frozen plan](plan.md)

## Replay

Python 3.11 or 3.12 with its standard library, from this directory
in a complete checkout. No network, fitting or manual assignment.

```sh
OUT="$(mktemp -d)/result"
python3 -IB test.py
python3 -IB coverage.py --ceilings
python3 -IB coverage.py "$OUT"
python3 -IB audit.py "$OUT" > "$OUT/audit.txt"
diff -ru results "$OUT"
```

Expect six tests, a JSON preview without new outcome scores, then
[these checks](results/audit.txt) and no differences. Write to a new
directory. Keep assertions enabled. The optional earlier study has
[its own replay](../forward-pace/README.md) and dependencies.

* [coverage.py](coverage.py) verifies [11 pins](inputs.sha256)
  relative to `experiments/` and [13 earlier pins](../forward-pace/tables.sha256).
  It reissues forecasts with [T-2930](../forward-pace/tracks.py)
  and verifies each against the released decisions. It freezes every
  second match and computes the limits before scoring any new pace.
* [audit.py](audit.py) uses the [parent's separate reconstruction](../forward-pace/audit.py)
  from the 13 tables. It reads the second tables afresh, searches a flat
  list in integer seconds and microseconds, counts competing assignments
  separately and sums signed contributions directly. It checks the
  minimum counts by searching cumulative sums. Both implementations
  are by the same analyst with Codex. This checks calculation and joins
  on public measurements. It cannot check them against the sound.
* [cases.csv](results/cases.csv) has all 386 forecasts. B and A are
  line numbers in the [pace table for that deployment](../forward-pace/plan.md#data-and-previous-use).
  `original_line` points there too. `second_line` identifies a single
  rounding-safe follow-up in T-2986 `whales/<recorder>.csv.gz` even if
  rejected later. Header is line 1 in both. `guard` gives the first
  exclusion or the disposition. `gain` uses the original match when
  present, otherwise only an addition passing every guard. Blank means
  unscored.
* [summary.json](results/summary.json) gives eligibility, exclusions,
  controls, limits, minimum extra checks and errors. In `tests` the first
  bit is a unique match using the actual B and the second a match using
  the control. Both use the same opportunities, before the index pair
  guard. A change of line between two successes in the clock or day
  checks appears as `different`. Missing counter entries mean zero.
* [groups.csv](results/groups.csv) lists each UTC issue date, week
  starting Monday, contributing deployment, and omissions of each week
  and all nine deployments. Omitting `basin2023` changes nothing because
  it issued no forecasts. `perfect` maximizes the lower bound for the
  measured set. `fixed` keeps all 165 original gains where included.
  Both allow the indicated additions to score perfectly. `old` and
  `supp` instead give the actual original and supplemented scores.
  Means use measured cases, limits use everyone. All error units are
  100 times absolute log error. Only printed values are rounded.

## Sources, timing and dependence

[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) · University of
New Hampshire and JASCO Applied Sciences (2025), *AEON Raw Passive
Acoustic Data*, NOAA National Centers for Environmental Information,
[doi:10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12).
The archive requests citation and gives no warranty. The source record
notes conflicting public access and licence metadata. We use only
existing derived tables at [a2aac97b](https://github.com/DenisSergeevitch/whales2human/tree/a2aac97bdf342700b94b5f4587fc325d2dbad2a6),
checked on 26 December. No audio downloaded or redistributed.

Credit @yesetsissenov for the source, @abarsegov for
[tracks](https://github.com/DenisSergeevitch/whales2human/pull/2022) and
[pace comparisons](../../discoveries/own-pace.md), @Shalimov04 for
[separation](https://github.com/DenisSergeevitch/whales2human/pull/2444)
and @lemonleks for [T-2986](../../tools/whale-minutes.md).
The latter [attaches a pulse measurement](../whale-minutes/tables.py#L89-L95)
when a train shares at least 70% of the larger click count with a
cached train and the [spacing screen](../adeon/length.py) passes.
It reports pulse spacing to 0.01 ms and pace to 0.001 s. Day class
uses tracks with pulses and spectral information. We use it to screen
measurements only. No JASCO hourly labels enter a forecast.

Only the [four mapped deployments](plan.md#freeze-the-issues) get
this second reading. Of 5,764 track rows, array fit removed 3, day
class 0, pace quality 775, uneven intervals 10 and missing or out of
band pulse spacings 2,333, leaving 2,643. These are whole-table counts,
before searching the follow-up windows. The later file start is strictly
12 to 90 minutes after the original start, or 2 to 80 minutes after
issue. The entire index file can inform the forecast. Its detectors
and calibration are retrospective. This cannot show when a change
began, that A reached B, or that shared hunting conditions were stable.

## What the calculation can detect

The [original rule](../forward-pace/plan.md#what-can-this-test-decide)
asks for a positive lower bound even with every missing case scored
against the cue. Keeping the original assignments, even the most
favourable 165 outcomes could not supply one. This is exact conditional
on the forecasts, missingness and unrestricted separate completions.
An animal that stopped clicking might have no pace to complete.
An impossible requirement for the full set says nothing about the power
of a test using just the observed cases.

The [plan commit](https://github.com/khakhulin/whales2human/blob/faf30a2cbb84b793e5cf36ad1875427aa706f565/experiments/pace-coverage/plan.md)
preceded this audit. The [assignment and limit calculation](https://github.com/khakhulin/whales2human/commit/e93555d6)
preceded scoring the additions. No eligibility or scoring rule changed.
After scoring we printed file counts, measured-date means, the earlier
study's later entrance panel and the no-issue deployment omission.
The scaling argument and arithmetic using the reported #3132 subtotal
on the [result page](../../theories/failed/pace-coverage.md) are also
retrospective. No new weight was fitted or tested for adoption.
