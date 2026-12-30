# Can the lower and upper counts meet?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post hoc.** [Motion](motion.txt) requires at least two blocks
with a change under the main settings, while [explicit paths](separation.txt)
need at most five. With peak uncertainty 2.5 ms per arrival the
corresponding interval is zero to one. Try to close both gaps by
constructing one-caller motions with a moving source between two
moving receivers. The required proofs must use the same motion,
clock and range assumptions on both sides.

Permit any block offset with the full planned errors and no extra
cap on delay. Use one source near the first receiver throughout
(the designation is arbitrary, without a requirement to be the
same animal across blocks). Order emissions by the first recorder's
measured arrival time. Require the source to lie between receivers
on a line with distance [1,4] m to the nearer one at first arrival
and positive delay corresponding to ≥1 m. Solve with a floating
linear program, then round to rationals and independently verify
every path length, clock range, arrival ordering and motion
constraint. Count only verified examples. A failed construction
does not prove impossibility. Use the previously found two-emitter
motions elsewhere. Apply only to the first matched anchors. Report
whether examples also meet a 0.2 s cap, and repeat attempting that
cap as a constraint.
