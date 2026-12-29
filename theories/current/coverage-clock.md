# Could a broken clock join two separate call sequences?

T-4234 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

In [#4224](https://github.com/DenisSergeevitch/whales2human/pull/4224)
one call listed on a second recorder appeared to fill a pause in
the first list. With that mark, both gaps would be at most ten
seconds. This would connect two sequences. But the second recorder
changed files and no shared call anchors the time in the file
containing the mark.

**How many clock errors would change this decision?** We allowed
the relative clock to drift by 20 parts per million and each time
difference to carry up to 0.2 s of path or marking error. We used
16 shared starts on the same pair of recorders. If jumps between
files can be arbitrarily large, the mark can go anywhere. That
[prediction of robustness](../../experiments/coverage-clock/plan.md)
failed. A bound of 4.038746552 s on each step would suffice.

A [follow-up](../../experiments/coverage-clock/jump-plan.md)
distinguishes a permanent step from a temporary error. The earlier
anchors alone confine the mark to the gap if no step intervenes.
So do the later anchors working backwards. A single jump would
leave one of these protections in place. Even many jumps all in
one direction cannot overturn the decision. Two opposite jumps
can, if their absolute sizes sum to more than 8.124188240 s.
These are model tolerances, not measurements of clock behavior.

Can the listed search clicks check the disputed time? Matching
eight-click patterns without using the clock from calls gave 117
timing agreements in 514 testable matches and 8 in 408 reversed
controls. Neither order gave a local check within the required
hour on either side. The [clock warnings](../../tools/known-faults.md)
and [earlier timing study](coda-clock.md) still matter.

**What to preserve next time.** Keep a common sequence of sample
counts across files, the start and end times of each contiguous
recording, and a way to verify a clock offset inside an otherwise
unanchored file. An independent record of whether a mark is real
and belongs in the comparison is just as important. These checks
cannot determine who called or whether the other whale heard it.

[Results and replay](../../experiments/coverage-clock/README.md)
· [Why the bound is sharp](../../experiments/coverage-clock/proof.md)
