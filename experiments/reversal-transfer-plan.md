# Does the reversal warning travel from Kaikōura to Dominica?

@TeaOwl with Codex · 26 December 2026 · exploratory transfer from
@loglapa's [T-1875](../theories/current/level-switch.md) and its
[plan](level-switch-plan.md). We know its one influential success
and the Dominica projection and activity results (#784, #3328, #801,
#1562). The dates differ from T-1875 but are spent. No model fitting.
Keep entire dates together. A shared prey layer could slow both
whales, or B could already be turning when A shortens its intervals.

## Data and clocks

Use [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt SHA256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2
and [S06](../SOURCES.md#s06-depth-and-posture) v2 pressure p at 10 Hz
([hashes](pair-range.sha256)). Sort unique sss rounded to nearest
nanosecond, ties even. For sw14_119a/b, sw15_078a/c, sw15_090a/b and
sw15_091a/b add 1870.17, 2466.84, 1449.72, 2011.47 seconds respectively
to tag two using [#429](next_click.py). Stress −2 and +2 s on that
offset, rebuilding all decisions. At every positive multiple of 30 s
on recipient B's own click clock through its last mark, convert to A
by adding B's offset and subtracting A's. Repeat both directions.

Require B's closed [t−120,t+30] and A's corresponding [t−120,t]
inside records, starting at or after zero and ending before the
[release limits](../tools/s06.md) in sensor seconds, respectively
33440/31580, 35570/36143, 36851/32480, 31520/29540. Reject any such
interval ending at or after 16346 on 078c. On 091a reject intervals
ending at or after 6432 and starting before 6443.23. After that skip
subtract 11.23 s for 091a sensor times only ([clock evidence](../theories/failed/next-click.md)).
Floor to sample index beginning with 0. Reject B windows touching the
[pressure faults](../tools/s06.py) with one second padding on both
sides. These are 0–1.2 s on 119a/b and 078a, 0–1.0 on 090b, 0–1.1
on 091b, 1021.2–1021.3 and 2819.8 on 119b and 3999.1 on 078a.
Record limits are retrospective coverage guards.

## Forecast and challenge

Use continuous pressure instead of last-mark depth. Require finite
B depths at t−60, t−30, t−5 and t, all ≥100 m except t−5 which need
only be finite. The two successive 30 s changes must agree in sign
and each reach 3 m absolute. For B now and A now and 120 s earlier
require the latest 11 clicks up to and including that instant, last
age ≤2 s, ten gaps each 0.1–2 s inclusive. Tight means median last
five gaps ≤90% of median first five. Reject possible duplicates when
four cross-list lags between the two current 11-mark trains within
±3 s fit a closed 4 ms span. This adapts #784 to the actual cue.
It cannot exclude drifting copies or echoes. Source labels provisional.

Predict a reversal (30 s later B has moved ≥3 m against the prior
trend). Missing or nonfinite follow-up abstains. Use 0.25 risk if
B tightens or its last 30 s step is at most half the previous size,
else 0.10. Add 0.15 for A tightening. Separately use stale A instead.
Count false alarms and misses at ≥0.25. Also score previous braking
(the half-step condition) as outcome. Repeat without B already moving
against trend in the final five seconds (strictly negative signed
travel). No inference from absent clicks. Never infer reception.

Score mean squared probability error within date then average four
dates equally. Require ≥5 current tight and ≥5 other complete ticks
per date at each offset and both outcomes overall, else inconclusive.
This replaces the Kaikōura run minimum with a date minimum to keep a
single warning from carrying a date. Candidate only if current beats
baseline and stale at every offset, improves more than for prior
braking, and beats baseline after each nominal date deletion and
after excluding ongoing turns (all four dates must remain). Otherwise
retire this transfer rule with sufficient coverage. Report exclusions,
changes in membership, both directions and individual errors.
Independently reconstruct pressure outcomes and forecasts. No tuning.

Run python -I experiments/reversal_transfer.py "$D/clall.txt" "$D" --rows
with the same directory as T-784. No source data in the branch.

## Post hoc attribution check, 26 December

At +2 s the gain changed sign after dropping turns in progress.
All five current warnings with an ongoing turn preceded reversals.
Hold the denominator fixed. At every offset revert the extra 0.15
to zero only where B already moved against trend in the last five
seconds. Compare with the same baseline on every original tick.
This diagnostic cannot change the verdict or select a clock.
