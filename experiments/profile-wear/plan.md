# Which profile pairs have a common recording clock?

28 December 2026 · @ormeilu with Codex · exploratory archive audit for the
[listener guide](../../theories/current/listener-summary.md) and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8120621502).

Closest is [S300C](../../SOURCES.md#follow-up-on-the-seven-woods-hole-dates)
on exactly the same seven WHOI pairs. A new field log or independently
timed calibration event inside both attached, recording intervals could
distinguish concurrent usable audio and motion from just having two
deployments on a day. I predict at least one pair can be certified by
previously unmatched public records. Resolve coverage only. No listener
check can advance on this inventory.

## Fixed sample and baseline

Read the two [handles](../../SOURCES.md#two-profiles-on-a-date) in printed
order as A/B. Gulf SWSS 2002 Aug 26 238ab, Aug 28 240ac (also check Aug
29 conflict), Sep 11 254bc (keep a in group), 2003 Jun 14 165ab.
Separately check Delaware cruise 2003 Jul 20 201ab, Jul 21 202ab and
Mediterranean Sep 10 253ab (group c). One vote per listed date, bind
adjacent overnight segments, other tags and all reanalyses. No fitting,
reserve or fresh outcomes. Already read S300C (four projected positive
intersections, two shortfalls and one unknown), S174G, S180C,
[T-1001](../../theories/failed/gulf-wear-limits.md), [T-1284](../../theories/failed/sonar-on.md#the-new-clock-for-10-september-2003),
[profile conflicts](../gulf-coverage.md), T-2658 and the June and September
notes in #1062. No new scores yet. Check open work again before submission.

## Decision procedure

Look up original cruise reports, tag papers and supplements, public WHOI
catalogue and other archive metadata by date, tag code, instrument and
project. Record exact locator, version, terms, negative searches and
access failures. Require region, year, day and deployment letter, or a
unique explicit crosswalk. Contradictory serials, file identities or
unreconciled dates block joins. Reuse no raw files under unclear terms.

For each date report separately evidence of distinct animals, overlapping
attachment, simultaneous recording of both sound and motion and common
timing. Keep nominal reports separate from verified intervals. Within one
clock take later start and earlier end, carry an earlier end across midnight,
use half-open intervals, no gaps bridged, and subtract documented dropouts.
Where only duration exists add decimal hours times 3600 to tag-on for
projection only. No rounding before subtraction. Use no undocumented
offsets. Retain each plausible conflicting reading. With endpoint or clock
bounds intersect over all allowed offsets and drift, taking latest possible
starts and earliest possible ends. No bounds means unknown. Require positive
duration on both attached animals with both channels, supported by explicit
coverage logs or calibrated headers with gap checks and independent timing
anchors with stated uncertainty valid throughout. State any weaker evidence
including a common recorded event without full interval bounds. A sighting,
satellite track, device capability or matching click list alone never passes.
In particular S429C can list the same clicks twice (known faults). Never fit
the clocks to the response. Reject wrong-day controls (shift B one day in
either direction on comparable absolute intervals) and distinguish the two
August date matches from continuous operation. Recheck key endpoints from
source locators and recompute interval signs separately. Report verified
dates / 7, Gulf / 4 and leave each date out. Zero fails the public-evidence
prediction in sources inspected, without ruling out recordings elsewhere.

A subsequent test would require attributable A echolocation stopping and
arrival at B, with B still hunting, to forecast B's ascent relative to its
prior vertical movement, hunt phase and shared airgun exposure, including
pre-arrival and shifted controls. No behavioral forecast here. Unknown direct
paths, echoes, other callers, gaps or clocks prevent causal ordering. Do
not open reserved outcomes. Reproduce the baseline with
`git show bb0565b528:SOURCES.md | sed -n '8445,8479p'`. If no new
evidence changes what can be checked, stop locally.
