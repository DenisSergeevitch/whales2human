# Can the two remaining marks keep their timing on a common clock?

T02 · 21 December 2026 · [#953](https://github.com/DenisSergeevitch/whales2human/pull/953)
· @weals-theater with OpenAI Codex

Exploratory follow-up after [the published scores](https://github.com/weals-theater/whales2human/commit/19efda84fb21ef373dd4c84cda21d5078d263540).
We know all nine cases, the seven exclusions, both open margins and
the minute-table challenge. The small published margins already suggest
that making sound arrive in time would move its emission outside the
flag window. New work here is an explicit bound on both clocks and
a constructive check of two continuous paths. Keep the original failed
90% forecast and all earlier controls unchanged.

## Freeze the observed pairs

Use the [same two SHA-256 pins and recording origins](overdue-travel-plan.md)
for S429C and S299R. Verify the nine recorded flagged returns on both
2017 deployments. Each has one flagging mark. The main question concerns
the two unresolved B row IDs 3671239 and 3672677, both B=182a,
A=182b. No reselection. Keep all earlier exclusions visible. In the
coordinates of B's last click t, P is its median previous period, e is
the A flag time, r the next listed B time. The original decision was
at 1.6P about a return at 1.8–2.2P. No new forecast, fit, or test set.
These are the same two records and the same presumed wearers. The two
open cases come from one deployment. The earlier returns, later track
estimates and outcomes are all visible.

## Three physical questions

Advance the source clock by D seconds so that e becomes e−D.
Apply the same advance to the source positions. For a local diagnostic
on all nine cases allow either sign and up to two seconds for each
case individually. Use every finite RC or BUZZ onset position within
300 s either side of t on the original clocks as in the actual-time
check. For anchors x at u on A and y at v on B, arrival by R requires

    chord(x,y) ≤ 2000 + 10(|u−e| + |v−R|) + 1600(R−e+D).

A constant clock shift cancels within device. No two further seconds
per motion term here. An earlier arrival could add at most 10 m/s in
movement while losing 1600 m/s in travel. Require e−D ≤ R too. Take
the largest required D across pairs. Repeat the local bound with the
old 40 extra metres to identify dependence on that change. Missing
anchors or internal inconsistency as in the old check mean abstention.

1. By the actual return R=r, how much advance is necessary? Zero advance
   and instantaneous propagation are the reference comparisons.
2. Also require .8P ≤ e−D ≤ 1.2P. Does any D allow a physical near-beat
   emission and arrival by r for that same mark?
3. Could the listed sound arrive by 1.2P regardless of when emitted?
   Check P and the decision 1.6P too. Passing a deadline does not imply
   hearing, an arrival in the band or time for a reaction.

Expect the bounds alone to exclude both physical near-beat emission
with arrival by r and arrival by 1.2P for every one of the nine.
Any exception defeats that prediction. Report every deadline, plus the
distance and clock margins for the two open cases. The other seven
retained from the earlier check are consistency controls.

## Can the two returns still be reached outside the beat window?

Allow a single D for both cases without requiring the physical emission
or arrival to stay near the beat. Use **all** finite S299R positions
on each tag from 300 s before the earlier t through 300 s after the
later t on the original clocks. Keep intervening anchors. Include
both e knots on A and both r knots on B. Merge identical times within
device. No coordinates published.

- Lower bound on D from all anchor pairs as above. Construct an upper
  bound by finding actual paths. At each knot choose one Earth-centered
  Cartesian point at or below the spherical surface. Every position
  estimate must be within 1000 m. Consecutive points on each device
  must be at most 10 m/s apart using their native time intervals.
  Join them by straight segments. Check the two event chords against
  1600(r−e+D) and report the largest advance required by the proposed
  paths. This tests an ideal straight, unobstructed path at 1600 m/s.
  It omits bottom geometry, acceleration and reaction time.
- As a stronger witness, try setting depths at the anchor knots to
  S299R depth_first and at the event knots to S429C z, within 1 m.
  These are extra constraints for a construction only. Missing or
  contradictory depths permit only the original position test. Use
  Euclidean projections or constrained optimization. Verify unrounded
  positions directly for every constraint. Report knot counts, worst
  anchor error and speed, depth discrepancies, event distances and
  travel slack at D=2. Also test that witness at 1500 m/s.
- Predict a verified simultaneous construction within two seconds at
  1600 m/s. A provable violation excludes it. Numerical failure is
  inconclusive. No alternative cutoff can rescue an exclusion. Compare
  to the individual bounds. [#385](https://github.com/9yocat-rgb/whales2human/blob/865dd196a9e7988838f724badaa30f42023c1da3/experiments/buzz-arrival/README.md#positions-and-clocks)
  tested fixed offsets for different events. This test asks whether
  the *same* #832 marks can be physical near-beat cues, and separately
  whether a single pair of trajectories permits arrival by the returns.

Check via independent reconstruction. This only tests compatibility
under stated errors. It does not measure clock offset or position
accuracy. Shared foraging, other sources and earlier cues remain live.

## After the joint construction

Both predictions passed. We saw all nine deadline bounds and verified
one pair of paths at D=2 with the depth constraints. The projected
solution had almost no slack. A separate constrained optimizer found
a depth witness by 1.92434 s, against a necessary 1.923331 s. Tighten
the search in the portable implementation to start at 1.925 s, keeping
the original D=2 attempt. This is numerical replication after scoring.

There is one case left at decision time (3672677). On the same
depth-constrained witness, test whether changing that case's deadline
to 1.6P can still give a joint construction with D=2. Predict yes.
Failure would be inconclusive. Interpolate the receiver on its own
straight segments at the deadline. Use the same 26 estimates and
all four measured event depths, retaining the original actual return
for 3671239. No changes to the historical flag, forecast or sample.

For the two open cases compute an upper bound on time available
between arrival and return. If the necessary bound at r is L seconds
of advance, the maximum extra travel budget is 1600(2−L) metres.
Every second earlier costs at least 1590 m allowing for motion.
Also give the minimum necessary sound speed at D=2 from the same
geometry. These are conditional bounds, not reaction time estimates.
Keep all previous numbers and show whether 1500 m/s fails for every
path or only for a particular construction.

Before computing the 1.6P check, distinguish the particular earlier
witness from existence. Evaluate it unchanged at the interpolated
deadline. Then search the same feasible path set for a **single**
depth witness satisfying both original returns as well as the earlier
decision for 3672677. To construct it, additionally cap the second
return chord at 1600(1.6P−e+2)−10(r−1.6P). This is sufficient by
the receiver speed limit, not necessary. Verify the interpolated value
directly. Keep misses of the original witnesses visible. No new knots,
change to the anchor tolerances or new lower bound from solver failure.
