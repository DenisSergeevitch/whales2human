# Can the next minute of a Gulf angle track label rising or diving?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit for
[Movement and hunting](../../theories/current/listener-summary.md).

Closest is [#2615](../../theories/failed/gulf-slowing.md) on the same
Canyon 2018 files from [T-2560](../../discoveries/pace-of-the-hour.md).
If the elevation trend alone tells which way the second track moves, two
paths starting together and fitting the same following three summaries
cannot end one above and one below their shared start, even if one comes
closer and the other recedes.

This tests a possible outcome label, **not** a claim made by either paper.
[T-2800](../../theories/current/echo-direction.md) used echo drift, a different
observable. [T-2826](../../theories/current/canyon-ray.md) moved a source
around the cable at fixed depth. Here depth itself changes. I read the
published results, including the 165 Canyon 2018 forecasts across both
partitions, code, schemas and pins before choosing the method. No new
movement score seen. No new dates, training, power or stage claim.

## One reused sample

Use only the remaining Canyon files, partition rest2018, in
[S2567P](../../SOURCES.md#s2567p-gulf-pace-tables) from @abarsegov,
[revision](https://github.com/abarsegov/whales2human/tree/eb6b4831ed45f482086746ffdf2897fdafa0053a/experiments/gulf-pace).
Read whales, minutes and pairs from the first data row in each, plus
inputs.csv for the file clock. Verify these four against
[the #2615 pins](../gulf-slowing.sha256) before parsing. No raw audio.
[Source and geometry](../../SOURCES.md#s1812g-gulf-receivers) and
[dates](../gulf-clock/plan.md#dates-in-scope), rest2018 list in full.
One spent set including adjacent nights, S6, other channels and annotations
(#1812, #2599, #2634, #2567, #3711). No splitting, no claim of independence.
No entries for these IDs in known_faults.py. Leave Slope 2018 closed as in
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8125938987).

## Freeze the opportunities

Copy [#2615](../gulf-slowing-plan.md#clocks-and-eligibility) for the
following decisions, separately per Canyon file. Join local integer
track IDs via whales.file. Nominal UTC seconds with zero adjustment.
Read interval and sine as exact multiples of 0.0001 and 0.001 respectively.
File start is YYYY_MMDD_HHMMSS after SHRU_, end the earlier of start +
13740 s and next Canyon 2018 file start from inputs.csv across partitions.
Centers c = start + 30 + 300k seconds for integers k ≥ 0. Require issue
t = c + 30 and t + 690 ≤ end. Use only centers ≤ c for selection.

* Both A and B have c, first center ≥ start + 60, ≥8 rows spanning ≥480 s,
  finite sines and positive finite intervals throughout history, and
  ≥1 row in each of the pairs of offsets (0,−60), (−120,−180),
  (−240,−300) from c. A's cue is the sign of the first pair's median
  interval minus the second's. Longer gaps provisionally predict rising.
* B also needs ≥13 centers picked greedily from the first at spacing ≥60 s.
  Require a different A with ≥5 common centers in [c−300,c] and absolute
  sine gap ≥0.08 at every common center there. Maximize common count, then
  current gap, then minimize A's current sine. Abstain on ties or no A.
* One case per B and c. Both depth explanations inherit exactly the same
  history, A, clock and shared setting. Record missing B prehistory at
  c−60 and missing follow-up at any of c+60,+90,+120 separately, in that
  order. No interpolation. These last three centers summarize overlapping
  60 s windows starting no earlier than t. We ask about **net** motion
  from t+30 to t+90, not instantaneous velocity. As a sensitivity only,
  require a full-pair row with repeats ≤0.20 and twin ≤0.25, both finite
  (#2615). This screen looks ahead. Neither screen verifies two animals.

## Try to reverse the inferred direction

Treat each printed B value as a rounded summary of one direct arrival
at the center. This favorable simplification intentionally discards
within-minute timing, actual delays, path ambiguity and cable motion.
Use [nominal Canyon geometry](../canyon-ray/protocol/floor-plan.md)
and [tracks.py](../gulf-pace/tracks.py). For horizontal range r and
depth z in metres let L(d) = hypot(r,200+d−z). For d = −25,50,75 compute
q(d) = (L(d)−L(0))/d. The assumed sound speed 1500 m/s and 9766 Hz
cancel. Use F = sum(d² q)/sum(d²) when it differs from median(q) by
strictly less than 0.03, otherwise median(q), just like the tracker.
Positive is from above. Invert the weighted mean by 55 bisections on
z in [10,330] m, leaving margins inside a nominal 345 m water column.
Require a bracket, the weighted branch and residual ≤1e−9 for each
solution, else abstain. Check center and both limits of each printed
sine ±0.0005. The weighted mean decreases strictly with z because each
q is an average of an increasing vertical direction cosine over a sensor
interval translated down relative to the source as z decreases.

Fix range 500 m at c−60, c and c+60. For c+90 and c+120 try respectively
470 and 440 m, 500 and 500 m, 530 and 560 m. These are illustrative
radial speeds −1, 0, +1 m/s on receiver time, half the 2 m/s example
in T-2800 for the moving branches. Repeat at 1000 m with the same offsets.
No range is measured. Require all fits and absolute vertical steps ≤2 m/s
at every combination of rounding limits between consecutive modeled
centers, including the common prefix. This is a feasibility guard only.

Primary numerator: approaching and receding paths have strictly opposite
net depth signs over the last 60 s even at the worst rounding limits,
and the fixed-range reading also has a strict sign. Denominator: all
complete, feasible cases at 500 m, retaining rounding ties as misses.
One witness defeats universal identification under these assumptions.
Zero leaves it open. Negative control: duplicate fixed range instead
of allowing range change, expecting no reversal. Also tabulate the cue,
B's own prior fixed-range sign (c−60 to c) and daily counts by UTC file
start, omit the largest day (earliest on ties), and show the first witness
in file, c, B order. Reversing A's cue cannot change feasibility.
This is no accuracy test against pressure. Missing rows do not mean silence.

Run `python3 -I experiments/canyon-sign/audit.py` from the root, with
`--cases` for all decisions and misses. Independently recount the key
contrast with a second implementation. Freeze any additions before scoring.
