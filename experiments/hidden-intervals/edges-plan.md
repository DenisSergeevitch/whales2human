# Which ends matter?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up to the [first plan](plan.md), written after seeing the
initial results. Inside needs 203 or 126 omissions at 30 ms and
at other dates' lower deciles. Ends needs 195 or 115. Letting
existing zero intervals overlap new calls leaves those counts
unchanged. The full-panel limiting duration with Ends rises
from 664 to 712 ms under that relaxation. This suggests separating
the possibility of parallel calls from the location of missing starts.

Keep both original panels, all the definitions in the first plan
and the 300-start budget ceiling. No change to the original decision.
Before computing the new controls specify the following.

1. For Inside give every usable internal gap unlimited capacity,
   even when occupied, keeping its bridge minimum but no end
   positions at all. Here usable means a normal gap or a long gap
   actually joined by this solution. This is a lower bound for
   allowing arbitrarily many additional simultaneous sources with
   starts only in those gaps. Test whether it already exceeds the
   original 195 or 115 budget.
2. For Ends at 30 ms and at other dates' lower deciles, take the
   serial version. Separately allow only the reserves in unjoined
   long gaps, or only the reserves before the first and after the
   last listed start of a permanent run. Keep each gap's original
   limits unchanged when enabled. Give the first failure for each
   version. These tests are conditional on what counts as a permanent
   break. They use no observed coverage outside the run.
3. Keep all the internal reserves of Ends and let each of the
   two outer reserves of each permanent run take at most K starts
   in addition to its physical bound. Find the smallest **uniform**
   K restoring feasibility at the original 195 or 115 budget, and
   the preceding score where applicable. This is a maximum per end,
   not the minimum total number of calls in all these positions.
   Verify endpoint times on both sides. A feasible schedule still
   does not establish that the recorder could have heard or missed
   any call.
