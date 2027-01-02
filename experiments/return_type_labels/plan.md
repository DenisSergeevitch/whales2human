# [NEW] Does return-to-type survive S19A label disagreement?

Plan frozen before scoring. Owner @SeiOkami; Codex contribution is the method and independent recount. Closest current work is #1893, which tests motion against vowel-label agreement and does not test type-return sequences. #1923 concerns recording rank; it motivates local nulls and date/recording-weighted summaries. All S19A encounters are previously used; this is exploratory reanalysis, not replication. The first two source rows were incidentally seen during a schema check; no sequence outcome was computed.

## Question and rival

Does a whale's type sequence return to its initial type after one intervening different type more often than expected from the two labelers' own type frequencies and disagreement rate? The candidate pattern is ABA (first and third labels equal, middle differs). The rival is category rarity plus labeler disagreement: apparent returns arise from marginal label frequencies or vanish when the two annotations agree.

## Input and mapping

Use only the Assayag et al. S19A retag CSV at release commit `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93` (pinned by the source ledger); expected SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Primary labeler A is `guy_coda_type`; labeler B is `decision_tree_coda_type`. A type is the literal UTF-8 cell after trimming surrounding whitespace; do not merge, remap or recode categories. A row agrees only when both nonblank strings are exactly equal. A row with either label blank is missing and breaks the run. Do not redistribute rows or labels; source terms have no separate dataset license, so publish derived summaries only.

## Sequence, unit and denominator

A sequence is within one `(Tag, Date, REC, Whale)` stream; `Whale` is the local role within a recording, not cross-recording identity. Order valid rows by numeric `TsTo` (seconds from the recording start); `codaNUM2018` is a row/catalogue key, never the clock. Exclude rows missing any grouping key, numeric `TsTo` or positive `Duration`. Equal `TsTo` rows are all excluded and split the run. An overlap (`next TsTo < prior TsTo + prior Duration`) splits the run. A missing label splits the run. No maximum inter-coda gap is imposed. Within each remaining run, use every overlapping three-consecutive-coda window exactly once. Denominator is the number of eligible windows with both labeler fields nonblank; report exclusions, run/window counts, unique recordings and dates.

For each window, calculate ABA independently for A and B. Classify a window as unanimous only if A and B agree on all three rows; otherwise it is discordant. Report each labeler's observed ABA rate and count in unanimous and discordant windows, the annotators' ABA-outcome disagreement count, and date/recording breakdowns.

## Chance control and decision

Within each `(Tag, Date, REC, Whale)` valid run, jointly permute the observed `(A label, B label)` row-pairs, preserving the exact joint pair frequencies and each labeler's marginal type frequencies while breaking temporal order. Use 9,999 permutations with fixed seed `20261223`; recompute all overlapping windows, unanimous/discordant status and ABA rates each draw. For each labeler and stratum, report observed rate, null mean, 2.5th–97.5th percentile interval and one-sided randomization p `(1 + draws >= observed)/10,000`. Report equal-date mean excess and leave-one-date-out range; dates, not windows, are the uncertainty units. A return pattern is supported only if both labelers' unanimous-window rates exceed their own null 97.5th percentile, unanimous-window excess is positive on at least two thirds of dates that each contribute at least five unanimous windows, and no single date contributes over half of pooled unanimous-window excess. It fails this test if both unanimous-window rates lie inside their null intervals or any apparent pooled excess is confined to discordant windows; otherwise it is inconclusive. These criteria test serial return structure, not communication or biological replication.

## Replay and checks

Input provenance: source ledger S19A entry, pinned upstream revision above and the expected SHA-256 above. Main replay, once implemented: `python -I experiments/return_type_labels/analyze.py "$S19A_CSV"`. Independent direct recount: `python -I experiments/return_type_labels/check.py "$S19A_CSV"`; the checker will separately parse fields and enumerate windows, then reproduce the decisive observed and permutation counts using the same seed and definitions. Expected output is the input hash, exclusion/run/window counts, labeler/stratum ABA counts, all 9,999 null summaries, date-level table and leave-one-date-out values. No outcomes have been viewed or computed for this question. Stop without a claim if paired labels or chronology cannot support the stated strata, or if terms prohibit derived summaries.

## Dated data-cleaning note · 2026-12-23

The source `Date` field mixes Hebrew and numeric month strings (for example, `02-מרץ-2015` and `02-03-2015`). A first raw-string run was exploratory and revealed 18 literal date strings; that split can fragment sequence groups and misstate date-level summaries. Before the corrected score, normalize only the Hebrew month token in `DD-month-YYYY` to its numeric equivalent (`מרץ` → `03`, `מאי` → `05`), leaving day and year unchanged; then use normalized `DD-MM-YYYY` in the existing `(Tag, Date, REC, Whale)` key and all date-level grouping. The primary type, ABA, run breaks, permutation, seed, strata and decision criteria are unchanged. Preserve the raw-string run as a failed data-cleaning version and do not use it in the final result.
