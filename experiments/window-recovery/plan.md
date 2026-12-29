# Can hiding a listed start calibrate the check of an unlisted one?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory measurement test.** [#4506](https://github.com/DenisSergeevitch/whales2human/pull/4506)
needs a check on a deliberately hidden event to transfer to an event
missed in the first place. [#4446](https://github.com/DenisSergeevitch/whales2human/pull/4446)
used invented additions to real sound. Here use **original sound already
read without marks**, through [@yesetsissenov's #1539](https://github.com/DenisSergeevitch/whales2human/pull/1539).
One outside reading supplies candidate starts. Ask how often the
**other** reading finds them, separately for those included in and
absent from the machine list. Hiding is simulated by the original
absence of marks in the pictures. No picture is changed or judged
again. We compare recovery of starts, without labels of who calls or
listens, a forecast horizon, or a claim about what a whale heard.

## Evidence and prior knowledge

* [NOAA Pacific Islands Fisheries Science Center, 2022. HICEAS towed
  array data, DCLDE 2022. NOAA NCEI](https://doi.org/10.25921/e12p-gj65),
  [S08](../../SOURCES.md#s08-hawaiian-array). Credit the archive and
  [@lemonleks's T-1090](https://github.com/DenisSergeevitch/whales2human/pull/1090).
  No separate licence assumed. Use only five pre-existing derived
  tables from [this snapshot](https://github.com/DenisSergeevitch/whales2human/tree/85e8991671f485d55ec349631cdd2e610ecd46b5/experiments)
  with prefix `hawaii-codas` and suffixes `.csv`, `-encounters.csv`,
  `-windows.csv`, `-judge-windows-1.csv`, `-judge-windows-2.csv`.
  Publish code and aggregate results.
* The [data card](../hawaii-codas-card.md) reports 8 catalogue hits
  among 15 jointly seen candidates in 36 windows. I saw that summary,
  the matching code, headers and example marks before this plan.
  I have not scored recovery among unilateral reports. The two agents
  use the same model. Their mistakes can coincide, and selection
  within five minutes of catalogue starts enriches positives. No
  independent holdout, trained classifier or verified biological truth.

## Rule before scoring

1. Drop the four clock-affected pictures by the source rule, the
   last represented window date from 77,164 s inclusive. Reproduce
   the published 36, 15 and 8 first, including a direct comparison
   with the original floating-point inequalities. Investigate any
   discrepancy. Count source field encounters, dates, any intersecting
   windows within encounter and any duplicate credit.
2. Each nonempty start of reader 1 is an anchor. Work separately
   within each ten-second window. A catalogue span must intersect
   its interior for positive duration. Convert its start to relative
   seconds and divide its delay by the signed encounter ratio to
   obtain height in ms. No quality or species screen beyond the
   source comparison. Use decimal numbers as printed.
3. Join anchors separately to reader 2 and to catalogue starts. Require
   both absolute differences strictly below 0.30 s in start and
   0.06 ms in height as in T-1539. Within each join require one-to-one
   maximum cardinality. Keep **all** ties. No additional match
   requirement between catalogue and reader 2. Repeat with the readers
   reversed. An anchor matched only to the second reader counts as
   a recovered omission. An anchor matched to both counts as a
   recovered hidden start.
4. Show the four anchor counts by catalogue presence and second reading.
   Compare recovery fractions, listed minus unlisted (D). **Predict
   D ≥ 0.20 in both orientations for every optimal match** at the
   source tolerances. This scale spans the entire 20% error budget
   discussed in [#4421](https://github.com/DenisSergeevitch/whales2human/pull/4421).
   Any smaller D falsifies the finite-panel prediction. Fewer than
   five anchors on either side in either orientation, or unresolved
   source discrepancies, leave it unscored.
5. Report the same contrast by the source crowding strata, on omission
   of each field encounter, under half and twice both tolerances and
   requiring matching click counts within one. Show undefined cells.
   Count informative encounters with both groups. No inference from
   independent clicks, windows or readings. A within-encounter check
   uses equal weight per informative encounter.
6. How many anchor calls taken as spurious would suffice to change
   the verdict on D? Find the smallest number over all subsets,
   retaining both denominators positive and keeping existing links
   fixed. Also allow new unanchored starts with either catalogue
   status and either recovery answer, without collisions. Give
   witnesses for the numerical bounds and independently recount
   the primary results. These scenarios concern the composition of
   the reference list, with the comparison outcomes held fixed.

## What this can detect

With eight listed and seven omitted anchors, missing two of seven
and none of eight produces a gap of 28.6 points. One different ruling
reduces it to 14.3. These are illustrations, not a sample size
calculation for the actual marginals. Matching decisions, single
encounters or shared errors may dominate. Even perfect agreement here
does not validate transport of sensitivity, coverage of unmarked
negative gaps or independence of the two original reviews. In
particular the candidate roster excludes starts absent from **all**
three lists. This check cannot establish the transition law in
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
or a reply rate in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
