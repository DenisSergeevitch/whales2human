# Can following a direction prevent both false pauses and neighbour capture?

@eugeneasib with OpenAI Codex · 27 December 2026 · exploratory simulation

Base `201be8534aa2094f9a4818a552efc3858b634100`

[#3823](https://github.com/DenisSergeevitch/whales2human/pull/3823)
showed a continuous train escaping a fixed 3° cone. Here a second
direction can fill that gap even when the first source really stops.
Test whether following past peaks beats widening the cone. See also
[alternating paths](https://github.com/DenisSergeevitch/whales2human/pull/3742)
and [planted pauses](https://github.com/DenisSergeevitch/whales2human/pull/3739).

Use only two published BLE aggregates from [T-3304](../ble-relative-motion/result.txt).
Equal-date mean absolute changes in ray separation at B between minute
halves were 0.5084° and 0.9065°. Divide by a nominal 30 s to set two
simulation scales. Neither measures an individual's angular speed.
No field files, per-date values, tracks, recording keys, response events,
hidden targets or reserved labels. Respect
[#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198)
and [T-3448](../panel-overlap/README.md). No minute matching or reuse
of its assignments. No test of a listener, new encounter or progress change.

## Generate paired trials

Use a single angular axis in degrees and times −4 to 39.5 s inclusive
every 0.5 s. Speeds v in degrees/s are 0, 0.5084/30, 0.9065/30, 0.05,
0.10, 0.20, 0.40 and 0.80. Source A emits every tick at vt. In the
paired pause trial remove all A emissions over [30,38), including
copies, then resume. Use the 8 s scale from
[T-3112](../../theories/failed/silent-neighbour.md).
Seed all rules with the eight noisy A peaks before zero. From zero use
four separate scenes.

* Straight A alone.
* A alone reversing at 30 s, at v(60−t) thereafter.
* Crossing with B emitting every tick at 34v + 0.5(34−t).
* Alternating paths. Replace A's direct arrival on odd half-second
  ticks by a reflected peak at vt + 6°. No B.

For each replicate r = 0 through 63 initialize Python 3.12
`random.Random(164000+r)`. At every tick including seeds draw two
`randint(-500,500)` errors in millidegrees for A and B, then a
`randrange(2)` bit to reverse their input order if one. Reuse these
draws across all conditions. Copies take A's error. Use exact rational
comparisons. Hide source and path labels from the rules.

## Decide and score

At each tick choose the closest peak within the inclusive half-width,
breaking ties by input order. No such peak means blank. Fixed 3° and
9° cones stay centred on the seed least-squares line evaluated at zero.
Moving 3° extrapolates a least-squares line in time from its last eight
accepted peaks, including seeds as needed. Blanks never update history.

Primary comparison issues every trial. Repeat with identical abstentions
for all rules, withholding both members of a pair if two observed peaks
at 29.5 s differ by ≤1.5°. A blank is a measurement, separate from
withholding a trial. In [30,38) score a false pause if all ticks are
blank on continuous A, a missed true pause for any selection on paused A,
and capture for any B selection during continuous crossing. Count any
reflection selected on continuous trials separately. Report denominators,
rates by scene and speed, and pooled rates for each comparison.

Require lower pooled false pauses and lower crossing capture than each
fixed cone, without more missed pauses, at both abstention settings.
Otherwise report the longest prefix of the speed grid starting at zero
where all three error rates are ≤5% for each rule and setting, stopping
at an empty denominator or failure. Report none if zero fails. Also
report the corresponding false-pause limits separately on straight and
turning A alone to distinguish drift from crowding. This grid is a
stress test with paired noise, with no population inference.
Check decisions independently and verify a noiseless stationary source
with and without the planted pause.
