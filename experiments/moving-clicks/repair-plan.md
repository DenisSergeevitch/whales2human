# Follow-up after the 19/33 control result

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Post hoc.** In [the first run](score.txt) 19 of 33 controls were
uniquely correct at the primary angular allowance, below the required
22. None was uniquely wrong. Neither allocation passed on the disputed
opening at any allowance or under any calibration-block deletion.
The weaker separate edges missed two path exclusions in the controls
and changed no final assignment. Keep those outcomes unchanged.

Before that run the artificial antipodal example with free motion
gave an avoidable 0.00000242 upper error on a true zero. We added
the unmodified middle spectrum as an additional possible center
to bound that endpoint. The analytical model and empirical
thresholds were unchanged.

## One unreliable pulse

At the original 2.5 microseconds per step, suppose up to one of
the six supplied stereo spectra can be arbitrarily wrong. Treat
it as a wildcard on its assigned path. Keep both starts, second
and third slots, both permutations, step sizes and the original
calibration. The other five pulses must still fit. For each triple
with one wildcard the remaining two pulses must fit with δ on
adjacent positions or 2δ across a missing middle. Prove sufficiency
by constructing the missing latent line. Also count the least
number of wildcard positions needed to fit either assignment up
to four, without interpreting a path with just one retained pulse
as verified. Check by enumerating every mask. Give the control
and opening decisions at zero and one wildcard, including the
disputed case and calibration-block omissions. This treats a bad
spectrum at a known event slot. It does not reconstruct missing
event times or change the chronology of a train.

## Can one common recalibration ever settle this case?

For zero and one wildcard separately, multiply every held-block
threshold by an arbitrary common factor k ≥ 0. Keep all other
choices fixed. Find the largest number uniquely correct among
33 controls allowing at most one uniquely wrong. Then require
the pivotal opening to have one stable unique second allocation
at this same factor, including every extra calibration-block
omission. Try each of the two answers. A fixed assignment cost
activates once. Use intervals for the cost and calibration, with
the same absolute 10⁻⁶ error guard. Bound the maximum from above
using possible correct and unavoidable wrong counts, and from
below using guaranteed correct and possible wrong counts. Check
all activation intervals and their endpoints. Cross-check the
count sweep by direct classification at representative factors.
No rescaling selected here can rescue the original forecast.
