# How far can the two timing corrections move?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up after the [initial test](plan.md). The .30 exclusion failed, and the maximum compatible fraction was about .388 on both panels at ±1 ms per stamp and a common 0–50 ms latency. The original timing boxes already extended to ±10 ms. This extension asks whether the assumed **dependence** between the two errors matters on the scale of a tag-to-head path. It leaves the original test and all its outcomes in place. The algebra of the bounds below was worked out while writing the plan, before scoring these scenarios.

## Physical scenarios

Use the [same views and restricted screen](plan.md#recordings-and-selection). Follow the order of magnitude of [@ZabelinK's direct-path check](../../theories/current/prefix-tracks.md), using straight paths at one constant speed c ≥ 1,450 m/s and point speeds up to v = 10 m/s. Here apply a distance limit R to both the ear-to-recorder and emission-point-to-recorder separations on B at the same instant, in metres. Take R = 0, 5, 15, 20. These are conditional stress scales requiring physical validation. We have no measured attachment geometry or propagation speed at these events. Allow another a = 2 ms independently on every timestamp for marking and other residual errors. [The S19A audio check](../../theories/current/caller-audio.md) describes jumps of around this scale between pulse peaks in a small check. It supplies no bound for this panel. Larger mistakes, delayed reflections and missing direct paths remain possible.

Let H = R/(1450−v) seconds, converted to ms in computations. The difference g between the arrival at B's ear and at the recorder lies in [−H,H]. The travel time h of B's emission to the recorder lies in [0,H]. Derive these using relative motion during the difference in arrival times. Thus the offset u = g + h to **subtract** from the B-minus-A difference lies in [−H,2H] at each click. There is no second subtraction for travel from the other animal to the tag.

Compare three bounds on |u₂−u₁| within each pair. The frozen-offset scenario sets this change to zero. The opposite extreme allows 3H. In between, use a conservative direct-path bound from motion. With x and y the two recorded first intervals, X = x + 2a, Y = y + 2a, the two emissions of A are at most (1450+v)X/(1450−v) apart in time. Bound the changes in the three path lengths by the sum of endpoint movements. In matching time units use

    K = min(3H, (v/1450) [2 (1450+v) X/(1450−v) + 2X + 2Y + 3H]).

Check this expression independently. Keep only the nominal pairs whose d, x−d, x and y all exceed 2a + 2H, the same conservative panel for all three models at each R. This places a stricter margin than needed on some differences. Within a panel the retained annotations stay fixed. For any compatible correction, independently varying offsets inside these bounds is an outer description of possible tracks. A feasible set in the box need not come from a trajectory.

## Comparison and checks

Derive sharp limits for the specified offset boxes by optimizing over u₁,u₂ and residual timestamp errors. Compare the minimum exceptions for b = .30, .50, 1, and the upper bounds on compulsory b with unknown common or independently variable t in [0,50] and [0,100] ms on each panel. Use exact arithmetic as before. Report sample sizes, date counts and at R = 15 the leave-one-date-out ranges on the middle model. I expect allowing the two corrections to change independently to admit a larger common fraction than the motion limit in at least one R = 15 comparison. Equality would leave that prediction unsupported. Report the other scenarios regardless. Check the optimization by enumerating the vertices of the offset polygon and testing the projected schedule constraints, including zero width and complete copying. Recheck that preserving x and y in memory does not change the first summaries.

The original universal-rule test remains primary. This extension is a sensitivity analysis on reused views. Neither fitted latency nor actual sensory precision or a biological response rate can be learned this way.
