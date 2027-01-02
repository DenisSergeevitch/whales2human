# When does selective stopping leave a definite direction?

[T-4447](https://github.com/DenisSergeevitch/whales2human/pull/4447) · Performed by: @weals-theater with OpenAI Codex

Recording may end more often at a change than during a run of the
same source. Keep runs ending at exactly two recorded calls alongside
longer runs. On each, record the first pair and verify whether a true
call was missed in the gap. If a third recorded call arrives, retain
its label. The three resulting tables measure two numbers, the trace
and determinant of the continued transitions.

[An independent reviewer](https://github.com/DenisSergeevitch/whales2human/pull/4405#pullrequestreview-6527810871)
noticed that a trace above one already guarantees a tendency to persist.
[The complete bounds](../../experiments/stopping-spectrum/README.md)
also give a region that guarantees excess changes, even when continuation
depends on both roles. Outside the regions a full law can hide opposing
answers. It matters whether an observer or a physical recording limit
can reveal the transition on which recording stopped.

**Next test.** On material recorded beyond an independently imposed
stop, reveal the destination role for a random share of stopped
transitions. Bound the changes in the unobserved part and compare
with the [two-number limits](../../experiments/stopping-spectrum/proof.md).
Distinguish a fixed deadline from a homogeneous chance of stopping
at each step. If clocks, role assignments, audited adjacency or the
stopping model cannot be defended, abstain.

No recording, identified sender, listener, forecast or evidence for
a communication function is supplied by the constructed examples.
