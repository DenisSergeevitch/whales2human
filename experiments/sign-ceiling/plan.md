# Can a pilot rule out a power target before revealing the signs?

21 Dec 2026, exploratory follow-up to #998 (7e79c5b).
Known: #1035, #998 .15 conservative power, the original three unequal waits,
conditional Markov idea using singleton non-ties and 280-pair example.
No fresh observations. Before estimating log growth, test if the upper
product over all signs can have nonpositive expected log even with
absolute mean above .10. Keep .45, cutoff 20, ≥5 groups and ≥10 pairs.
Uniform .5/1 s vs uniform .129275/.546325/.9904833 s as stresses.
.20 non-ties, .25 h overhead, 1/2/4 h visits, two visits/group, .8 survival
and .6 retention, Exp(1) shared rate and Poisson counts. Check one pair
and constant group mean controls. Bound log growth with explicit
remainders, bracket critical non-tie fraction, verify independently.
Simulate at 768 h with 50,000 studies per cell, seed family 21359.
Check >0 and >.10 separately, no tuning, no claim about populations
or pilot confirmation. Verify the proposed finite conditional bound.
