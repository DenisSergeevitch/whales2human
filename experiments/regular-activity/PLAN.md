# Does learning regular activity improve the restart forecast?

T01 · @maximlafe with Codex · 2 January 2027 · exploratory follow-up

In [#5731](https://github.com/DenisSergeevitch/whales2human/pull/5731)
425 of 683 missing annotated restarts had a nearby listed click but
no start of a regular run. Five consecutive clicks can be broken by a
single insertion. Also, one apparent A opening had annotation only on B.
Can a second-by-second activity estimate recover more real boundaries,
then help predict B's next minute? Measure each step. [#4100](../../theories/failed/joint-pause.md)
concerns returns from joint gaps, [#5368](../../theories/current/paired-search-restart.md)
and [#5725](https://github.com/DenisSergeevitch/whales2human/pull/5725)
the vertical forecast. See the [listener guide](../../theories/current/listener-summary.md).

All original results, list diagnostics and date counts from #5731 are
known. There is no untouched encounter here. Freeze the learning rule
before fitting or viewing its output. New cases for the detector include
182, 186 and 259, previously used in the movement fit. Different tasks,
no claim of independent confirmation. No onset score selects a forecast.

## Clock and eligibility for learning

Verify [pins](input.sha256) from ef4e4911495dd447f4e79defedcb7db76c155313
and external digests in [listener-map](../listener-map/inputs.sha256)
and [#5652](../norway-clock-decomp/analyze.py). Use S429C nonnegative
sss by full tag name, round decimal seconds to integer ms (nearest,
ties even), sort and deduplicate. RC comparison from the S2648R #3107
extract, same rounding applied to sfromtot and sfromtot + duration.
Merge touching or overlapping RC marks, retaining isolated points.
Exclude sw10_147a entirely (negative duration), known copy sw19_243a,
and tags lacking either stream. Stop on any other invalid RC duration.
Include all sessions for measurement, no sensor features. S429C is
incomplete on some dives and can list a sound on both tags. Labels
are another reading of the recordings. They cannot certify sources.

Train on every intersecting Norwegian tag through 2016, by tag code.
Evaluate **all** 2017 and 2019 intersections, no calibration on those
years. Group tags by date code (drop last letter), including duplicate
views of a wearer. For measurement, overlap is from later first RC
start or first click to earlier last RC end or last click, trimmed
120 s at each edge, inclusive. Use all preceding spans even outside it.
Training seconds are the even nonnegative whole local seconds inside
the trimmed overlap, sorted by tag then time. Label 1 if start ≤ second
< end of an RC span. No sampling by class or reweighting.

## Detector

Evaluate at integer local second s. Each listed click carries its gap
from its predecessor (infinity for first). For each interval
[s−30,s−10), [s−10,s−3), [s−3,s), [s,s+3), [s+3,s+10) count right
endpoints of gaps in these five bins in order, in ms: [0,200),
[200,500), [500,1000), [1000,2001), [2001,infinity] including first.
Flatten interval-major. Append elapsed ms since last click strictly before
s and ms until first click ≥s, each clipped at 10000 (also when absent).
Use integer features only. A hole or isolated rapid interval changes
local counts without forcing a break.

Python 3.12, NumPy 2.6.0, SciPy 1.17.1, scikit-learn 1.8.0,
HistGradientBoostingClassifier with log_loss, learning_rate=.1,
max_iter=80, max_leaf_nodes=15, min_samples_leaf=40, l2_regularization=1,
early_stopping=False, random_state=0, defaults otherwise. One numerical
thread. Threshold probability ≥.5. Fill bounded negative runs of ≤2 s
once, then remove positive runs shorter than four consecutive seconds.
No recursion. Return [first positive, first subsequent negative), using
one past last second for a run at the edge. For scoring compute seconds
0 through at least 20 s beyond last click and pressure coverage. Only
states before t−20 enter forecasts. Ten seconds right context plus
smoothing and minimum duration fit inside this guard. Verify using fresh
click prefixes ending at issue. For the rigid comparator take maximal
runs of ≥4 consecutive gaps from 200 to 2000 ms inclusive with the
first and last clicks as endpoints.

## Restart timing check

Score each method against RC, qualifying both list and reference starts
only after a preceding end 20–120 s earlier. Starts must lie inside the
trimmed overlap. Hits within ±2 s inclusive, unique by spacing. Report
also ±1, ±5 s and +10 s list shift after selection at 2 s tolerance.
Compare pooled F1 = 2 hits / (reference + detected), recall and precision,
by date and deleting one date. Zero denominators fail. Require both
recall and precision ≥.80 overall and after each deletion, ≥.05 pooled
F1 improvement over rigid, and more hits than shifted. Stress by removing
short lists flagged in tools/known-faults.csv (sw17_186a, sw19_241b,
sw19_245a, sw19_248a, sw19_259b among later dates). Report separately.
A result below target retires the detector as a substitute for RC.

## Paired decisions and actual forecasts

Keep the [#5368 forecast](../recheck-paired-search-restart/plan.md)
using #5652 collect_group and score_rows with the same S160W, S2648R,
censors and pressure timestamps. Fit on the 36 annotated decisions
on 182/186/259 only, reproduce the 241 gain .024421 to six decimals.
Do not train on 241 or Dominica movement. At native B minute t predict
depth(t+60 s)>depth(t). Require three consecutive deep (≥100 m)
measurements ending at t on B, and at A's latest reading available by
q=t−80 s, less than a minute old. Use 180 s common-start guard,
one-ms regularity and full coverage as in #5652. Last A span starting
before q must end in [q−60 s,q]. First new start in [q,t−20 s) must
follow a 20–120 s pause. A later or absent start means continued pause.
Other returns are excluded. Both tags use the same detector, including
B activity at q and age since last start capped at 120 s. Baseline C
uses these, each tag's depth, two steps and deep age capped at ten,
pause age and depth difference. Standardized ridge slopes penalty 10,
unpenalized intercept, probabilities clipped .05 to .95. H uses B only.
F multiplies odds by 2, 1 or 1/2 by A's positive, zero or negative last
step only on restarts. Compare U updating every time, mirror reversing
F's step and B persistence .75/.5/.25 by sign.

**Primary guarded update G** keeps every decision. Use F only when both
±1 s shifts of the entire A span list keep the same prior and restart
spans in those windows, and A's opening has no matching pattern on B.
Otherwise use C. Matching means any five consecutive listed clicks on A
whose first is within 2 s inclusive of A's restart start, all four gaps
200–2000 ms, with a consecutive B quintet having the same gap bounds,
each gap difference <2 ms and first times within 3000 ms inclusive.
Both end by t. No change of opportunity set under the guard.

For 241 use [the pressure clocks](../paired-dive-plan.md), 29 August
2019 UTC midnight +30765.4 and +34995.4 s. Compare list and annotated
scored rows by B and native row. Report overlaps by class before
guard and how many annotated restarts G would use. Never infer silence,
hearing or which animal produced a duplicated sequence.

For Dominica retain [#1667 offsets](../listener-map/data.py) and the
same nine S06 tags as #5731. In seconds, offset/end exclusive:
sw14_119a 0/33440, b 1870.17/31580, sw15_061b 0/26800, c 3833.84/21860,
sw15_078a 0/35570, b 1224.22/file end, c 2466.84/16346, sw15_090a
0/36851, b 1449.72/32480. Stop earlier at file end. Truncate clicks
too. Use pressure p at 10 Hz from local zero, exclude [faults](../../tools/s06.py)
as missing, no posture, no known sonar censor. All ordered pairs on
each date. Sample local seconds 0,60,… for both. Repeat at 15,30,45 s
phases separately. Also drop 119b and 078c together (suspect missing
dives) and each date separately at phase zero. No 091 or one-list 133.

Report 241 and four-date scores separately even on measurement failure.
Use equal issue weight per ordered direction, then equal directions
within date and equal dates, omitting empty directions or dates and
reporting counts. Compare both detectors on their own panels and on
shared (A,B,native B row) keys. Shared rows are a selection diagnostic.
No pooling across detectors, phases or regions. For follow-up require
G on the learned Dominica panel to improve Brier loss by ≥.005 over C,
beat H, U, persistence and mirror, be no worse than F, retain positive
C minus G in all deletions and phases, ≥10 guarded restarts, ≥10
continued pauses, ≥5 C/G disagreements (ties deeper) and ≥3 dates.
Missing stress panels fail. Without both detector and forecast support
seek direct independent time and source labels before promotion. History
can already contain a response and shared dive phase remains a rival.
