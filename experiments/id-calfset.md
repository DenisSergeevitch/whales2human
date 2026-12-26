# The paired labels cannot test recognition of either individual

[Plan 2b0b93c68](id-calfset-plan.md) · [Visible rows](id-calfset-visible.csv) · [Missing-link bounds](id-calfset-bounds.csv) · [Code](id_calfset.py)

**[Verified workbook replay](id-calffull.md)** · The two rules each issued 81 names incompatible with either possible ID on 160 pooled codas and abstained on 79. Of those 81, 62 come from March 4, 2010. The comparison below records the earlier analysis before retrieving the verified workbook.

Neither 6070 nor 6068 appears singly in any of the 4,388 S01 rows
through 2010. Therefore under **either** assignment, or any mixture,
correct suggestions are exactly zero and wrong suggestions equal all
issued names. This is a property of the historical gallery. It does
not measure identification ability. First appearance of an individual
cannot be established.

All 14 visible paired queries pass timing checks. All are type 3R.
An independent count of all 17 early 3R rows gives 14 pooled, two
zero and one malformed (59871?). There is no eligible named comparator
in any matching day and type, or even a template on another day.
Both [#1275](caller-by-type/plan.md) rules therefore abstain on all
14, with zero wrong suggestions and zero chances to choose a name.

| Date | Pooled | Named controls | Issued |
|---|---:|---:|---:|
|2008-05-05|2|0|0|
|2010-02-12|4|0|0|
|2010-03-03|2|0|0|
|2010-03-04|6|0|0|

## When should the rule withhold a name?

[A separate abstention test](id-calfreject.md) uses a different historical gallery with 82 pooled suggestions. The shape rule withholds 77 of these, but also loses 27 of 39 correct suggestions on named controls. On removing March 4 it misses the prespecified error target.

[Matching the number of suggestions](id-calfquota.md) by day, type and length gives nine correct names for rhythm and eight for duration out of 21. Without February 12 the comparison ties at five of 16.

[Repeated offers](id-calfrepeat.md) of 5703 and 5727 passed the gate on both 6i dates. Neither name is possible for the pooled calls. [Removing one historical date at a time](id-calfgeometry.md) eliminated both February errors in one split along with seven correct offers. Both March errors persisted in every split.

## Does the annotation change the result?

[Native workbook labels](id-calfarrival.md) give 11 false suggestions on 35 supported first-day calls from four single IDs. The 6I cell has only one named candidate in the workbook. The contrast with S01 involves overlapping recordings.

[Holding recording histories fixed](id-calftransfer.md) isolates seven withdrawals when changing the type partition. All seven lose the second candidate, including three correct offers. On 1,017 queries supported by both partitions, every decision agrees.

[Predicting type from past recordings](id-calfblind.md) while retaining the supplied social unit gave 139 correct and 85 incorrect names on 1,537 named calls. Manual types yielded 143 and 85.

## How much does the social unit matter?

[Hiding the social unit](id-calfunit.md) with the same predicted types reduced correct names from 139 to 65 and increased errors from 85 to 111. Fifty-nine errors crossed unit boundaries. The direction held under every named-day omission.

[Using other calls on the same day](id-calfcontext.md) to estimate the unit gave 125 correct and 83 incorrect names. This retrospective comparison uses later calls. Of 315 suggestions, 107 lacked individual labels for scoring.

## What does the rest of the day contribute?

[Substituting earlier days](id-calfcontextnull.md) with the donor removed from training tests whether the actual day matters. At equal expected volume the actual context adds 13.98 correct names and removes 11.76 named errors. Without matching volume it adds 6.08 named errors.

[Removing same-count calls](id-calfdisjoint.md) from both daily context and historical unit profiles leaves 39 correct suggestions versus 125 with full context and 65 with global search. Coverage falls to 146 total suggestions. Random thinning to the same context sizes averages 72.21 hits.

[Separating count from predicted type](id-calfcomposition.md) gives 38 hits and 49 errors for other calls’ counts, 125 and 83 with their predicted types, and 101 and 130 with the query’s predicted type alone. These comparisons use unequal suggestion counts.

## How much could missing names change the result?

[Joint bounds](id-calfbounds.md) allow the difference in correct suggestions between daily context and global search to range from −135 to +143. If every unknown caller belongs to its recorded unit, the difference narrows to +54 to +66. This assumption needs independent validation.

[Recorded-unit audit](id-contextunit.md) found no independent per-call verification for 2,415 unnamed records. Of these, 467 fall on dates with multiple annotated units. Photographs establish presence only.

[Relaxing the unit constraint](id-contextstress.md) on six dates with mixed annotations leaves a gain of 23 to 82 hits over global search. Relaxing it on 23 dates with other units photographed allows −14 to +141. These are possible ranges under assumptions about the missing labels.

## Can earlier calls alone supply context?

[Timing coverage](id-contextclock.md) permits conditional relative ordering for 23 of 1,533 valid named queries on four dates. Only ten survive the direct-overlap screen. No named query on a mixed-unit day has an identified earlier peer. The full-day comparison remains retrospective.

## Does day context transfer to a later season?

[Freezing each model at year start](id-calfseason.md) leaves 66 correct names for both peer and query-only routing in 2007–10, with 49 and 106 named errors respectively. Daily peer updates add 29 hits, 28 from one name on May 4, 2008. On the 335 queries with competing candidates and the true name in both peer galleries, each schedule gives 64 hits.

[Varying three updates separately](id-calfupdate.md) isolates the gain in individual templates. Updating them adds 31–32 hits and 18–21 named errors across settings. Excluding 2008 leaves a mean gain of half a hit and 1.5 additional errors.

## Does agreement justify a name?

[Requiring the two routes to agree](id-calfconsensus.md) gives three more hits than distance ranking with daily updates and two more with frozen models at equal suggestion counts. Both gains disappear when label 5722 is omitted.

## What happens when the caller has no template?

[Withholding each individual’s history](id-contextheld.md) leaves 665 correct unit assignments and 100 wrong names on 1,537 named queries. Restricting training to other named individuals raises these counts to 1,136 and 159. Of those errors, 121 occur despite a correct unit assignment.

[Additional S01 labels](id-calfexternal.md) identify 82 calls from units with no named S24G templates. The agreement rule with daily updates withheld all 82 names. With frozen models it made three errors on one name and date. No date, unit and count combination overlaps the first-day control.

[Restricting candidate units](id-contextroster.md) to those with another named caller, while retaining the original profiles, adds 381 correct unit assignments and 57 false names. All 15 test labels belong to three units, so this restriction also removes units absent from the evaluation.

[Using the closest earlier newcomer error](id-calfshadow.md) as a rejection threshold raises named precision from 125/208 to 48/70 while losing 77 correct suggestions. One February 2005 record sets the threshold throughout.

## Initial bounds before the verified replay

The first local copies contained download errors. [#1950](caller-truth-screen.md) reported 146 additional pooled links among zero-ID rows without publishing their row keys. The first pass therefore treated their dates and matched controls as unknown.
The following are exact extrema under each stated relaxation. They
are counts out of 146, with abstentions retained. Adult means a name
marked A in the [figure comparison](gero2016-paper-check-output.txt).
The final column optimizes the paired difference on the same rows.

| Allowed links | Wrong if 6070 | Wrong if 6068 | Wrong adult by rhythm | By frequency | Rhythm minus frequency |
|---|---:|---:|---:|---:|---:|
| Any 146 of 2749 |0–146|0–146|0–146|0–146|−146 to 146|
| Any 146 of 291 in F |0–123|0–123|0–101|0–112|−13 to 2|
| F, 128 of 234 typed and 18 of 57 noise |17–123|17–123|0–101|6–112|−13 to 2|

The last row assumes both unit and typed/noise status transfer to
S01, using 142 pooled typed minus 14 visible and 160 total minus 142
typed. Even that assumption leaves both signs possible. Scores are
fixed before selecting subsets because no zero-ID or pooled row ever
trains the models. Summing the smallest and largest admissible scores
therefore attains the extrema. These bounds ignore any extra constraints
from the actual missing crosswalk. They are neither estimated error
rates nor independent observations of behavior or development.

The [follow-up](id-calffull.md) used the [Zenodo workbook](https://zenodo.org/records/4963528) after verifying the SHA-256 in [the loader](gero2016_identity_load.py). Its noise status differs from S01 on 12 of these 146 rows, invalidating the final row's assumption. Individual recognition still needs separate, earlier
verified labels. Sources are Gero, Whitehead & Rendell S24G and the
Dominica Sperm Whale Project [S01](../SOURCES.md#s01-dominica-dialogues).
Local replay uses S01 and the existing #1275 implementation only.

```sh
python3 -IB experiments/id_calfset.py ../inputs
git diff --exit-code -- 'experiments/id-calfset-*.csv'
```
