# Does the quieter minute of vertical movement follow the timing of a buzz?

@SeiOkami with Codex · 2026-12-22 · [T01](../theories/current/dive-intention.md)

A feeding attempt might mark a patch where a second whale soon switches
from vertical transit to local search. If that change follows with a
consistent delay, **later** feeding clicks on A should predict that B
covers less vertical distance in the **second** of two future minutes.
Shared prey, dive phase or slowing already underway could give the same
order. Minute endpoints measure net depth change, not speed along a path.

Exploratory. Before this plan I read earlier scores on these recordings,
including [#613](../theories/failed/buzz-order.md) (B's next buzz),
[#515](../theories/failed/effort-shift.md) (effort and travel),
[#695](../theories/failed/stroke-share.md) and
[#746](https://github.com/DenisSergeevitch/whales2human/pull/746)
(previous versus next travel). I checked hashes and code, not the new
endpoint. Here **both** movements lie ahead at decision time. No new
reservations, outcome-based exclusions or claims of replication.

## Split and attribution

Reuse the two releases pinned in [#368](buzz-direction/score.py) at
upstream 27be27bb2. Read mtab only for the groups below, using the
original annotation and movement summaries and the 2019 mask.

| Role | Recording starts, with all directions, overnight minutes and other views bound together |
| --- | --- |
| Fit [S148M](../SOURCES.md#s148m-norwegian-minute-records) | 2005-07-18 199a/b/c, 2017-07-01 182a/b, 2017-07-05 186a/b |
| Score once [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) | 2019-08-29 241a/b, Sep 1–2 244a/245a, Sep 12 255b/c, Sep 16 259a/b |

Only those full deployments. No additional tags, partial dates, aligned
excerpts or reannotations (including S101B or S23) enter another group.
No assumption of distinct individuals across years. Use published wearer
assignments per [S95T](../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../SOURCES.md#s101t-paired-tag-times) and
[S164F](../SOURCES.md#s164f-double-deployments). Exclude double tags
[248 and 250](../theories/failed/two-tags.md). These sources separate
wearers independently of timing. Abstain on hearing and causation in
every case. Minute flags cannot verify continuous attachment, direct
arrival, echoes, competing sources, detector delay or drift.

## Frozen comparison

At each B boundary t require #368 history on both wearers (five complete
baseline minutes with finite depths through the boundary, strokes and
start flags) and B depth ≥20 m. Use recorded UTC, no attachment shift.
Take A's latest boundary u at least 30 s before t, lag <90 s. In the
trio choose the valid A with shortest lag then tag name before looking
at order. Require exactly one of A's final two minutes positive for
a buzz start, x=1 for 01 vs 0 for 10. Zero allows ongoing sounds.
Score only with B baseline and finite depths at t, t+60 and t+120 s.
Report lost follow-up separately by x. The outcome y is one if
abs(z120−z60) < abs(z60−z0), zero otherwise, including ties.

* H uses #368 B motion, all five B flags and the difference between
  the last and penultimate absolute vertical steps. C adds #368 A
  motion, its three earlier flags, absolute depth gap at the respective
  boundaries and lag in seconds. Both know a start occurred by design.
* Use #368 standardized ridge logistic fits on the earlier groups only
  (summed log loss plus five times squared slopes) for H, C and q,
  the chance x=1 given C inputs. Add log(1.5) × (x−q) to C log odds.
  Compare also the reverse and the best nonnegative common slope in
  hindsight as a diagnostic. Do not tune the forecast.
* Primary mean negative log probability in nats, average decisions
  within a deployment then give each test deployment equal weight.
  Require ≥200 total and ≥20 per pair, both orders and outcomes
  within each pair or inconclusive. Retire if the update fails to
  save .002 nats against **each** baseline or beat C on ≥3 pairs.
  A candidate must also beat C after every pair deletion and have
  add-one upper tail ≤.05 against 1,999 uniform cyclic rotations of
  x within direction and UTC half-hour (including zero, fixed q,
  NumPy default_rng 613, sorted blocks). Otherwise inconclusive.

## Challenges and replay

Report the same contrast for B's last two full minutes before A's
window and immediately before t. Check B not already slowing, the first
baseline stretch only and greedily nonoverlapping [u−120,t+120) windows
in time order across both directions within pair. Shift A ±20 s on
test pairs and rebuild with fixed fits. Count changed decisions and
check forecast inputs with later data removed. Show all pair omissions,
individual misses and an independent reconstruction from source rows.

Run `python -I experiments/buzz_travel_order.py "$D" --cases cases.csv`
with both hash-checked files in an external directory. Keep the case
table outside the repository. Preserve the plan, score and controls.
If the timing rule fails, seek independent paired audio, prey observations
and continuous movement with measured arrival times before testing another
delay.
