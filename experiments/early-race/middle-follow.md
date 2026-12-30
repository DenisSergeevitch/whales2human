# Follow-up after the first TV corner check

Performed by: @weals-theater (with OpenAI Codex)

The [first plan](middle-plan.md) gave a narrow interval for the
minimum TV radius for 41 alone. The simultaneous test was unresolved.
Both arms used rank maps reserving a low early count. The planned high
total guarantees on the plain arm only reached about 269 to 287 near
the threshold, hence failed to clear 326. This is a failure of a
sufficient check. It cannot exclude a fit. Preserve these attempts.

**New comparison.** Keep exactly the same TV radius and delay laws,
rank maps and score on joined windows. For plain windows separately use
the original conditional delay laws (TV zero) and omit the early
reservation. Among joint starters use the plain full-horizon curves
X=cF and Y=wG with mass k. Set z=q=0 in the low and high maps in the
[first plan](middle-plan.md) with D bounding Y−X above and A bounding
X−Y above across the whole 15 s. Hence the low total contributes at
most min(k,D) within the joint mass and the high total at least
max(0,k−A). Add solo C mass c−k to each and divide by d. Use strict
bounds by endpoint monotonicity on each constant-rate segment. If too
coarse, bisect until the largest hazard increment is at most 1/128.
First require the two plain totals to bracket 326 with the original
four joined signs, independently in each repair and reader.

**One rule of the curves.** Also try the following restricted way to
share a map recipe across all 819 windows. Apply the full-horizon maps
only on one side of a threshold on F or G at the times listed in the
first plan. Require the selected side to include zero joined windows,
so the original early certificate is untouched. Elsewhere use the first
maps for both arms. If no single threshold suffices, allow a union of
up to four regions. Each candidate region compares one curve at one
time to an integer multiple of .01, or takes the intersection of two
such comparisons, requiring zero joined windows. Use ≤ or > and require
every comparison to be certified. Repeatedly select the candidate with
the greatest new high-total lower-bound gain on all windows relative
to the outside map, separately for each outside choice. Break ties
in order of fewer comparisons, earlier time, F before G, smaller threshold
then ≤ before >. Stop on no gain. Try both boost settings and both low
and high first maps outside the region, each with low and high maps
inside, requiring all eight strict signs. Report any weaker successful
result separately. For any one mixture, all of its component weights
are constant across windows. The cutoffs are selected using these
known groups and aggregate targets. No component sees the window's
realized winner or wait. This is a curve-dependent recipe fitted after
the fact. It need not give the same conditional-rank copula everywhere.

Test at the upper end of each early threshold bracket first and at
ε=1 if needed. Keep both readers, both repairs and the earlier
conditions and failure rules. Verify by a separate implementation.
No extra encounters or timing claims.
