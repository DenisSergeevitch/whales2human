# Can two known catalogue names be matched across days?

@alitsvin with Codex · exploratory · prerequisite for [T02](../theories/current/shared-rhythm.md)

[Sharma et al. 2024, S01](../SOURCES.md#s01-dominica-dialogues),
DominicaCodas.csv SHA-256 53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45.
Known, reused 2005–2010 material only. I inspected the schema, example rows,
label counts and shared dates at minima of one to three calls, plus prior
results including [#1195](https://github.com/DenisSergeevitch/whales2human/pull/1195).
Unlike its single-target prediction or the [pulse](../theories/failed/remote-voice.md)
and [spectral](../theories/failed/acoustic-id.md) classifiers, require a
one-to-one assignment with identical date exposure for both candidates.

Use complete day/month/year dates. Keep four-digit nonzero IDs, single
letter units, named non-noise types, 3–10 clicks, positive duration and
positive active gaps. Drop repeated active gap tuples within day, including
cross-label copies. Each unit/type/count and pair of IDs needs two or
more calls per ID on each of two dates at least two days apart. Use every
such chronological split. Earlier day only for references, later day only
for queries within each split. No other tables or fitted parameters.
No untouched dates. Repeated dates, callers and units are dependent.

At completion of both later bundles, take each caller-day mean of
per-call gap shares and minimize total squared Euclidean distance across
the two possible mappings. Do the same with mean Duration alone.
Assume known membership and perfect anonymous grouping. Hide later
names from scoring. Relative cost gap |a-b|/(a+b) at most 1e-10
(including zero total) earns half credit for abstention. Report assigned
precision and coverage also at .10 and .25. Compare with swapping later
names (average over the two orders gives .5), and reverse one pair's
labels on one date across all its splits as a stress test.

Average within later day then equally across later days. Require shape
above .5 and above duration overall and after removing each date
(either role) or unit. Otherwise retire that robustness prediction.
Report cross-year and same historical cohort subsets per
[#27](../theories/current/role-from-voice.md). Fewer than two units
cannot support generalization for a subset. Shared age class differences,
activity, channel or annotation could explain concordance. No tag wearer,
independent localization, direct path, recipient, behavior or response
horizon is available. Next test requires independently localized,
age-matched callers and unseen encounters.
