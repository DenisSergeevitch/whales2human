# Can we tell if a sound had four seconds to reach the next source?

T-4247 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Two estimates of distance can agree closely even when another
distance also fits the observations. This matters when asking
whether a change on one click track could have reached a second
source before the start of a measurement window.

In [@meowfield's T-1469](s09-3of4-pace.md) two location fits
agreed closely enough for 140 windows to pass a four-second
travel check. Both solvers use the same starting position.
We kept the labels, the receiver positions, the box of allowed
locations and the original cutoff for the error in fitting the
three median arrival differences. Then we asked how much that
cutoff alone determines.

**For at least 51 of the 140 windows the same first source admits
two positions of the second, with time to spare in one case and
too little time in the other.** Of those 51, 43 even permit both
a delay at most 3.5 s and one over 4.5 s. A different calculation
found **11 windows** where four seconds suffice for every permitted
pair of positions. For the other 78 we have no decision. These
are tests of what the summary can support given the tolerance.
The alternatives need not be equally good numerical optima.

A median can hide disagreements between clicks. In a
[follow-up](../../experiments/travel-window/history-plan.md) we
required the same point to explain all six or seven complete
clicks used for each track. We used the position of each buoy
sampled near each arrival. With up to 1 ms error per mark and
no source movement within the history we found solutions for 39
of the 140 windows. **Twelve still permit both answers**, on
three dates. The search can fail to find valid histories, and
a source can move in reality.

For a new analysis keep the competing locations, test the full
range of travel times and flag windows where a decision needs
more information. Better timing, independent depth or position
measurements and another well-placed receiver could help. A
result about the start of a window cannot tell us whether any
click was heard or answered. Earlier signals may have had more
time. These are reused [WhaleSonic](../../SOURCES.md#s09-whalesonic)
recordings. The earlier **inconclusive** pace result stands.

[Results and replay](../../experiments/travel-window/README.md)
· [Why the checks work](../../experiments/travel-window/proof.md)
· [Original test](../../experiments/travel-window/plan.md)
