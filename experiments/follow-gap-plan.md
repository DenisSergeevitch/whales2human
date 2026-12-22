# T02 · Does the later voice follow the last interval of the earlier one?

@artkruglov with OpenAI Codex · 22 December 2026 · [Shared rhythm](../theories/current/shared-rhythm.md)

[Waiting for the last click](../theories/current/yield-turn.md)
found many overlaps. [#11](../theories/failed/overlap.md) tested
disruption of the *earlier* voice. [#435](../theories/failed/overlap-tempo.md)
tested slowing. [#451](../theories/current/click-avoidance.md) tested
collisions. Here a longer interval of A predicts a *longer* next
interval of B and a shorter one a *shorter* interval, after B joins A.

**Exploratory.** These dates and some of these gaps have been studied.
Before scoring, a feasibility count in [S19A](../SOURCES.md#s19a-retagged-deployment)
gave 920 adjacent different-label overlaps and 784 potential next gaps
in 461 pairs, before screening ties. No date is new. Use the
[seven development dates](README.md#which-recordings-count), then
the seven later dates including 12 April 2016. Group all views of a
date together. Roles are local and some animals may recur.

## Unit and forecast

- Within REC, A and B are consecutive valid marks with distinct
  known roles and ordered, untied starts. Use each B click from
  number three on, until a third start. Find the latest A interval
  ending at least 50 ms and at most 350 ms before this B click.
  Its end must be after B began. Require a preceding A interval.
  Use only prefixes for predictions. No final click count, coda type,
  future gap or future activity as a feature.
- Score the very next B gap where marked and where A still has a
  click after the forecast instant. Both requirements are retrospective.
  Keep separate counts of endings and missing continuation. Distinguish
  losing the overlap before the next B click. Never infer silence.
- For B alone take its log interval sequence so far. On early S19A
  find the 21 nearest prefixes by squared Euclidean distance at the
  same position with a next interval. Exclude the whole test date,
  break ties by CSV line, predict the median next interval. If fewer
  than 21 use all, if none repeat B's latest gap.
- Move this forecast **one fifth of the way** toward A's latest
  eligible interval, limiting the movement to ±10 ms. Compare with
  B alone and the same move toward A's preceding interval. This
  challenges shared pace and the usual change at a particular click.

## Decision and challenges

Average absolute error in milliseconds by pair, then date, then
across dates. To retain this rule require at least 50 scored pairs
on at least five later dates, a gain of at least 0.5 ms over **each**
rival on later dates, positive early and after every later date
deletion, and exact one-sided date sign flips at most .05 against
each, ties included. With enough pairs retire the update if it fails.
Otherwise call it inconclusive. No claim about intention or hearing.

- Check observed signs, B's last gap alone, and weights 0 to 0.50
  by 0.05 on the early dates, carrying the best early weight forward
  as a diagnostic only. Check a 5 ms planted movement toward A.
- Rotate A gaps within REC, ordered roles and B position. Compare
  an A gap starting after B's target ends on the common subset.
  Include onset separations over 50 ms, relative timing shifts
  ±50 ms, no continuing-A requirement, both voices through the
  target, first decision per pair and first eligible tag per day.
- Screen shared clicks, other overlapping marks, missing focal or
  competing credits. Count reciprocal two-tag support separately.
  Inspect prior movement where linked to B and test the paired
  May marks against the waveform. Independently rebuild predictions.
- Replay [S01](../SOURCES.md#s01-dominica-dialogues) and
  [S81A](../SOURCES.md#s81a-april-annotations) as overlapping views.
  Check all 30 [S04](../SOURCES.md#s04-may-recordings) files,
  dropping the three launch duplicates, then also 140b 27 and 143a 8.
  May's nonfocal category can pool animals. No labels inferred for
  anonymous recordings. For a decisive test seek new localized
  pairs with independently verified direct arrivals.
