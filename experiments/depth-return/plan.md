# Is click spacing longer going up through the same depth?

27 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory test on reused [minute tables](../../tools/whale-minutes.md)
of @lemonleks. [#2463](https://github.com/DenisSergeevitch/whales2human/pull/2463)
and [#2465](https://github.com/DenisSergeevitch/whales2human/pull/2465)
of @kviz781 disagreed on pace in transit. [T-2991](../../theories/failed/adeon-updown-pace.md)
by @apodgaiko controlled for depth across tracks. We reuse Blake Escarpment
recordings from that study and [#3778](https://github.com/DenisSergeevitch/whales2human/pull/3778).
Compare opposite passes on **one track**, in both orders to distinguish
vertical direction from linear drift over time. A short turn is not a
whole dive. I have seen prior results, day and track summaries and basic
coverage (4,564 tracks with a minute containing depth and interval,
2,027 with four consecutive such minutes). No return selected or scored.
No fresh encounter, holdout, listener, causal effect or progress claim.
Direction requires a later minute. This is retrospective.

## Selection

Use all 32 deployments at upstream f3593cc7. Verify [98 digests](inputs.sha256).
Use recorder, UTC file start and local track number. Never transfer numbers
between runs. Match recorder and file start date for the [day rule](../../tools/whale-minutes.md#use-it).
Require an entry other than "other", file fit ≥70, track uneven ≥0.5
and <10, steady ≥60. Missing values fail. A usable minute has finite
positive depth and interval. No adjustment to clocks or gaps.

Take edges (i,i+1) and (j,j+1) with j ≥ i+2. Require every minute
i through j+1 usable. Depth steps must have opposite signs, each
at least 18 m absolute (T-2991 uses 0.30 m/s). Require a 10 m overlap
of depth intervals to avoid near touches and allow a 5 m stress. Choose
one pair per track by greatest overlap, then least j−i, then earliest i.
Use exact decimal depths. Interval magnitude does not select the pair.
At the overlap midpoint interpolate minute index and log interval
linearly in depth on each edge. Y = up minus down log interval,
T = up minus down time in minutes. Positive T means down first.
Neither the crossing time nor a click there was directly observed.

## Decision

Average Y and T separately by order, equal tracks within UTC date
across recorders, then equal contributing dates. For these order
means (Y+, T+) and (Y−, T−), calculate

D = (T+ Y− − T− Y+) / (T+ − T−), G = (Y+ − Y−) / (T+ − T−).

D cancels a **common** linear drift G in log interval per minute.
Tracks may have different trends. Report also the unadjusted mean
using equal dates and equal tracks per date across both orders.

Expect slower upward clicking as in the all-depth comparison of
T-2465. Require D ≥0.05 (the smaller comparison band in T-2991), both
Y means positive, a central 95% block range entirely above zero and D
positive after deleting any one block. Reflect all signs to check the
opposite pattern. Otherwise the prediction fails. Fewer than eight
blocks per order, an order missing on deletion or over 1% undefined
draws makes the design inconclusive. A miss cannot establish equivalence.

Block = floor of days since 1970-01-01 UTC divided by seven. Draw the
observed number n of blocks with replacement by sorted block index,
NumPy default_rng(37781).integers(0,n,size=(10000,n)). Repeat all date
summaries of each sampled block and recompute D and G. Use linear
2.5 and 97.5 percentiles on defined draws, report failures. Provide
date breakdown, each recorder, Blake vs other sites, through 2018 vs
2019 onward, counts and exceptions. Grouping does not establish
independent animals or populations.

## Planned checks

1. Recompute the main score independently. Add 0.03 per minute and
0.001 per metre to every log interval. D must stay fixed within 1e−10
and G increase by 0.03. With these terms alone require D zero, then
+0.05 when adding 0.05 to both up samples of each selected pair. These
controls test arithmetic on fixed pairs.
2. Repeat selection with 36 m steps, with 20 m overlap and with both.
Separately require a whole-day sperm label, a track pulse measurement,
no other track number in the file, or ≥30 clicks at all four chosen
endpoints (after selection). Also remove dates contributing multiple
recorders. No sensitivity result rescues the primary test.
3. Add independent ±5 m with equal probability to each usable minute,
redoing selection and interpolation. Sorted recorder, timestamp, numeric
track and minute. Use 1,000 successive vectors of integers(0,2) from
default_rng(37782) on all usable minutes passing the base track gate,
zero means −5. Report D percentiles (2.5,50,97.5), missing orders and
unchanged track and edge choices. Also count selected pairs that remain
valid under every such perturbation of their four endpoints, without
requiring they still win selection. No error rate implied.
4. [Known faults](../../tools/known-faults.md) include changing lander tilt
and missing hours. Stay within reprocessed tracks. Calibration, surface
echoes, shared clicks, switching tracks and selected hours remain concerns.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New
Hampshire and JASCO Applied Sciences, NOAA NCEI. Tables by @lemonleks
using methods of @abarsegov. No raw material or individual source rows.
Retain failures and identify any later checks.
