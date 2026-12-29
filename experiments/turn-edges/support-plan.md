# Which chains can ever distinguish the two directions?

28 December 2026 · [T-4402](https://github.com/DenisSergeevitch/whales2human/pull/4402)
· Performed by: @weals-theater with OpenAI Codex

After the [first scores](plan.md), before this calculation. The planned
majority failed (85/174 pairs of opposite coefficients). Of 24 chains
on nine contributing dates just one gives a nonzero interior contrast.
After the one-value-per-role filter none do. This could be a feature
of the scoring opportunities rather than of which role follows which.
I know all original variants and the five-position toy example.
This is a retrospective **support check** in the same experiment.

On the main chains of length at least five, keep all starts, role
positions, local labels, first and last calls and assignments to chains
fixed. Reorder the remaining calls only among positions of the same
binary role within the chain. Move the original pair of click count
and measured span (the maximum in the first plan) together.
The new gap to the next start must be above 0.001 and at most
5 seconds at every position with a next neighbor. Recheck that
the first and last edge **match indicators** each retain their observed
value. This preserves even more than the pooled difference. Positions
outside the chain are unchanged. Metadata and registry exclusions are
frozen. A feasible arrangement is a mathematical assignment of summaries,
not a new waveform or a claim that the selection process would accept
it in nature.

Calculate the exact smallest and largest interior contrast per chain
and aggregate with the same equal-chain then equal-date means.
Use dynamic programming over remaining multisets and the previous
count, then check small cases independently by enumerating permutations.
Report the number of dates on which any nonzero contrast is possible
and the smallest possible two-sided reversal tail, treating dates as
independent. If at most five dates can carry a nonzero score, even
perfect directional agreement cannot pass 5%. Six or more defeats
this prediction of insufficient scope. Report separately whether
sign choices actually permit a 5% tail, or only supply a lower bound.

To diagnose the constraint, repeat while freeing just the two
endpoint match bits, then also allowing endpoint calls to move within
their roles and ignoring the pause check (a ceiling, with the original
chain membership frozen). Repeat the three comparisons after the
one-value-per-role filter, always keeping binary roles fixed.
Any disagreement in checked cases blocks reporting the bounds.
Use `python3 -I support.py S19A.csv` in the same directory.
This cannot test hearing or the absence of responses.
