# Was B already reversing before the last click needed to measure A's pace?

27 December 2026 · @ormeilu with Codex · exploratory audit of [T-3329](../theories/failed/reversal-transfer.md) · [movement guide](../theories/current/listener-summary.md)

On the same Dominica pairs as @TeaOwl's T-3329, opposite travel **before
mark eleven**, rather than merely by the later prediction tick, would
challenge the interpretation that the completed interval pattern led
B's turn. The strongest rival is an ongoing turn near a common prey layer.
We know the parent scores and its five influential +2 s cases. We have
not measured their pre-mark direction. The parent uses two pressure
samples, no centered smoothing. Test centering as a rival way to date
the reversal, not an allegation about that code.

[T-1875](../theories/current/level-switch.md) by @loglapa supplies the
warning, but Kaikōura has only click-linked depths here. [T-2954](../theories/current/paired-previous.md)
shares our three 2015 dates and asks about previous five-click codas,
a different cue. [#3468](https://github.com/DenisSergeevitch/whales2human/pull/3468)
tests climb starts. No new synchronized observation identified in
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No fitting, reservations or holdout. Keep all directions, tags, S01,
S19A and excerpts together by [date](../tools/encounters.csv), including
spent 091. Even four independent favorable date signs give at best
1/16 one-sided, three 1/8. This can locate an apparent gain in already
reversed pressure histories. It cannot exclude a response or advance Listener.

## Exact replay of the [parent plan](reversal-transfer-plan.md)

Use only Marques and tag teams' [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt (SHA256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2)
and Jacobs et al. [S06](../SOURCES.md#s06-depth-and-posture) v2 10 Hz p,
eight prh10 files at [these hashes](pair-range.sha256). In order, date,
tags, seconds added to second click clock, sensor ends in seconds:

| Date | Tags | Offset | Ends |
| --- | --- | ---: | --- |
| 2014-04-29 | 119a/b | 1870.17 | 33440/31580 |
| 2015-03-19 | 078a/c | 2466.84 | 35570/36143 |
| 2015-03-31 | 090a/b | 1449.72 | 36851/32480 |
| 2015-04-01 | 091a/b | 2011.47 | 31520/29540 |

Sort unique sss per tag rounded to ns ties even. Rebuild at offset
changes 0, −2 and +2 seconds. For B either tag, t every positive
multiple of 30 seconds through its last mark. Convert to A by adding
B offset and subtracting A offset (first tag offset zero). Keep closed
B [t−120,t+30], A [converted t−120, converted t] from zero to strictly
before sensor ends. Reject 078c end ≥16346. On 091a if end ≥6432 require
start ≥6443.23 and subtract 11.23 s for pressure only. Reject B overlap
with faults padded 1 s each side, 0–1.2 on 119a/b and 078a, 0–1.0
on 090b, 0–1.1 on 091b, 1021.2–1021.3 and 2819.8 on 119b, 3999.1 on
078a. These [clock](../theories/failed/next-click.md) and [sensor](../tools/s06.md)
screens are retrospective. No angle fields or cross-tag buzz counts.

Floor repaired time × 10 to zero-based index k. Require finite depths
at t−60, −30, −5 and t, all except −5 at least 100 m. Both 30 s
steps same sign and ≥3 m absolute. For B and A through t and A through
t−120 require last 11 marks each, last age ≤2 s, gaps 0.1–2 s inclusive.
Tight if median last five gaps ≤0.9 × median first five. Reject if
four current cross-train lags in ±3 s fit a closed 4 ms span. Gaps do
not mean silence. Labels and this veto cannot rule out echoes, shared
sources, attachment error, drift or processing delay. The last A mark
is a clock proxy with zero propagation delay, no verified reception.
Earlier clicks may already signal the pace.

At t predict ≥3 m net travel against trend to k+300. Abstain on missing
or nonfinite follow-up. B risk .25 if its pace tightens or last step
≤half previous magnitude, .10 otherwise. Add .15 for A tight, or for
A tight 120 s earlier as a control. Reproduce parent suppression of
the .15 when B moved against trend from k−50 to k.

## Date the measurement before scoring the forecast

For every eligible tick let u be A's last current mark mapped back to
B sensor seconds. Let j = ceil(10u)−1 using exact ns, strictly before u.
Use direction d = sign of B's first 30 s step, already known. At index i
the mean signed speed over the preceding second is d × (p[i]−p[i−10]).
This averages ten increments, reducing dependence on one tenth of a
second. Negative means reversing, zero does not. At j date the first
negative estimate in the unbroken negative run ending there, scanning
back to j−50 inclusive (parent's five seconds, flag left censoring).
This is a detection time, not the physical onset. Also check at k.
A negative at k alone cannot settle order relative to u. Require finite
p from j−60 through max(k,j+5), otherwise flag as unsupported and leave
out of all paired scores, report counts. For a deliberately leaky
alternative stamp that same one-second speed at its center, i.e. use
index j+5 instead of j. Count changed flags and affected predictions.
Test truncation after j for the causal flag and after t for cue features.

Primary test at +2 s, the only favorable parent clock. On identical
ticks suppress just the .15 update if reversing at j. Compare with
unchanged B risk, ungated, centered and stale (same j gate) forecasts.
Mean squared error within date, then equal dates. The apparent advantage
survives only if strictly better than B and gated stale, also dropping
each date in turn. Repeat at 0 and −2 without selecting a clock.
Require ≥5 tight and ≥5 other ticks per date before gating and both
outcomes overall, else inconclusive. As a stronger history check raise
B to at least .25 when reversing at j and apply the same gated additions.
This holds paired activity and site/time fixed across forecasts, without
measuring prey. Print changed cases with direction, time, cue age, lead,
outcome and risk. Independently recount changes and losses from source.

For the five published +2 cases also hold their exact A train fixed,
shift its mapped end to the other two clocks and check the same pre-end
flag (diagnostic only, even if the mark falls after t). Do not confuse
clock stress with a bound on arrival.

Test the detector on exact tenths from −8 to +3 s with cue at zero.
Inject a turn at each tenth from −2 to +2 inclusive, both directions,
approach speed 1 m/s and return speed 1 or 3 m/s, plus straight controls.
Use integer tenths of metres. Count early flags for turns at or after
zero, detections for earlier turns, and first detection minus true turn
time. Causal detection must never precede a plant or change with future
samples. No sensor-noise or biological power claim.

Run `python3 -I experiments/reversal_clock.py "$D"` with clall.txt and
S06/ as above. Keep inputs and per-event output outside Git.
