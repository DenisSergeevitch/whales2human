# Does an imminent overlap predict a displaced click?

@vezmenov · [T02](../theories/current/shared-rhythm.md) · 2026-12-20

Take the 10 ms avoidance forecast from [#55](../theories/current/pacific-arrival.md),
which had only four near cases. Use @TeaOwl’s
[#74 detector and path histories](hawaii_pace.py) unchanged. That study
tested attraction to pace at any phase. Test instead whether B’s next
arrival shifts away from A’s projected arrival, even against B’s
stronger last gap. Early and late moves have opposite predictions.
Both could also reflect missed detections when two waveforms overlap.

## Freeze before scoring

[S08](../SOURCES.md#s08-hawaiian-array), survey workbook as in
[#55](pacific-arrival-plan.md), 1705, species 46. Known development
set, the three October 28 files in [#74](hawaii-pace.sha256), encounter
266, also [F01](../theories/failed/rapid-invitation.md#hawaii).
I read the other tests including October’s 1,264 pairs and 197 long
returns, inspected metadata and file availability and began downloading.
No new scores. No tuning. Freeze all tests here.

New excerpts from the other 1705 acoustic detections on dates outside
F01 and #55, counting UTC dates together. No associated sighting in
these rows. Use the two file midpoints nearest the specified UTC
time, one file for short 337. Report every file and absence of support.

| Detection | 2017 UTC | Detection | 2017 UTC |
| --- | --- | --- | --- |
| 105 | Sep 05 01:57 | 175 | Sep 27 02:51 |
| 181 | Sep 28 04:33 | 235 | Oct 22 17:37 |
| 236 | Oct 22 18:45 | 240 | Oct 22 22:23 |
| 269 | Oct 29 02:16 | 304 | Nov 06 22:50 |
| 337 | Nov 18 03:42 | 352 | Nov 21 02:30 |
| 392 | Nov 26 18:17 | | |

Do not count neighboring dates 105, 269 or 304 as independent
confirmation. Each is within a day of an earlier sample. Report
them separately as a sensitivity. Other dates are reserved. These
are other detection records, potentially recurring animals. Six
receivers provide one measurement. Sperm whales are documented at
encounter level. Paths at a towed array cannot establish two whales,
the origin of every pulse or the times either animal heard the other.

## Forecast and rejection

30 ms after B's click use the latest eligible separate A and B
histories from #74. Require their two-gap histories and spatial and
copy guards. Keep only the first B return after the anchor if later
than the cutoff and within two seconds. Count censored and already
started returns. Predict A from its latest click plus its last gap
and B from its own last gap. Require A's prediction after cutoff.
When projected times differ by 10–100 ms inclusive, move B 10 ms
away. Compare mean absolute error in ms to unchanged, moving toward,
B’s two-gap mean, and rotating the sign by every nonzero step among
near cases within each minute. Use the same rule for a distant
200–400 ms control. Report singletons without a rotation as such.
Show minutes, move directions, individual misses and leave-one-minute
sensitivity. Report dates separately and weight supported dates equally.

Require at least 20 near cases over two minutes in development and
on each of two reserved dates. Otherwise inconclusive across dates.
Require ≥1 ms improvement over last and mean, beating the other
controls including the distant saving, on development and supported
reserved dates. Require both signs and positive savings after
each minute omission. Use 999 random nonzero circular sign shifts
per minute (seed 55), tail ≤.05 for a candidate. They preserve
local counts and outcomes, but can change the pace context. These
uncertainty checks do not provide a population interval.

Stress tests without changing the primary set. Require positive
savings with an A lead over 200 ms, after excluding returns over
1.5 times B's mean, and without an actual accepted A-direction
pulse within 25 ms of B's projected or measured return. This last
retrospective screen tests masking and can remove true effects.
Check opposing directions at the other end of the array by
recomputing times and forecasts at phone 4 on the frozen cases.
Recount from integer times separately. Lack of a detected return
cannot establish silence. Publish the exact manifest, replay with
`python -m experiments.hawaii_phase AUDIO` and preserve failures.

## Accounting after scoring

Development 387 near forecasts, 138.966 → 140.118 ms. No transfer
pairs. The #74 iterator can break at the one-second limit without
incrementing "no A". On November 26 this leaves 35 accepted arrivals
unaccounted for. Add a diagnostic with the same history and direction
tests, counting opportunities with no recent pulse, no separate pulse
and no regular separate pulse. Check that the total reconciles with
all other exclusions. Do not change membership, scores or controls.
