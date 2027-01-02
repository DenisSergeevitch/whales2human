# Does an ascending caller shorten the deeper tag's time to the top metre?

27 December 2026 · @ormeilu with Codex · exploratory · [Listener guide](../../theories/current/listener-summary.md)

Closest is [T-1955](../../theories/failed/rise-duration.md) on overlapping
29 April 2014, 19 and 31 March and 1 April 2015 Dominica records:
if a quickening opening signals catch-up, it should shorten **time to an
observed shallow visit** beyond both tags' rising trajectories even where
B had not accelerated by click three, whereas a brief rise can end at depth.
[T01](../../theories/current/external-prefix-surfacing.md) tested a binary
visit after five marks without A's pressure. [#3408](https://github.com/DenisSergeevitch/whales2human/pull/3408)
found joint ascent on 31 March. [#3706](https://github.com/DenisSergeevitch/whales2human/pull/3706)
exposes the danger of timing a change at a later decision tick.
I know these results and prior support counts, not these outcomes.
No new reserve in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
This audit asks how many distinct returns and still-unaccelerated
opportunities lie behind the forecast. No translation check.

## Fixed views and clocks

Use Dominica Sperm Whale Project via [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
aab40e2 and [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) v2,
verified against [pins](../heard-coda-surfacing.sha256).
Each row below is one spent date including both directions, other tags,
S01 and all alternative annotations. No fitting. Use only these pairs from
[#436](../paired_swing.py) with wearer labels on both tags. Times in
seconds since each file began. Fixed retrospective offsets are second
minus first, used only to look for copies. Ends exclusive from
[the fault reader](../../tools/s06.py).

| Date | Tags | Offset | Ends |
|---|---|---:|---|
| 2014-04-29 | 119a/b | -1870.161 | 33440 / 31580 |
| 2015-03-19 | 078a/c | -2466.838 | 35570 / 36143 |
| 2015-03-31 | 090a/b | -1449.715 | 36851 / 32480 |
| 2015-04-01 | 091a/b | -2000.202 | 31520 / 29540 |

Use S06 p only, fs=10, index zero at zero. Reject nonfinite or missing
samples, first two seconds on all, 119b 1021.2–1021.3 and 2819.8,
078a 3999.1. Reject 078c from 16346 (skip), reject 091a windows touching
6432 (coda and sensor share the skip). Count cut history and follow-up
separately. No interpolation. These screens cannot prove attachment.

## Decision and controls

For each B nonwearer row (Focal 0 and Whale present other than 1) across
all RECs, use TsTo and ICI1 and ICI2 only, both gaps ≥15 ms. At B click
three plus 0.5 s require exactly one opposite-tag prefix (all roles,
same gap floor) with each gap within 2 ms and both first and third marks
within 0.5 s of nominal alignment, inclusive with 1e-9 s tolerance.
Require that A row Focal 1 and Whale 1. Thus even a later A third
mark is available under the nominal clock. Process by B third then line
(header 1), keep first match per A line. Count disputed double wearer
matches separately by running the same search on wearer rows, never use
them as evidence. Audit agreement later with [#3074](../../tools/coda-pairs.md)
S19A line pairs. The tested bit is B gap two strictly shorter than gap
one, first observable at B click three. Tag time is an arrival proxy,
not an identified animal's receipt. Whole-file calibration and labels
assumed supplied. No verified direct path, drift, filtering delay, echo
separation, masking or source identities. Missing annotation is not quiet.

For each tag end history at last sample strictly before local click
three, cap A further at nominal B issue mapped onto A minus 0.5 s
(strict). Round mark times to nearest nanosecond before indexing.
Use trailing ten-sample mean depth d. Require continuous data from
21 s before the last sample strictly before local click one through
the history end and on B through last sample strictly before issue.
Require B mean >1 m at every tick from just before onset to that
issue tick. At history end require A rising (d five seconds earlier
greater than d now) and B deeper than A. B need not yet rise.
For each tag set v=(d[-5s]-d)/5, acceleration a=(v-v[-5s])/5.
Flag B already speeding up when v-v[-5s] ≥0.05 m/s (25 cm differential)
at any tick in the five seconds ending just before click one. Separately
flag first occurrence after that through just before click three and
from there to issue. Report unflagged through issue separately.
Also flag another listed start on either tag from its click one minus
one second through its history end, excluding only the selected lines.
Repeat without these possible conflicts. No future row needed.

Project ten seconds of acceleration with equal shrinkage toward constant
speed, using effective speed v+2.5a on each tag. Forecast B's speed
as 3/4 B plus 1/4 A, scaled on A's term by max(0,min(1,dA/dB))
to reduce influence near the surface. Predict seconds from issue as
(dB-1)/speed less the time from B history end to issue, clipped to
[0,120], using 120 for nonpositive speed. Compare B alone (own
effective speed), paired history, subtracting 5 s after shortening
(floor zero), subtracting 5 after every prefix, or only after other
prefixes. Five seconds is one velocity window. Shared dive phase
could explain apparent benefit even after this simple comparison.

Outcome is time from issue to the first of ten consecutive raw B
samples ≤1 m beginning strictly after issue within 120 s. Cap at 120
if no visit with complete follow-up through floor(issue*10)+1209.
Abstain at the first missing sample before resolution, never substitute
end of file. Count distinct (tag, start tick) visits. Also score the
earliest eligible issue per B then skip subsequent issues within
120 s of the last retained one, before outcome checks.
Repeat primary with both local pressure clocks shifted ±0.5 s together
(rebuild eligibility, issues and targets, fixed prefix links).
For a strictly pre-call placebo apply the same direction to travel:
at the last sample before each local onset minus 10 s compute the same
paired speed, predict signed B rise over the following 10 s as ten times
speed, add 0.5 m for shortening (0.05 m/s over ten seconds). Compare
absolute errors with and without this bit before the call. Repeat from
the last pre-issue B tick with main paired speed for ten seconds after,
requiring complete B coverage. This is a separate movement check.

## What could this study detect?

Average absolute errors within date then equally across supported dates.
Report per-date and drop-one gains, every miss and exclusion by class.
A useful descriptive win needs ≥1 s gain (one sustained visit length),
better than both indiscriminate and reverse updates, positive after each
date deletion, both clock shifts, spacing, conflict and acceleration
screens and a larger positive post than pre travel gain. Require both
classes on at least two dates for the primary and each restricted ETA
comparison. Missing support means inconclusive. Retire a losing point
forecast even if the biology is unresolved. Even four independent
favorable date signs give one-sided 1/16, three after loss give 1/8.
Repeated individuals may reduce information further. No test of absence.
Check by separate scalar reconstruction, truncation at issue and planted
edge cases. Replay with python3 -I experiments/ascent-clock/score.py D
where D contains S06 and S19A as in the pins.

### 27 December, before scoring · boundary conventions for #3714

Use ordinary decimal gaps as printed, convert absolute times to ns
(nearest, ties even), apply 1 ns tolerance on gap and alignment
comparisons only. Count each B prefix once. First match per A is
within a direction among qualifying role matches, before motion.
For the negative control use the two pre-onset histories, even if a
very early A cap would precede A onset (abstain if control needs
samples past that cap). Set A weight multiplier to zero for pre-control
B depth ≤0. Apply shifts to all sensor lookups including nominal
alignment cap, keep conflict times in the original sound frame.
Exclude the tick exactly at 6432 on 091a. Require raw B still >1 m
at the last tick before issue as a separate sensitivity to entries
already underway. Treat gaps exactly 120 s apart as spaced.
