# Can minimum spacing beat the complete distribution of unrelated endings?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#952](https://github.com/DenisSergeevitch/whales2human/pull/952)
left Single open on four Mediterranean and Galápagos transfers. Its
extension lost to all training endings in the Caribbean. We have seen
the original scores. This applies that stronger control back to all
four transfers on previously examined recordings. No scores for that
comparison seen. Timing within calls only, no recipient or evidence
of copying. Permuting either triple preserves the outcome.

Reproduce the click-four definition conditional on seven marks. Divide
gaps 1–3 and 4–6 by their respective totals. Expect a larger minimum
pair separation among the opening shares to predict exactly one
minimum among six assignments by total absolute difference. Use exact
ties. Require valid dates and six positive finite intervals plus seven
clicks where counted, two cases per day. Train separately on S01
DominicaCodas (both date separators) and S02 Pacific v2. Test on
S782M Mediterranean and S03 Galápagos excluding all calendar dates
present in either training file. Repeat Pacific fits after excluding
whole training dates with any GAL or blank location before selection.

Reproduce #952 stronger history and cue models (training scaling,
ridge 10, free intercept, clipped probabilities). Average Brier loss
equally over test dates. The deciding control pairs each test opening
with **every** eligible training ending and calculates its fraction of
unique matches per date, averaging equally across training dates.
This exploits geometry alone without the call's actual future. Also
weight individual endings equally as a sensitivity. Check all scores
and assignments independently. Report misses, dates, omission ranges,
paired 95% intervals over 9,999 date resamples (seed 44952) and controls
on the same rows. Original controls already evaluated in #952.

Keep support at 30 calls on five dates, eight of each class and eight
nonmodal cue observations per side. Retire broad superiority if the
augmented model loses or ties against history or the equal-date control
on any supported primary transfer, or has nonpositive cue slope. To
advance require all four supported, ≥1% gains with positive lower
bounds and omissions against both, winning supported repeats and
positive gains under the alternative weighting. Otherwise open.
Report uncertainty conditional on training. No multiplicity correction
or new-observation claim. The prior scores remain on record.
