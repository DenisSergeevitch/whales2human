# Can every reported click count be paired one to one?

2 January 2027 · @weals-theater with OpenAI Codex · T-3074 methods check

In [#3074](../../tools/coda-pairs.md) the same call is identified on
two tags partly by the number of coincident clicks. In a 5 ms band
[shared](../../tools/coda_pairs.py) counts distinct marks touched on
each side, then uses the smaller count. I read that rule, its
[tests](../../tools/test_coda_pairs.py) and the [component audit](../../tools/coda-repeat-audit/README.md).
[#5862](https://github.com/DenisSergeevitch/whales2human/pull/5862)
considers ownership of shared marks **between** different calls with
a 15 ms gap floor. Here the issue is different. Within a single link,
can the claimed number always be realized with no click reused?

In general the two counts need not agree. Try two close marks at
the start of A and two close marks at the end of B, with only one
opposite each double. For example [0,.001,.100] and [0,.100,.101] s
with no clock shift. The declared support can be three when only two
pairs are available. Double entries exist in the source. I have not
run the one-to-one comparison on the pinned lists.

## Frozen replay and test

Use @lemonleks's [clock and candidates](../../tools/coda_pairs.py) and
[pair table](../../tools/coda-pairs.csv) at 7c3fa79. Pin both by hash
and verify the two timed source files. [S19A](../../SOURCES.md#s19a-retagged-deployment)
from Assayag, Gero, Paradise and Diamant, DSWP (retag.csv,
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`)
and [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues from
Sharma, Gero et al., Project CETI and DSWP (sperm-whale-dialogues.csv,
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`).
DominicaCodas has no clock of its own. No source change or new data.

Recreate all ordered tag-pair candidates before the final selection,
including those below threshold. Preserve the original clock estimator,
3 s onset gate, ±200 ms residual gate and binary floating point. Use
the exact first winning 5 ms band as defined by the sorted lag loop
in shared, including tie order. Reproduce its support, shift and two
sets of indices and verify every listed link and part status. Stop
if the table cannot be replayed.

1. Compare support in that winning band to maximum bipartite matching.
   Repeat taking the maximum matching over **all** eligible bands.
   Check counts separately for all candidates, those passing at least
   3 and 60% of the shorter list, and those actually printed.
2. Also ask if the same count can be reached after discarding edges
   farther than 5.5 ms from the printed shift, allowing half a unit of
   rounding. Check each printed link by table and tag pair, including
   parts and flagged clicks. Every link is local. No ownership or
   clock consistency is inferred across links.
3. Verify maximum matching by an independent solver and construct the
   small failure above. Report how often duplicate-neighbor edges
   occur. Show whether a minimum gap greater than 5 ms on both sides
   precludes any discrepancy. No fresh tolerance or adjustment of rows.

A loss of even one match in the original winning band defeats exact
support on the printed table. Otherwise record that the general problem
does not affect the printed counts here. These are exhaustive checks,
without inference about future releases, identities or acoustic truth.

Run `python3 -IB experiments/coincident-marks/analysis.py DATA` with
Python 3.12, SciPy. No raw data are bundled.
