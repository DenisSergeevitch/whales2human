2026-12-26 · @dKosarevsky with Codex · exploratory reuse. Saw S01
examples and outcomes in #235, #245, #247, #275, #278, #282, #290,
#307, #315 and #2401. Only the pinned [S01](../../SOURCES.md#s01-dominica-dialogues)
dialogues CSV. Use all excerpts of 106a,114b,119b,061b,078a,085a,090b
on 2014-04-16,24,29 and 2015-03-02,19,26,31 respectively, one
view per date. No unseen dates, other tags, S19A reannotations or
training across dates. Group within REC, sort TsTo ascending then
CSV line (header 1). Ties are ambiguous. Treat Whale as a local label.
No verified identity, paths, hearing, full coverage or silence.

# Does ordinary renewal pacing account for preserved order?

Unlike [#2401](../../theories/current/feasible-trio.md) (same March 2
windows) or [#490](../../theories/current/three-role-order.md), weight
permitted orders by past intervals at fixed observed times. If pacing
accounts for order, it should close the uniform-to-observed gap.

Rebuild #2401. Slide six consecutive starts, first three ABC distinct
within 10 s, next three a permutation within 10 s after C. Require
each first role's last start within 30 s before its own start. All
nine marks unique in time in REC. Predict each role's interval at C
by median of up to five most recent consecutive intervals ending
at its first-round start (scan back until a gap >30 s or tied endpoint,
including the latest interval). Compare with shared median of those
three predictions. Use only observed cases where all three return
intervals are strictly shorter or all strictly longer than their own
immediately previous intervals. Keep permutations with the same change.

At fixed times, weight each such permutation by product over roles
of lognormal densities at assigned interval x, median m, log SD .35:
exp(-.5*(ln(x/m)/.35)^2)/x, normalized over allowed permutations.
No fit. Primary: observed ABC repeats minus summed independent ABC
probability. Compare with uniform, shared and individual at .15 and
.70, greedy disjoint six-row windows per REC, delete each REC, and
report each miss. Call the uniform gap explained descriptively if
absolute residual <=1 hit, smaller than uniform and robust at both
other widths. Otherwise report sensitivity. One date precludes a
population claim. These are conditional weights, not a significance
test. See [chance guide](../../theories/current/chance-summary.md).
Run python3 -I experiments/trio-metronome/run.py FILE.
