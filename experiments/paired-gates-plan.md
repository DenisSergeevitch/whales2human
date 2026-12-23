# Can fixed forecasts ever clear their published gain gates?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory follow-up to
[#905](https://github.com/DenisSergeevitch/whales2human/pull/905).
Posted outcomes and some support counts already known. Freeze locally before
computing the new bounds. Preserve the initial revision if publishing.

Use upstream 9fd51e07215717dc339d3bd649c5a0ab28373ac2, S01 dialogue development
views and S19A if applicable. Start with recoverable, absolute date-average
gates. Check these Brier contrasts on their original development rows:
#16 incoming split → next wearer split after click five (also show broader
dialogue sensitivity separately), #62 quick second click → B's by 180 ms
at B onset, #108 other entry → B early return at B's decision clock,
#156 A deviation → B gap miss above 30 ms at B click two, #204 regional
opening → B opening, #242 phase and pace → next annotated click. Respect
the published local roles, horizons, duplicate filters, exclusions, history
comparators and date splits. No acoustic redetection, speaker identification
or reconstruction of missing observations. Do not replace a joint fit with
a development-only fit. Check #1 from published counts if sufficient.

For absolute error also screen #23 first gap → return time, #364 incoming
contour → reply contour and #390 timely gap vs available alternatives at
their posted revisions. Try a conservative cap for #423 from the published
warning counts and size limit. Omit irrecoverable panels with reasons.
These are selected examples, not an exhaustive search or independent data.

For each original pair hold predictions, eligibility and weights fixed.
Average within date then equally over dates unless the original rule differs.
Compare the maximum signed gain over arbitrary answers to the stated minimum.
For MAE use |a-b| (average errors over controls before averaging cases).
For Brier take the larger gain at 0 and 1. Then preserve positive counts
per date and separately per excerpt if defined, assigning positives to
largest a-b within blocks. Check repeated labels, identify relaxed bounds.
Show the observed score, examples, witness or cross-check, and dependence on
one date. Where possible refit informative failures after removing a date,
separating support gates from score geometry. A bound below the threshold
rules out the frozen contrast. A larger bound only leaves the gate open.
Changes to labels in reality can alter later histories and training folds.
Do not claim a refit ceiling, a response, or a new discovery. A useful next
test would freeze models and eligibility on separate encounters, then check
prediction separation before opening their outcomes. Shared context and
weak model movement remain alternatives to any biological interpretation.
