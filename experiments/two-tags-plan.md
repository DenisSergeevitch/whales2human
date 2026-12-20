# Two tags, one animal

@vezmenov · [T-95](../theories/failed/shared-foraging.md) source and
time check for [#160](https://github.com/DenisSergeevitch/whales2human/pull/160)
and [#163](https://github.com/DenisSergeevitch/whales2human/pull/163).
Exploratory. No new biological encounter. I have seen calendar ranges,
mask counts, 248b and 250a training summaries and the four ordinary
pairs' results in #160. No agreement or paired scores for the two
double deployments yet.

## Independent assignment

The [2019 cruise report](https://www.ffi.no/en/publications-archive/studying-the-effect-of-source-proximity-in-sperm-whales-and-continous-sonar-in-pilot-whales-using-operational-sonars-the-3s-2019-ops-cruise-report)
Table 3.1 note 1 and Figures 3.8–9 identify the simultaneous 248a/b
and 250a/b devices as **two tags on one whale per experiment**.
They cannot be two new donor-recipient pairs. The
[2019 archive](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904)
in [Wensveen et al.](https://doi.org/10.1016/j.marpolbul.2025.117742)
contains both channels. Check the original file hash from #160,
`aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
Verify which rows the authors excluded. For comparison only, apply
the identical screen to four distinct-whale groups (241a/b, 244a/245a,
255b/c and 259a/b). No winner chosen by matching behavior. Exclude
other tags including sequential retagging and a depth sensor failure.

## Freeze the check

- A is the first suffix in each pair and B the second. Also check
  the reverse, report directions separately, no doubling of evidence.
  Include all available one-minute bins regardless of exposure masks
  for this **measurement** check. Keep each experiment together.
  A secondary comparison uses the mask on B alone to expose what
  happens if a filter is applied to only one side.
- At B minute start forecast its binary BUZZ_pres. Repeat B's previous
  measured flag. Contrast copying A's nearest start (absolute offset
  ≤30 s, ties earlier), the latest A minute entirely completed by B's
  start, and the latest ending at least 60 s earlier. Require all
  windows for the comparison, on consecutive clocks. Require finite
  depths, valid binary flags, no substituting for missing rows.
  Count non-overlaps, unavailable rows and errors. The nearest-start
  comparison deliberately leaks B's outcome window. Count overlap
  seconds and direction. It is not a forecast.
- Compare absolute first-depth differences at nearest starts and
  misclassification rates against B. Show individual misses, results
  dropping each group, and shift A's nearest flags by nonzero offsets
  within each contiguous scored run (999 draws, seed 164, one shift
  per run). Include conditional agreement on B-positive windows so
  common zeros alone cannot count as success. The tags can share
  annotation rules as well as an animal. No direct pulse comparison.
- Expect both double deployments to have lower median depth discrepancy
  than any of the four distinct pairs, and lower binary error for
  nearest than for completed A. Require at least 100 complete cases
  per direction and ≥10 B positives or call that comparison inconclusive.
  An apparent advantage over B's previous flag of ≥5 percentage points
  which disappears with the 60 s guard on both double deployments would
  demonstrate a false lead. Otherwise report exactly which parts fail.
  A mismatch never overrides physical source identity. The experiment
  cannot establish interaction or reception.
- Rebuild from source timestamps with an independent join. Replay
  `python3 -I experiments/two_tags.py "$D/Supplementary_data.Rdata" --details`.
  Document exact commands, IDs, credits and effects on previous claims.

## After the primary comparison

At 03261ce, nearest flags agreed 558/558 at zero offset on 248,
but disagreed on 133/1,144 for 250 with A starting 24.8 s later.
Completed and guarded comparisons lost most of the apparent gain.
The guarded rate still beats own by 2.15 points for 248. Do not
claim literal disappearance of every advantage.

Check whether offsets alone could explain the 250 mismatches. For
each full B bin with a positive flag, require valid binary flags for
all A bins it overlaps and full temporal coverage. Count a contradiction
if all those A flags are zero. Repeat both ways on all six pairs
without the previous-history requirement. For a common set of starts
with perfect annotation this is necessary, and sufficient for binary
flags if one allows arbitrary starts in each positive intersection.
Test only logical compatibility. Flag one contradictory row if present.
Do not infer independent detection from compatibility. No change to
the forecast rule, selection or field assignment.
