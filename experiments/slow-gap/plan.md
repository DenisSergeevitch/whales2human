# Can an unexpected slow gap forecast the next whole gap elsewhere?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory feasibility audit.

Closest are [T-2619](../../theories/current/slow-click-answers.md) and
[#3708](https://github.com/DenisSergeevitch/whales2human/pull/3708), with
**all 56 files on 47 dates shared**. A change of pace in an already active
second direction that improves prediction only for a gap *starting after*
the first direction's change is recognisable would distinguish tracking
that change from coincident starts or an adjustment already in progress.

[T-2038](../slow-listeners/match-plan.md) compared whole-bout medians
(27% close vs 23% on other days). [T-3091](../pace-change-warning/plan.md)
used overlapping files for hunting pace. Here both trains must be slow.
[#3707](https://github.com/DenisSergeevitch/whales2human/pull/3707) on
different Norwegian tags motivates a single consistent alternative assignment
across marks. The [guide](../../theories/current/slow-click-summary.md)
retires these dates for listener evidence. Audit what this detector can
supply, never infer response or absence. I saw these results, the parent
case list (including two example rows), methods, faults, headers and hashes,
no click histories or scores. No new paired evidence for this test in
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) or
open work. No contact, training, holdout or reservation.

## Which opportunities exist?

Use the complete [case keys](../slow-answers/cases.csv), even if starts
are far apart. [Inputs](inputs.sha256) at 5f4c46fa73 plus the three
[release files](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
by @lemonleks. [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) and
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) are views of one
16 kHz four-channel recorder at a time (UNH and JASCO via NOAA). AMAR511,
700 and 370 map to 2022, 2023 and 2024. Join by exact UTC stamp, use
[recordings](../whale-minutes/recordings) integer seconds from zero.
Reject ambiguous stamps or midnight crossings. Group by UTC date and
Monday weeks. Males could recur. Discard fit missing or <70%, days marked
other, flag days without sperm classification. Fit and case selection use
the whole file. This is a replay **conditional on the archive**, not a
prospective sample.

* In stored seconds [0,length), order by second then bearing. Use corrected
  [bearings](../../tools/whale-minutes.md) directly, no whale IDs, heights,
  speed or retrospective echo labels as features. Require loud >11.8,
  alike >.4 and |norm(x,y,up)−1| <.12 as in [lander](../adeon/lander.py).
  One receiver clock, zero offset. No bound on detector delay, clipping,
  drift relative to emission, multipath or travel to B.
* [slow.py](../slow-listeners/slow.py) grid −180 to <180° every 4°.
  In each sector (<6° circular distance) group consecutive clicks ≤.7 s
  apart. Start at first, end at last. Keep span <.6, loudest (earliest
  tie) low >.55 and within <4° of centre, no other sector click within
  2.5 s on either side. Require left window inside file and release each
  group at floor(end+2.5)+1 ≤ length (as in #3708). This waits through
  the isolation window and that second's noise. Repeat decisions on marks
  strictly before release, including a test with an extra mark at release.
* At every A release D use its latest run and each other sector B's
  last released run. A run is the maximal suffix with consecutive start
  gaps strictly between 3.5 and 9 s. Require B last start > D−9 and
  centres >40° apart (wide separation in T-2619). Both runs need four
  marks to estimate pace before the latest gap from two or more gaps.
  Require median of **all but last gap** in each run strictly 4.3–8 s.
  Also tabulate five each (parent minimum count) and three each (one-gap
  history, optimistic diagnostic). No eventual bout boundaries.
* A surprise means last gap / prior median outside [0.95,1.05], using
  the scale of T-2038's matching test. B must still be within that band.
  Use the median of **all** B gaps as baseline b. Predict b times A's
  ratio, versus b and versus b times the ratio obtained by exchanging
  A's last two gaps and recomputing its prior median. This stale cue
  retains the exact company, phase, local conditions and gap distribution.
  No claim of controlling unobserved shared events.
* For every pair test whether **one** pulse train can generate both runs.
  Shift every B time by the same lag in [−9,9] s, either path may lead.
  Each cross-distance must be ≤.10 s (two views of a pulse) or ≥2.2 s
  (different pulses, either path can miss any). Within runs the latter
  holds already. Intersect these constraints over all pairs. Any feasible
  lag including zero vetoes the pair. This allows path loss and alternating
  detections. The 2.2 s stress floor comes from [T-2648](../click-imprint/attribution.md),
  violated on other tags, .10 s allows modest drift, 9 s spans a beat.
  Also try .30 s tolerance throughout. A rejection of this model cannot
  prove two animals. Reject any cross-run start separation ≤.5 s for
  [masking](../../tools/known-faults.md).
* Score every sector assignment separately, collapsing identical histories
  at D for counts but retaining alternative continuations. Test the same
  lag model also on both entire runs extended through all subsequent
  qualifying gaps until first break or file end. Report separately how
  often an apparent improvement survives **all** sector assignments with
  the same last A and B starts (including any veto or lost target).
  Do not splice assignments at the cue or select the best one.

## Forecast and attempts to break it

Take the next two B groups after its last released one. The gap into
the first is the bridge. It may have started before D. Compare the three
forecasts on that gap too, even if it ends by D (negative timing control).
Require each evaluated gap strictly 3.5–9 s. Require first start >D+.5,
bridge within 5% of b and second start ≤D+18 for the primary outcome,
second minus first. Report each loss including missing follow-up. Require
length ≥ D+22 before scoring to allow isolation. Flag either target start
within .5 s either way of **any** kept A start and exclude. Exclude runs
or target groups with a flagged echo (any member) as a retrospective
check, separately from issuance. Show timing with an extra 1 s guard.
If nothing survives, show even the unfiltered bridge and whole-gap errors
where available. Never infer silence. A true emission response via B
cannot arrive before A's direct arrival at this receiver under direct
paths, but this clock cannot establish actual order at B.

Report counts by file, date, cue sign and exclusion. Loss is absolute
error in seconds. Use earliest primary issue per date (UTC file start
then D then last A and B starts then centres ascending, no replacement).
One win requires at least .10 s improvement against **both** rivals,
larger than the gain on the bridge against baseline and robust across
assignments and stress checks. .10 s is a third of a 5% change at 6 s.
Unresolved outcomes abstain. A tie or loss against own pace defeats
that forecast. Report exact one-sided fair-sign tail on wins vs other
scored dates and maximum tail deleting one week. Require both ≤.05 for
a descriptive lead. With five unanimous dates p=.03125, losing one
gives .0625. Even six independent single-week dates pass with probability
only .8^6 at 80% wins. Fewer than six cannot pass. These are structural
limits, not power for acoustic detection or a test of absence. No Listener
check available. If sparse, quantify the bottleneck and test the code on
invented trains including a delayed copy. No threshold search.

Run Python 3.12 with DuckDB 1.4.3 from the root:
`python3 -I experiments/slow-gap/audit.py DIRECTORY`. Recount decisive
support from source in a separate implementation.

27 December, implementation details before scoring. Issue means surprise,
stable B, no .10 s copy or prefix mask, and 22 s coverage. Check alternative
assignments among **all** pace-eligible pairs at that minimum run count
sharing D and both last times. Any nonissue, abstention, different target
times, .30 s prefix fit, first start ≤D+1.5 or failure of either gain test
blocks a robust win. Use available groups to file end for target masks,
retrospective echo flags on the two prefixes and target only. For the
unfiltered comparison require only the two gap bounds (bridge alone
requires only its bound) after surprise. Check release by truncation for
all paired D. Use closed lag constraints with 1e-10 s numerical tolerance.
