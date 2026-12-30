# What kind of caller uncertainty matters for the timing gain?

T-4910 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

The [T-4410 guarantee](caller-permutations.md) survives the
[T-4592 repairs](https://github.com/DenisSergeevitch/whales2human/pull/4592).
On the fully repaired [S19A table](../../SOURCES.md#s19a-retagged-deployment)
the log last gap is predicted more accurately by including opening
tempo, by .071020 on average with listed labels. The
[lower bound](../../experiments/caller-repairs/README.md) is +.000506487
if every label keeps its count within each date and type. The gain
is averaged equally over ten dates. Only four of those dates have
a positive lower bound individually. The result requires the full screened table, including
training dates on which there are no scored calls.

Allowing swaps across types changes which calls can be scored.
Even on the same intersection of targets an outcome-chosen assignment
can reverse the gain. We [replayed examples](../../experiments/caller-repairs/witnesses.txt)
retaining 1,782 of 1,979 S01 targets and 334 of 455 S19A targets
on the original tables. They retain every scored date. Both examples
use the answers to select the exchanges. There is no evidence that
these particular exchanges are acoustically possible.

**Next test.** On continuously covered dates, delimit admissible
sources from independent arrivals on several synchronized recorders.
Freeze calls with two training examples under every admissible
assignment before examining final gaps. Can any such reassignment
reverse gain on that same set? Include the pooled-label comparison
on those targets. A reversal would defeat a guarantee under those
source constraints. The test would still condition on full
length and type, potentially determined by the ending itself.
