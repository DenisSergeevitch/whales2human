# Does compression within a coda opening forecast the wearer's return to the surface?

T01 · @SeiOkami with Codex (research agent) · Exploratory. Canonical key
`t01-external-prefix-shape-for-wearer-surfacing`.

## Decision and rivals

At the fifth recorded click of a coda attributed to an outside caller A on
wearer B's tag, forecast whether B reaches the surface layer in the next 30 s.
The cue is one bit: the last two opening gaps sum to less than the first two.
A tie counts as uncompressed. A relative compression may carry more information
about imminent joining at the surface than overall tempo. The directional
forecast is higher probability after relative compression. The rival is that
overall tempo, B's existing movement and common recent activity give the same
forecast. Pressure measures a surface-layer visit, without confirming a breath.
The fifth click is used even if the coda continues. No subsequent click, final
call length or future annotation coverage enters a forecast.

[#1174](https://github.com/DenisSergeevitch/whales2human/pull/1174) compared the
presence of a marked outside start with its absence on a grid on these dates.
It had 997 grid points, 796 cue positives and 130 positive outcomes. The
published past-only coverage correction had 1,240 points and 172 positive
outcomes overall. These windows repeat episodes. Here both cue classes have an
observed prefix, and the comparison conditions on its duration, so it asks what
the shape adds. [#2611](https://github.com/DenisSergeevitch/whales2human/pull/2611)
identified the original future-coverage issue. [#172](https://github.com/DenisSergeevitch/whales2human/pull/172)
and [#2](https://github.com/DenisSergeevitch/whales2human/pull/2) used overlapping
Dominica recordings for downward crossings. The corrected S2L listener table
has 319 screened predictions for two distinct downward crossings and provides
a reuse check only. [#3135](https://github.com/DenisSergeevitch/whales2human/pull/3135)
asked about acceleration onset; [#3214](https://github.com/DenisSergeevitch/whales2human/pull/3214)
asked about resuming a descent. The new endpoint is a surface-layer visit.
Only prior published outcomes and source descriptions were seen.

## Inputs and opportunities

Read [S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S06 v2](../../SOURCES.md#s06-depth-and-posture). The S19A digest is
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use the S06 file digests from [the earlier manifest](https://github.com/DenisSergeevitch/whales2human/blob/b03d103cabc09ad190b9404eef9f31bd250adbb5/experiments/heard-coda-surfacing.sha256).
Require the nine files marked Included; abort on a missing required file, bad
digest or unreadable sampling rate. The local views 097a, 115b and 134a
stay unused. No further views are added. Day is the unit for fitting and
comparison. Separate annotations, neighboring deployments, and repeated
animal identities do not furnish independent replication.

| Date | Retag key | S06 file | Analysis use |
| --- | --- | --- | --- |
| 2014-04-16 | sw106a | sw14_106aprh10.mat | Included, alternate view of a previously used date |
| 2014-04-24 | sw114b | sw14_114bprh10.mat | Included |
| 2014-04-29 | sw119b | sw14_119bprh10.mat | Included |
| 2015-03-02 | sw061b | sw15_061bprh10.mat | Included |
| 2015-03-19 | sw078a | sw15_078aprh10.mat | Included |
| 2015-03-26 | sw085a | sw15_085aprh10.mat | Included |
| 2015-03-31 | sw090b | sw15_090bprh10.mat | Included |
| 2015-04-07 | sw097a | sw15_097aprh10.mat | Unused |
| 2015-04-10 | sw100b | sw15_100bprh10.mat | Included |
| 2016-04-12 | sw103a | sw16_103aprh10.mat | Included |
| 2016-04-24 | sw115b | sw16_115bprh10.mat | Unused |

Use CSV row numbers counting the header. Work in tag seconds. Read `TsTo`
and valid successive `ICI1` through `ICI4` in seconds as exact decimals;
require four positive finite gaps and `nClicks >= 5` for the candidate.
Take `t = TsTo + sum(ICI1..ICI4)`. Ignore retrospective pairing fields.
Partition by fixed tag, whether or not REC changes. Use all numeric `TsTo`
as onset marks for the context and overlap checks, including those with missing
focal status. For other rows reconstruct the longest valid prefix up to the
reported integer click count, stopping at the first missing or nonpositive
gap or 40 gaps. Do not require evidence after t to reject a coincident voice:
reject a candidate if any other row has any observed click in the closed
interval from its first to its fifth click. That is a screening rule for
catalogued conflicts, not a measurement of acoustic isolation.
Eligible cues require `Focal = 0`. Set aside bad candidate rows, same-time
prefixes with reported competing clicks, and nonfinite movement.
Unassigned and unresolved voices can count as activity, never as verified
callers. [S19A's caveats](../../SOURCES.md#s19a-retagged-deployment) include
shared clicks, echoes, missing surface annotations and potentially pooled
labels on sw061b.

Read pressure `p` and `fs` with the
[pinned repair tables](https://github.com/DenisSergeevitch/whales2human/blob/b03d103cabc09ad190b9404eef9f31bd250adbb5/tools/s06.py)
for documented pressure faults and attachment ends. Cut 30 s before the
listed end or use file end if no end is listed. Exclude any case whose
history [t−120 s, t] intersects a known fault expanded by one second
on either side or contains unusable pressure. No imputed motion enters a
forecast. Smooth with the trailing median of the last five samples
(only complete finite windows). Sample time is index / fs; a feature at u
uses the last sample at or before u. Require pressure coverage over the
whole history, including smoothing history back to four samples before the
sample at or before t−120 s. For evaluation, mark a forecast censored if
(t,t+30 s] intersects an expanded fault interval or has unusable pressure
or pressure ends before the first sample at or after t+30 s. Record
censoring separately by class. At t require
3–40 m inclusive and pressure >1 m for every sample assigned to [t−5 s,t],
including the sample at or immediately before t−5 s. The outcome is any
smoothed sample ≤1 m at a sample time strictly after t and at or before t+30 s.
Select greedily by increasing (t, source row) on each tag, accepting the first
eligible cue and skipping later candidates with t less than 30 s after the
last accepted t. Apply follow-up censoring only after this selection. The date
grouping controls dependence even if multiple forecasts concern one surfacing
episode.

**Source-confirmed forecast.** The same two rivals would be scored for cues
with independent support of the external source (a synchronized second tag
with a positive source check or a verified direct-arrival separation), and
B's climb would have to be unstarted at both first and fifth arrival. For an
operational guard against a climb already underway, require depth changes
over each preceding 5 s to be greater than −0.5 m. A direct-path error,
indistinguishable echo or arrival-order overlap requires abstention. The
pinned tabular inputs lack an independent positive source check or calibrated
acoustic bounds, so the source-confirmed estimate is unavailable here.
No acoustic absence or identified-sender behavior is inferred. The
source-unconfirmed comparison below is interpretable on marked cues and
recorded movement, including as a check of forecast usefulness.

## Comparison on annotated outside cues

Score both models on the same nonoverlapping evaluated windows, with this
feature order for the baseline:

1. Depth at t.
2. Depth at t minus depth 5 s earlier, divided by 5.
3. Depth at t−5 s minus depth at t−10 s, divided by 5.
4. Log(1 + seconds from the last sample at ≤1 m within 120 s, capped at
   120 s and set to 120 s if there is none).
5. Log(1 + wearer starts in the 30 s before cue onset, including the left
   endpoint and excluding cue onset).
6. Log(1 + all starts over the same interval).
7. Log(total duration of the four gaps in seconds).

Add only the compression bit in the extended model. Use
leave-one-date-out logistic regression with equal weights per training date
and equal rows within dates. Center and scale by weighted training mean and
population standard deviation; use scale 1 for a constant. Minimize weighted
mean binary log loss plus 0.05 times the sum of squared slopes, intercept
unpenalized. If the training labels are constant, both models use the
training-rate comparison defined below. The wider calibration comparison
reports the baseline versus a training-only constant
`(D * mean(training-date rates) + 0.5) / (D + 1)`, where D is the number
of training dates, on all available nonoverlapping annotated cues; aggregate
predicted and observed probabilities per date and provide overall weights.
Retain sparse and one-sided dates in that calibration, and show them
separately for the compression contrast.

Score the change in Brier loss, baseline minus extended, averaged first
within date and then across dates. Treat dates with at least three cues in
each shape class and both outcomes as contrast-supporting. Require at least
three such dates for a verdict; score every supported date and show wider
totals. A surviving update needs at least +0.002 Brier on the supported dates,
positive gain and a positive compression coefficient on at least two thirds
of those dates, and positive gain after removing 2 March from training and
scoring, using the remaining supported dates. Under support, gain ≤0 or an
opposite coefficient on the majority retires this fitted update; intermediate
or unstable gains are inconclusive. No null claim about hearing or behavior
follows. Provide per-date gains, pooled group contributions, each miss
(probability ≥0.5 with no visit or probability <0.5 with a visit), acquisition
and rejection counts, and gain range deleting each supported date and
refitting. If there are fewer than three supported dates, report the exact
support gaps beside wider calibration on the original rows.

As diagnostics, report (i) the same comparison when eligibility also
requires the no-climb guard at first and fifth click, and (ii) rotation of
the binary cue over the accepted rows within each tag in chronological order.
For shifts 1–99 use the common integer shift modulo the tag's row count,
score both models after refitting and report how often the rotated
equal-supported-date gain meets the observed gain. Use the original
supported dates for rotation, so denominators stay fixed; include unchanged
shifts and report how many were unchanged. A negative result on a few
reused dates remains limited to this forecast. No held-out groups are spent.

## Replay and audit

Run `python -I experiments/recheck-external-prefix-surfacing/score.py RETAG.csv S06_DIR`
and `python -I experiments/recheck-external-prefix-surfacing/check.py RETAG.csv S06_DIR`
with Python 3, NumPy and SciPy. The second implementation uses the same pinned
inputs and independently rebuilds event times, eligibility and decisive
scores. Test cutoff invariance by changing subsequent clicks and marks
and confirming that forecasts issued by t do not change; adding a future
pressure value may change follow-up labels or censoring only. Report all
miss locators locally; publish permitted aggregates and instructions, without
source rows or raw sensor data. S06 v2 is CC BY 4.0. The S19A dataset terms are
unconfirmed, so link to the release instead of redistributing it.
