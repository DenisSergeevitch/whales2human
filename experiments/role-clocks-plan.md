# Do recent role repeats still help when both pauses are known?

Pre-score local plan, 22 December 2026. Exploratory T02 follow-up to
[@kolascoco #1246](https://github.com/DenisSergeevitch/whales2human/pull/1246)
at 8928c1c76dcb325bf543c8856604df29993577a7. The published counts, date
scores and interaction gain of about .0031 are known. The two-clock
comparison has not been scored here. No new encounter is reserved.

## Question and rival

At the marked start X following three non-overlapping marks A, B, C,
predict whether X has a different local role than C. This conditions on
X's start and retrospective quality filters. It does not predict whether
or when X starts or assign a listener. Does letting the effects of three
gaps vary with B and C being the same role still reduce squared error
once we know time since each candidate's last annotated ending? Different
return schedules and a nonlinear dependence on the latest pause alone
could mimic such an interaction.

## Cohort

Rebuild #1246 from [S19A](../SOURCES.md#s19a-retagged-deployment) with
the repository's [derived screens](galapagos-ocean/extensions/DOMINICA.md).
Match the 970 eligible starts and reproduce the parent losses first.
Within tag and REC break at >10 s between starts or any rejected mark
(ties, missing role, motion screen, dual credit, click/interval or
duration failure in parent order). Require A, B and C to finish by the
next start in each case. Use no provided pair or history fields.

Primary sample: exactly two distinct prior labels since this segment
began, no earlier mark still running at X. Count exclusions in order.
Use the last start for each label and its reconstructed last click.
Never require X to have one of those two labels. Count a third as a
switch and report it separately. The candidate set and predictors use
only prior marks and X's onset, not X's eventual label or length.
The parent eligibility rules do inspect the target retrospectively.

All views on each of 2014-04-16, 04-24, 04-29, 2015-03-02, 03-19,
03-26, 03-31, 04-01, 04-07, 04-10, 2016-04-12, 04-24, 05-12 and
05-13 stay in one fold per date, including recordings reused by S01
and S06. No new dates, identified recipients, audio checks, synchronized
paths or claims of silence. Compare only annotated starts.

## Frozen contrasts

Use #1246 standardization, equal training date weights, ridge .05,
clipping and leave-one-date-out Brier loss, averaged equally by test
date. Refit on each subset. Let A0 be the parent's additive model
(history, log1p current and prior pauses, log final within-C interval),
I the three gap terms multiplied by the same-role indicator for B,C.

1. Reproduce the original interaction on all starts and on the primary
   subset. Test the nonlinear alternative on both sets by adding
   exp(-u), with u in seconds from C's end to X (model U).
2. On the primary subset add log1p(v), exp(-v) to U, v seconds from the
   other role's last end to X (model V). Compare U vs V and V vs V+I.
   **Primary** gain is loss(V) minus loss(V+I). Also show U vs U+I
   so selection, curve shape and second-clock adjustment stay separate.
   Fixed one-second scale. No search.
3. Offline alignment control: rotate v by one eligible row within each
   segment and B,C repeat stratum, wrapping the last to the first.
   Leave singletons fixed. Refit this placebo V and compare with real V.
   The shifted feature may come from later in the segment. It is not a
   usable predictor or a randomization p-value.
4. Check the primary contrast with one view per date (most original
   S19A rows, tag name breaking ties), and by removing the largest
   primary date entirely and refitting. Report per-date scores, sign
   counts, fixed-score delete-one-date ranges, a date-resampling 95%
   percentile interval for the mean primary gain (10,000 resamples,
   seed 1246, no refit) and row locators for the worst misses.

With fewer than six scored dates or either class absent, abstain.
Otherwise call a gain consistent only if positive on average, positive
on a strict majority of dates and positive under each single date-score
deletion, as in #1246. The primary prediction fails if it misses this
rule. If the original interaction already fails on the subset, do not
credit its loss to recovery adjustment. Require a consistent gain over
both U and the rotated control to favor actual second-clock alignment.
Sensitivity reversals weaken interpretation. This is a fixed predictive
comparison on reused labels, not a significance or causal test.

Run from repository root with Python 3.11 or newer:

```sh
python3 -I experiments/role_clocks.py "$D/retagged.csv"
```

Check the primary count and score with a separate calculation. Preserve
failures. Only row locators or aggregates may be shared.
