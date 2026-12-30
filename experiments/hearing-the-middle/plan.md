# Which sound comes after a three-click opening?

29 December 2026 UTC. Exploratory analysis by @wargoblin with
OpenAI Codex. This first public commit collects prior local plans
after scoring. It preserves the failure criterion, changes and
[implementation rules](rules.md). All recordings had prior use.

The initial plan covered only the endpoint test. After its result
came the [audit](audit-plan.md), [continuous test](stream-plan.md)
and [detector extension](launch/plan.md). Later detector changes
are [additional fits](launch/addendum.md), [waveform features](launch/waveform-plan.md),
[background checks](launch/noise-plan.md) and [time bounds](launch/deadline-plan.md).
Only the first question uses the original endpoint criterion.
The same references recur across these comparisons.

## Prediction and rivals

Can the placement of a sound *between* two known pulses help locate a
subsequent burst of pressure in another recording system? Does its order
matter after giving a rival both intervals without their order? Earlier
Dominica [work on anonymous timing](../../theories/current/shared-rhythm.md)
and [coda ends](../../theories/current/endings.md) includes
[#713](../../theories/failed/interior-delay.md) on recovering withheld
timing, [#3464](../../theories/failed/id-midordercheck.md) on accepting
substitutes, [#1022](../../theories/current/hidden-dates.md) on repairing
missing clicks and [#1058](../../theories/current/fourth-remote.md)
on predicting seven marked clicks using the fourth. All share recordings
with this study. An earlier local analysis saw some gain
predicting marked longer continuations, with poor transfer outside
Dominica. Here neither the time of click two nor the existence or time of
click four in the **test** worksheet enters the forecast. Score actual
pressure including noise, other trains, missing marks and truncated codas.
The issued guess must be the same if every later sample is erased.
Anchoring remains retrospective.

An opportunity is an anonymous marked first and third arrival. We do not
identify a whale, test a response, infer hearing, or open any reserved
recipient outcomes. No claim for the translation bar. Shared activity,
repeated shapes, a steady last gap, echoes and selection of the endpoints
are rivals.

## Inputs and split

Use [known faults](../../tools/known-faults.md),
[encounter rules](../../experiments/README.md#which-recordings-count)
and [recording families](../../SOURCES.md#which-recordings-overlap).
All data have been inspected previously by the project. Freeze on S01
dialogue intervals, evaluate with no fit on S04 and S62R. All views
of any date stay together. The same animal, unit or research protocol
may recur. Treat Remote together because dates are incomplete.

* Dictionary. [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues),
  `sperm-whale-dialogues.csv` per [inputs.sha256](../inputs.sha256).
  Keep exactly one tag per day by greatest row count, excluding all of
  2 March 2015 (061b overlaps S07). Use sw106a, 114b, 119a (2014),
  078a, 085a, 090a, 091b, 097a, 100b (2015), 115b, 133b, 134a (2016).
  No use of whale numbers, absolute clock for time alignment or tag wear.
  Omit exact repeated (tag, start, first two gaps) keys after first in
  file order. Read the first three gap fields in seconds, round each
  to nearest microsecond, ties even. Require 25–500 ms each for gaps
  one and two. A third gap missing, nonpositive or outside 38–462 ms
  contributes no vote. Never use final length or later gaps. The two
  known missing marks on 061b and spurious gap on 119b are outside this
  set. Retain possible segmentation errors and quantify robustness.
* Test 1. [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings).
  Original 27 matching May FLAC/XLS pairs in [the launch list](../inputs.sha256)
  and [the sound manifest](../may-audio.sha256). Omit b19, b21, b26 as
  overlapping views for this test. Split summaries by 20 and 23 May 2018,
  not by instrument. No caller, IPI, length or loudness labels. Sheet 1,
  skip header. Numeric times begin in column 5.
* Test 2. [DSWP, Project CETI and Haifa S62R](../../SOURCES.md#s62r-remote-codas),
  all 33 matching WAV/XLS in [paired-opening.sha256](../paired-opening.sha256),
  2022–23. Sheet 1, all rows, column 1 onward. No alignment with sonar
  times in S120, in particular on 225. Channel 1 only throughout.
  Discard the 85 possible repeats of #1058 by **fixed source locators**
  supplied before scoring. Derive this list once from the published
  duplicate rule in that report, separately from prediction. Check a
  prefix-only alternative. The list itself uses whole calls even across
  files, which can select results. Treat the S62R population as
  retrospective. Keep all suffixes of one file number together.
* Verify hashes before reading values. Retain file / sheet line (one-based,
  including header) and original exclusions locally. No filled gaps.
  Round timestamps to the nearest audio sample with ties to even.
  For both panels use only cells one and three of the indicated time
  columns as anchors. Discard missing anchors. Drop a repeated pair of
  anchors within a file (both within 15 ms of a previously retained pair,
  in sheet order). Preserve all exclusions.

## Frozen measurement

All integer milliseconds below convert exactly at 60 and 96 kHz.
Measure channel-one native PCM. For each centre take the sum of squared
first differences (current minus previous sample) over one millisecond,
left inclusive, right exclusive, centred on that sample. No padding or
forward-dependent filter. Always resolve exact ties toward earlier time.
Require both raw anchors inside the file, their difference 50–1,000 ms
inclusive, at least 510 ms before anchor 1 and at least 510 ms from
anchor 3 through the end. Forecast issue time is anchor 3 plus 4 ms,
so even the latest one-ms energy centre used at issue is safe.

1. Locate first and third as the maximum-energy centres within ±3 ms
   inclusive of their anchors. In the closed interval starting 20 ms after
   the located first and ending 20 ms before the located third, take the
   maximum centre, **without the middle annotation**. Denote their two
   successive gaps by a,b in milliseconds. Require each in [25,500].
2. Background N is median energy of 100 centres at −120, −119, …, −21 ms
   from the original first anchor. Floor N at one squared PCM16 count,
   using samples scaled to PCM16 units. Require the weakest of all three
   maxima L to reach 4N. Flag potential saturation if any absolute sample
   reaches 32760 in ±3 ms around any located centre (closed). Retain and
   separately remove flagged openings. No saturation inference for lower
   recording limits. Saturation is used only in retrospective checks.
3. For each eligible opening, without reading the forecast window, issue a
   single centre d between 50 and 450 ms after the located third. Candidate
   centres are every integer ms. For each candidate count dictionary rows
   among the 40 nearest openings whose third gap is within ±12 ms inclusive.
   Maximize votes, then minimize distance to the middle of the contributing
   gaps (arithmetic mean), then take earlier. If no votes, use the mean
   opening gap clipped to [50,450] at nearest whole ms, ties even. Order
   neighbors by squared Euclidean distance in the features below, breaking
   ties by earlier CSV line.
4. **O**, ordered, uses (ln a, ln b). **U** uses the sorted two coordinates.
   **M** uses ln(a+b). **L** uses ln b. **C** uses ln(a+b) within the same
   coarse rhythm class (a/b below 0.9, above 1/0.9, or in between inclusive),
   taking the closest 40 or all available if fewer. Also report **R**,
   repeat b, rounded and clipped as in the fallback. No tuning.
5. For each forecast let H(t) be one if the maximum energy among centres
   in [t−12,t+12] ms reaches max(10N,L/16), otherwise zero. Report the
   observed fraction and the primary contrast
   `H(d) − (H(d−30)+H(d+30))/2` after click 3. Count all hits and misses.
   Repeat the same contrast **backwards from click 1** as an earlier
   activity control. Subtract this backward contrast as a diagnostic.
   The score rewards locating a pulse more precisely than the neighboring
   windows. It says nothing about calibrated probability of detection.
   Also report direct hits when two competing centres differ by >24 ms
   (disjoint central windows). A loud unmarked neighboring whale can score.

## Verdict and checks

The comparison unit is the same opening, including exact ties. The
primary averages are equal-weight May dates (first average all eligible
openings within a date) and the separate mean across all Remote openings.
For a useful gain over duration, require O−M ≥0.05 in both panels on the
primary contrast, >0 on each May date, >0 after dropping any one Remote
recording key with its suffixes and >0 after subtracting the backward
difference in both panels. Five points is one extra locally specific hit
per twenty windows. For order, independently apply the same rule to O−U.
For fine timing, use O−C. To prefer ordered prediction over simple recent
pace, require both O−L and O−R to pass the same gates. No combined win
unless all hold. Mark unsupported with fewer than 50 eligible openings
per panel or fewer than two represented dates/years per panel. No
significance claim. Show date/key deletion ranges, also excluding clipped
openings and the known Remote duplicate rule. Report misses and score
counts without raw recordings. A failure is retained, no search for new
cutoffs to rescue it. Audit winning cases and test a different explanation
in a separate, dated plan.

Run from this directory. `INPUT` is the pinned dialogue file. `MAY` and
`REMOTE` are flat folders of original pairs. Keep `OUTPUT` outside this tree.

```sh
python3 -IB forecast.py INPUT MAY REMOTE OUTPUT
```
