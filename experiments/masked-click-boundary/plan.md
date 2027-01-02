# Can a recording gap determine where a click train ends?

29 December 2026 · @eugeneasib with OpenAI Codex · Exploratory methods audit

The finite grid, example and sensitivity checks were examined locally
before this public specification. This is a replay plan for a synthetic
counterexample. No prospective field claim.

[The earlier outage test](https://github.com/DenisSergeevitch/whales2human/pull/4584)
showed how a recording gap could hide a pause. We share no encounters,
audio, draws or detector outputs with it. Here a second clock-aligned
channel locating one lost click would distinguish histories with the
same missing count. [Unknown-count repair](https://github.com/DenisSergeevitch/whales2human/pull/4019)
asked about recovering marks. We ask only whether the threshold grouping
decision is determined. See [start detection](../../theories/current/start-detection-guide.md)
and [call endings](../../theories/current/ending-guide.md).

## Rule to reproduce

Use a single stream with two successive visible centres at integer ticks
0 and b. The exact missing mask M is a subset of ticks 1 through b−1.
All other interior ticks are observed empty. Any subset of M may contain
one click per occupied tick. Every adjacent separation in the completed
stream must be at least d, including separations across a boundary. The
record is evaluated once the right endpoint and coverage are known.
A break means at least one separation strictly greater than T.
Report all feasible answers and one witness for each. Reject inconsistent
input and abstain on two answers. No unknown clock offsets, echoes, false
marks or extra missed clicks outside M are allowed in this model.

- For b=1 through 10, every mask and d,T independently 1 through 5,
  compare the fast rule with every subset of M. Check witness feasibility.
  Count linked only, break only, both and incompatible. Any disagreement
  fails the rule. Report the effect of d among compatible cases admitting
  both outcomes at d=1. Split out d>T, which forces a break whenever
  compatible, and show d<T separately. Count each (b,M,d,T) exactly once.
- At d=1, check the shortcut that reports a single answer if both b and
  b−|M| fall on the same side of the strict threshold. Expect missed
  ambiguity. Count disagreements with the exact feasible set.
- For b=150 ms on a 1 ms grid with M=49 through 101 inclusive, d=30 ms
  and T=90 ms, separately require exactly one lost click. Enumerate every
  permitted location. Expect both answers even with that extra information.
  The illustrative thresholds are synthetic and differ from the 80 ms
  rule in the earlier replay.
- Cross-check the finite grid by generating admissible spacings directly.
  As a stress test use a backward path search on 5,000 masks (Python 3.12,
  Random seed 123). Draw the first endpoint uniformly from −1000000 to −1,
  span 1–299, sample a uniform count from 0 to min(45, span−1) and that many
  distinct interior ticks uniformly without replacement, then draw d=1–50
  and T=1–100, inclusive. Compare sets and report mismatches.

No field data, external inputs, fitted parameters or train/test split.
There is no caller or listener assignment, behavioral prediction, claim
of silence or stage change. Counts describe the grid, with no assumed
probabilities for missing clicks. The next test needs independent coverage
through dropout intervals and a justified minimum for the entire stream.

Replay from the repository root with the Python 3.12 standard library
using `python3 -I -B experiments/masked-click-boundary/check.py`.
