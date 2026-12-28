# Can marks outside the fixed blocks remove a time break?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Additional exploratory question in [#4224](https://github.com/DenisSergeevitch/whales2human/pull/4224).**
After the [first plan](plan.md) we saw 152 interior B records and 31
interior A records across 32 clock-qualified pairs of anchors in
different blocks. Inside fixed blocks only six witnesses qualified
and none forced a second omission in a slot. We have seen those
counts and the screens, but have not yet measured bridgeability.
The earlier coverage analysis in
[#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)
suggests some absent episodes may stand apart from the recorded
ones. The counts alone cannot say whether two old blocks must join.
No re-estimation of the score in
[#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142).

I predict **at least one forced join** under the following scenario.
Zero defeats this prediction. Distinguish an impossible join using
only these witnesses from one that is optional. No claim about the
number of truly missed starts, biological grouping, hearing or roles.

## Fixed observations

Keep the first plan's inputs, calendar groups, partner selection,
eligibility, anchors and clock rules. Use just its 32 cross-block
brackets, in the original direction. Keep the primary 0.4 s path
term. Allow B recording changes as in that cross-block comparison,
conditional on the clock continuing across files. Delete all brackets
with any B recording change as a separate check. Apply the original
B witness validity, breakpoint and strictly interior positive-width
interval screens to all 152 marks. Report all exclusions. For a
further check, retain all 32 brackets but apply the first plan's
disjoint-span and zero-shift S01 checks together to the witnesses.
Drop one register encounter at a time on the primary version.

Use the same fixed A blocks. A boundary between neighboring retained
starts is movable only if they were consecutive in the full A list,
have the same REC and stand strictly more than 10 seconds apart.
Dropped rows or different REC create permanent breaks here. Count
all original boundaries, those between the included anchors and
the movable subset of each. Date edges are never candidates.
No time gap from outside a bracket enters its constraints.

## What filling a gap means

Use the original A time intervals for the qualified B starts. Allow
any distinct positions in them, in any order, with at most one B
start at a given A row. Positions equal to existing starts contribute
no new marks. Treat new marks as eligible starts when recomputing
time gaps. This is a hypothetical completion with retained roles.
No information here assigns those roles or certifies that a
new mark belongs to the same acoustic episode. Marks inside any
other raw A gap may still be placed there but cannot remove a
permanent break. No other invisible starts, deleted A rows or
altered recording IDs in this calculation.

A movable break disappears if its endpoints are connected by a
chain of starts at consecutive distances **at most 10 s**. A long
gap can contain many B records in a separate episode and still
fail that test. Also count witnesses whose entire interval lies
strictly within one movable gap and is covered by the union of
the two closed 10 s neighborhoods of its endpoints. Each of these
must add a start adjacent in time to an old block, even if it
does not bridge both.

Report sharp minimum and maximum numbers of disappearing breaks
simultaneously over all placements. Also count individual forced,
possible but optional, and impossible joins. Distinguish joint
from individual maxima. To permit reorderings use the monotonicity
of both interval endpoints in B time, with an exchange argument.
Allocate consecutive groups of the sorted marks to the consecutive
open raw A gaps by dynamic programming. Justify endpoint handling or
keep point positions separately. Track whether a gap can remain
open as well as whether forward propagation at steps of at most
10 s can close it. Check exact equality cases and two neighboring
gaps competing for the same witness on artificial lists. Cross-check
the field decisions with an independent test, retaining ties,
abstentions and failures. Give no event-level output.
