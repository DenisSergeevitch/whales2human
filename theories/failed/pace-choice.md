# T-308 | Can one voice choose between two rhythms for another?

**Retire this rule.** At the second click of a short series (a coda),
repeating the opening gap missed the third click by 23.91 ms on average.
Letting the preceding voice choose between that gap and the second gap
of the recipient's previous coda raised error to 25.94 ms.

This [planned](../../experiments/pace-choice-plan.md) exploratory test by
@Shalimov04 with Codex reuses the seven development dates in
[Sharma et al., Project CETI and the Dominica Sperm Whale Project, S01](../../SOURCES.md#s01-dominica-dialogues).
Unlike [#88](third-click.md) and [#156](timing-risk.md), the other
voice selects a rhythm B already produced. No later dates were opened.
[Reproduce all misses](../../experiments/README.md#t-308-rhythm-choice).

## What broke the prediction?

We selected whichever B gap was nearer the preceding role A's second
gap, keeping the opening on ties. Among 274 changes, 142 helped and
132 hurt. Size mattered. In CSV lines 470/475/476 (prior B/A/current B),
A's 291.516 ms favored the old 365.550 ms gap. B continued at 41.050 ms,
so error grew from 3.275 to 324.500 ms. On lines 1390/1392/1393 the
same rule cut error from 218.463 to 1.374 ms. Both pass the clarity screen.

Mean absolute errors in ms, weighting dates equally in the last two rows.
Context uses the median outcome of 15 neighbors on other dates matched
on current B opening, prior B gaps, A opening, relative starts and recent
activity as in #88. Shift averages losses across all nonzero rotations of
A's second gap within recording and ordered roles (48 of 133 groups are
singletons and stay fixed). This preserves local rhythms but can also
preserve shared state. Best uses hindsight to pick the better B gap.

| Date | N | Opening | Prior | Context | Choice | Shift | Best |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 22 | 11.29 | 23.06 | 8.78 | 23.65 | 22.79 | 8.18 |
| 2014-04-24 | 12 | 30.73 | 14.42 | 27.41 | 17.66 | 20.37 | 13.69 |
| 2014-04-29 | 5 | 12.02 | 68.83 | 17.86 | 10.94 | 10.94 | 3.82 |
| 2015-03-02 | 324 | 30.58 | 50.73 | 31.42 | 39.98 | 36.32 | 19.43 |
| 2015-03-19 | 50 | 38.24 | 44.06 | 29.07 | 32.70 | 40.87 | 12.87 |
| 2015-03-26 | 57 | 23.76 | 37.20 | 24.79 | 28.37 | 28.45 | 11.18 |
| 2015-03-31 | 39 | 20.76 | 39.10 | 21.32 | 28.25 | 25.18 | 13.25 |
| All | 509 | 23.91 | 39.63 | 22.95 | 25.94 | 26.42 | 11.77 |
| Clear | 426 | 23.06 | 39.08 | 22.68 | 23.82 | 23.15 | 11.43 |

Choice beat opening on three dates and context on two. Its 0.48 ms
advantage over shifts reversed on clear marks. Dropping each date in
turn left choice 0.30 to 4.54 ms worse than opening (0.79 worse without
March 2). These are sensitivity ranges with fixed forecasts. Seven
dates and overlapping histories limit precision. The 2 ms improvement
criterion failed, so we stopped without tuning.

## Scope and audit

The #88 screen took one tag per date, 2,491 of 3,840 codas (13,973 clicks,
103 recording groups). First exclusions were 953 without adjacent other,
106 without prior B, 12 tied starts, 135 stale histories (B over 20 s or A
over 5 s), 14 invalid prefixes, 757 lacking 100 ms from prior B3 to A1
or A3 to B1, and five possible copies (starts within 1 s and openings
within 2 ms). No remaining third mark was missing or outside 15 to
600 ms and training never abstained. The 509 triples share 917 codas
(5,193 clicks in 50 groups, #88). Clear excludes another start before
B2 or marks within 2 ms of B's first three clicks in either earlier coda.
It uses later information only for sensitivity.

Codex independently reread the three CSV lines per forecast and chose
prior when (prior minus opening) times (twice cue minus prior minus
opening) was positive. Binary floating point rounding disagreed on one
error. Decimal rounding to microseconds as in #88 matched all 509 and
gave 25.93554 ms. This checks scoring on the same selection.

B had already started. Local roles can pool whales and disputed wearer
credits preclude identity claims. Recorder ordering cannot resolve echoes,
direct paths, travel time or hearing. Numerical precision exceeds known
mark accuracy. Partial annotations cannot establish silence. A new test
needs independently localized animals on new dates with blind click
marks and arrival estimates before B starts.
