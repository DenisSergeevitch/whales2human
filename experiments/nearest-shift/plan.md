# Would the same hunting track still be nearest?

27 December 2026, NEW, @antonakulov with OpenAI Codex. Local plan before
computing any ranks, perturbations or switches. Exploratory measurement
audit on spent recordings, [listener guide](../../theories/current/listener-summary.md).

On exactly the 448 Blake Escarpment recordings scored in
[@sergey-nechaev's T-3145](../../theories/failed/heard-click.md),
I predict that separate horizontal range errors for the tracked sources
will displace the nearest eligible neighbour at least **10 percentage
points** more often than an equally large error shared by the recorder.
The strongest rival is a largely common error or a large first-to-second
distance margin, leaving the nearest neighbour stable.

## What this can settle

The [parent](../heard-click/plan.md) tested whether the beat of ordinary
hunting clicks from A changes B's next interval. Its nearest version kept
one eligible A for each B and minute. It reported +0.303 ms² over slides,
p = 0.1988, in 6,489 decisions. [T-3515](../heard-prefix/README.md),
[#3811](https://github.com/DenisSergeevitch/whales2human/pull/3811)
and [#3817](https://github.com/DenisSergeevitch/whales2human/pull/3817)
concern the response clock. [T-2904](../../theories/current/early-bearing.md)
forecasts depth using an early horizontal distance. Here we hold the actual
scored alternatives fixed and ask about their **three-dimensional order**.
One displaced assignment in ten contested decisions would warrant reporting
assignment sensitivity alongside a nearest-only calibration. This is a
decision threshold for this audit, with no biological interpretation.

At file completion use only the saved pair roster and locations. This is
retrospective. No forecast time, behavioral outcome, phase, arrival order,
propagation correction or horizon is scored here. No inference about
a particular animal, audibility, listener power or lack of response. A
different prior history, current, prey layer, missed source, echo or split
track could change which neighbours matter. Thus no progress check is at stake.

## Inputs and prior exposure

Only derived tables at `1333fcd6681020f6ed69413e42b8bcf62adf43d8`.
Check SHA-256 on compressed bytes before parsing. Paths below are relative
to experiments/. Use [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA
NCEI, via [@lemonleks's T-2986](../../tools/whale-minutes.md) with
@abarsegov's tracking and the published T-3145 selection. No audio read.

```text
6cabc2de88b0f0ba42f14802b22ccfe6a77bcaa160528d4260650989b58ef188  heard-click/results/pairs.csv.gz
e271a7b91bf7e43178fac221d545b9ebdf3e299eb40af7ef279419cce8c5d562  whale-minutes/minutes/BLE2017-501.csv.gz
26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377  whale-minutes/minutes/BLE2018-384.csv.gz
db63030e7626142b7cd56991885730403dd3489f09484ec1b463cae8ec1e37af  whale-minutes/minutes/BLE2018-508.csv.gz
339a5c423cd4b62cc1b1994bff5b56557b8ac04645fafcd7621d64ed6b777367  whale-minutes/minutes/BLE2019-705.csv.gz
```

I read the published scores, plans, code, PR descriptions, headers,
field precision and coverage keys. At most 19 local track IDs per recording.
All dates are reused, no fitting, independent split or reserved clicks.
Use all UTC file-start days below, including partial days. Pool all views
of the same day, then join successive observed days at most two calendar
days apart transitively as in [T-3145](../heard-click/heard.py). Never
split an encounter. Repeat individuals across groups remain possible.

| Deployment | Dates, YYYYMMDD |
| --- | --- |
| BLE2017-501 | 20171207 20180206 20180217 20180324 20180331 20180401 20180427 20180430 20180604 |
| BLE2018-384 | 20181125 20181126 20181129 20181205 20181212 20181219 20190130 20190208 20190323 20190410 20190411 20190616 20190617 20190629 20190703 20190826 20191003 20191004 20191015 20191016 20191023 |
| BLE2018-508 | 20180625 20180710 20180711 20180714 20180909 20180910 20180911 20180912 20181004 20181006 |
| BLE2019-705 | 20191028 20191030 20191031 20191101 20191102 20191104 20191105 20191106 20191111 20200113 20200324 20200428 20200601 20200607 20200608 20200609 20200612 20200615 20200621 20200706 20201024 |

The [parent exclusions](../heard-click/results/reserve.txt) apply by
construction. Reuse only files already in its pair table, including the
ten near reserved files. No held recording enters. No new claims of
independence from other BLE analyses, including T-3604. The pre-plan
[known faults](../../tools/known-faults.md) lookup on SADEON and all four
recorders gave seven source warnings. Use the T-2986 verticals (inversion
at 501, changing lean at 384), with a sensitivity excluding both. No
old double projection, window speed errors, HAT channel swap or VAC/WIL
outages enter. Inherit the fit ≥70 and non-other-day screen. Ambiguous
species and the accuracy of the correction are unresolved.

## Exact test

1. Use every directed row in the saved pairs table, keyed by recorder,
   recording, integer minute from file start, B and A. Hold fixed all
   parent screens including 15° minimum bearing difference, echo and
   close-click vetoes. No extra candidate, offset or new selection on
   rhythm. Stop on duplicate directed rows, self-pairs, missing geometry,
   or failure to recover 10,981 rows, 6,489 B-minutes, 448 recordings,
   61 days and 41 encounters. A single alternative cannot switch. Abstain
   on a tied printed minimum. Count both separately. Primary denominator
   N is all remaining B-minutes with at least two eligible As.
2. For each involved ID use the same recording's nearest minute with
   both range and depth within five minutes inclusive, earlier on ties,
   as in the [source calculation](../heard-click/heard.py). These integer
   horizontal ranges r and depths z are the parent inputs, treated as
   fixed before scaling. Its unrounded angular differences are encoded
   in the printed 3D separations d, rounded to metres. Protect each with
   [max(0,d−0.5),d+0.5]. Do not substitute the minute-table bearing.
3. Give every local track one multiplier 0.85 or 1.15, constant across
   **all minutes and both roles within its recording**. Average equally
   over all sign assignments. Control uses two equally weighted assignments,
   one common multiplier for the entire recording. Magnitudes match the
   15% standard deviation of the horizontal component in T-3145's planted
   test. This two-point stress omits its Gaussian tails and swimming drift.
   Hold depths and bearings fixed. Every rival sees the same B.
4. For multiplier x on A and y on B, vertical difference h = zA − zB,
   the new squared distance is
   `xy(d² − h²) + (x − y)(x rA² − y rB²) + h²` by the cosine rule.
   Evaluate at both rounding endpoints using exact arithmetic. A certain
   switch requires some rival's upper squared distance strictly below
   the printed winner's lower one. For an upper bound allow any rival's
   lower at or below that winner's upper, including ties. These are outer
   bounds, with no assumption that all endpoint distances coexist.
   Count once per B-minute even with many rivals. A new winner need not
   be unique to displace the old one.
5. Sum expected switch counts over files and divide by N. Primary
   contrast in points is 100 times separate minus common, lower against
   upper and upper against lower. Also report each scheme's maximum
   simultaneous switch count (maximize each bound within each file,
   sum maxima across files). These maxima are stress cases chosen with
   hindsight. As a check, scaling the vertical differences too by the
   common factor must give zero certain switches, as must 0% error.
6. Require ≥100 contested decisions from ≥5 contributing encounters,
   otherwise inconclusive. Support if the lower contrast reaches 10 points
   pooled and after dropping each one of the original encounters. Fail
   if even the pooled upper contrast is below 10. Otherwise inconclusive.
   Do not regroup after omissions. Give counts by encounter and recorder,
   the equal-contributing-encounter mean and the deletion range. This
   finite census has rounding and group sensitivity, no independent-click
   confidence interval. No absence of listener response is tested.
7. Descriptive only, repeat at ±5% and ±10%, at ±15% excluding 501 and
   384, and separately at ±15% requiring same-minute locations for B
   and **every** candidate. Use the same signs per file. Report a concrete
   switch witness where available. Include the primary expected share of
   the contested winners' summed printed T-3145 weights displaced, using
   those same sign probabilities. No reweighting of alternative scores,
   new p-value, or recalibration of the parent result.

Run `python3 -I -B experiments/nearest-shift/analyze.py` and independently
`python3 -I -B experiments/nearest-shift/recount.py` from repository root.
Require identical output including the bounds, exclusions and group counts.
A mismatch calls for diagnosis. A decisive next check would measure range
errors jointly for simultaneous tracks with an independently synchronized
array and repeat the nearest-only calibration with those errors.
