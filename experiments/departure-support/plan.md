# How many distinct shallow visits support a ten-second departure question?

@eugeneasib with OpenAI Codex · exploratory design audit.
All 45 selected [W02 examples](https://github.com/DenisSergeevitch/whales2human/pull/3599)
were already deeper than five metres by the first click.
[Minute windows](https://github.com/DenisSergeevitch/whales2human/pull/1577)
and [four warnings](https://github.com/DenisSergeevitch/whales2human/pull/3714)
motivate counting visits. I expect at least twice as many qualifying
ten-second windows containing a first pressure signal as distinct signals.
Short visits or a long wait for eligibility could instead leave mostly single
opportunities. [Pressure checks](https://github.com/DenisSergeevitch/whales2human/pull/3735)
warn that even a crossing can have other explanations. This measures
support for a future design. No caller, reaction or predictive score.

## Start without acoustic data

Use all 27 [S06 v2](../../SOURCES.md#s06-depth-and-posture) records at the
[hashes](../behaviour-labels/inputs.sha256), including tags without listed
calls. Read pressure p, sample zero at zero, fs from each file. Keep
[estimated wear](../behaviour-labels/deployments.csv) from on+30 through
min(off, [END](../../tools/s06.py) if present)−30 inclusive. Mask nonfinite
samples, inclusive FAULTS plus 1 s either side, and the seconds containing
file skips at 6432 s on 091a and 16346 s on 078c. No interpolation.
Use the pinned repository tables and FAULTS/END from upstream
201be8534aa2094f9a4818a552efc3858b634100. Checked known faults, recorder
keys, file availability and prior results before scoring.

For integer second s take median depth over [s,s+1), requiring all
expected samples (indices ceil(fs·s) through ceil(fs·(s+1))−1). Label
that bin by its **end** t = s+1. Split on any invalid bin. Report full,
worn and valid seconds, segments and visits by tag. All decisions use
only completed bins.

1. A visit on one tag opens at the first of five consecutive bins ≤5 m
   in a segment. Count it once through the first five consecutive bins
   >10 m or segment end. Require another five shallow bins after a reset.
   Keep left-censored visits, separately repeat excluding the first visit
   of a segment unless five consecutive bins >10 m preceded it.
2. A pressure signal at bin end u uses D(u)−D(u−3) ≥1.5 m with all three
   successive increments ≥0.2 m, all four bins inside the visit. Use
   only the first such signal. This adapts the [pressure-only rule](../surface-lead/plan.md)
   to seconds. No pose claim. Pitch on 115b is unreliable.
3. Count visits surviving each successive requirement at some integer t
   in the visit. Require 60 completed bins ending at t inside that visit,
   all 60 ≤5 m, no signal yet through t, last ten bins spanning ≤1 m,
   then ten further valid bins in the segment, irrespective of depth.
   Record all such t and the earliest per visit. Report visits lost to
   right censoring. Require the signal strictly after t and by t+10,
   distinguishing u−t of 1–3 s (support overlaps prior time) and 4–10 s
   (all four bins later). An unresolved start or absent flag cannot
   establish stillness or no departure. Count signal windows, unique
   (tag, visit, u), multiplicity and first-decision captures separately.

## Attach listing availability last

Only after fixing pressure opportunities, verify [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues)
and [S19A](../../SOURCES.md#s19a-retagged-deployment) against [inputs](../inputs.sha256).
Map REC first six characters to the unique S06 sw + DDD + suffix,
checking S19A Tag. Derive calendar dates from S06 year and day number.
On each local recorder count **only binary presence** of a finite TsTo
in [t−60,t) at the earliest eligible decision. Use S01 time minus
7446.3355 s on 133a. Codas and pressure on [091a](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off)
share the skip. Keep later 078c pressure visits but withhold the listing
join from 16346 s onward. Report tag present, missing tag, withheld,
listed and no listing by table and their overlap. Never sum aliases,
assume silence or infer completed delivery. No roles, cross-tag clock
joins or tabulation against future movement.

## Checks and decision

All 14 dates are spent. No train/test split or reserve. Report the seven
W02 dates (106, 114, 119, 061, 078, 085, 090) and remaining dates separately.
Keep every tag of one date together and join consecutive dates ≤3 days
apart transitively for block deletions. Repeat excluding presumed young
115a and 133b together. Also drop one possible wearer at a time across
all dates using the numeric S19A ID in [names](../tag-names/names.txt),
else its NAMED ID, else omit that tag alone. These are sensitivity groups
only. No claim of independent animals.

Require the pooled ratio ≥2 overall and after each block or possible
wearer deletion. Fail below that threshold, abstain on zero distinct
signals in any required comparison. Report strict timing, first-decision,
age and censoring sensitivities descriptively. Check on artificial flat
water followed by a sustained 0.6 m/s descent, with a masked prehistory
and duplicated windows. Duplicating each opportunity must double raw
counts while preserving visits and unique signals. No new evaluation
of the reserved departure forecast or of sound preceding movement.
