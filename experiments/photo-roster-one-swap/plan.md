# T-2353 · Can one changed photo ID reverse a pulse-based name cue?

@SeiOkami with Codex · 2026-12-29 · Exploratory registration

An acoustic name cue is more useful for tracking potential listeners if a partly observed roster cannot turn a correct label into a wrong one. Can removing one documented name and adding one historically enrolled but undocumented name reverse a correct singleton at the same roster size? Acoustic separation predicts no direct reversal. A plausible rival omitted from the photos could make a reversal possible. A singleton names a catalogue label at the end of an offline deployment query. This study has no verified emitter, recipient, response, or prediction horizon.

The parent [T-2353 review](https://github.com/DenisSergeevitch/whales2human/pull/3470) reports four correct and zero wrong same-day singletons in its 128-pulse panel. Its [photo audit](../id-sourcephotos.md) permuted whole days or deleted one name. The registered substitution changes composition while holding the number of observed gallery names fixed. We have read the published aggregate outcomes, including the broader panel, and reuse the same 2014–2016 deployment dates. All views on a date stay together. No encounters are held out.

## Inputs and fixed comparison

Read these two Git blobs under `experiments/` from `17a427defdd6b1d084c02b253203027dbef7eb91`. Check SHA-256 on bytes:

- `id-sourcefrontier-distances.csv` · `3bb3931e3af8849d4e31767d6bd50b0d1089ae0e2456c74c2213318e5f2291e4`
- `id-sourcephotos-decisions.csv` · `d4b7deba5af14a2bd5c9220a17c2e3ee0adaa228493dffbddbed644233cc92fe`

These [#3470 derivatives](../../SOURCES.md#use-log) combine S01, S19A, S58B and S1663B. Use the decisions file's full-mode entries to enumerate date and tag queries, including empty galleries. Use distance rows from the original batch only. A name qualifies at distance ≤0.10 ms, using exact decimal values. Require each photo distance to match its full counterpart and reconstruct full and photo gallery sizes and singleton classifications against the decisions file. Stop on discrepancies. Exclude query tag `sw106a` from all panels. The stored distances cannot be recomputed after discarding its late records. Repeat after excluding label 5720 both as query label and from all candidate sets, to remove its reference contribution from the diagnostic. Assume the parent's earlier-date medians and deployment grouping. No clock order, hearing, or event-level source inference is used.

## Substitution and decision

Score the original 128+ valid-pulse panel first, with 16+ as nested sensitivity, including empty and multiple outcomes. In each panel and date, union all retained queries' photo galleries as P and their full galleries as F. Enumerate every ordered removal from P and insertion from F minus P, once per date. Apply that single substitution across all retained queries on that date, intersecting the modified roster with each query's unchanged compatible full-gallery set. First verify that applying P without substitution reproduces each original photo set. Membership in F indicates availability of a historical reference. Presence, proximity, and detectability on that date are unverified.

Compare each changed decision with its own unswapped decision. Count eligible queries and dates, each baseline outcome (correct singleton, wrong singleton, multiple, empty), and the swaps and distinct baseline-correct queries producing a wrong singleton. Also count correct-to-empty and correct-to-multiple transitions, and show the ungated counts. Report date support and recompute after each date deletion. One correct-to-wrong example refutes single-substitution stability for the tested panel. Zero reversals support only this finite check, and zero testable correct queries leaves it unresolved. The swaps are possibilities, with no estimated probabilities.

Replay with `python -I experiments/photo-roster-one-swap/score.py` and independently verify the transition totals from compatible and admitted set intersections with `python -I experiments/photo-roster-one-swap/check.py`. Publish aggregates only.
