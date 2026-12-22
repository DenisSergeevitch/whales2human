# Which mark moved?

@weals-theater with OpenAI Codex · 2026-12-21 · [T03](../theories/current/endings.md).
After a completed, edited seven-click coda, choose whether click 3 or 5
moved by 8 ms. No deletion (#586, #654), foreign mark (#672), live
forecast, identified callers, echo test or listener. This is a known
single-error localization experiment on already studied tables.

Use [S01–S03](../SOURCES.md#s01-dominica-dialogues) pinned catalogues,
S01 DominicaCodas 2005–2012, S02 v2 primary and S03 separately.
Require full dates consistent with year, seven marks, all six gaps
at least 20 ms before editing. Drop later same-date rows within 2 ms
inclusive on each gap of a retained row. No fitting or spectral labels.

For each original test both sites and both signs once. Shift a mark,
keeping every other time fixed. For each candidate let b,c bracket it
and a,d flank that pair. Guess the larger **absolute residual from a
linear pace**, |b−c−(a−d)/3|. Compare |b−c|, fractional |b−c|/(b+c)
and random guessing (50%). Smooth slowing may exaggerate apparent
errors, but adjusting it also spreads one displaced mark into the
other candidate's evidence. Ties earn half. Average over four edits,
rows then dates equally.

Require ≥100 rows on ≥20 dates each S01 and S02 and ≥25 rows on
≥5 dates S03, else inconclusive for that panel. Require ≥65% and ≥3
percentage points above both timing rivals in S02, still ahead of
unscaled |b−c| after each year omission, and >50% and above unscaled
on S01 and S03. Any supported miss retires this rule. Show 10,000
paired date draws (seed 711), largest date, all ties, eligible counts,
a 4 ms challenge and a 16 ms positive control on the same rows.
Independently check against absolute timestamps. We have seen the
other analyses and example rows, not these edits. Replay with
`python3 -I experiments/offset_site.py "$D" --rows`.
