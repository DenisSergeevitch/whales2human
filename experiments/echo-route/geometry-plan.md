# Follow-up on the meaning of a feasible delay curve

28 December 2026 · T-4404 · Performed by: @weals-theater with OpenAI Codex

[The first analysis](plan.md) gave a remainder −0.131515 with a
symmetric rate bound and lost the positive contrast first at 7/30 ms/s.
In the test removing pieces only after calls and recomputing the
denominator the remainder was +0.050505 at zero tolerance, −0.059718
at ±14 ms. I knew the line values from the original calculation.
This is a post hoc question on the same tables. No thresholds in the
original analysis change.

**Can such a curve actually come from one moving point?** Test an
ideal flat surface, fixed omnidirectional receiver at depth H, straight
paths of speed c = 1450 m/s, no horizontal constraints, one point
source in the water with speed ≤ v < c, no acceleration cap. Use a
direct path and a single reflected image. Ignore other boundaries,
emission intervals, strength, beam and detectability. A curve refers
to potential delays had the point emitted continually. The observations
are still the fitted one-minute bands. This model cannot establish
that any given echo or call belongs to that source.

The hypothesis comes from a construction found before this extra test.
Use timestamps a fraction a of the way from direct to reflected
arrival. Try a=0, 1/2 and 1, each convention uniformly across all
pieces. For an admissible lag in [0,2000H/c] ms I expect the exact
bounds on increasing and decreasing delay (ms/s) to be

    up = 2000v / (c−(1−2a)v),   down = 2000v / (c+(1−2a)v).

Check necessity from changes of range. Test sufficiency by constructing
a vertical path directly above the receiver with the prescribed
clock and delay. Disallow the degenerate endpoints by repeating the
primary comparison within [1,2000H/c−1] ms, a deliberately narrower
band, and report if this costs anything. At direct arrival also
repeat with the common conservative H = 430 m obtained from the
minimum recorded site depth minus 10 m.

Use the [deployment table](https://github.com/Tenischev/whales2human/blob/8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b/experiments/gulf-fast-start/deployments.csv)
SHA-256 `3546563e0e06c66ff98c9a58d9aa6fba84fdd5a55991693ec6ebc30bc90cbedb`.
For the sole additional practice deployment apply the 685 m bottom
depth of [score.py](https://github.com/Tenischev/whales2human/blob/8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b/experiments/gulf-fast-start/score.py)
and subtract 10 m for all receivers as in
[leaving.py](https://github.com/Tenischev/whales2human/blob/8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b/experiments/gulf-fast-start/leaving.py).
These are model inputs. No site calibration.

Keep the primary 27-window statistic, all individual minutes,
±14 ms, all 73 encounters and the velocity parameter v = 2.
In each clock give the mean remainder and the least v erasing the
contrast, checking both the boundary and the preceding candidate.
If unattainable give the best remainder. For direct timestamps at
v = 2 also compute the least band radius ε in [0,14] erasing the
**renormalized selected-window-only** contrast. Use exact changes of
pair or individual band feasibility. No assertion about real errors
or hidden trajectories follows from the required tolerance.

Verify constructive witnesses by direct distances and elapsed emission
time. Independently validate the original optimum calculation at the
announced settings and immediately around the threshold. If scalar and
point-source results differ, keep both.
