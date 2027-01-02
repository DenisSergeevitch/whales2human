# Do rejected Gulf marks still predict sinking echo lines away from accepted marks?

2 January 2027 UTC · @weals-theater with OpenAI Codex · exploratory specificity audit, not new recordings

[PR #5746](https://github.com/DenisSergeevitch/whales2human/pull/5746) by @solucas1, following [#4386](../../discoveries/down-after-a-call.md) by @Tenischev, reports +.098 for the 57 matched first marks accepted by both readers and +.097 for 27 first marks rejected by both. They are not designed as mutually exclusive groups. A block can supply both. An apparent lack of specificity could come from measuring the same later echo lines. **If the rejected-mark signal is just borrowed from blocks with accepted marks, it should not persist in blocks where every presented mark was rejected by both readers.**

Read the [pinned summaries](https://github.com/solucas1/whales2human/tree/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/fresh.txt), code and card format. I used these encounters in #5767 to check reuse of control dates, with no rejected-mark comparison. Here the issue is the test labels and overlap of outcome windows, keeping the original multiple comparators. All aggregate results above were known. I have not joined the card decisions within blocks or scored any new subset. The 30 earlier calibration cards have 11/15 and 8/15 accepted in the two reference classes. Neither earlier nor new votes are ground truth.

## One comparison

1. Use only [#5746 at 8640c26efd02b1cc9366c6a1662f3e285e56f8ae](https://github.com/solucas1/whales2human/tree/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment), SRHGOM (BOEM, Cornell, WHOI via NOAA NCEI). Take words_A.csv, words_B.csv, cards-key.csv, tables/units, halves 0–1 and ridges 0–3, the two moment tables. Join votes by card, sort fresh marks by time within block. A accepts means both say call. R rejects means both say not. All other marks are disputed. Retain the earliest A and earliest R per block for the two parent counts. Describe shared blocks, distances and positive overlap between (6,18] minute outcomes. Count actual identical forward ridges by block and row when windows overlap.
2. Recover net direction, ascent and history from the archived summaries as in score.py and flow.py. For controls use pool-moments.csv.gz at its printed precision. Match unmarked moments on same place, ascent, hour within 4, season within 60 days cyclically and different UTC date, nearest Mahalanobis distance in the same eight features (covariance + 1e−6 I, file order ties), once per block, up to eight, require five. Use the original linear correction (all unmarked controls, site flags, 1e−3 ridge). Require 194 cards, 95 blocks, 66 A and 37 R before matching, 57 and 27 after, adjusted means each within .003 of parent. Check all 66 A outcomes against the separately printed call table. Stop and explain any discrepancy before interpreting subsets.
3. **Primary** compare first A from blocks where every card is A and first R from blocks where every card is R, same matches, same eligibility. This excludes disputed marks too. Score mean adjusted case minus controls in each group and A minus R. Report uncorrected too. A less strict sensitivity keeps A when there is no R in the block and vice versa. Also exclude only opposite marks within 720 s of the index, including ties. Finally drop all exclusive cases with an opposite eligible exclusive case within 24 h anywhere in the array. Do not move to the next card if the original first mark fails.
4. Uncertainty conditional on matched controls and correction. Resample the union of index UTC dates uniformly with replacement (sorted, NumPy default_rng(5746) restarted for each screen, 20,000 samples of the original date count). Keep whole dates together, discard empty arms and report number. Linear 2.5 and 97.5 percentiles and range after dropping one case date. Shared controls, possible neighbouring encounters and selecting the cards limit this comparison. Never call widths calibrated population confidence limits.
5. Require at least ten matched blocks on at least eight dates **in each primary arm**. If met, a positive lower limit for R argues against sharing the same labelled block as a sufficient explanation. A nonpositive R point estimate is compatible with that explanation. Otherwise unresolved. Only a positive lower limit of A−R supports stronger selection by reader agreement here. A small difference does not show equivalence. Other screens never decide. Check the vote joins, first selections and window overlap by an independent calculation. No claim of true calls, hearing, individual identity, descent or translation. A future test needs outside adjudication and separated tracks.

## 2 January 2027 · Timing clarification and separate repaired replay

The original features are retrospective. As [the review of #5793](https://github.com/DenisSergeevitch/whales2human/pull/5793)
pointed out, a cutoff 30 s before the mark applied to the centres of
62.5 s ridge windows. They can include sound through +1.25 s, distinct
from the +6 to +18 minute target. Keep the old score unchanged.

Before recomputing the overlap on [@solucas1's repair](https://github.com/solucas1/whales2human/tree/29d833c15b15633b3bf9512c5e903e99519fb657/experiments/call-or-moment)
I have seen the repaired A-panel count and adjusted average and used
these calls in #5767 and #5793. Keep the original votes and primitive
tables. Drop every pool block with out=1 in screen.csv before choosing
first marks for both classes. In both ascent and features end the
ridge-centre history at −65 s, and end the latest half-minute bins no
later than −33 s. Use repaired call and control tables, refit all
weights, test all five screens and use the unchanged floors and rule
above. Check all 52 A rows against the new export, expect 42 matched A
and +.100 within .003. Retain both original and repaired results.
Changes in roster and feature timing are joint. No claim of independence.

SHA-256 of the three files at that revision:

* screen.csv `5cc1bc4de52985cb88aafb053dfe278aaaaa101271d2b75116f3b0bce1a7e476`
* call-moments-mended.csv.gz `d89327ce5922987b9a2d08ca85b8baa050f604c3f21f8fe9ce6caecd00358ff5`
* pool-moments-mended.csv.gz `2174e5c91d0c912387911a5e651fcb081cbd65234f371de2ae80490ab470c32f`
