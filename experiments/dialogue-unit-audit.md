# Follow-up after scoring · 22 December 2026

The planned binary margin check left only 2 flexible groups on the first
seven dates. The second panel's apparent improvement over the additive
model (+0.0211 bits) did not beat context. This raises a sharper question.
Does the lack of room to rearrange outcomes persist for the actual **three**
bins and does rearrangement change the score difference? This is a post hoc
diagnostic on the same recordings. It cannot rescue the forecast.

* Within each REC and role order, hold counts of (A,B), (A,Y) and (B,Y).
  Enumerate the 3x3 integer counts of returns per cell consistent with those
  pairwise margins. Count groups with at least two allocations on the full
  and disjoint samples. Cross-check by detecting alternating cycles of
  occupied return / nonreturn cells.
* For the already fitted forecasts, bound the original mean log gain as
  these counts vary. Compare the least and most favorable assignments at
  the **cell count** level, not the identity of individual targets.
  To make that well-defined even with varying histories, average the
  joint-minus-separate logit difference within cell before multiplying by
  changes in counts. Equivalently, freeze every case's contextual part of
  both models and intervene only on the pair term in the loss. Do not
  refit on hypothetical responses. Report what this cannot identify.
* Audit whether the later gain survives ignoring same-day credit flags
  (quality stress test only) or moving the release margin to zero. Check
  sensitivity to a strong fixed interaction by assigning an artificial
  outcome (one but not both openings have 5+ clicks) on the real rows.
  Check class imbalance and never call that experiment power for natural
  signals. None of these calculations changes the primary verdict.

Separately give the exact extrema of frozen forecast gains even allowing
different outcomes within a cell. For k returns in that cell, assign them
to the k smallest or largest logit differences. Relax chronology and
consistency across overlapping triples. These are outer bounds on the
fixed-score exercise only, not an attainable change in behavior.

**Clarification after calculation.** The cell average can include contextual
differences between the fitted models. In the cell-mean sensitivity we keep
the contribution of within-cell deviations fixed. The phrase “only on the
pair term” above does not isolate a regression coefficient. The exact
extrema use each trial's own fitted probabilities.
