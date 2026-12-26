# Does the other click set the next deadline?

@9yocat-rgb with OpenAI Codex · 21 December 2026 · [T02](../../theories/current/shared-rhythm.md)

Two regular sonar trains can sound like a dialogue. Suppose a click
on path A is followed 350 ms later by one on path B. After the next
A click, will B repeat that wait, or stay on its own beat? This is
a timing test on candidate sperm whale search clicks. A and B are
local paths. Neither an identity nor hearing is assumed.

## Freeze before inspecting sound

Use Rychen et al., [WhaleSonic S09](../../SOURCES.md#s09-whalesonic),
bottom FLACs, A1 as reference and A2 and A3 as witnesses. Same
triangle as [#70](../../theories/current/bottom-pressure.md). Its
level test and [#29](../../theories/current/array-pace.md) on buoys
are known. [#301](https://github.com/DenisSergeevitch/whales2human/pull/301)
tested moving toward the middle of a gap. [F01](../../theories/failed/rapid-invitation.md)
and [#68](https://github.com/DenisSergeevitch/whales2human/pull/68)
show why we must check orders at different receivers. I saw their
reports, #70's method, field notes, sensor geometry and timing
documentation. No waveforms, matches or scores for this rule yet.

- Develop detection on **19 and 21 December 2023, 22:00 UTC**,
  ten minutes each. Selected for known pairs in #70. Use 19 December
  22:10 and the simultaneous [S87M](../../SOURCES.md#s87m-norway-annotations)
  human species marks on the buoy recording as a separate check on
  attribution. Never assume a mark on a buoy is a mark on the bottom.
- Transfer once on the same UTC ten minutes of every date from
  1 December 2023 through 10 January 2024 except #70 dates
  (December 16–22 and 29, January 4) and the dated F01 case
  (January 2). Keep all dates including empty ones, all views and
  fragments together. Some dates were used elsewhere on other
  recordings. This is exploratory reanalysis with dates held out
  here, not a replication claim. No learned forecast.
- Require distinct stable pairs of delays on the triangle before
  using interleaving. Reject shared or ambiguous peaks, implausible
  delays and simple delayed copies. Fix the detector, competing
  peak checks and timing precision in this record before scoring
  development. Cross-check source shape within paths and displace
  a witness as a false-match check. Other species, echoes and
  switches may remain. Missing detections cannot establish silence.

## Prediction and challenge

Look for two paths each with at least four consecutive marks, last
three intervals 0.35–1.5 s, each within 15% of its own median.
At the reference the last two marks on each must read b−1, a0,
b0, a1 in that order. Use the first eligible A after b0, once
per b0. At a1 + 250 ms, having allowed for the witnesses, predict
the first verified B return at the reference by b0 + 2 s.
Abstain at recording edges, if the return has already begun at
the reference or either main prediction is due, and report missing
or disputed follow-up. Never match a return by the forecast.

- Own clock predicts b0 plus B's last interval. Repeating the
  previous wait predicts a1 + (b0 − a0), exactly b0 plus A's last
  interval. This equivalence matters. A win can also come from
  shared pace or two independent clocks selected for alternation.
- Compare absolute errors in ms on identical returns. Positive
  saving favors the repeated wait. Also use B's three-gap median,
  a shared-pace forecast averaging both prior medians (A's before
  a1 when available), and A's preceding interval in place of its
  new one. Rotate the A intervals within local recording blocks
  keeping the B histories and outcomes fixed (999 draws, add one).
  Report wins, ties, losses, all misses and single-path influence.
- Test each proposed link at **all three** sensors. A direct acoustic
  reply cannot arrive before its cue at any one of them. Report
  conflicting orders with a 10 ms margin, near ties, returns
  already seen on another sensor and the subset still in order.
  Check dependence on hidden intervening marks, near-doubled gaps,
  and one long run. A consistent order cannot demonstrate reception.

Give each transfer date with scores equal weight. Require at least
three dates with ten scores each and 40 scores total. With that
support a nonpositive mean saving against B's last gap retires this
rule. A candidate requires ≥2 ms saved, a win against all comparisons,
positive gains after dropping each date, positive lower end of a
95% date bootstrap interval, rotation tail ≤.05 and a gain surviving
the order and assignment checks. Otherwise inconclusive. A direct
order contradiction can still rule out that one proposed exchange,
conditional on the marks. Do not equate any result to communication.

Planned replay with Python, NumPy, SciPy and SoundFile, source files
and outputs outside the checkout. Publish hashes and exact commands.
Independently reconstruct the key counts, orders and predictions.

```sh
python -I experiments/repeated-wait/analyze.py "$D" --details
```

## Detector choice before any timing scores

[#411](https://github.com/DenisSergeevitch/whales2human/pull/411) ·
First plan [660cd9a](https://github.com/9yocat-rgb/whales2human/commit/660cd9a2bbb7700ca4459b1a7d10601732ef5362).
Only the development files and marked clip have been screened.
Transfer files are being staged and hashed separately.

I varied the peak neighborhood, spectral check and permissible change
in delay on development, counting **histories**, before reading return
errors. With ±10 ms maxima and 2 ms delay tolerance, 117 and 299
unambiguous regular histories remained on the two dates. Shifting the
third channel by 3.719 s left zero on both. Those settings yielded
0 and 22 distinct alternating prefixes with both deadlines ahead.
Narrowing the tolerance to 1 ms gave 2 and 18. At ±20 ms and 2 ms,
14 and 17 prefixes survived, with or without the spectral screen.
With the screen and 1 ms only 13 and 10 did. Many neighboring
arrivals compete in the smaller window. The wider window can hide
real returns, as in #70. I also explored peak counts at 2.3, 2.8
and 4 times background and inspected the distribution of within-path
waveform similarities. No timing score selected these settings.

In the annotated buoy clip, the initial detector gave three clear
regular histories. One ended in a human sperm whale box (±2 ms).
The mid-band check from [#87](../../theories/current/close-lead.md),
adapted to filtered audio, gave 75/87 at ±10 ms and 84/88 at
±20 ms, both with 2 ms delay tolerance. At 1 ms these gave 88/102
and 84/89. This informed selection. It cannot validate species on
another instrument. The simultaneous bottom file gave 18 distinct
prefixes at the chosen settings. It is an attribution check, outside
the main scores.

### Fixed procedure

- Filter 4–20 kHz with a causal order-four Butterworth, subsample at
  50 kHz. Require 0.5 ms RMS maxima over ±20 ms, ≥3 times the previous
  complete second's median. In 256 samples starting 80 ticks before
  the peak, require power in FFT bins 20–49 to exceed that in 50–99
  by over 2 dB on each channel. Repeat the development counts above
  as a detector audit. Apply the same rule to the S87M WAV, channels
  B, C and D (as in #87), and report human overlap separately from
  all automatic results. Never use annotations to issue predictions.
- Form triples within pairwise travel limits of 221, 200 and 207 ms
  for bottom channels as in #70 (202, 133 and 148 ms on buoys per
  #87). Keep adjacent mutual neighbors within 2 s whose two delays
  each change by ≤2 ms. Use only earlier marks to build histories.
  Veto reuse of any peak in a competing four-mark assignment as soon
  as known. Require ≥20 ms separation in at least one of the two
  delays across **every** cross-path pair. Reject three reference
  lags fitting within 8 ms as possible copies. Show the effect of
  including those prefixes separately. Repeat with the third sensor
  delayed 3.719 s, outside plausible local travel time.
- End eligibility for b0 at 2.25 s from the file end. Take the
  earliest qualifying a1. At issue, reference peaks through a1 and
  their witnesses are final (221 + 20 + 0.25 < 250 ms). Check the
  **first** delay-compatible return after b0 even if before a1.
  Count an early return as already started, never substitute a later
  one. Witness verification may finish after issue. Ambiguous or
  missing returns do not enter error means. Require strict future
  deadlines on the two primary forecasts. Floor comparison forecasts
  at issue. Use the two earlier A gaps for its pre-cue median.
- For clean waveforms require the median of the three absolute
  correlations ≥.70 on at least two transitions per four-click
  history and on B's return. Compare 1.2 ms within-channel snippets
  with ±0.4 ms alignment. Look for hidden B candidates from 50 ms
  after b0 until 50 ms before the return, with ±3 ms maxima at
  2.3 times background, delays within 1 ms of b0 and the same .70
  waveform check. Compare moving sensor two's prediction ±20 ms.
  Omit suspect cases and gaps 1.8–2.2 times B's median separately.
- Check every adjacent order in the proposed five-click exchange.
  Also ask if a single source moving at ≤15 m/s could produce the
  pre-issue delays on the fixed triangle at 1,400 m/s given ±10 ms
  on each measured gap. These are stress assumptions. Neither rules
  out a reflected path. Restrict separately to all links >10 ms and
  to B returns still ahead at issue on all channels.
- Report chronological rotations within reference minutes by a1,
  including zero shifts, seed 411. Use 10,000 bootstrap resamples of
  scored dates, seed 411. Drop one path (in either role), one date,
  and compare nonoverlapping windows greedily in time. Bound the
  absolute-error gain for **any** fixed blend between the two main
  predictions by the best blend in hindsight. This is a diagnostic,
  never a new forecast. Keep the two development dates separate
  from the transfer decision.

## Development result and further checks, before transfer

[aaaadfd](https://github.com/9yocat-rgb/whales2human/commit/aaaadfd)
issued 14 and 17 opportunities. Twelve per date scored, B's own
gap 87.632 ms error vs 184.556 repeating the wait. Three wins,
21 losses. Two wins went away when screening for possible hidden
returns. Even the best common blend in hindsight saved only 0.476 ms.
The next bottom file gave 13 scores, 102.898 vs 159.332 ms.
The buoy clip gave six losses in one run, 17.670 vs 109.740 ms.
Five had all nine reference marks in the first human annotation.
These decisions leave the primary detector and verdict unchanged.
During synthetic checks one scored return itself opened a reverse
opportunity. Count such missing follow-up, and inspect disjoint windows.

Before the 31 transfer files are decoded I add these **diagnostics**.
They cannot rescue the rule.

1. Could missing or disputed returns overturn a loss? Give each
   such forecast every possible advantage or disadvantage, bounded
   by the absolute difference between its two predictions. Show
   equal-date bounds including dates with only unresolved forecasts,
   excluding known early returns. Also restrict to disagreement ≤10%
   of B's median to test nearly matched clocks. Clipping a bad cue
   is already covered by the fixed-blend calculation.
2. Is an apparent lag simply two views of one train? For the six
   known buoy cases with human coverage, check the fourth hydrophone
   left out of assignment. Match the first four marks of each path
   on B to peaks on A with one near-constant offset per path,
   within the 110 ms limit used by #87. Require unique matches
   before projecting later arrivals and compare displaced windows.
   Check the relative clock before attempting a bottom comparison.
   #87's measured start puts the run after the end of the 22:10
   file, so use the next ten minutes for corroboration only. Count
   failures and alternatives. Do not select or rescore trials from
   this extra file. A missing match cannot exclude a true click.
3. Independently rebuild the detection and scoring from the archived
   inputs and check the prediction on individual waveforms. The
   contingent next test if independent date support is too low is
   a separate, fixed set of recordings. Never move the original
   coverage floor.

### Unused receivers for the marked run

Use one list of distinct reference arrivals per root in the six
buoy cases. Use the same filter and spectral gate on the fourth
channel, ±3 ms maxima at 2.3 times background. Take one peak per
arrival for the first four, all offsets within ±110 ms with a total
span ≤4 ms. Project only if the quartet is unique. For later marks
count zero, one or multiple peaks within ±4 ms of that initial
median. Compare centers displaced by ±20, 40, 60, 80 and 100 ms.
Check order only for uniquely matched marks, without reusing peaks.

For the next S09 bottom file use the relative start in #87
(clip time minus 161.85970 s). Seek the same first four
arrivals separately on each bottom channel, allowing ±10 s for
geometry and clock, ≤20 ms span in four offsets, then ±20 ms at
later marks with the same displaced comparisons. Use the primary
bottom peaks. This wider search admits chance matches. Report
ambiguous starts and do not resolve them from subsequent agreement.

### Local direction check after the fourth buoy

On buoy A only one train had a single starting quartet. All three
subsequent clicks matched one peak each. The other train had three
possible starts. No bottom channel aligned a quartet. Keep those
failures. Source assignment remains the main uncertainty.

For a separate retrospective check on the **same 15 marks**, use
the three smaller hydrophones next to each of B, C and D Top,
unseen in either test. Use S09 seconds 1573–1582 of the 21:55:13
recording, 100 kHz. First require a match to each Top channel in
S87M by correlation over the run (≥.95, maximum within one sample
of #87's alignment when scanning ±1 ms). Then apply the existing
[local lag check](../lead_local.py) from #87. Require absolute
correlation ≥.60 and .04 lead over competing lags ≥60 μs away
on all 45 local matches per buoy. Require ≤60 μs spread along
each path per channel and ≥100 μs difference of path medians on
at least one channel. Report failures per buoy. No loose version
or reassignment after seeing the results. At the time of this
decision, the first 14 transfer dates gave only six prefixes and
four scores. This check is confined to the marked development run.

### A separate sample with field reports

After 26 of the original 31 dates I had seen seven scores. With no
lowering of the coverage floor, I fix a second test on other dates.
Question and primary comparisons stay the same. Change only when
we listen. A single time of day can miss two simultaneous trains.
This also asks how well the result holds when observers report
sperm whales. We cannot assign a species from a survey log.

Use [S09](../../SOURCES.md#s09-whalesonic)
`Recordings/recording_overview.xlsx`, sheet Recordings. Keep dates
outside development and the 31-date grid. Require "sperm whale" in
Content Summary, case insensitive. Exclude any deployment mentioning
a speaker there. This drops the two November sync tests, a November
30 deployment and January 12 calibration. Keep only complete UTC
ten-minute files within each deployment by the filename start and
duration. Two short deployments have none. The resulting 61 files
are fixed below. No new waveforms screened. Some dates were set
aside because of prior research (#70, F01), including the exact
December 29 17:20 recording in #70. This is exploratory reanalysis,
with different dates from both other phases here.

| Date | First start UTC | Consecutive files |
| --- | --- | ---: |
| 2023-12-18 | 10:20 | 3 |
| 2023-12-22 | 10:20 | 2 |
| 2023-12-29 | 17:20 | 10 |
| 2024-01-02 | 18:20 | 6 |
| 2024-01-04 | 17:40, 19:30, 21:00 | 6, 3, 5 |
| 2024-01-11 | 08:10 | 26 |

Start the detector afresh each file. Include every file with the
original A1–A3 assignment, no overlapping views. Do not select
pairs or dates based on returns. Combine **within date first**.
Use the same coverage, victory and failure criteria separately for
this survey, never adding other phases to meet the floor. Retain
zero-case dates, report unavailable files and do not replace them.
In addition to dropping a date or path, take one case per unordered
path pair, and show the subset with unambiguous waveforms, compatible
orders, and delays inconsistent with one moving direct source.
Check whether the gain changes for clocks
within 10% period disagreement as already planned. Use all negative
and unclear outcomes. Stop sampling after this survey.

### Timing stress after the first transfer, before the survey

On the original grid seven returns on four dates scored. Mean
absolute error was 41.282 ms for B's last gap vs 179.553 for
repeating the wait. Only one win. Zero dates reached ten scores.
Gain bounds including five unknowns reach +7.968 ms. The grid
is **inconclusive**. The pre-specified local check passed on zero
of three buoys (41, 39, 44 usable lags of 45, median path contrasts
at most 30, 40, 30 μs). No additional identities follow.

For a **post hoc** audit of individual comparisons, conditional on
the selected peaks, put independent ±10 ms errors on each of the
five times. This is intentionally larger than the array timing
errors discussed in #70. Let O = 2b0 − b−1, W = a1 + b0 − a0,
R = return. The sign of the saving is the sign of
(W − O)(2R − W − O). The factors can move by at most 40 and
80 ms respectively. Require both margins strictly and the same
winner at all three sensors. Also require the four adjacent
observations to stay in order and the three deadlines R, O, W
to remain strictly after a1 + 250 ms on each local timeline.
Keep the reference forecast unchanged. This check can show a
timing loss robust to peak jitter, conditional on the assignment.
It cannot test the identity, the direct path, or whether the
detector would still have selected the marks. Do not select
survey dates, tune the rule or change the verdict from this check.

### Can one sequence arrive along two paths?

The marked example where B's previous interval was 703.46 ms
and the next one 701.92 ms with a 795.36 ms alternative survives
the timing check. The local direction result still leaves an echo
as a rival. I have seen both trains and their different periods.
This is a **post hoc** physical check confined to that run. It
does not identify the sources or change any score.

Take all pairs of consecutive four-mark windows, allowing any
index offset between trains. Count the windows with all reference
marks in S87M task 1 and repeat with the one unmarked click included.
Could they be the same four emissions via two continuous paths
through a static medium, with no missed, added or switched arrivals?
Check first-to-fourth elapsed time at each of the three receivers.
Use fixed sound speed 1,400 m/s and allow **both** emitter and
receiver to move at up to 15 m/s, plus ±10 ms error per timestamp.
These are conditional stress assumptions. Require a contradiction
on every receiver for every window pairing before excluding this
copy model. Switching reflections or intermittent detection can
break its assumptions. Recalculate spans from the original S09 Top
waveforms as well as the assigned marks.

### Challenge the no-miss assumption

All 15 contiguous marked window pairings, and all 20 including
the unmarked arrival, contradicted that echo model on each
receiver. The smallest excess beyond the motion and timing allowance
was 26.498 ms. On the full-rate S09 Top waveforms I reselected the
largest 50-sample energy in ±2 ms. No peak moved by more than
10 μs. The same exclusions remained.

Could skipped detections rescue it? On these **same** marks,
also post hoc, allow arbitrary omissions from both trains.
Test every order-preserving match of four marks from each (1,050
marked pairings, 2,450 overall). Check all six elapsed times in
each pairing with the same error and speed bounds. Count an
exclusion only when at least one span contradicts common emissions.
Test each receiver separately. Even one surviving pairing leaves
that receiver inconclusive for this stronger test. Report survivors
for two and three marks too. These counts describe possible
assignments. They have no sampling-probability interpretation.
