# What can a single moving caller explain?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post hoc plan, after running the [first test](plan.md).** All
45 main blocks pass the necessary screen at radius zero. On listed
onsets one group needs 1.058331 m. These results suggest a second
question. Can actual moving trajectories fit the corrected anchors
and still force changes of caller? No counts for the following
tests have been computed.

## Necessary change without tag labels

Use exactly the retained primary links. Fix v=4.5 m/s for receivers
**and for a putative single caller**, c=1500 m/s, R=5 m and the
same primary clock uncertainty. For each pair require secure emission
order under either nearby side, then ask whether any one caller can
move between the two emissions. A direct elapsed travel time obeys
the reverse triangle inequality separately on each path. Intersect
the resulting two intervals for the elapsed emission time. No
intersection forces a change somewhere between these two emissions.
Use no direction label or assumption that a tag wearer emitted.

Report the longest chain of such ordered conflicts within a block
(count edges), number of affected blocks and groups, and fewest
link deletions removing all such conflicts within each block.
Sum the deletion counts across blocks only as counts of links.
Dropping a date with a clock skip means excluding that whole group.
Check all deletion counts independently. Repeat at doubled speed caps,
at 2.5 ms per arrival, under all admissible openings, under variable
speed with the same conditional 0.2 s delay cap as in the plan,
and with all those relaxations together plus 1000 ppm clock error.
An edge must survive **every** allowed opening choice for both
links. Report separately without the two known skip dates.

## Sufficient construction

Try to realize actual one-dimensional receiver motions and direct
emissions at their own positions. Use only the first matched pulses
in the main panel. Keep measured times exactly except for a block
offset. Then separately allow each arrival to change by at most
0.5 ms, 1 ms or 2.5 ms, no drift. Constrain absolute true delay
to 0.2 s in this construction to avoid needing distant receivers.
Retain c=1500 and v=4.5. On each link choose the source as the
receiver with earlier arrival. At the two arrival times put
receivers on opposite sides of a fixed origin at half the acoustic
path length. Interpolate linearly. Sufficient conditions and their
failure need not identify the limits of arbitrary physical paths.

Test whether these witnesses can use one single emitting receiver,
then whether they can use both. Verify all arrivals, receiver speed
limits, distinct emissions and path equations. Report counts of
successful blocks, blocks with returns and total insertions needed
in the **constructed** histories for strict alternation if emissions
can be hidden and have no minimum spacing. For reproducibility use
the midpoint of the allowed offset interval and the least feasible
nonnegative path lengths. Check also the one-emitter restriction
by asking for a constant sign of all estimated delays before
adjustment. Analyze whether nonzero source radius, unknown arrival
peaks or free missing pulses could make these histories unique.
This is a test of first anchors, with no claim that the unmodeled
clicks within each series also follow these paths.
