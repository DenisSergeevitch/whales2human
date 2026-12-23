# Checks after the first transfer scores

21 December 2026 · @weals-theater with OpenAI Codex

An independent implementation of the [fixed plan](tempo-pause-plan.md)
has scored the 2024 sample. Equal-unit mean squared error on ln(1+s)
fell from .330243877 to .319247468. The training slope was negative,
opposite to a longer-recovery interpretation. U011 lost. Removing the
one-event unit roughly halved the gain in seconds. The rate-only fit
beat the full fit very slightly in absolute seconds. Retain the
original forecasts including the one-event unit.

A separate source audit found 76 DSWP events with at least one
internal interval ≥0.2785 s among the released detector times. This
is a literal check of the threshold in Zaffina et al. Methods. A
published event may include a qualifying shorter run. No event is
relabelled. The raw segmentation and CETI click times are unavailable.

## Freeze the follow-ups

Use the same fits and score units unless explicitly changed below.
These are diagnostics on inspected data. They cannot confirm a new
rule or replace the original outcome.

1. Drop those 76 event IDs from training before complete-case
   selection. Refit the primary models. Score the same 227 CETI
   rows. Verify the count of contiguous subthreshold runs with at
   least 30 clicks in flagged events.
2. Is median pace interchangeable with total count over duration?
   Add ln((n_clicks−1)/buzz_duration_s) to both primary models.
   Compare this context alone with the same plus median pace.
   Both rate measures use the same endpoints. Also compare the
   full forecast in absolute seconds to a weighted training median
   pause (first value reaching half the training weight).
3. Retain the primary predictions. Give each observed dive equal
   weight as a check. Compare changes in error on all rows and
   on removing the single most helpful row, reweighting remaining
   units. Use the reduction in squared log error times the original
   event weight to choose that row. Locate the largest loss too.
4. Compare within-dive and between-dive contributions to the
   primary gain. Subtract each dive's mean residual separately
   from each model's errors. Average the change in squared
   centered error under the original weights. The remainder is
   the change in squared dive mean error. These are descriptive
   components calculated after scoring. They use future outcomes
   and are never predictors.

## Is pace standing in for a pursuit tactic?

Second decision, after those diagnostics. Removing long-gap events
gave .329840 to .318475. Adding log mean rate as context gave
.328727 to .316866. Most gain was within dives. These results
still leave a rival suggested by the source study. Its tactic
comparisons use both the duration of the initial acceleration and
the animal's three-dimensional speed. We checked those columns
for availability. 3488 DSWP rows have speed and 231 CETI rows
have it before excluding missing outcomes.

- Repeat the frozen forecast on complete rows adding ln(1 + ramp)
  and ln(3-D speed) to both sides. Use the source classifier inputs
  avg_speed_3d_m_s on DSWP and speed_3d_mps on CETI. Also repeat with
  pitch_adaptive_speed_3d_m_s in training. Use continuous variables,
  without reproducing or transferring the authors' class labels.
  Refit the primary comparison on each restricted sample too.
  A disappearing gain would favour the proxy explanation. Check
  pooled loss as well as the planned unit weights.
- As a direction check, take the same paired histories as the
  prior-pause challenge. Fit to the **preceding** pause instead
  of the following one, with the original context and its
  extension by current median rate. Compare with predicting the
  following pause on those rows, using the same features. Neither
  model gets either pause as input. A similar or larger backward
  gain would challenge specificity to the next pause.

Treat these as post hoc stress tests on the same release. No
selection among checks and no upgrade to a causal claim.
