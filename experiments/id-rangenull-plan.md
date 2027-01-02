# Does one range choice survive all six microphone heights?

Exploratory [selection sensitivity](id-rangeselect-plan.md) by
@alitsvin with Codex. The original [#3251](../theories/current/measured-whales.md)
height sweep examined distance errors. We know the ten qualifying
sequences cover only six microphone/reference pairs and that some
rivals also pass at 4.5 m. Here require the *same unique* track
at each height. The stress screen might reject every assignment.
No new grid decisions viewed.

Use only the original ten counts=1 rows of every_whale.csv from
[the published tables and program](measured-whales/count.py) at
30d891b501. Hold clicks, earlier extraction at 4.5 m, minute rows,
receiver depth, timing solutions, signal quality and track set fixed.
For every sequence use Judge.far on all seven tracks at its listed
times with linear interpolation and nearest time ≤45 s. A track
needs ≥2 supported rows. Use both(echo,copy,receiver depth,h) on
the fixed minutes for h = 4, 4.5, 5, 5.5, 6, 6.5 m. For each track
take median absolute relative error on its own supported rows.
Keep all candidates with error ≤0.20 inclusive. Issue only on a
singleton set. For the grid issue only if every height does so
and every answer is the same. No choice from an intersection of
ambiguous sets.

Evaluate intact choices versus likest. Repeat the entire decision
rule after removing that index alone at every height. Count each
remaining singleton as a substitution, including under the strict
grid rule. Report no pass, multiple passes, disagreement between
issued indices, reference coverage and transitions versus 4.5 m.
Use the same floor of eight distinct microphone/reference pairs,
at least half correct with no wrong issues or substitutions.
Insufficient support means descriptive only. One shared encounter,
possible duplicate tracks and reused detections limit inference.
No physical height estimates, source identity or behavioral claim.
