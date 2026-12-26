# Why do long gaps look different in May 2018?

25 December 2026 · @weals-theater with OpenAI Codex · exploratory audit

[The closest comparison, #2919](https://github.com/weals-theater/whales2human/blob/455776ece291b01250992e5f70d9f8a38df7fd7a/experiments/neighbouring-waits/coverage.txt)
used these very same encounters. We can distinguish fewer A marks anywhere
in a longer B wait from different placement of those marks by preserving
all A spacings in each wait and varying only their phase relative to the end.
See the [joining guide](../../theories/current/joining-summary.md),
[#865](../../theories/current/lead-placebo.md) and
[coverage warning](../../theories/current/deaf-surface.md).

Known before this plan from [the endpoint table](https://github.com/weals-theater/whales2human/blob/455776ece291b01250992e5f70d9f8a38df7fd7a/experiments/neighbouring-waits/endpoints.txt)
and its coverage appendix: among unequal pairs outside the mirror comparison,
40 short-only vs 47 long-only in S19A and 22 vs 2 in May. Subtraction gives
75/245 and 28/89 short hits but 82/245 and 8/89 long hits respectively.
We know the broad sign and inspected earlier studies. No within-wait phase,
duration-standardized or prior-state results yet. All dates spent, no fit,
holdout, progress check or independent listener test. A and B here mean
worksheet roles 0 and 1 on one recorder. A may pool sources. No inference
of who heard what, attachment, clock across tags, direction or silence.
An end is defined using the future B start. This is retrospective.

## Freeze the opportunities

Use unmodified [T-865](../lead_placebo.py) and [May reader](../lead_placebo_may.py)
on the pinned inputs, following the [parent plan](https://github.com/weals-theater/whales2human/blob/455776ece291b01250992e5f70d9f8a38df7fd7a/experiments/neighbouring-waits/plan.md).

* S19A aab40e2, one clock per Tag. Read TsTo and consecutive positive ICIs
  to min(nClicks−1,40), stop before blank, use exact 10⁻²² second ticks.
  Complete if nClicks≤40 and reached. Focal blank is neither role.
  Incomplete A blocks from its last known click through 7 s later. S01
  DominicaCodas.csv 7228c8e supplies the modal date per tag via codaNUM2018
  (strip final .0 on S19A, normalize slash to dash, first seen on ties).
* S04, 27 launch XLS files in [the manifest](../inputs.sha256), one unit
  per first tab. After header, count A-column, role B-column, numeric
  timestamps from E onwards in 2⁻⁶⁴ s ticks. Skip blank count or no marks.
  Any remaining role outside {0,1} clears all roles on the sheet. Require
  stated count and ≥2 clicks for completeness. Incomplete rows block from
  first through last plus 7 s. First six filename characters give tag.
  Keep 140a/b together on 20 May 2018 and 143a on 23 May 2018.
* Flag both rows across tags on a date with ≥1 B if stated and available
  counts agree and corresponding gaps differ by ≤2 ms. Sort per unit by
  first click then line. New cluster if start exceeds running last known
  click by >30 s. Use all rows for clustering. Take complete B end E,
  exclude flagged or blocked E, flagged spans touching [E−60,E] or next B
  by E. Follow to earliest of E+60 s, cluster last click, next block or flag
  start. Keep positive intervals. A return requires the next B in the same
  cluster unflagged and starting by the limit. No alignment across clocks.
* In successive retained intervals require two actual returns in one cluster,
  the first returning coda complete and ending at the second origin.
  Keep unequal waits, once per adjacent edge (overlap allowed). Require
  871/223 edges. Let s<l be sorted durations. Focus on the 245/89 with
  l>2s−1 s, the exact complement of #2919's mirror support. This cutoff
  is geometric. It was never proposed as an animal's decision rule.
  Short and long flags are any A start, including flagged, in (t−1,t]
  at each respective return t. Reproduce both marginals and discordances.
  Show complement and all edges. Split the panel difference in the mean
  short flag minus long flag into mix and within-stratum changes using
  average rates times weight changes and average weights times rate changes.
  Report each date, including dates with zero edges, and each May unit.

## Primary comparison and decision

For a long wait of length l≥1 use A starts in (E,E+l]. Hit H means any
in its last second. Place these starts on a circle of circumference l.
The fraction C of possible endpoints with a hit is the sum of circular
inter-start gaps capped at 1 s, divided by l (one gap of l for one mark,
zero for no marks). This integrates a uniform common phase shift exactly.
No redraws, independent click assumption or p-values. R = H−C. The pooled
early-minus-May long deficit equals the deficit in C plus that in R.
Also factor mean H into the fraction with any A and hit rate given any A,
using the same symmetric decomposition. Report missing support explicitly.

Compare l≥1 focus edges in strata of **both** durations and order.
Use bins [0,1), [1,2), [2,4), [4,8), [8,16), [16,infinity) seconds for
each, and whether the short came first. In each shared cell give both
panels weight n1*n2/(n1+n2), normalized over shared cells. Show losses,
margins, H, C, R, any A and the short endpoint. Report pooled vs common
support, then weighted means. Repeat standardization separately by May
date against all early dates, dropping each early date, dropping each
May sheet and splitting by order. Keep the bins if support is poor.

The proposed signature of different **placement** is an early-minus-May
difference in R ≥0.10 after matching (one extra hit per ten long waits,
about two fifths of the known gap), positive against each May day and in
both orders, with ≥30 May edges on shared support overall and ≥10 per
day and order. If it passes, call this a candidate timing difference only.
A smaller R gap with C explaining over half of a positive matched H gap
favors unequal opportunity. If matching alone removes ≥half the raw H gap,
flag composition as well. Insufficient support or mixed signs leave the
explanation open. Report all components even if negative.

## Competing explanations

One primary contrast, all checks below descriptive challenges. No search
for significance or independent votes. Recompute matched contrasts for:

1. Same REC and Bout on S19A for all B origins and returns (unique nonempty
   Tag, time and role locators for ends and starts, as #2919), then also
   require A marks from that same REC and Bout. S04 already within sheet.
2. Keep s≥1. Separately exclude A rows sharing any click within 1 ms of
   any B click in that unit. Separately drop flagged A. Separately use
   (t−1,t−0.2] with circular arc width 0.8 s, l≥1 unchanged.
3. Drop sw140b_Coda_27 and sw143a_Coda_8 before building. Separately add
   sw140b_Coda_19, _21, _26 from [these pins](../sensor-shape.sha256)
   for duplicate screening only. Repeat using alternate edges in each
   chain of linked waits (start at zero, even then odd left index before
   selecting unequal and focus edges). Also count each distinct long
   wait once, retaining its earliest focus edge. Split S19A May vs other
   months. Report the two earlier May dates even if support is zero.
4. For l≥2 contrast H with (t−2,t−1] and for l≥3 also (t−3,t−2].
   For l≥2 with a last known mark of the same cluster ≥t+1 compare
   (t,t+1]. All use original A, same cases within each comparison.
   Cluster span does not certify coverage. For l≥1 compare ends with
   the first second (E,E+1], flag overlap if l<2.
5. For l≥1 test one version of a changing state. Before either wait,
   at the first origin E0, require the cluster to extend back to E0−6 s
   and split by any A in (E0−6,E0]. Within the same unit compare R
   with recent A minus R without, weighting shared units as for cells.
   Show each date. Also cross units with the two duration bins and order
   defined above. A positive contrast ≥0.10 in each panel and both May
   dates surviving this last restriction with ≥10 edges per arm per May
   date would motivate an active-state test. Otherwise leave it open.
   This proxy may reflect audibility. Even a pass cannot establish modes.
6. Verify C against explicit interval union and synthetic empty, uniform,
   clustered, phase-locked and wraparound cases. Recount independently.
   Report influence of overlapping long waits and extreme sheets.

### What could this study detect?

Two reused May dates cannot establish transfer or bound an absent listener
response. The decision is to audit observable marks only. The known
gap could in principle be explained entirely by phase or opportunity.
This calculation distinguishes those descriptions on observed support.
C is a geometric reference, not a physical model of random calls. Check
the two actual dates and every one-date deletion instead of treating
overlapping pairs as independent. Missing annotation, recording boundaries,
a common cause and local role errors can all change these contrasts.
No unused encounter will be spent. Replay from the repository root with
`python3 -I experiments/may-long-gaps/score.py DIR`.
