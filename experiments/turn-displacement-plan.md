# Does a return call undo a shift in the timing of two turns?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

A wearer P gives way to another role A and returns as B.
Measure the two waits from the start, second, penultimate or
last click of P and A to the next onset. At B onset let d
be the second wait minus the first, in seconds. A late return
could make up time within B. Shared tempo may explain the
same pattern. Unlike [#1007](https://github.com/DenisSergeevitch/whales2human/pull/1007)
the answer changes if B shifts in time without changing shape.

For each origin use four landmarks, the second, third,
penultimate or last click. Write p,a,b for time from the
respective onset to that landmark. Score the reduction in
absolute displacement |d| − |d+b−p|. Repeating P gives zero.
If A already differs from P in the compensating direction,
expect a larger reduction. Add −sign(d) × (a−p), with zero
at ties. Primary last origin and last landmark, plus 15 related
predictions. Count strictly positive gains as a diagnostic.

Reuse #1007 S19A and S04 local-role triples, same disputed
sheets, assignment and 10 ms minimum gap, 50 ms end clearance,
adjacent starts within 30 s. All dates previously examined.
Compare #1007 first 14 predictors plus both waits, d, |d|,
sign(d), a and p against that history plus the cue. This
interaction adds no raw observation. Other controls are zero,
training median, using a for b, and averaging loss over every
other cue that day. Cap all predictions at |d|. Ridge 10,
free intercept and training population scaling. Absolute errors
in seconds. Withhold each earlier date in turn. Fit all earlier
dates for each May day. Equal test dates.

Require 30 cases on five jointly varying dates with eight
nonmodal cue and answer values each earlier and ten cases
with both variables varying on each May day. Fail on any
supported panel with nonpositive mean slope or no gain over any
control. Require ≥1% lower loss than every control everywhere,
positive earlier date omissions and 95% lower bounds (9,999
fixed-loss date draws, seed 4901), plus gains over history after
#1007 disjoint selection everywhere. Otherwise open. Independently
check selection and losses, retain misses. Conditional on
recorded roles and eventual minimum length. No audibility claim.
