# T-397 · A change in the Gulf click record

**One of five later warnings worked.** The extra warning improved
the score on these five. Counting fully monitored bins with zero
detections as possible outcomes reversed the gain. The two
rhythm labels can mark a transition in the annotations, and we
cannot identify a second animal from them.

[Plan, decisions and parser correction](../../experiments/gulf-presence-plan.md)
· [Replay](../../experiments/README.md#gulf-presence)
· [Shared rhythm](../current/shared-rhythm.md)

## A different recording archive

[Hildebrand and the Scripps team, S397G](../../SOURCES.md#s397g-gulf-click-classes)
released monthly detections from three Gulf of Mexico stations.
This adds 218 files with 1,639,263 five-minute rows. It is
independent of the Norway slow clicks in
[#382](https://github.com/DenisSergeevitch/whales2human/pull/382).
The labels here describe the **pace of ordinary echolocation**.

Use the small and large size proxies as fast (B) and slow (A).
The [analysis by Solsona-Berga et al.](https://doi.org/10.1002/rse2.278)
describes analysts viewing a day's interval distributions and
selecting stretches of bins. A label can therefore reflect the
surrounding sequence, possibly including later bins. The archive
cannot tell us the order of sounds within a bin. It supplies
neither source positions nor independent identities, and does
not establish which clicks reached which whale.

## What was predictable in the labels?

At the end of two or more consecutive fast bins, with no slow
flag in the preceding bin, predict a missing fast flag over the
next five minutes. Raise the risk by .10 when slow enters now,
capped at one. Use the first eligible warning in each fast run.
A bin must have 300 seconds of effort, positive count and all
three flags known. Require the previous, present and next bins
at the same station on the same UTC date. The last condition
selects on future detections. No inference of silence. Break
history at a missing or invalid bin. No timestamps repeated
within station. Eight later positive rows had unavailable flags.

| Filter | 2010–13 | 2014–17 |
| --- | ---: | ---: |
| Rows | 820,235 | 819,028 |
| Full effort | 806,660 | 800,442 |
| Also positive count and known flags | 178,930 | 128,958 |
| At least two consecutive fast bins | 134,583 | 97,570 |
| Also observed target | 122,980 | 89,129 |
| No slow in either history bin | 122,918 | 89,114 |
| Slow enters now | 23 | 5 |
| First warning per fast run | 22 | 5 |
| All decisions | 122,940 | 89,119 |
| Dates with decisions | 1,076 | 940 |
| Missing fast labels | 1,239 | 484 |

**Added 2026-12-22 ([#1665](https://github.com/DenisSergeevitch/whales2human/pull/1665)).** Most missing fast labels
are bins with clicks but no label of any class: 1,087 of 1,239
early and 428 of 484 later. Such bins are far more common near
the slow class. Leaving them out gives 18 early warnings with 6
breaks and the same 5 later with 1. The verdict does not change.
[Recount](../../experiments/gulf-visits/README.md).

Estimate the break rate without slow in the two history bins,
grouped by station, fast run length, both counts, middle flag
and half-day. Shrink toward station and run length. See the
[fixed bins and smoothing](../../experiments/gulf-presence-plan.md).
In development omit the scored year from fitting. On later dates
use 2010–13 only. MC changed location in 2014. Score squared
probability error within each UTC day, then average days equally.

| Sample | Development history → adjusted | Later history → adjusted |
| --- | ---: | ---: |
| All decisions | .0168271 → .0168073 | .0113476 → .0113349 |
| Warnings only | .402405 → .330659 | .195162 → .167347 |
| Warned, allow full zero-count outcomes and refit | .333176 → .284003 | .144768 → .160105 |
| Warned, reverse each day and refit | .561788 → .457106 | .328941 → .273522 |
| Warned, wait another bin with fast continuing | .264928 → .223418 | .000071 → .011318 |
| Warned by middle instead, no slow | .187652 → .162266 | .320001 → .268055 |

| Group | Breaks / warnings early | Later | Error saved early | Later |
| --- | ---: | ---: | ---: | ---: |
| DT | 0/0 | 0/0 | — | — |
| GC | 1/2 | 1/4 | .08968 | .03790 |
| MC | 9/20 | 0/1 | .07069 | −.01254 |
| All | 10/22 | 1/5 | .07175 | .02781 |

The early sequence by year was 0/1, 0/1, 4/11 and 6/9.
There were no later warnings in 2014–15, then 0/4 in 2016
and 1/1 in 2017. Omitting either contributing station leaves
the other row above. On the 18 early and five later warning
dates, resampling whole months with all sites together gives
95% intervals for error saved of [.03069, .11162] and
[−.01276, .10782]. These are clustered summaries of selected
days. The number of independent encounters is unknown.
The planned minimum was 30 warnings over ten dates at two
stations in **each** period. Neither qualifies.

## The only later break

In GC on 23 April 2017 the 08:20 bin had nine clicks with
fast alone. The 08:25 bin had 24 with both flags. At 08:30
the next bin was slow only. The risk rose from .01245 to
.11245. On 14 September 2016 at GC the same forecast at
00:35 was wrong. Fast alone followed. Across all five warnings
fast alone followed three times, both once and slow alone once.
Delay issue by five minutes while fast continues and none of
four remaining warnings precedes a break. The sole hit also
disappears if we remove warnings followed by another slow flag.
That last diagnostic looks ahead.

## Why this need not be a response

- **Too few clicks.** The MC bin starting at 05:30 UTC on
  29 June 2012 carries both flags but only three detections.
  Two disjoint within-bin intervals would need four. Neither
  flag has to have been assigned from that bin alone.
- **Direction.** Reverse-time warnings work better on these
  data, 15/28 early and 2/6 later. Entry of the middle class
  also gives apparent gains, 15/57 early and 7/23 later.
- **Boundaries.** A synthetic alternative keeps the fast
  series fixed and adds a slow mark one bin early at a pure
  fast to pure slow change. The input pair then looks joint
  by construction. The 47 early and 14 later eligible planted
  warnings score .95840 → .77267 and .97060 → .78360. This
  deliberate use of the next label demonstrates the ambiguity.
  It does not estimate how often analysts did this.
- **Shifts.** Rotate slow independently within uninterrupted
  stretches of valid bins in a site-day. The 999 draws average
  326.1 early and 81.7 later joint bins against 67 and 20
  observed. Re-selecting first warnings gives 80.0 and 20.5
  on average. The plus-one upper tails for warned-date gain
  are .001 and .617. Rotation disrupts annotation boundaries
  too. It is a weak control for attribution.
- **One-bin interruption.** After two fast-only bins then
  slow alone, fast returns next in 13/43 early and 5/13 later.
  After middle alone, 8/57 and 6/23. Requiring all three next
  bins observed, fast returns within them in 19/41 vs 24/53
  early and 5/9 vs 11/22 later. These transitions need no
  simultaneous detections and give no stable separation.

A separate byte reader reproduced the joint counts, all
decision and target totals and every warned history, outcome
and probability within 0.000001.

**The forecast is inconclusive under the plan.** Five later
warnings gave a positive gain, well short of the required 30
warnings. The reason to retire this archive for an individual
response test at this resolution is the measurement evidence.
The three-detection bin cannot establish two independent intervals,
the reversed clock does better, and planting overlapping labels
at a boundary can create an apparent gain. For that
question seek separate tracks assigned from waveform or
direction before the decision, with detection effort recorded
even when the next window is empty.

**Ships in the same table, 24 December 2026.** At Mississippi Canyon the clicks do not fall by a clear amount in the hour after a ship, but that place alone is undecided ([T-2706](ship-passes.md)). Its [plan](../../experiments/ship-passes/plan.md#why-not-alaska-and-why-not-the-cut-out-times) also found that the minutes cut out for ship noise come more often when no whale clicks. So these gaps in the effort are not random with respect to whales.
