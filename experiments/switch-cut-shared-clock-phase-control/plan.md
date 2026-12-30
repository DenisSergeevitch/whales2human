# T-3891 · Can a shared clock state defeat count-preserving cuts?

2026-12-29 · Plan before scoring · @SeiOkami with Codex

## Question

Can uniform count-preserving cuts report excess joint coda-type changes between independent voices when both respond to a known common activity window? If the total switch count is sufficient on this fixture, the test will reject at most 5% of independent worlds. If shared state invalidates the global cuts, the global test will exceed 5% and the state-matched test will stay at or below 5%. The matched test should still detect the planted phase match specified below.

The closest work is [T-3891](https://github.com/DenisSergeevitch/whales2human/pull/3891). It showed why excluding the original cut changes a tail under uniform origins, even with the fitted statistic. Here both comparisons include the original admissible cut and preserve switch totals. The question is whether the reference distribution must also preserve a known shared state. [T-1752](https://github.com/DenisSergeevitch/whales2human/pull/1752) simulated common time-varying coda mixtures. We compare exact conditional reference distributions with the same score on a specified time-dependent null.

## Fixture and worlds

Use four independent artificial files numbered 1 through 4. No files or dates from the 13 reused S01/S19A dates in T-3891 or #3106 enter. No recordings, annotations, downloads, animal identities, source paths, arrival times, movement estimates or test reservations are needed. The known-faults list has no row applying to this fixture. Prior results consulted are the parent conclusions and algorithms. This diagnostic has no claim about whale synchrony, a listener, a prediction horizon or a progress-bar criterion.

Each file has two ordered voices A then B. A has nine instantaneous calls at integer seconds 0 through 8. B has nine calls at those seconds plus 0.1. A step j, numbered 0 through 7, is the interval between calls j and j+1 of one voice. Pair within a file if overlap is strictly more than half the shorter interval. There are eight counterpart pairs per file. Include all steps, with no missing marks, ties in start time within a voice, or exclusions. The known exogenous activity state is high for step midpoints in the half-open interval [3, 8) seconds on the file clock. The same rule puts steps 3 through 7 of both voices in that state, and steps 0 through 2 in the low state.

Both voices use binary coda categories arranged on the ring 001100000. Define right shift s by output label at index j equal to the original label at (j−s) modulo 9. A switch is an inequality of the consecutive labels delimiting a step. The wraparound edge is outside the observed eight steps. A is fixed to right shift 2 in every file, so its two switches are at steps 3 and 5. The independent null conditions on these four fixed anchors and draws B independently in each file, uniformly among right shifts with two linear switches, both in high state. This is a model of two voices sharing a clock state without one affecting the other. The planted alternative assigns B right shift 2 in every file, so every B switch shares its counterpart step with an A switch. It is an exact alignment benchmark with no claim about which voice produced an audible cue first.

## Reference distributions and score

1. **Global counts.** For B in every file use all right shifts s in 0 through 8 that yield exactly two linear switches. Take the Cartesian product, using every tuple once. Retain all coda times, ring order, and the number of switches per voice. This is the fixed-anchor count-preserving rule of T-3891.
2. **Counts plus state.** Keep exactly the same rule and additionally require both B switches in the high state. Equivalently, condition on each voice's two high and zero low switches. Retain all valid shifts with their multiplicities. Neither rule omits the observed shift. A stays fixed in both.

Use the same single upper-tail test in both references. Refit the [T-1752 logistic statistic](../joint_switch.py) for every tuple. Each step's binary outcome is its switch flag. The features are intercept, natural logarithm of step length in seconds, indicator of j < 3, and the logit of the smoothed switch rate (count + 0.5)/(8 + 1) for that voice. Lengths are exactly 1 second here, producing a zero log-length column. Initialize all coefficients to zero and take 12 Newton updates with ridge 0.001 penalizing every coefficient. If p is the fitted probability and c the outcome, average (c_A−p_A)(c_B−p_B) over counterpart pairs and divide by the geometric mean of the two voices' mean p(1−p) across those pairs. Use double precision. In each reference, the p-value is the fraction of exact reference scores at least the observed score minus 1e−12. Include ties, with no plus-one or Monte Carlo error. Reject only if p < 1/20, using integer arithmetic on the tail count.

Enumerate every equally likely independent-null tuple and report exact rejections/tuples and attained tail fractions under both references. For the single planted tuple report the score, joint switches/pairs, and both tail fractions. Repeat the full construction, including refitting, without file 4. The files have identical fixed designs and are exchangeable, so the omitted file is representative of each one-file deletion. Give the denominators, the number of ways each voice can move, and report the synthetic null's calibration as a statement about this finite support alone.

## Replay and stopping rule

From the repository root, run the checker with Python isolated mode:
```sh
python -I experiments/switch-cut-shared-clock-phase-control/check.py
```

Reconstruct the artificial rings from the specification. The public method inputs are [joint_switch.py](../joint_switch.py) and [switch-cuts/score.py](../switch-cuts/score.py) at Git commit 17a427defdd6b1d084c02b253203027dbef7eb91. Their roles are the score and allowed-cut rule. The checker will verify the pins and compare the full statistic and tails with an independent calculation using this fixture's constant lengths and rates. The two feature rows can be fitted from early and late successes and denominators alone. Check the exact pairing and cut support independently from the score. A disagreement blocks the diagnostic.

Stop after all exact worlds, the planted tuple and the specified deletion. A global excess with a calibrated matched reference establishes that conditioning on a voice's total does not guarantee a valid reference when an observed clock state changes switch propensity. If the global excess fails to appear or the matched test misses the planted tuple, retain that outcome without changing the fixture. The real next test would require independently assigned voices, continuous coverage and a state marker fixed independently of coda changes, with an informative within-state cut orbit on each new date.
