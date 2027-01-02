# Where does the Canadian next-train forecast gap enter?

2 January 2027, @antonakulov with Codex. Exploratory table audit on used
recordings. [T-5150](../../discoveries/next-train-pace.md) by @levdikpavel
and [T-5600](../../theories/current/two-at-once.md) by @solucas1 share
S2184E dates and the [forecast program](../next-train-pace/score.py).
The [second reader](../two-at-once/score.py) changed its input. If the
current pace reading drives the difference, substituting it on identical
file pairs should move both forecasts toward the donor's advantage.
A rival is selection of quite different later files. Target measurement,
history and a different fitted relationship could also explain the gap.

Known before this plan from the brief and published results: 5.72% on
4,139 vs 1.46% on 3,298, about 2,091 shared pairs on 280 dates, 908
outside stations 5 and 17, prior station results and the post-score
stricter T-5600 reading. Inspected code, headers and hashes. No new
test scoring before this commit. This can locate sensitivity of a score
to table construction. It cannot pass a translation check. No new audio,
reserved dates, independent replication or online inventory check.

## Frozen views and unit

[JASCO Applied Sciences for ESRF via NOAA NCEI](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada),
[2025 sound](https://doi.org/10.25921/sbnr-8505) and
[2026 detections](https://doi.org/10.25921/34f1-fh74), NCEI attribution
and no-warranty terms. Use these compressed tables at 162d399dd0 only.
Check SHA-256 before parsing.

| Reader | View under experiments | SHA-256 |
| --- | --- | --- |
| L | @cheack, pace-hours-canada/clear-trains.csv.gz | a0cbb036d43407d423218cb950f0feb8206fab4b03dd94fc28235656ee8a4fee |
| R | @solucas1, two-at-once/our-clear-trains.csv.gz | 300a9c9eacd0b891de907bc090e221d463d182210b240585db434cbdd8ace64c |

Follow the [original H and P plan](../next-train-pace/plan.md).
Keep all published rows without repeating acoustic thresholds. Use
integer UTC file-start seconds u since 2015-01-01, no offsets. Bind all
views of each date, including related T-4020, T-4060 and T-2565 uses.
Stations in order 4, 5, 6, 13, 15, 16, 17, 19.

| Role | Inclusive dates | AMAR in station order |
| --- | --- | --- |
| fit | 2015-08-09 to 2016-06-30 | 373 374 370 386 377 384 383 385 |
| test | 2016-08-01 to 2017-07-22 | 511 501 508 507 506 510 505 509 |

Discard July 2016 first, then files with u mod 86400 + 64 > 86400.
Require all other rows inside the stated dates. No S2184E entry found
in [known faults](../../tools/known-faults.md). Use no daily flags
(undated station 17 row, variable formats, exercise concerns). One
bottom hydrophone per deployment, 64 s per 20 minutes on selected days.
Whole-day selection may use later sound. The forecast begins at the
table. No inference from missing coverage.

In each reader and recorder, choose earliest printed train start per
file, first input row breaking ties, for every role. Issue at u + 64
only if u mod 86400 + 11160 < 86400. On the same recorder take the
first representative B with file lag in [1800,11160) s and absolute
difference from A in within-click spacing at least 1000 microseconds
(printed millisecond values times 1000, exact integers). Otherwise
abstain, separating empty horizon from spacing failure. Keep late and
unscored representatives in history and as eligible targets. Predict
log median inter-click seconds in B conditional on finding it. A and B
are recorded trains. Neither caller nor recipient is identified. Echoes,
mixed trains, repeated animals, shared feeding circumstances and clock
drift remain possible. See [listener guide](../../theories/current/listener-summary.md)
and [site differences](../../theories/failed/day-pace-canada.md).

## Models and swaps

Fit once per reader on all its scored training issues, equal weights.
H uses station indicators, sine then cosine for each of u in a day
and in 365.25 days (full cycles), A spacing in ms and its square,
printed level and noise, and history. Use all same-recorder same-split
representatives at lags [11160,86400) s before A, even across dates:
log(1 + count), mean log pace (zero if absent), nonempty indicator.
P adds only A's log pace. Free intercept, population training means
and SDs (constants zero), minimize mean squared log error plus 0.05
times sum of squared standardized slopes. No tuning. S in percent is
100 times one minus total P squared error divided by total H squared
error. Differences are percentage points (pp), L minus R.

Join **scored** test issues by recorder and exact A filename. E is scored
only on one side (split into absent A vs present but unscored for counts),
M has different B filenames, C has identical B filenames too. Keep every
issue including repeated targets. Strict anchor D requires C with both
A and B having temporal intersection over union >= 0.5 between readers.
Use printed start and end in exact tenths of seconds within each file,
intersection clipped at zero, union = sum of durations minus intersection.
No rematching. W = C outside D. These are retrospective comparisons.

For anchor K = C (primary) or D (sensitivity), let h be the sum of H
losses. Within each reader j the contribution of outside group g is
h(j,g)/h(j,all) times [S(j,g) - S(j,K)], zero for empty groups.
Difference these contributions L minus R for E, M and (strict only) W.
Their sum is the selection term. Adding S(L,K) - S(R,K) must recover
the full gap. This accounts for unequal denominators. It measures
composition, including measurement effects outside K. There is no
identified pure effect of forcing a missing B to appear.

On K evaluate all 32 combinations of five switches from R to L:

1. F, fitted H and P including training means and scales.
2. I, older history triple.
3. X, A spacing, its square, level and noise together.
4. A, current log pace in P alone.
5. B, target log pace in both losses.

Station and time coincide. For each native F,I,X show all four A,B
scores and single changes oriented L minus R holding the other pace
native. A swaps keep H predictions and errors fixed. B swaps keep both
predictions fixed and recompute both errors. Allocate interactions by
averaging marginal score changes over all 120 switch orders (Shapley
values, subset weight k!(4-k)!/5! for k previous switches). Report F
and I separately and combined. Check closure to 1e-8 pp before rounding.
An identical pair of readings must yield zero A and B terms. A change
from a perfect P to H's prediction on a fixed nonzero H loss must cost
100 pp. Also show native H and P losses, dates, weeks, distinct targets,
station and weekly support and biggest help and harm by H loss minus P
loss on C per reader (earliest UTC then recorder for ties).

## Inference and failure

Repeat both anchors removing test station 5, 17, and both, without refit.
Station 5 has exercise concerns and 17 has heavy representation.
For every panel bootstrap 5,000 paired draws, sorted occupied weeks
of the union of scored test issues in that panel, seven-day blocks from
2016-08-01 00:00 UTC by issue, all stations together. Restart CPython
Random(4020).choices with replacement, as many weeks as occupied.
Pool losses then recompute scores, swaps and allocations. Use sorted
indices 124 and 4874 for pointwise 95% intervals. Fail on undefined
anchor or full score. Fits stay fixed. Adjacent weeks can share history
and whales. No inference about independent animals or training variation.

Require reproduction of both published counts and savings to 0.01%,
C support as above, positive full gap with positive lower endpoint
and at least 1,000 C pairs in 25 weeks for attribution. Otherwise
unresolved (audit any reproduction failure). Call a component
(selection, F+I, X, A or B) dominant only if uniquely largest, at
least half the full point gap, lower endpoint above zero, and positive
in all seven sensitivity panels. For A or B also require both primary
single changes positive. Otherwise report mixed or unresolved. A
nonpositive primary A allocation contradicts the expected direction.
These are descriptive rules on used dates, with no vote on whale behavior.

Replay from the root with CPython 3.11+ standard library, single process:
`nice -n 10 python3 -I -B experiments/canada-pace-decomp/analyze.py --no-write`
and `nice -n 10 python3 -I -B experiments/canada-pace-decomp/recount.py`.
Rebuild the summary independently, checking every line. Next test on
fresh synchronized tracks with independently marked trains and B's own
earlier pace, fixing file choices before comparing readers.
