# Did filtering calls remove the agreement or change who could be compared?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory audit of [T-1882](../../theories/current/file-tempo.md)
and @lebedevilya's [T-3185](../../theories/current/file-tempo-contamination-audit.md).
We know their eight aggregate results. Two files on a visit could be
ranked by the duration of two forms of coda. The forms ranked them
alike 64.35% of the time by date, and 52.10% among clean calls with
classification confidence ≥0.80. This also removed 731 of 1,153
comparisons. I saw the [review by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3185#issuecomment-8095428863).
Random deletion preserving each **file's** remaining count gave 59.4%
on average. This permits a different set of type pairs on each draw.
[T-840](../../theories/current/type-flags.md) matched file and type
counts for a label classifier. Here we keep the exact comparisons of
T-3185 and compare ranks. Also read [T-1921](../../theories/current/tempo-weights.md),
[T-3340](../mediterranean-repeats/README.md), [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and searched merged and open work. Before this plan I checked the
header, digest and raw cell sizes for computation, no new ranks.
No fresh dates. No translation or listener claim.

## Prediction and rival

A whole date or a comparison can disappear under both filters
together. If those losses matter more than changes in duration
ranks, applying just the new eligibility to the **old** ranks should
already account for at least half the 12.25 percentage point fall.
The rival is that the shorter/longer order actually changed on the
surviving comparisons. Mixing a smaller number of calls into the
median can do this even if no particular call was worse.

## Lock the panels

Use [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh,
Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026)
and the Balearic and Hellenic survey teams. OSF W39RM, CC BY-SA 4.0.
Verify the [analysed CSV](https://osf.io/download/hvj6k/) by SHA-256
`67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
No recording, row or coordinate to publish.

* Reproduce the original [selection](../file-tempo/plan.md) and
  [all eight panels](../file-tempo-contamination-audit/plan.md)
  through counts and rank agreement. Finite positive intervals,
  3–10 clicks, valid date and nonempty area, group, file, type.
  Remove every member of a same-area/date exact interval repeat.
  A visit is date, area and group. A cell is visit, file, label.
  Label is the literal type and click count. Sum intervals exactly.
* A comparison uses two files in one visit and two labels in both.
  Compare median span in the two files for each label, splitting
  ties half and using the mean of the middle two for an even count.
  Score one if both signs agree, zero if opposed and half if any tie.
  Average over label pairs per file pair, file pairs per calendar
  date, then dates equally. No clock order or individual assignment.
* The primary cut requires codacontam clean and codamax ≥0.80.
  A row affects a median and can also determine whether the cell
  survives. Either can affect many comparisons. Do not treat
  comparisons, calls or files as independent animal trials.

## Account for the change

A is T-1882. Keep those same medians but successively restrict to
dates, file pairs, then comparisons present after the cut. Call
the last score B. Restore equal weighting inside every surviving
level at each restriction. D is T-3185 on these comparisons using
the actual filtered medians. Print the changes at every step,
the number gaining, losing and unchanged, and a case illustrating
a changed rank if present. Also show the result pooled and the
two areas separately. Calendar dates crossing areas get one vote
in the combined calculation. Report the different-click guard too.

C is an exact intermediate comparison. Uniformly draw without
replacement from each original cell as many rows as survived in
that same cell. Draw independently across cells and use each drawn
subset for every occurrence of the cell. Thus the available comparisons
and weights are identical to D. Obtain the exact random-removal
mean from the distribution of the middle order statistics. Each
comparison has four distinct cells. Compare the mean of each sign
and use independence between labels. Give the standard deviation
under this artificial rule, accounting for shared cells. Check
against small exhaustive examples, including ties. This random
control does not model how contamination or confidence arise.

A−B is the contribution of **lost comparisons and changed weights**.
B−C is the further expected contribution of fewer calls within
retained cells. C−D is the remaining difference after choosing
which calls to keep. Their sum must be A−D. The detailed split of
A−B depends on the declared order. The total does not.

## Decision and checks

Primary descriptive candidate if A>D and A−B ≥ (A−D)/2 in the
original equal-date main comparison and after deleting any one
of its dates. Require ≥10 dates surviving the cut, ≥5 in the
different-click guard, and A−B positive in the combined guard.
Failure at sufficient coverage retires the prediction on this
table. Show deletion ranges and the largest date. No new thresholds,
formal significance claims or rescue from other comparisons.

Repeat descriptively using the current [T-3340 duplicate list](../mediterranean-repeats/README.md)
**instead of** excluding exact repeat groups. The order of cuts
and definitions of cells stay fixed. Check the main A, B, C, D
separately, using a second reader and a different calculation
of median probabilities. The two programs use the same dates.
Test by hand as well. From root with D pointing outside the tree:

```sh
python3 -I experiments/tempo-support/score.py "$D/S782M/med.csv"
python3 -I experiments/tempo-support/check.py "$D/S782M/med.csv"
```

This analysis can separate missing comparisons from altered ranks.
Shared whales, unequal sampling, fitting the labels on the same
calls, clock drift and correlated measurement errors can still
produce either. It cannot tell which rankings are biologically
right or whether an area difference is real.
