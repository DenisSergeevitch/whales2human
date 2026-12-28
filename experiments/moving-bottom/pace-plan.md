# Did prescribing equally spaced emissions create the counterexample?

27 December 2026 · T-3794 · check after [the forward score](forward.txt)

The moving model cleared the readout on six of seven constructed
examples. Other clear observations ruled out the proposed path in
every row where such a reading existed. Only line 54 has no other
clear reading. It also shows the weakness of our synthetic clocks.
Its median direct gap is 0.689 s, whereas 137 gaps spanning 112.62 s
average 0.822 s. All seven published median gaps have been viewed.

Keep the same paths, chosen signs, pulse models, controls and decision
rule as in [the first forward plan](forward-plan.md). Now set direct
arrival intervals instead of emission intervals. Preserve the
reported `med_ici_s`, plus duration, count, median delay and filtered
range. Fill the k−1 intervals at each stationary end with the
observed median gap. Set the fewest extra central intervals needed
for these to make a strict majority, symmetrically about the centre
(use none if already a majority, otherwise one if odd or two if even).
Split the remaining duration equally over all other intervals. This
is an existence construction and need not preserve the true schedule.
Abstain outside 0.30 to 15 s for any gap. Use the same positions but
let f advance linearly over direct arrival time between the stationary
ends. Subtract the direct propagation time at each position to recover
emission times. For the same upper bound M on distance travelled per
unit f, the speed is bounded by M/(moving arrival span − M/1500).
Require positive denominator and this bound <=10−0.000001 m/s.

Predict at least one moving-only apparent match with both negative
controls failing and internal control passing, reported separately
for the single example without another clear reading. State failures
and whether the same orientation and lags were recovered. No retuning,
new scoring cohort, field prevalence or claim to fit the observed
quality or loudnesses. Stop this audit after this check.
