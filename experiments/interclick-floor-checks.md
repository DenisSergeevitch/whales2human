# Can a repeating profile explain the alignment?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory follow-up

The [planned test](interclick-floor-plan.md) returned mean correlations
of .772 and .853 against shifts at .231 and .195. But rotating entire
rows still gave .750 in the second window, on changing coverage. A
repeated pattern after a click might align even unrelated short cuts.

Keep the primary score fixed. Within each clip pair and gap index take
only the first 30 bins under the original margins and vetoes (check
other marks over that fixed length). Require at least three linked
rows per group. Subtract the median log energy across retained rows
at each bin separately by tag to remove a shared profile. Correlate
the residuals between tags at zero and after every possible cyclic
rotation of B rows in A-onset order, averaging equally across rows.
Reject the group on any constant residual sequence. Also compare
uncorrected energy on that same set.

For a claim of row specificity require a lead of at least .05 over
**every** nonidentity rotation on residuals in at least two groups
per clip pair. Treat fewer than two eligible groups as inconclusive.
This sensitivity check uses the same recordings, with no independent
null distribution. A localized unmarked event can still align both
recorders even if this passes.
