# Can a dedicated one-or-more-than-one rule travel to earlier recordings?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

[T-2167](../id-partitionrisk.md) and [T-2172](../id-riskmono.md) predict
whether a two-way partition is exactly right. Their eligibility, counts
and failures are known. Here ask whether a separate **multiplicity**
decision can beat that rule when every window has seven selected
clicks. A poorly split window may still contain several rows. Different
rows can come from the same whale. The name-based sensitivity tests
that mismatch where the catalogue permits it.

Use only their frozen decision CSVs, no new recordings or refitting the
features. Train separate models on every unclipped row in Remote
([S62R](../../SOURCES.md#s62r-remote-codas), CETI22 and CETI23 including
uncertain dates together) and S04 ([May](../../SOURCES.md#s04-may-recordings)
20 and 23, 2018). Test each on the other panel and on all 67 previously
scored 2005 components in [S07](../../SOURCES.md#s07-wham-clips)
linked to [S01](../../SOURCES.md#s01-dominica-dialogues). Use the
whole year only for testing. Never train on a 2005 component. Analyse
both rows and names on the same 67 components, no common flag filter.
All samples, including repetitions of animals, stay inside their
original panel. No inference of biological independence.

Binary target: tracks ≥2 (or rows ≥2 on 2005, secondary names ≥2).
At window completion use spectrum, level, distance, gap, agree exactly
as published. Standardize by training mean and population SD, treating
zero SD as one. Minimize summed logistic loss with per-example weight
n/(2 times class count) and add half squared L2 norm excluding
intercept. Start at zero, double precision BFGS, analytic gradient,
accept max absolute gradient <1e-5. Predict multiple at logit ≥0.
Compare the same procedure on spectrum alone and level alone, and
the published issued flag interpreted as multiple, other cases one
(S04_issue or Remote_issue on 2005, issued on opposite panel).
This latter decision was designed for precise partitions.

Report false splits, missed multiples, recalls of exact doubles and
3+ and balanced accuracy (mean of the two class recalls). Each row
votes once. Primary S04 to 2005 row target: require balanced accuracy
above all three rivals and ≤10% false splits, both pooled and omitting
each 2005 date with both classes remaining. A missing class leaves
that comparison unresolved. Print errors by component and changes on
name scoring. Repeat as diagnostics on opposite panels omitting the
largest block, removing all undated Remote blocks together and omitting
each test block. Misgrouping, changing gain and annotation choices
remain rivals. An independent count of vocalizing animals and maintained
identities across annotated rows would be needed to validate whale count.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
