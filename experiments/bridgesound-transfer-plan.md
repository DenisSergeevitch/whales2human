# Do the Galápagos reconstruction probabilities work in Dominica?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [initial comparison](bridgesound-plan.md) was selected from a
50-question screen. Its ordered probabilities scored .090257 versus
.102714 for adjacent labels alone on later Galápagos dates. Outer
counts alone captured 89% of the gain. We examined both results
before this test. Here we move the **unchanged** probability tables
to different recordings in another population. This is retrospective
transfer to earlier calendar years.

## Collections and duplicate safeguards

Use the pinned [Beguš S03 Galápagos](../SOURCES.md#s03-galapagos-codas)
release (2023 dates), and [Beguš et al. S58B](../SOURCES.md#s58b-spectral-labels)
in Dominica. Read autovpkcodastr in codasp.csv. Join unique codanum
to codamd.csv and to codaNUM2018 in [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues)
DominicaCodas and [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment)
by number. Require matching declared counts in S01 and S19A, as many
a/i letters as marks, three durations within 1 ms, and a tag whose
day of year agrees with S01's day-first date. Check hashes below.

| File | SHA-256 |
| --- | --- |
| S03 | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` |
| S58B codasp | `770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b` |
| S58B codamd | `e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899` |
| S01 DominicaCodas | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| S19A retag | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |

On each qualifying Dominica date keep just the recorder with the
most eligible rows, breaking ties by tag in ascending order. Repeat
with the last eligible tag in lexical order. Never treat two tags
as independent encounters. Compare earlier and later Dominica dates
at 1 April 2015. Count and date checks inspected metadata before
this test. The 2014–16 recordings have been extensively reused for
other questions and do not overlap S03 dates. Both tables supply
automatic codes. Their acquisition, selection and classification
protocols may differ. No real-time cue, caller, echo path or
recipient is identified.

## Frozen test

Fit the same three models on exactly the original first 12 S03 dates.
With the first five a/i codes present hide the third. Estimate its
probability of a from codes two and four by adding one per outcome.
Refine with eight observations at this estimate plus observed counts
for the two outer letters, using their count or their order. Only
the first five labels are used. Score all eligible Dominica prefixes
using mean Brier loss within date then equally over dates. Repeat on
exactly five marks and on prefixes where the outer codes differ.
Shuffle both outer letters as a pair within evaluation date and
neighbor pair 999 times, and shuffle orientation within the subset
with different outer letters. Give date results, example errors,
each date deletion, 10,000 paired date bootstrap draws and a
separate probability check.

Require ≥100 test cases over ≥7 dates. With support retire the transfer
forecast if order fails to reduce overall error against adjacent codes.
Advance only with ≥2% relative improvement, a positive 95% lower limit,
positive gain on each deletion, both date periods, the alternate tag
and exact-five checks, and lower error than 95% of pair shuffles.
Otherwise inconclusive. Separately retain the original order criterion
against counts on ≥20 different-endpoint cases over ≥6 dates, with
≥2% gain, positive lower limit and each deletion positive, beating
95% of orientation shuffles. Preserve the original results either way.
