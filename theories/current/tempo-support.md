# T-3810 · Most of the fall in tempo agreement precedes any change of speed ranks

[#3810](https://github.com/DenisSergeevitch/whales2human/pull/3810) ·
27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [First plan](https://github.com/weals-theater/whales2human/blob/df8947c6f78ad669939ef2bc66925f4448770987/experiments/tempo-support/plan.md)
· [Calculation and replay](../../experiments/tempo-support/README.md)

When two forms of coda ranked the same two recordings by duration,
they agreed **64.35%** of the time with each date counting equally
([T-1882](file-tempo.md)). After keeping clean, confidently labelled
calls @lebedevilya found **52.10%** ([T-3185](file-tempo-contamination-audit.md)).
That misses the original 55% target. **Keep the old durations and
the old ranks. Just ask which comparisons the filter still permits.
Agreement is already down to 55.69%.** Lost comparisons and changes
to their weight account for 8.66 of the 12.25 percentage points.

This is an exploratory result on the same Mediterranean recordings.
It qualifies our reading of T-1882. The 64% belongs to a particular
choice of dates and comparisons. It cannot by itself support a
general tempo shift across forms.

## What changes when the filter is applied?

Use an unordered pair of files on the same date, area and group.
Choose two forms in both files, each defined by its published type
and click count. Sum the intervals in each coda, then compare the
file medians separately for each form. Count one when the same file
is faster for both forms, zero when they disagree and half for a tie.
First average across forms per file pair, then across pairs on a date,
then across dates. A small visit can matter as much as a large one.

Starting from 5,290 eligible calls, the two original analyses drop
38 in exact repeat groups. Requiring `codacontam` clean and
`codamax ≥ 0.80` leaves 3,476 of 5,252. We reproduce the counts,
date and pooled scores for [all eight comparisons of T-3185](file-tempo-contamination-audit.md#main-audit-results).
Its permutation tests answer a different question. We did not rerun them.

| Scores in order | Dates | File pairs | Comparisons | Equal dates | Pooled |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · All, original ranks | 57 | 308 | 1,153 | 64.35% | 53.51% |
| B · Surviving comparisons, original ranks | 41 | 161 | 422 | 55.69% | 53.08% |
| C · Same comparisons, random removal to the actual counts | 41 | 161 | 422 | 52.00% | 53.33% |
| D · Same comparisons, actual calls retained | 41 | 161 | 422 | 52.10% | 55.69% |

- **Lost comparisons and weights (A to B).** Restricting the old
  scores to the 41 remaining dates gives 56.94%. The 16 lost dates
  averaged 83.33%. Retaining just the surviving file pairs gives
  57.17%, then keeping only the shared forms still available gives
  55.69%. Weights are recalculated at every step. The division
  between these steps depends on their order.
- **Less information per median (B to C).** Randomly choose within
  each file and form as many calls as survived there. Every retained
  comparison and weight stays fixed. Exact expectation gives a further
  fall of 3.70 points. The standard deviation under this removal rule
  is 2.52 points, allowing for repeated use of the same calls.
- **Which particular calls survived (C to D).** On these weights
  the extra change is a rise of 0.10 point. Yet 44 scores improve,
  33 worsen and 345 stay the same. These changes can offset one
  another. On 31 July 2004 forms 41 and 52 in files 11 and 12 change
  from disagreement to agreement. The medians for form 52 in seconds
  move from 0.6665 and 0.6655 to 0.6665 and 0.672. The other form
  continues to rank file 11 faster.

The [earlier control by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3185#issuecomment-8095428863)
matched the **total in each file**. Its mean was 59.4% and only
2.6% of draws were at or below 52.10%. That asks whether a file can
lose the same number of calls at random and preserve the result.
The filter also selects **which forms** keep their counts and which
comparisons survive. Here we condition on this selection, following
the count control of [T-840](type-flags.md) for a different outcome.
Thus the filter may matter greatly even when C and D are close.
Selection can itself depend on durations or on classification errors.

## Where the explanation stops

The [plan](../../experiments/tempo-support/plan.md) asked for A above
D and at least half the fall before changing ranks, even omitting any
one original date. It required at least ten surviving dates, five
across click counts and a positive A−B in that guard. **This passed.**
In the 57 deletions the fall is 10.31–13.41 points and the margin
above half is 1.85–3.97 points. Removing 31 July 2004, the largest
date by original comparisons (203), leaves a 12.10 point fall
including 8.68 from lost comparisons and weights.

| Check, equal dates | Dates A → D | A | B | C | D | SD of removal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Different click counts | 47 → 38 | 59.17% | 55.80% | 52.53% | 52.24% | 2.30 pp |
| Balearic | 29 → 19 | 66.08% | 63.33% | 60.92% | 62.23% | 3.87 pp |
| Hellenic | 29 → 23 | 61.60% | 49.21% | 44.58% | 43.72% | 3.16 pp |
| [T-3340](../../experiments/mediterranean-repeats/README.md) duplicate rule | 57 → 41 | 64.37% | 55.45% | 51.98% | 52.17% | 2.52 pp |

The guard loses 3.37 points before ranks change, **less** than
half its fall. Pooling gives a rise overall. Even C to D is +2.35
points pooled, with a removal SD of 1.51 points. Weighting matters
as in [T-1921](tempo-weights.md). One date occurs in both areas.
The different area means cannot establish a dialect difference.
Dropping only the 33 later copies identified by @sergey-nechaev
leaves 1,197 original and 438 surviving comparisons. The main
decision holds under this preferred rule too.

**Additional descriptions after scoring.** The 83.33% mean of lost
dates follows directly from the first restriction. The A−B share
of the fall is 70.67% and ranges from 65.31% to 88.52% over deletions.
Only 26 of the 41 surviving dates contribute variance under removal.
6 September 2019 accounts for 23.41% of that variance. The SD describes
random removal within the observed cells. It supplies no population
interval, significance test or evidence of equivalence.

## What would distinguish tempo from selection?

On new recordings, mark the same caller on calibrated clocks. Fix
pairs of recording windows and the candidate forms before evaluating
speed. Have a second team time and classify the calls without seeing
the file rankings or first team's confidence. Keep rejected cases
for review. Report how often independent labels recover lost
comparisons and whether file order transfers at equal counts.
Clock errors, changes of callers or contexts, repeated animals,
echoes and labels fitted to the same calls can all contribute here.
There is no inference about who heard a signal or what it meant.
