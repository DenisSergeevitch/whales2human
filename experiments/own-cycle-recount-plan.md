# Plan: a separate recount of T-516 and two rival checks on the same 2018 tags

Track `T-1132`, owner @prokopchukalexan, PR [#1132](https://github.com/DenisSergeevitch/whales2human/pull/1132). Written and committed before any interval,
count, hazard or rotation for this question was computed by this branch's code.

**Status: reproduction and sensitivity analysis on already-seen recordings. Exploratory, not
a confirmation.** No new recordings are used. Nothing here can move a progress-bar check.

## Question

[T-516](../theories/current/may-own-cycle.md) reports that on the May 2018 S04 tags a wearer
starts fewer codas in the 2 s after another whale's coda ends than its own calling cycle
predicts: O 31 vs E_own 39.77, HR 0.676 (profile 0.451–0.985), rotation p 0.006, HR 0.648 on
20 May and 0.745 on 23 May. [T-1059](../theories/failed/audio-caller-check.md) (#1059, merged
as inconclusive) reports that a caller check with audio-measured pulse intervals (IPIs) moves
the HR to 0.937 ("erased" under its frozen rule), but count-matched random removal reaches that
value in 12–31 of 100 draws.

1. Does the T-516 number come out of the raw worksheets with an implementation written from
   T-516's frozen rule alone, with a different worksheet reader?
2. Does it survive two rivals:
   - **Caller rival:** the "other whale's" codas that carry the shortage are mis-assigned
     wearer codas (the wearer's own refractory pause after its own coda).
   - **Structure rival:** the shortage comes from bout structure (the wearer is quieter while
     other whales are calling) and the follow-up rules, not from the 2 s after a coda end.

## The two competing claims as read before scoring

- **T-516 (@Takexito):** at equal time since the wearer's own last coda ended, with recent
  other-whale and own calling adjusted, a finished non-wearer coda in the last 2 s lowers the
  wearer's start hazard (HR 0.676). Frozen gates passed: β_cue < 0, rotation p_lower ≤ 0.05,
  held-out gain > 0, β_cue < 0 on each date alone. Weaknesses stated by the author: about 35%
  power, sw140b supplies 21 of 31 cue events, and without the uncertain-assignment sheets
  sw140b/27 and sw143a/8 the profile interval includes 1.
- **T-1059 (@lemonleks):** removing other codas whose audio IPI lies within 0.10 ms of the
  wearer's signature (125 of 241) gives O 23 vs E_own 22.48, HR 0.937 (clip jackknife
  0.635–1.381), "erased" under its frozen rule. Its own post hoc checks show the removal is
  not distinguishable from removing as many random other codas (P 0.129 from all 241, 0.317
  from the 170 with a reliable audio IPI), so it was merged as inconclusive. It does not show
  that the residual is gone, and it does not show it is robust.

## Inputs

- [S04](../SOURCES.md#s04-may-recordings), first sheet of the 27 launch worksheets
  (`experiments/inputs.sha256`) plus `sw140b_Coda_19`, `_21`, `_26`
  (`experiments/sensor-shape.sha256`), read for the duplicate screen only. Download links:
  `experiments/onset-sources.tsv` and `experiments/join-may-files.txt`. Every file is
  SHA-256-checked before parsing; the script aborts on any mismatch.
- **Reader:** a standard-library OLE2/BIFF8 reader written for this check (no `xlrd`). All
  earlier S04 implementations of T-516 (#516 scorer and checker, #738, #888, #1059) used
  `xlrd`, so a reader error common to them would not have been caught.
- **Not replayable here:** T-1059's audio IPIs need the 60 kHz FLACs and a FLAC decoder, which
  the Python standard library does not have, and no per-coda audio-IPI list is committed. Its
  audio variant is compared by published numbers only; its count-matched random-removal null
  is recomputed (variant A4).
- The date convention (sw140 = 20 May 2018, sw143 = 23 May 2018) is taken from the S04
  ledger; T-516's S01/S19A cross-check of the day-of-year convention is not repeated.

## The rule as I read it (primary, P0)

T-516's frozen plan (`experiments/may-own-cycle-plan.md`) with its review corrections 1 and 4
(screen-only views are read for duplicate flags; flagged non-wearer rows are not rotated).

- **Rows.** First sheet; col 0 `Coda size`, col 1 `Focal`, click times from col 4. A sheet
  with any `Focal` other than 0 or 1 supplies no case and no covariate (8 sw140b sheets are
  expected to be such). Unknown end: coda size ≠ number of times, or fewer than 2 times;
  blocked span [first, last + 7 s]; never a covariate.
- **Cross-view duplicates:** a wearer row and a row of any role on another tag of the same
  date (all 30 sheets), equal click count and every gap within 2 ms: both flagged.
- **Shared clicks / echo copy** screens for non-wearer rows as in the plan (≥ 2 clicks within
  1 ms of one wearer row's clicks, or first click within 1 ms of any wearer click; or same
  count, all gaps within 2 ms, onset lag in (0, 1] s after a wearer onset).
- **Clusters:** per sheet, all rows sorted by (first click, line); join if first click ≤ 30 s
  after the running maximum last click; cluster end = maximum last click.
- **Case:** origin E = last click of a wearer row; target = next wearer row by (first click,
  line). Follow-up to the first of: event (next wearer start in the cluster within 60 s),
  60 s, cluster end, first click of a flagged row in (E, stop), entry into a blocked span.
  Exclusion order: focal unknown, unknown end, duplicate flag (W flagged or a flagged row
  meeting [E − 60, E]), own overlap, origin blocked, no follow-up, else retained.
- **Covariates at t = E + e:** z = 1 if a retained, unscreened non-wearer row has its last
  click in (t − 2, t]; a = log(1 + n), n = such rows with last click in (t − 60, t − 2];
  w = log(1 + m), m = wearer rows (not unknown-end) with last click in (t − 60, t].
- **Model:** Cox partial likelihood stratified by tag, clock = elapsed e since E, Breslow
  ties, ridge λ = 1 on all coefficients, Newton–Raphson from 0. HR = exp(β_cue).
- **Counts:** O = events with z = 1; E_own = Σ over events of the mean z in its risk set.
- **Rotation null:** 499 draws, `random.Random(20261221)`, rotation-major, sheets with roles
  sorted by name, clusters in start order, k = randrange(1000000), u = k/1e6 · L; retained,
  unflagged non-wearer rows shifted as a block, first click ≥ cluster end moved back by L.
  p_lower = (1 + #{β_r ≤ β̂}) / 500.
- **Held-out gain:** leave one date out, mean over held-out events of the full-minus-base
  log partial-likelihood term (base x = (a, w)).
- **Profile 95% interval** for β_cue by bisection (twice the drop ≤ 3.8415).

I have not read T-516's scorer or checker. I may read their data-loading code only after my
own reader has produced counts, to diagnose a discrepancy, and will say so if I do.

## Reproduction criteria (fixed now)

- **Reproduces exactly:** cases 244, starts 234, O 31, |E_own − 39.77| ≤ 0.01,
  |HR − 0.676| ≤ 0.001, date HRs within 0.001 of 0.648 / 0.745.
- **Reproduces approximately:** case and start counts within 3, O within 1, HR within 0.03,
  HR < 1 on each date alone. Every differing row is listed and explained.
- **Does not reproduce:** HR ≥ 0.90, or HR ≥ 1 on either date alone, under this rule.
- Anything else: **discrepant**; the rows are listed and the verdict waits for an explanation.

## Rival checks (all on the P0 cohort unless stated)

**Caller rival.**

- **A1, uncertain sheets out:** sw140b/27 and sw143a/8 removed from cases and covariates
  (still read for duplicate flags).
- **A2, IPI-free certified callers.** A retained non-wearer coda is *certified other* if its
  [first, last] click span overlaps the span of a wearer row (not unknown-end) in the same
  sheet: one whale cannot produce two overlapping codas, so, given the wearer label, it is
  not the wearer. The cue is split into z_cert and z_unc (all other retained non-wearer
  codas), fitted together with a and w. This uses no IPI. Read only if E_own for z_cert ≥ 8.
- **A3, worksheet-IPI far callers (secondary):** certified also if its worksheet IPI differs
  from the median worksheet IPI of the wearer rows of the same sheet by more than 0.30 ms
  (three times the T-465 band). Reported with A2's split, same read rule. Worksheet IPIs are
  noisy (T-1056/T-1059), so A2 is the primary caller check.
- **A4, count-matched random removal (T-1059's null, without audio).** 200 draws,
  `random.Random(1059)`: remove 37 / 61 / 27 random retained non-wearer codas on sw140a /
  sw140b / sw143a from the cue only (they stay in a), as T-1059's frozen variant does. Report
  the median HR, its 2.5–97.5% range, and the share of draws with HR ≥ 0.937 and HR ≥ 0.90.

**Structure rival.**

- **B1, near-shift null (bout structure kept).** 499 draws, `random.Random(516)`: per cluster
  draw s uniform in [3, 10] s and a random sign; shift the cluster's retained, unflagged
  non-wearer rows as a block by ±s, wrapping by L as in the rotation (a row whose shifted
  first click is ≥ cluster end moves back by L, one whose first click is < cluster start
  moves forward by L). This keeps which stretches of a wearer silence have other whales
  calling, and moves the ends by a few seconds. p_near = (1 + #{β_s ≤ β̂}) / 500.
- **B2, cycle and follow-up definitions:** clock from the wearer's own last *start* instead of
  its last end (cases unchanged, the covariates still evaluated at sheet time); 60 s cap
  replaced by 30 s and by 20 s.
- **B3, cue windows:** (0.25, 2], (0, 1], (1, 2], (2, 4] s (each refitted with its own z; a
  uses the window's lower edge).
- **B4, duplicate views:** without sw140a (sw140a and sw140b may record the same events on
  20 May); without sw140b.

**Uncertainty and dominance.** Two recording dates are the only independent units
(sw140a and sw140b share 20 May). Report: per-date fits, per-tag O / E_own, leave-one-tag-out,
and a leave-one-clip-out range (descriptive: clips on one date are not independent). No
interval is claimed at the date level; with two dates none can be computed.

## Readings (fixed now)

- **Caller rival does not explain it** if A2 HR_cert < 0.90 and HR_cert < 1 on each date that
  has E_own_cert ≥ 4. **Caller rival explains it** if A2 HR_cert ≥ 0.90 and HR_unc < HR_cert
  (the shortage sits in the uncertain cues). Otherwise, or if E_own_cert < 8,
  **caller rival unresolved**. A4 is read only as: is HR ≥ 0.937 common (≥ 10% of draws)
  under random removal of 125 codas? If yes, T-1059's "erased" is not specific in this
  implementation either.
- **Structure rival does not explain it** if p_near ≤ 0.05. **Structure explains it** if
  p_near > 0.20 while the rotation p_lower ≤ 0.05. Between: **structure rival unresolved**.
- **Overall:** "reproduces and survives the tested rivals (exploratory)" only if the
  reproduction holds (exactly or approximately), neither rival explains it, and HR < 1 on
  each date alone in P0, A1 and B4. "Reproduces but does not survive rival X" if X explains
  it. "Does not reproduce" by the rule above. Otherwise "reproduces, rivals inconclusive".
- A held-out confirmation is impossible: every S04 date has been used. The next decisive test
  needs new paired tags.

## Abstentions and what cannot be excluded

- Sheets without roles, unknown-end rows and flagged rows abstain as in T-516.
- Annotated excerpts: no annotation is not silence; follow-up stops at cluster ends.
- A2 trusts the wearer label of the overlapped coda. It certifies callers only near wearer
  codas, so certified cues sit early in the wearer's silence; the own-elapsed clock compares
  them at equal elapsed time, but the certified set is not a random sample of cues.
- Timing alone cannot tell the wearer holding back from other whales timing their ends
  (T-901). A third whale driving both cannot be excluded.

## Already seen before this plan (prior exposure)

- T-516's page: all its reported numbers, sensitivities and corrections; its frozen plan.
- T-738's, T-888's and T-1059's pages and index summaries (HR 0.644 with worksheet IPI
  removal, 0.937 with audio IPI removal, random-removal P values, band sweep), #1059's checks
  file header and gate output (per-tag near counts 37 / 61 / 27).
- Titles and opening lines of PRs #997, #1056, #1068, #1081, #1083, #1085.
- No S04 row has been parsed by this branch. The S04 files were downloaded and their
  SHA-256 verified (30 / 30) before this plan; nothing else was computed.
