# What happens at one clock origin?

2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex.
Exploratory method audit on `27f76feef04ff7e679d5665b2ddeef51d8503d30`.

On the same Hawaiian detections as [#5005](https://github.com/DenisSergeevitch/whales2human/pull/5005),
@kirill-developer's H2.2 reports 97.24% widely separated hydrophone
delays among resolved pairs forced to overlap in one printed second.
If that clearance of 95% depends on averaging the clocks before taking
the fraction, **some single shared clock origins will miss 95%**.
If every origin with support passes, the prediction fails. An empty
denominator is unscorable and counts separately. A lack of any
resolved pair at every origin leaves the test open. No revised verdict on
their pooled rule. This asks which other interpretations of the rate
are justified.

I saw their [report](https://github.com/kirill-developer/whales2human/blob/fe532d5ce2/theories/current/clock-bound-subsecond.md),
including the single same-direction forced pair with lag 0.8752 s,
the 86.73% rate after dropping 19 July, their code, a few source headers
and example rows, and verified the hashes. The one pair motivates a
worst-origin check. I have not computed the exact phase distribution,
distinct-pair ratio or range. This tests weighting of known marks.
There is no held-out split or reserve. [#4493](../../theories/current/clock-bound.md)
bounds two spans. [#4494](../../theories/current/stamp-runs.md)
bounds joint schedules. Neither measures a delay contrast or establishes
animal identity. Also checked [the guide](../../theories/current/shared-rhythm.md),
known faults, concurrent work and [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Inputs and pairs

Reuse [S08](../../SOURCES.md#s08-hawaiian-array) by NOAA PIFSC, HICEAS 2017,
DCLDE 2022 (DOI 10.25921/e12p-gj65). Only the two derived tables
by @yesetsissenov, [#1539 / #1764](../hawaii-codas-card.md), v1.1
tables with v1.3 warnings. Pin SHA-256 before reading.

* `experiments/hawaii-codas.csv`:
  `04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0`.
* `experiments/hawaii-codas-encounters.csv`:
  `5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66`.

Copy the [parent's H2.2 protocol](https://github.com/kirill-developer/whales2human/blob/fe532d5ce2/experiments/clock-bound-subsecond/plan.md).
Use all 2017 streams in those tables. Within a single encounter string,
sort by start, end, CSV line (header = 1). Never pair across streams.
Keep whole field_encounters together; list dates of selected streams
and omit each whole contributing field encounter. The five development
dates 16, 19, 31 July, 18 September and 28 October and the numbered
recordings are all reused. No independent observations are being added.

1. Reject any flag token endfire, double, echo. Require sharp_db ≥12,
   as in Tier A (expect 1,150 marks on 10 field encounters). Consider all
   distinct unordered row pairs whose starts could share a whole second:
   later minus earlier start strictly below 1 s. Require both printed
   end−start spans ≥1 s. These are the only same-bin pairs that could
   enter the forced subset. No further ceiling, nearest-neighbor
   screen or thinning. Verify subsecond overlaps but recognize this is
   necessary by construction.
2. With absolute difference in delay_ms ≤0.40 ms classify as close,
   ≥1.00 ms as separated, else ambiguous. Retain ambiguity counts,
   exclude them from the fraction separated/(separated+close).
   A shared direction need not mean a shared caller. Different delays
   can arise from separate paths, motion or errors. Do not treat this
   as testing the number of whales or whether either heard the other.
3. For each phase u in [0,1) replace both starts t by floor(t+u).
   Count a pair if its two integers agree. Reproduce the ratio pooling
   all hits at u=0,.01,...,.99, also showing u=0. Use exact printed
   decimals throughout. Check the parent result to four places; if it
   differs, give its binary float counterpart and explain before drawing
   a conclusion.

## What is averaged

* Count each resolved pair once across the union over all phases. A
  pair with lag d has measure 1−d of shared-bin phases. Verify the
  ratio of integrated counts by this second formula. Short lags thus
  get more weight in the pooled rate than in the union.
* **Primary**: one shared phase for all rows. Sweep every interval
  cut by 0, 1 and (−t modulo 1) for participating starts. Evaluate
  at left edges, right excluded. For each interval count separated,
  close and ambiguous pairs. Report extrema of the supported fraction,
  total measure passing 95%, failing it and empty; the mean of fractions
  conditional on support; the ratio of integrated counts. Report at
  least one failing example if available. No inference of sampling
  precision from either phases or pairs.
* **Other clock model**: one independent uniform phase per field encounter
  shared by all its streams. Convolve integer count distributions with
  masses given by phase-interval widths. Report the same summaries.
  This is a sensitivity model, not a claim about clock management. Full
  encounter deletions and actual pair counts address concentration.
* Repeat the shared-clock check at the parent's wider 3.50 ms separation
  criterion, with 0.40 ms unchanged and intervening differences excluded.
  Separately replace sharp_db by likely ≥.5 (Tier C with same flag bans,
  at the original 1.00 ms). As a guard for the July 1706 front-channel
  warnings, drop all July streams together from Tier A. Keep no inferred
  silence or coverage claims; short files, clutter, detector bias,
  shared echoes and the use of later context in likely remain limitations.
  No source tapes or new measurements. These controls cannot rescue a
  failed primary prediction.

Independently rebuild the primary result with all 10,000 possible
0.1 ms offset ticks, which cover every change at the published precision.
Check an artificial pair crossing an integer edge and a tie. Stop on
a digest or unexplained arithmetic mismatch. This resolves a timing
assay's dependence on phase; a physical test needs independently assigned
callers and direct paths.
