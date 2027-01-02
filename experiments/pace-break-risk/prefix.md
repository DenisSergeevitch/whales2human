# Choose the group a bin earlier, then bound the unseen outcomes

29 Dec 2026 UTC. Exploratory follow-up to [the reciprocal analysis](reverse.md).
Its weak positive score still selected a neighbour by future survival.
Can that score survive choosing both tracks on preceding bins alone?
Same #1624 input, six reused encounters, directional and echo filters,
regularity look-ahead and limitations in [the original plan](plan.md).
No new arrivals or sound validation. No judgment on a biological null.

At row bin s=t-1, require both directions of an unordered edge.
This certifies two distinct track indices, separated on average over
t-2 and t-1, with measurable changes through t. It requires no
numeric pace at t+1. Freeze this graph for nominal issue at end t.
Count one forecast per (date,t,B). On both sides use pace at s plus
the published next change for pace at t and that next change as the
recent change. Use no later information for features or eligibility.
Repeat the same three models as before on this population. Aim to
predict abs(change to t+1) >= .10 or failure to produce a measurable
step (including change outside ±.3). If B occurs on either side
at t, use the earlier verified numeric/blank status. For an absent
B seek a row with B on either side at t+1 and use its previous
change. Failing that, a row at t+2 certifies the pace at t+1 via
current minus previous change. Reconstruct against the frozen pace
at t. Treat reconstructed magnitudes within 1e-7 of .10 as unknown.
Check consistent overlapping evidence within 1e-7, allowing blanks
for >.3 or an absent pace. Without evidence leave B unknown.

Fit on known training labels only (other dates). Score known cases.
For each unknown fix predictions, calculate squared-loss gain under
both labels, sum row minima and maxima plus known gains, divide by
all targets. Likewise bound .99 times control loss minus cue loss
to assess 1% improvement without dividing by a changing denominator.
Report per date, pooled, and deletion refits on known labels. Also
test the two extremes of all unknowns as events or all as stable,
refitting on those assignments. The bounds are only for the fixed
forecasts, with free labels, not for all refits or selection laws.
To support the extra cue require >=500 known on >=4 dates with >=30
known and both outcomes, positive 1% lower bound vs both controls,
positive slope and known gain vs main control on >=4 dates and a
positive lower gain bound on every refit omission. Failure of even
the upper bound rejects that margin, overlap is unresolved. Show
the worst known loss per date. Run python3 -I experiments/pace-break-risk/prefix.py.
