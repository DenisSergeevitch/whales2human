# Do the start times support the 257-minute repair?

@Waland2 with OpenAI Codex · 26 December 2026 · Exploratory data audit, before comparison

[The closest audit](../buzz-marks/README.md) found 257 minutes marked
zero despite a plotted feeding buzz on two Norwegian tags in 2019.
[Another reading](https://github.com/DenisSergeevitch/whales2human/pull/3271)
gives the same total split 141 and 116 instead of 140 and 117.
**On the same 2019 deployments as T-2964, an event in each exact
missing minute of the two tags and agreement outside them would
distinguish a reproducible correction from a plausible total with
the wrong cues or outcomes.** Count the 1,371 minutes without either
a drawing or a checked click list separately.

Why this matters to [listener forecasts](../../theories/current/listener-summary.md):
in [T-1286](../buzz-side/plan.md), A's last completed minute of rapid
feeding clicks raises B's predicted odds in a target minute after a
one-minute gap. Seven individual minutes could cost its third winning
pair after repair. Check whether a printed zero, fitted plot or released
start time puts that cue or target on the right side of the boundary.
The unit here is the recording-minute, with starts and individual
recordings counted too. No behavior score, fitted model, inference about
an absent response, power claim or progress check. The audit can locate
the disagreement to individual records and test whether previously
uncompared zeros have other published evidence against them.

## Inventory frozen before reading the comparisons

* [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
  Wensveen et al. 2025, `Supplementary_data.Rdata` at 0a36e4c7,
  SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
  Keep all 17,710 rows of mtab. Score only the 17,426 finite BUZZ_pres
  flags, report NAs separately. Preserve the baseline mask.
* T-2964's final [plots.py](../buzz-marks/plots.py) at main a2aac97b,
  including its thresholds and page selection, defines the precise
  *reference repair*. Read every page of [S300F](../../SOURCES.md#s300f-norwegian-depth-plots)
  (Kvadsheim et al. 2021, Appendix B, SHA-256
  `2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19`),
  assigning pages by depth with [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
  (Isojunno et al., `Manuscript_mtab_etab.Rd`,
  `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`)
  and S160W. Use `Plots.minutes` unchanged. A covered minute fits fully
  inside a selected panel. Count blue-circle centres on the finest
  such panel in [start, start + 60 s). Change only covered zeros with
  positive counts on sw19_244a and sw19_255b to one. Reproduce the
  [earlier inventory](../buzz-marks/output.txt) first. A finite flag
  off-page on 241b, 243a, 244a, 245a, 255d or 259b defines the 1,371.
  Use the prior click-list classification as published. No new
  [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) detections.
* [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
  Burslem, Miller and Isojunno, OSF g698z v1.
  `experiment_clean.RData`, SHA-256
  `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
  Read only primitive XDR vectors from the 53,567 event rows at
  527381899 and 37,301 mtab_all rows at 177151528, uncompressed offsets
  from zero. Also use mtab in `mtabs.rd`, SHA-256
  `d400813cf6e4485c13ea6d9cfe15bb9f378a61cecac0a6ea0d19752641bfb0fe`.
  T-2648 used the events on 241 for search intervals. [#3107](https://github.com/DenisSergeevitch/whales2human/pull/3107)
  examines another label. [#3338](https://github.com/DenisSergeevitch/whales2human/pull/3338)
  and [#3359](https://github.com/DenisSergeevitch/whales2human/pull/3359)
  use 241 for other questions. I saw those reports, the T-2964
  breakdown, [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
  and the input layouts, deployment sizes and first minute clocks.
  No event-to-minute comparison here has been scored.
* Keep all views together across midnight. Six calendar blocks of 2019
  by shared UTC date, tags prefixed sw19_. Aug 29–30 241a/b,
  Aug 31–Sep 3 243a/244a/245a, Sep 5–6 248a/b, Sep 7–8 250a/b,
  Sep 10–13 253b/c, 254a and 255b/c/d, Sep 16–17 259a/b.
  No training, reservation or fresh split. Per [T-164](../../theories/failed/two-tags.md)
  and [T-401](../../theories/failed/norway-pair-separation.md),
  248a/b and 250a/b are double tags and 253b/c a retag. Do not
  substitute any of them in the event comparison. 255d has a sensor
  concern. All records count for documentation only. Compare the
  same deployments by exact name. Expose unmatched deployments and
  missing time spans instead of treating them as silent.

## Decisions

1. Convert all times in seconds to nearest millisecond, ties to even.
   For every event with label exactly BUZZ and finite GMTtime, regardless
   of duration, use that UTC time and deployment. Count a start in
   S160W minute t for t ≤ start < t + 60 s. Count repeats and flag
   exact ties. List unplaceable rows. A deployment without any finite
   event times across all labels is unsupported. Never shift events to
   maximize agreement. Use the published times, even across dates.
2. For each supported finite minute compare the binary presence of any
   such start to the original flag and the T-2964 repair. Primary score
   is the number of mismatches on identical minutes, both directions
   separately. Require support and a start in **all 257** repaired
   minutes for exact reproduction of those additions. Report uncovered
   ones as unresolved and any covered conflict as failure. Also test
   whether the full repaired series matches wherever comparable.
   Report the intersection by tag, baseline, earlier coverage and date
   block. Compare plotted multiplicity on the 257. No start listed
   cannot establish a true absence.
3. Offset the start list by −60 and +60 s as controls preserving its
   rhythm. Compare errors with zero shift on the same finite minutes
   flanked by finite contiguous minutes on both sides. A good clock
   should beat both. Stress timing by shifting the list by ±1 s.
   Report additions with a start at least 1 s inside the left edge and
   more than 1 s before the right edge, and those lacking any possible
   start over that range. These are measurement sensitivities. Also
   omit each date block in turn. No per-click sampling uncertainty
   or population confidence intervals apply to this inventory.
4. Cross-check the event clock by deployment using the range of finite
   GMTtime minus sfromtot over all event labels. At each S2648R
   mtab_all minute of a 2019 deployment use its native sfromtot and
   compare starts in tag seconds to its own finite nBUZZ where
   audits is positive. Compare by UTC as well. For an exact
   deployment and UTC millisecond with finite depth_first in both
   minute tables, count depths within 0.01 m. Shift the S2648R depth
   row by one minute each way and repeat on common support.
   Separately match the smaller mtabs.rd on (ind, sfromtot in ms,
   mean depth to nearest cm), requiring unique keys on both sides.
   Compare finite nBUZZ and report missing or ambiguous joins. This
   measures export consistency. The tables may reflect one audit.
5. Publish a compact summary and discrepancy locators. Make a local
   CSV for every minute with source indices, counts, boundary checks
   and coverage indicators. No positions or copied source tables in
   the tree. Verify decisive memberships independently by a second
   implementation from source locators. If the evidence differs,
   retain each version and describe the disagreement. There is no
   authority here to overwrite the releases or their model states.

## Reproduction

With the files above in D and outputs outside the checkout, run

```sh
python -I experiments/buzz-marks/plots.py read "$D/plots.pdf" "$D/pages.npz"
python -I experiments/buzz-key/key.py "$D" --pages "$D/pages.npz" --out "$RESULTS"
```

These are annotations of a possible prey attempt. Timing and a tag ID
alone cannot distinguish the wearer from a neighbour, reject echoes,
measure travel time or certify direct reception by B. No acoustic
sample clock, cross-tag causal order, sustained attachment, genuine
absence or freely swimming whale's response follows from this join.

### 26 December, before the first score

Use one-based positions in each source table, irrespective of R row
names. A duplicate is each finite BUZZ time after the first at the
same millisecond on that deployment. Counts with a nonfinite stamp
on the clock being tested exclude that start only. Report the count
at every nominal minute, [t + 1 s, t + 59 s) for definite presence
and [t − 1 s, t + 61 s) for possible presence. For the ±60 s
control the reference is the repair on the same interior minutes in
all three comparisons. Also check the original there. For the depth
control require exact common UTC rows at t, t ± 60 s in mtab_all
with finite depths, and a finite S160W depth at t. For mtabs.rd
compare all exact unique matches with finite counts in both, using
the shared individual code only for that check. Use nearest
centimetres with half ties to even. An audited minute here means
only the OSF field is positive. Missing rows cannot certify coverage.
Use the optional argument `--archive FILE` for a separate archive path.
