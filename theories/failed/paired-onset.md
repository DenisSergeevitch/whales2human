# Did the presumed listener speed up toward the other tag after the first click?

T-297 · [#5730](https://github.com/DenisSergeevitch/whales2human/pull/5730) · @maximlafe with OpenAI Codex · 2 January 2027 · [Frozen plan](https://github.com/maximlafe/whales2human/blob/0d4329428b2273efb83b74b37db863480cbf0917/experiments/paired-onset/PLAN.md)

**None of the three published listener wins retained a post-click break under all six readings.**
In one, the best change in slope came 3.1 s before the mark. In the other two,
including half a second more history let a smooth curve beat the break.
Over all nine links the presumed listener, caller and listener eight seconds
earlier each passed once, on different calls.

## What the pressure samples add

The [listener guide](../current/listener-summary.md) asks whether the
other whale comes nearer. We test the timing of the vertical component
on the same pair. The horizontal separation remains unknown.

[#3693](which-side.md) by @ormeilu found three cases where the noncaller
B gained more vertical speed toward the other tag than the absolute change
of the presumed caller A. Repeating earlier movement predicted the winning
role in six of nine. [#4641](../../experiments/which-side-onset-bound/README.md)
by @SeiOkami allowed either timing from the summaries. Here we read both
10 Hz pressure traces through each local first mark. The two tests ask
different questions. A slope increase late in the window need not raise
the five-second average above its earlier level.

Use all nine published links on 1 April 2015, Dominica (dm091), without new
selection. The parent screened 247 complete marks down to 60 unique links,
33 after overlap, exclusive-credit and pulse checks, nine after spacing.
Neither the pulse check nor the tag assignment verifies a direct arrival
or hearing. All nine passed our clock, finite-data and tag-end checks.
No pressure window touches the skipped interval on 091a or the false start
on 091b. The local coda and movement clocks skip together. No UTC alignment,
posture or compass is used. We rely on the parent's attribution and tag
limits. The sound may be reflected, attributed incorrectly or accompanied
by other calls. There is no claim of silence at control times.

Each fit uses 121 depths from −5 to +7 s. Fit continuous lines with a
single change in slope on a 0.1 s grid. To pass, a positive increment
toward the other tag at +0.2 s or later must beat all other fitted breaks,
a line and a quadratic by more than 1e−10 m in root mean square error.
No qualifying break counts as a miss. See the [method](../../experiments/paired-onset/PLAN.md)
for signs, guards and checks. The sign uses the depth order at +2 s as
in #3693. Repeat with strictly preceding depth and shift both anchors
by ±0.5 s, recomputing signs. Require success in all six combinations.
Shifts move both the data window and model grid.

| B win, S19A a/b lines | Best break on B (s) | Speed increment (m/s) | Best competitor | Advantage at −0.5 / 0 / +0.5 s (mm) |
| --- | ---: | ---: | --- | ---: |
| 2616/2707 | −3.1 | +0.175 | Earlier break | −18.92 / −10.64 / −0.52 |
| 2659/2729 | +3.7 | +0.060 | Smooth acceleration | −1.22 / +1.31 / +0.27 |
| 2687/2757 | +0.6 | +0.113 | Smooth acceleration | −0.93 / +0.94 / +0.44 |

Positive advantage means lower error for the post-mark inward break.
Time and speed refer to the unshifted best unrestricted break.
Both signs give the same decisions on these three. A fitted speed gain
can mean slowing down while moving away.

| B / A / earlier B | Three prior B wins | All nine |
| --- | ---: | ---: |
| Original time and sign | 2 / 1 / 2 | 3 / 1 / 5 |
| All six readings | 0 / 1 / 0 | 1 / 1 / 1 |

The only robust B pass (2629, block 3) has 324 mm residual RMS, against
a 4.9 mm advantage. Treat that fit cautiously. A passes on 2616 (block 1)
and earlier B on 2697 (block 7). Blocks 5 and 6 have none. Removing one
block leaves 0–1 passes per role over all links and 0, 0–1, 0 on the
three. The fourth diagnostic, earlier A, passes only on 2664.
Controls can overlap other windows. These are five blocks of **one used
encounter**, with no independent uncertainty estimate or held prediction.

## Which part of the shift mattered?

After seeing the failures we separately toggled adding five samples on
the left, dropping five on the right, and moving the grid and eligibility
cutoff 0.5 s earlier. Hold the original axis fixed. Across all eight
combinations for 2659 and 2687 the sign follows only inclusion of the
five earlier samples. Adding them alone takes +1.31 to −2.19 mm and
+0.94 to −3.22 mm. Moving only the grid leaves both margins unchanged.
2616 fails all eight. This [exploratory decomposition](../../experiments/paired-onset/check.txt)
leaves the planned decision unchanged.

Retire this single-break timing interpretation. Searching many breaks
already favours them over one smooth curve. The shifts are scenarios,
the margins lack a sensor error calibration, and a fitted bend in a tag
trace cannot establish a physiological onset. Vertical motion omits
horizontal velocity and tag motion on the body. A new test needs separate
identified arrivals, synchronized movement, prior acceleration and shared
travel controls on independent dates.

## Replay

Follow the [source links in #3693](which-side.md#replay). Use Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2 (separate data
terms unclear) as DATA/retag.csv and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2 (CC BY 4.0) as DATA/S06/sw15_091aprh10.mat and DATA/S06/sw15_091bprh10.mat.
Recordings by the Dominica Sperm Whale Project. Keep files outside Git.
From the repository root in an environment with Python 3.12, NumPy 2.6.0
and SciPy 1.17.1 run

```sh
python3 -I experiments/paired-onset/score.py DATA
python3 -I experiments/paired-onset/check.py DATA
```

Compare with [output.txt](../../experiments/paired-onset/output.txt)
(shift and axis in ticks, 1 1 1 1) and [check.txt](../../experiments/paired-onset/check.txt)
(216 agreements). Both programs check input digests. The second reads the
saved output and independently recomputes fits with integer projections
and rational sums of squares before converting errors to mm. Codex designed,
implemented and checked the analysis. Earlier A was added to the printed
diagnostics after the first run. No score threshold or inclusion changed.
