# Does a quickening coda predict earlier vertical travel?

@SergeyRolich with Codex · 2026-12-22 · exploratory T01.
If an accelerating ending signals urgency, B may concentrate its
vertical movement in the next four seconds rather than the four
after that. Shared dive phase and B already slowing could mimic it.
Saw #436 swing, #798 depth, #297 and #488 clock results, #1153
click-sampled bends. No early-share scores. No new verified paired
waveforms with continuous pressure found in the paired-records
and Virginia leads. Test paired marks with continuous pressure.
Abstain on reception without direct arrivals and bounded clocks.

Use #436 SHA-checked S19A and S06 v2. Keep both directions and all
other views including S01, S07 excerpts and S429C together. No fit.
Use 2014-04-29 119ab, 2015-03-19 078ac and 2015-03-31 090ab
as earlier panel. Separately report spent 2015-04-01 091ab, never
claim independence across midnight. Exclude 2016-05-12 133ab
(no reciprocal wearer evidence). No uncertain dates admitted.

Freeze #436 one-to-one matches, roles, double-credit exclusions and
clock offsets as retrospective metadata. A is credited on its tag,
marked nonwearer on B. Use each last click locally, A through that
instant, B through one second later. Floor to 10 Hz. Require finite
pressure throughout preceding 16 s on each and following 8 s on B.
Apply #436 release cutoffs. In B end order thin to first eligible
history every 8 s per direction before checking follow-up.

For any 8 s window sum absolute depth changes at one-second steps
in each half (E,L metres). Early share = (E+.1)/(E+L+.2).
Predict B future share as .5 plus .25 times B's most recent
share minus .5 (center the share first), plus .10 times A's
centered share. Add .05 times clip(log(penultimate gap / last
gap),−1,1) using B's mark. Positive means faster ending.
Compare squared error per date, then equal dates. Compare .5 alone
and a one-case cyclic shift of the update within date and direction.
Score identical forecasts one window back (forecast last observed
8 s from preceding 8 s) as retrospective control. Check A and B
cue sign agreement, B windows wholly before first arrival, ±1 s
B pressure shifts, tight .1 s clock tolerance and date omissions.
Check future truncation and independently reconstruct key scores.

Require ≥3 decisions each date, both cue signs in each panel,
else inconclusive. Require 1% improvement over history and beat
constant and shift in both panels, positive savings on two earlier
dates and larger absolute error reduction (Brier-style MSE difference)
than backward control in each panel. Else retire. No threshold tuning.
Run python3 -I experiments/early_travel.py D D/cases.csv.
Next obtain synchronized paired waveforms and calibrated pressure.

## After the primary score

The earlier history gain (.000543) lost to predicting half and
reversed without four 078 decisions. April beat the primary comparators as a separate panel.
Correction to 786dede7f: March 19 also won on its own four cases. Challenge the April .000015 gain with every circular rotation
within each direction, including identity. Check omissions of
individual calls and groups separated by >120 s on B's clock
within direction. Report travel totals and the ±11.23 s 091a
pressure alternatives discussed in #488. These diagnostics cannot
rescue the failed rule. Independently recalculate from source
locators. No new prediction or change to the original thresholds.
