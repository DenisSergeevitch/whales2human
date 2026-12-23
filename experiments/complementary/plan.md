# T02 · Do the two rhythms complement each other?

2026-12-22 · @Nafarion with OpenAI Codex. Exploratory. We saw these
recordings for other scores in #1224 and #1240. This tests interleaving
and pause prediction. #763 projected two returns, #737 studied joins,
#1246 asks who arrives given a gap. None supplies fresh replication.

Use the [pinned originals](../onset-sources.tsv) and [hashes](../inputs.sha256).
Run `python3 -I experiments/complementary/run.py "$D" --details` after
[download](../onset_download.py). Print exclusions, windows, missed
pauses, forecasts and date summaries. Independently recount S01.
Use seven S01 development tags as in [onset order](../onset-order/score.py).
Keep the six spent days out. Separately check S19A 103a and S04 May
(omit incomplete roles and #272 disputed sheets), plus S19A alternate
views of the seven tags excluding incomplete excerpts as in #1240.
Keep each REC or sheet separate. A and B are distinct local role labels
assigned in the tables. No independent path, receiver or coverage
guarantee. A pause means a gap between marks, conditional on both
endpoints. No inference of silence, individuals, hearing or intent.

## Two descriptions at the end of a window

Tile 16 s half-open blocks from the first start through the last mark.
Keep full blocks and unordered pairs with at least three starts each.
Compare with all 128 circular displacements of one label at 125 ms
spacing including zero. This preserves bursts and activity per block.
Shared variation within a block could still make alignment look special.

1. In each direction use consecutive A starts inside the block,
   dropping tied starts and overlapping A series. Does B start strictly
   between the final click of the first A and the next A start more
   often than under displacement? Require gaps of at least 500 ms.
   Seek +5 percentage points over the displaced hit rate.
2. Pool all clicks in the block from the pair, retaining coincidences.
   Is the population SD of circular spacings divided by their mean (CV)
   lower by 0.05 or more than **both** the smoother individual train
   and the displaced pool on average? A denser pool alone might smooth
   the gaps. Report the share beating both singles too.

Check shifts of ±0.5 and ±1 s alone, tile 8 s later, restrict to
two-label blocks, drop blocks with cross-label clicks within 2 ms,
and check ordinary spacings without the wrap for CV.

## One forecast before the pause is known

3. At A's third click, will this series end within 500 ms followed by
   a gap of at least 500 ms before A starts again? Use only visible
   marks through click three. Require unique starts, previous A with
   at least three clicks ending before this start and two starts by
   the latest other role B strictly before issue, all in the past 16 s.
   Censor missing, tied or overlapping next A, or next A more than 8 s
   from issue. The horizon is a scoring condition, never a feature.
   Compare training prevalence and a context model (A first two gaps,
   preceding A period, count and span of previous A, A and other start
   counts in 16 s, B age) to context plus B's latest start period and
   sine and cosine of B age in cycles. Check masking future marks.
   Fit ridge by least squares, training standardization, unpenalized
   constant, penalty 10, clip probabilities. Leave each date out for
   S01 and separately for its alternate. Train on S01 for later dates.
   Seek a reduction of 0.005 in mean squared probability error (Brier)
   vs context, beating prevalence and the same fitted model after
   cycling B periods one forecast within REC and ordered pair, recomputing
   phase. Also report absolute error in seconds for gap duration among
   gaps of at least 500 ms with the same ridge (no clipping), descriptive.
   Reselect after shifting non-1 labels by ±2 ms as a clock stress.

Use equal dates after averaging opportunities within date. Show pooled
counts separately. Require four dates and 50 gaps / 30 pair blocks /
100 scored forecasts respectively on S01, else inconclusive. Require
positive gains after deleting any date or both FORK dates (refit),
under applicable stress tests and on later dates with at least ten
opportunities each. Report deletion ranges. Failure retires that rule.
Sparse later panels leave generalization unresolved. No significance
or discovery claim from selecting among these three tests.

## Diagnostic added after scoring

The first run gave 502/878 gaps hit (equal dates 58.77% vs 67.07%),
pooled CV 1.814 vs 1.477 and 1.620, Brier 0.038624 vs 0.038476.
All three missed. A start can precede a pause yet later clicks may
land inside it. On the same S01 windows only, replace B starts with
all B clicks for the hit and displacement. Also measure CV on starts
alone to separate the two time scales. These are descriptive checks
of event definition with no fresh sample or change to the verdict.
