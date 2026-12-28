# Can an apparently steady sound settle the drift forecast?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit for
[Movement and hunting](../../theories/current/listener-summary.md).

Closest is [T-3747](../../theories/current/flank-yaw.md). We reuse all its
85 measured signs and its separate ship panel. If the **uncovered files
alone** can still lift pace to +0.010 after granting a steady third sound
perfect evidence of zero drift wherever it occurs, that coverage cannot
establish robustness to a turning recorder. Expect this to happen.

[T-3697](../../theories/current/relative-drift.md) required a third
track already at issue to forecast relative motion. Here any later source
can audit the outcome. [#4021](https://github.com/DenisSergeevitch/whales2human/pull/4021)
asks about simultaneous ships and shared course at HAT2018-381. We use
only published minute tracks and single-ship tables, no new sounds.
[Correction](../../theories/failed/recorder-turns.md) applies. Subtract
the common component once. This can resolve a coverage question only.
No claim of a missing listener response, fresh sample, fit or progress check.

## Spent observations

Read the guides, corrections, log, source ledger, open PRs and #1062.
Seen published counts, gains, examples, headers, dates and parent code.
Use main 00a45ede7a. Verify [all pins](../flank-yaw/inputs.sha256)
under whale-minutes, manifest SHA256
a4afe09a8b4694c33eee2132b6512c61edca43c635b4550a63efd4d9bf4ebf71.
Use [#3419](../../theories/failed/flank-pace.md) by @djsaijr as data,
flank-pace/decisions.csv SHA256
be046faf619503736b839de20c114e9aab3fe2cd0d48ebe763e981f2455c0ec5.
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
UNH and JASCO via NOAA NCEI, [S3158N](../../SOURCES.md#s3158n-ships-near-the-recorders)
USCG, NOAA and BOEM. Use @lemonleks's [tracks](../../tools/whale-minutes.md)
and [ships](../../tools/whale-north.md) using @abarsegov's work.

Keep all views of each file and UTC start date together. No split or
reserve. Use HAT2018-381, HAT2018-501, HAT2019-378, JAX2018-511,
JAX2020-495, VAC2018-510, WIL2018-504. Forecast file start dates follow.
Ship dates are all starts in the intersection of both pinned ship tables
on these recorders. No inference of independence between panels.

    20180630 20180703 20181003 20181004 20181005 20181108 20181109
    20190104 20190125 20190206 20190210 20190218 20190223 20190326
    20190328 20190329 20190331 20190404 20190405 20190407 20190409
    20190410 20190417 20190418 20190421 20190428 20190505 20190519
    20190524 20190608 20190622 20190625 20191201 20191216 20200513
    20200516 20200620 20201211

[Known faults](../../tools/known-faults.csv). Use corrected period verticals
and HAT channels. No heights, depths, range of whales or speed weights.
No dead deployments, check VAC before July 2019 lift. Keep ambiguous
species including possible Virginia double clicks as anonymous directions.
Also omit VAC and HAT2018-381 (lean) separately. Use the common 8/16 kHz
recorder clock, zero intertrack offset. No compass. Track labels can use
future sound. Echoes, copies, masking, continuity, tilt, direct paths,
arrival at B, tracking delay and clock drift remain unresolved. No inference
of silence, identity, initiation, heading or hearing.

## Which files could a third track settle?

Reuse [T-3747 rules](../flank-yaw/plan.md). Take issued rows as fixed.
Exactly one nonempty plus or minus gives A. Both first centres at most
T−150 s with minute m starting at 60m seconds from file start and issue
T=60(m+1). The motion probability is .5 + .2D_B + .1D_A cos(a), where D
is the wrapped bearing change m−1 to m divided by 2° and clipped to ±1,
a the wrapped A minus B angle at m. Pace adds .1 sign(a) times clipped
log(previous/current interval of A)/log(1.10). Keep B's pace instead
and reversed vote as controls. Freeze history, shared motion and probabilities.
Also show rows with nonzero vote and prior B drift times vote ≤0.

B must have bearings in m+2 and m+3 (centres T+90 and T+150 s), ≥12
clicks each, then nonzero wrapped change d other than −180°. Use integer
tenths of degrees and wrap to [−180,180). For each scored row find all
other local track IDs except A and B in those same two minutes with
bearings and ≥12 clicks each. No pace, fit, separation, species or
continuity test for these possible references. Count as steady if absolute
wrapped change ≤0.4° (T-3747 last safe radius). Count rows then grant
the **entire file** zero error if any row qualifies. Relax first to any
such third track regardless of change, then to any ID outside a scored
pair anywhere in that file's whales table even without minute coverage.
These are generous hypothetical controls. No track establishes zero yaw.

Use one constant additive error r per remaining file, |r|≤0.5°/min
(first crossing), also 0.4 and 2 (parent ship stress scale). Y=1 if
d−r>0, 0 if negative. Exclude rates inducing any tie, never drop rows.
Try every midpoint between sorted distinct interior d and the two limits.
Average motion squared error minus pace squared error over rows in a date,
then dates in original sheet block, then equally over blocks. Sum maximum
contributions per file with those weights. Also sum **minimum** contributions
on covered files plus maximum on uncovered files to challenge the zero
assumption. Report observed gain, deletion of each block (hold coverage
fixed), file contributions, fewest further uncovered files needing a zero
certificate for upper gain <.010 (remove largest improvements first).
If zeroing steady files blocks the crossing, prediction failed. If the
minimum also permits crossing, even exact rates in the allowed range
in covered files cannot settle it. No use of these choices as predictions.

## Can apparent stability stand in for external knowledge?

On the [same ship screen](../flank-yaw/plan.md#external-reference), test
whether any nominally steady adjacent pair has a residual change >0.4°
in magnitude under **all three clocks**, same sign. Expect at least one.
Check stability at each clock. Zero witnesses with eligible steady pairs
fails this prediction, no steady pairs leaves it open. Compare unsteady
pairs. Report by date and repeat removing each date. This is a falsification
of a proxy for residuals. Unknown source motion plus propagation or
measurement error can cancel yaw. Even a large residual cannot prove yaw.

Join on recorder and exact UTC start. For observed five-second centres t
with agree >.65 project x,y,up using the recorder or latest applicable moved
lean and toward. For vertical (u,v,w)=(sin lean cos toward, sin lean sin toward,
cos lean), vector s=(x,y,z), heard h=atan2(wy−vz,x−u(s·vertical)) minus
recorder north in degrees. Linear east,north interpolation at t minus
ships.csv clock (also ±15 s) minus .4 max(length,30)/max(.514 knots,2)
from first navigation row. Last duplicate wins. Require left ≤ query <
right and gap ≤180 s. Predicted g=atan2(east,north). From minute zero
through last sound minute, require both adjacent minutes with ≥8 retained
centres each, edges within 10 s and all gaps ≤15 s, all ranges ≥3 km,
g span ≤5° unwrapped around first, absolute wrapped h−g ≤15° throughout.
Use change of minute medians of h unwrapped about first h for stability
(absolute ≤0.4°), separately of wrapped h−g for residual. Retain the
intersection across clocks. Print all witness locators. Independently
recount bounds and witnesses. Python 3.11+ from root, no downloads.

    python3 -I experiments/flank-reference/audit.py
    python3 -I experiments/flank-reference/check.py

## 28 December, after the first run

The zero assumption mattered (8 files, +.006562 at .5 elsewhere against
+.013023 unrestricted). Nine of 20 steady ship pairs gave a large residual.
Zero is stronger than anything a steady mark promises. In a separate
sensitivity calculation give those eight files a common **cap**, keeping
their rates independent. Increase the cap from 0 to .5 by .1, all others
at .5. Report first attainable crossing and files gaining freedom there.
Repeat keeping only references whose ID never appears as A or B in any
scored row of their file. Try a negative control for coverage placement:
among all sets of eight of 33 files, what fraction block the crossing
when fixed to zero? Weight subsets equally, combine zero-improvement files
by binomial counts. This describes leverage only. It assumes no exchangeability
of ships or whales. No further tuning.
