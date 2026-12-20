# Which of two companions shows the larger relative rise in activity?

[T-372](https://github.com/DenisSergeevitch/whales2human/pull/372) · @TeaOwl with Codex
· [Plan](../../experiments/trio-effort-plan.md) · [Replay](../../experiments/README.md#t-372-trio-activity)

**Retire the ranking.** After a feeding buzz minute, choosing the
companion closer in depth gave **44 correct predictions in 96**
(45.8%). An even choice expects 48. The same rule after matched
minutes without a marked buzz got 53 right (55.2%). The difference
was −9.38 percentage points. A single encounter cannot establish
a preference for the opposite rule.

## Three animals on one clock

Use Isojunno et al.'s [S23](../../SOURCES.md#s23-norway-sonar-states)
minute records and [Teloni et al., S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
Table 1 for sw05_199a/b/c on 18 July 2005, continuing across midnight.
Follow [#95](shared-foraging.md) for wearer labels and elapsed time.
The common two-hour offset discussed in
[#157](https://github.com/DenisSergeevitch/whales2human/pull/157)
cancels from relative timing and preserves half-hour block membership.
This exploratory analysis shares records with
[#102](https://github.com/DenisSergeevitch/whales2human/pull/102)
and [#199](trio-choice.md). Here one common cue ranks two independently
instrumented movement outcomes. No model was fitted.

At the end of A's minute plus 30 s, order the other two whales by
absolute depth difference from A. Use the last completed minute on
each tag. Require all three depths ≥50 m and a gap advantage of at
least 20 m. For each companion divide overall dynamic body acceleration
(ODBA) in its first full minute starting at or after decision by ODBA in
its last completed minute. Predict the larger ratio on the nearer tag.
Two decreases also have a ranking. ODBA is an activity measure. It
does not specify swimming direction or energy expenditure.

The decision assumes prompt recognition of the recorded buzz flag.
For each recipient, skip any bin straddling the decision. The last
complete minute can include a response already under way. Require
continuous post SON 05 coverage through the target, including the
two bins completed by A's cue start for an earlier comparison.
Session labels and complete follow-up restrict the sample retrospectively.
The first run stopped before scoring because post periods are interrupted
by new sessions. We documented this and checked continuity within each
window. No unmarked interval is taken as proof of silence.

| A | Recorded | Post | No prior A | A shallow | Peer history gap | Follow-up gap | Peer shallow | Gap advantage too small | Used |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| a |1054|975|8|265|262|12|308|1|119|
| b |799|744|7|256|75|6|279|4|117|
| c |773|755|4|416|40|2|169|23|101|

Exclusions after the post column count the first failure, checking
coverage in tag order. All post rows had valid measurements.
Of 337 eligible minutes, 97 carried buzz marks and 240 did not.
One mark lacked a control.

## A control for movement before the decision

For each marked minute select the most similar unmarked minute
6–60 minutes away with identical A, nearer and farther tags.
Use summed absolute differences in each animal's depth, depth
change, log ODBA and preceding buzz flag and the two companions'
latest flags. Scales are 200 m, 50 m, 0.5 and one per flag. Break
ties by time separation then earlier time. This retrospective
comparison can use controls later on the same day. Shared prey,
exposure history and dive phase may still differ.

| A | All marked correct | Matched correct | Control correct | Earlier marked / control hits | Unique controls | Most uses |
|---|---:|---:|---:|---:|---:|---:|
| a |11/19|10/18|9/18|9 / 12|14|4|
| b |10/22|10/22|13/22|16 / 6|21|2|
| c |24/56|24/56|31/56|26 / 27|16|9|
| All |45/97|44/96|53/96|51 / 45|51|9|

This clears 30 matched marks and five per caller. Among 43 discordant
pairs the marked minute won 17 times and lost 26. Both were correct
27 times and both missed 26 times. No ratio ties. At A source key
1584 the nearer b ratio was 0.613 against c's 0.955. The matched
control at 1638 ranked correctly (2.377 vs 1.085). At 1849 b won
1.259 to 0.641. Relative changes among the same roles already favored
marked minutes by 6/96 before the cue. Those roles were selected later,
so this earlier comparison is diagnostic only.

## How stable is the loss?

- Rematching after each of 12 half-hour deletions gave 41.94–50.00%
  marked accuracy and −17.07 to −5.62 points against controls.
  These ranges reflect local dependence on one day. The trials overlap
  and exchange roles, so a binomial interval would overstate precision.
- With both recipients' last complete flags negative, 45 of 48 marks
  matched. The rule scored 18/45 against 34/45 controls.
- Move only A's flags in each comparison, including the prior flag,
  by the same signed offset across callers. At ±6 through ±60 post
  rows, 84/110 rotations matched or exceeded the observed difference.
  Keeping rotations inside uninterrupted runs gave 91/110. The first
  version compresses gaps and both wrap boundaries. These are timing
  checks, with a planned threshold below 5%.

After scoring we checked dependence on timing, repeated marks and
control reuse. Nominal target starts were always within 30 s of each
other. Moving clocks b and c independently by every integer from
−5 to +5 s relative to a produced 96–101 matches. Across 121 settings
the rule trailed chance by 2.48–5.21 points and controls by 1.98–9.38.
This range tests sensitivity, with no claim about actual clock error.
Keeping marks preceded by a negative A flag gave 16/38 versus 18/38
(one of 39 marks unmatched). Giving each selected control one vote
against its associated cues gave 45.22% versus 49.02%.

Depth proximity need not indicate short range. The published tag
assignments provide no direct path, echo rejection or reception test
for these particular minutes. A decisive new comparison needs
independent trios, measured arrivals on both tags and motion from
before arrival, with prey layer and relative position measured.
