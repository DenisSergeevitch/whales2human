# Does a nearby wearer click make a different coda look more like the wearer?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

In [#552](https://github.com/DenisSergeevitch/whales2human/pull/552#pullrequestreview-6438825768)
a local role often had a wearer-like pulse interval even before its
cued return. Its earlier call could already overlap the wearer. Test
one measurement explanation within a single annotated non-wearer
coda. Near a competing wearer click, the recorded interval between
pulses inside a click (IPI) may move closer to the wearer's reference.
Two similar animals, reflections, changing aspect, false click links,
a long spurious interval or missing measurements could defeat this.
No claim of physical identity, hearing or a behavioural response.

[Physical interference tests in #602](https://github.com/DenisSergeevitch/whales2human/pull/602)
compare receivers and long pulse estimates. Adopt their timing bands
for a different contrast. At the annotated coda end plus 30 ms, select
a pair by arrival times before reading either IPI. Compare the already
recorded marks, holding the receiver and the annotated coda fixed.

## Selection

Use [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment)
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
and [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues)
DominicaCodas `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
Group by tag, assign its modal date through codaNUM2018, parsing
both / and - separators. Build times with exact decimals from TsTo,
adding positive ICI values through nClicks or 40 marks, stopping on
a nonpositive or missing gap. All stored prefixes count as competitors.
Use Focal 1.0 for wearer and 0.0 for non-wearer. Never combine tags
to assign clicks. Use complete calls (all marks recovered) as targets
and references.

For each tag require ten wearer codas with every click ≥30 ms from
all non-wearer clicks and at least two valid pulse readings each.
Use the median of their coda medians. This full-recording reference
is retrospective. Treat missing, nonpositive and 65535 as unavailable.
IPIj must belong to mark j. Check positional coverage before interpreting.

For each complete non-wearer coda calculate each mark's minimum
absolute time difference to a wearer mark. Exclude the entire coda
if any separation ≤2 ms. Require a close mark in (2,10] ms and an
isolated mark ≥30 ms. Pick the closest competing arrival among close
marks, then the isolated mark nearest to that selected mark in
elapsed time, breaking all ties by lower click index. Use at most one
pair per coda. Do not replace a missing pulse reading with another
candidate. Report missingness for both arms and count exclusions.

## Decision

For each complete pair subtract the close mark's absolute IPI distance
to the wearer reference from the isolated mark's corresponding distance,
in ms. Positive means the close mark looks more wearer-like. Average
within date and then equally over dates. Show individual dates, pooled
mean, median, extremes, drop-one-date range and the one-sided inclusive
fraction of all whole-date sign flips at least as large as observed
under independent symmetric date effects. Repeated animals, dates or
several views of a call can undermine independence.

Require ≥30 measured pairs on ≥6 dates. Otherwise inconclusive.
Retire this directional prediction for a nonpositive primary difference.
Call it promising only for ≥.05 ms, sign tail ≤.05, positive after
each date omission and stronger than both shifted controls below if
each has ≥30 pairs and ≥6 dates. Otherwise inconclusive.

Report the fraction within .10 ms of the wearer on each side. Show
best and worst differences in that fraction if missing values could
fall on either side of the threshold. Rebuild timing pairs separately
with all wearer times shifted by −50 and +50 ms at fixed true reference.
To check position, compare the sign separately for isolated marks
before and after close ones. To check competing-gap picks report
how often the close IPI is within .10 ms of the actual between-click
separation. Recount the decisive cases independently.

The same data and individual IPIs have many previous uses. Before this
plan we inspected timing feasibility. There were up to 96 codas with
both timing bands on 12 dates and at most 70 on ten dates after the
≤2 ms veto and timing-only reference screen. No paired IPI contrast
or missingness comparison was scored.
