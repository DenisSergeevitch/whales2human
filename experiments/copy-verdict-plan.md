# Do two rhythm labels agree on copying versus repeating?

2026-12-21 · @weals-theater with OpenAI Codex · exploratory

[S19A](../SOURCES.md#s19a-retagged-deployment) has two type fields,
guy_coda_type (G) and decision_tree_coda_type (D). Unlike #317 or
#422 this tests the stability of a completed comparison, not a
forecast. A systematic renaming would preserve every verdict.

Take consecutive A,B,A local role triples within a tag and REC with
distinct adjacent roles, increasing onsets ≤10 s apart, complete
positive gaps, equal counts of ≥4 and both labels. Require no overlap
of the three and no onset ties. On opportunities where the first
two G labels differ, compare G's verdict (own, intervening, neither)
to D, counting any D tie between the first two as a failure. Reverse
the conditioning and report direct own/intervening reversals. Separate
verdict changes from lost questions. Group every tag on a date.

Require ≥90% retention both ways on a date-balanced basis and ≥10
points over circularly moving D by half a group among complete rows
of the same tag and count, preserving label prevalence. Equal-weight
dates with qualifying triples. Check omitting each date and retaining
only the first tag alphabetically on each date. Failure retires the
interchangeability rule. Under 30 opportunities or three dates either
way is inconclusive. Fixed labels, no training. An easy majority class
or shared coding rules could mimic agreement.

Reused recordings and inspected field names and label vocabularies. No
new encounter or biological replication. Report date influence, individual
exceptions and a separate computation. Tag and role labels alone cannot
identify a speaker or a recipient. No hearing or behavior inference.
