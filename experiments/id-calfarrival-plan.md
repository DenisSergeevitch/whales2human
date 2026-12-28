# Does an unseen single label attract wrong names on its first S24G day?

Local exploratory study by Codex for @alitsvin. [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
already found 6 shape errors in 33 supported first-ID S01 queries
after 2005. [#1950](caller-truth-screen.md) establishes the same
recordings underlie S24G and S01. Local 5902852bd used S01 types for
pooled queries. Here use S24G's own names, units, types and history,
including 2005 arrivals. Inspect support off pooled dates separately.
This is a distinct named control, never independent recording
replication. Prior aggregate type/unit/ID counts inspected. No new
caller, behavior, listener, age or physical arrival claim.

Use verified S24G, all 4,116 rows 2005, 2007–10, serial dates from
1899-12-30. Include 15 four-digit nonzero IDs as named, 6070/6068
as one held-out pooled group, 0 as unassigned. Exclude four five-digit
59871 rows per #2333. As sensitivity include that label as distinct
per [the Figure check](gero2016-paper-check-output.txt), without
renaming. First appearance means all calls on earliest labelled
calendar day including noise and duplicates. No within-day order.
Separate pooled first day and all 160. Train on earlier dates only,
never on pooled or unassigned rows. Independent control here means
different labelled examples on dates without any pooled labels.

Apply #1201 timing screen: 3–10 clicks, positive duration and gaps,
drop exact day/gap duplicates including unnamed copies, four-decimal
gaps per #1950. Use workbook Unit, CodaName excluding NOISE, click
count. For each eligible completed query report 0, 1 or 2+ earlier
distinct names in this cell and whether its label is present.
Separate subsequent named calls into enrolled, first day of this
type within unit for a previously seen ID, and other missing-template
cases based on raw historical labels. No post-selection by success.

#2333 shape averages normalized gap shares within day then across
dates for each earlier name. At least two names required. Unique
Euclidean nearest, issue strictly within half that template's nearest
rival distance. Compare identical rule on duration, and mode by
earlier eligible coda count withholding ties. Show errors, correct and
abstentions per date/name/type, omission of each evaluation date
holding training fixed, and exact same date/unit/type/count overlap
of supported first IDs with pooled calls. Require #2333 minimum ten
supported first-ID calls, three names and two days for a descriptive
rate comparison, including on dates outside the pooled panel.
Contrast #2333's 10% false naming ceiling without tuning. Record
all exclusions and absent controls. Run ../inputs/env/bin/python -IB
experiments/id_calfarrival.py ../inputs
