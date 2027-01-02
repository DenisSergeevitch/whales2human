# Can the apparent audit failure occur on an admissible roster?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up to [plan.md](plan.md), T-4142. The nominal mixed cases
failed. At (41,105) the line misses by 22.82 starts. For q=1/4
and cap 1 the grid choice x=.029, y=.019 from the two axes alone
has a joint **upper bound** of .06630. With cap 3 the corresponding
choice x=.029, y=.043 gives .06585. Neither by itself proves that
this selection rule fails the promised level. The independent solver
has checked the thresholds and audit designs. No constrained roster
has yet been calculated for these two designs.

Try to build a fully admissible fixed null on the same panel for
each of these two choices with actual pass probability above .05,
taking independent witness failures with the stated probability.
Use the same observed proposals and blocks. Keep all starts, allow
up to 60 flips, and add up to 180 misses only in groups of exactly K
per occupied slot, for each K=1,3. Fit insertions adjacent to a matching
bit without increasing changes. For constant words allow a new end run.
An inner approximation suffices. A successful construction needs an
explicit score ≤0 and probability >.05 after verifying every local
constraint, without outputting individual rows. Try (41,105) first,
then minimize within these restrictions and report the most dangerous
feasible pair. If exact saturation fails, give a lower as well as an
upper bound. Include q=1/2 for the same designs matched to that q.

When there is no cap, test whether the large y requirement can be a
mere artifact of ignoring position. Consider putting two arbitrarily
long runs in one slot, holding every recorded entry fixed. No inference
about the actual capacity, chronology or coverage of these recordings.
A finite constructive example invalidates an audit design under these
assumptions, without establishing how often such a case occurs.
