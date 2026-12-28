# Plan · Is a click hidden under the listener's own click a usable natural experiment?

Stage 5 (Cause) · lane cause-natural · branch `cause-own-click-mask` · 26 December 2026 · exploratory (the table has been read by many earlier studies; see "Data already examined")

Owner: unassigned in this local run (the contributor's GitHub handle goes here at submission). Agent: Claude Opus 5.5 (Claude Code) chose the question, wrote this plan before any outcome was computed, wrote the scorer and the report.

## Stage and check this study could move

- **Stage 5 · Cause, check `found`** (currently 0 of 4). It would pass only if all of these hold: the instrument is observable (A1) and balanced (A2), a collision lowers the wearer's copying of the other coda's type (risk difference below zero, date-bootstrap 95% interval wholly below zero, one-sided permutation p ≤ 0.05), and the placebo shows no such difference (its 95% interval contains zero).
- Any other outcome leaves the bar where it is. A clear demonstration that the instrument fails A1, A2 or the power bound (F) is the expected kind of result and is reported as a full result.

## The idea

Playback is not allowed here. A natural experiment needs something that removes a call, or part of it, for one listener for reasons unrelated to what the whales are doing. A candidate exists inside every overlap. When another whale's coda overlaps the tag wearer's own coda, some of the other whale's clicks arrive within a few milliseconds of the wearer's own clicks. The wearer's own click is by far the loudest sound at its own head, so a click arriving then is plausibly masked for the wearer (and, symmetrically, for the other caller). Whether a click lands inside that window depends on the millisecond phase of two click trains whose gaps are 100 to 300 ms. If that phase is an accident, a collision is as-if random given the overlap, and comparing collided with clean overlaps estimates what *hearing every click* of the other coda does to the wearer's next coda.

Assumptions (each is tested, not assumed):

1. **Observable.** The table lists a colliding click where it happened. Risk: annotators drop or merge a click that sits under the wearer's click. [T-2524](../../theories/current/second-voice.md) already found, over all 965 overlapping S19A pairs, far too many marks under 1 ms apart (one click entered in both rows) and too few 1 to 20 ms apart (ratio 0.71). Here this is re-asked for the wearer-versus-other pairs with the coda-level indicator this design needs.
2. **As-if random.** Given how much the two codas overlap and how dense their clicks are, a collision is unrelated to the whales' state. Risk: whales time clicks against each other ([T-451](../../theories/current/click-avoidance.md) found shifts leaning *toward* the other click, inconclusive; [T-2655](../../theories/failed/near-collision.md) found no 30 ms dodge in hunting clicks).
3. **Exclusion.** A collision affects the wearer's next coda only through what the wearer hears. Not testable in this table; named as a limit.
4. **Enough room.** The outcome must carry an association large enough that removing it is detectable. Copying the other voice's type has looked weak beyond the wearer's own history ([T-15](../../theories/failed/count-copy.md), open [#317](https://github.com/DenisSergeevitch/whales2human/pull/317)), so this is measured (F).

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table, `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (matches `experiments/inputs.sha256`). Columns used: `Tag`, `REC`, `Date`, `TsTo`, `Duration`, `nClicks`, `ICI1..ICI40`, `Focal`, `guy_coda_type`. Rows with missing `Focal` (sw133b, 157 rows) are excluded and counted. No S06 movement data are used, so no compass, posture or pressure repair applies.

Click times: `TsTo + cumulative sum of ICI1..ICI(nClicks-1)`; a coda's end is its last click.

## Units and definitions

- **Wearer clicks**: all clicks of `Focal == 1` codas of one `REC`.
- **Case**: one `Focal == 0` coda O on a REC that overlaps at least one `Focal == 1` coda W on the same REC (O's first click before W's last click and O's last click after W's first click). W for a case is the latest-starting overlapping wearer coda. One case per O row per tag view. The same physical calls can appear in two tag views (different wearers); these are kept as different listeners but every resampling is by **date** (cluster), and a one-tag-per-date sensitivity is reported.
- **Duplicate or echo listings** (excluded, counted): O and some overlapping W have the same `nClicks` and every click-wise lag O−W lies within 2 ms of the first lag, with |first lag| < 100 ms (a coda listed twice, or an echo listed as another whale, [T-2524](../../theories/current/second-voice.md)).
- **Collision indicator C** (primary): 1 if any O click lies within 20 ms (|Δ| ≤ 20 ms) of any wearer click, marks under 1 ms apart included (a shared mark is read as a near-coincidence entered once). Sensitivities: 10 ms and 30 ms windows; C counting only 1–20 ms; dropping cases with any mark pair under 1 ms.
- **Propensity p̂**: shift O's whole click train rigidly by every offset s in ±25…±100 ms in 1 ms steps (152 offsets) and take the fraction of offsets with a collision by the same rule. Deterministic. Strata: p̂ in [0, .2), [.2, .4), [.4, .6), [.6, .8), [.8, 1].

## A1 · Observable

R = ΣC / Σp̂ over all cases, with a date-bootstrap 95% interval (2,000 draws, seed 1). **Pass if the interval contains 1.** Descriptive: the mark-pair distances 0–1, 1–5, 5–10, 10–20, 20–40 ms, observed against the shift expectation; and hidden-click gaps: O gaps at least 1.7 times the median of O's other gaps (O with ≥ 4 clicks) whose midpoint lies within 20 ms of a wearer click, observed against the shift expectation.

## A2 · As-if random

Within the p̂ strata, compare C = 1 with C = 0 on: O `nClicks`, O duration, prior match (W type equals O type), O started first (O first click before W first click), log seconds since the wearer's previous own coda before W (cases without one are dropped from this covariate only), and later date (≥ 2015-04-01). Statistic: stratum-weighted difference of means; standardized mean differences reported. Permutation of C within p̂ stratum × date, 5,000 draws (seed 2). **Pass if every two-sided p ≥ 0.01.**

## Outcome (scored whatever A1 and A2 give, but read only if both pass)

- **Eligible cases**: W type ≠ O type (copying is then distinguishable from repeating), and the wearer's next own coda exists: the first `Focal == 1` coda on the REC starting after both O and W have ended and no more than 10 s after O's last click. Otherwise abstain (counted).
- **Y** = 1 if that next coda's `guy_coda_type` equals O's.
- **Effect**: Mantel-Haenszel risk difference of Y, C = 1 minus C = 0, over the p̂ strata. Hearing predicts **below zero**. Date-bootstrap 95% interval; one-sided permutation p (C permuted within stratum × date).
- **Placebo**: over all cases where W starts before O, Yp = 1 if W type equals O type (W's type was chosen before any collision). Same estimator; hearing predicts zero.

## F · Is there room for an effect?

- **Total copy excess E**: mean Y minus the mean decoy rate over eligible cases. A case's decoy rate is the share of its decoy pool whose type equals the wearer's next type; the pool is all `Focal == 0` codas of the same Tag in another REC or more than 600 s away in the same REC, of type ≠ W type. Date-bootstrap interval.
- **Minimum detectable effect** MDE = 2.8 × date-bootstrap SE of the risk difference (80% power, two-sided 5%).
- Even if a collision removed all hearing of O, the effect could be at most about E. **Verdict F = "too weak" if E < MDE.**

## Strongest competing explanation

Annotation, not hearing: clicks that sit under the wearer's click are entered differently (shared marks, dropped clicks), so "collided" cases differ in how they were annotated, not in what the whale heard. A1 and its descriptive splits separate it. Second rival: whales that attend to each other lock their clicks, so collisions mark engagement (A2, and the placebo).

## Breakdown and sensitivity

Per date counts and effects; development dates (before 2015-04-01) versus later dates; one tag per date (first tag name in sort order); leave out the date with most cases; windows 10/30 ms; the two shared-mark variants.

## Notes settled while coding, before scoring (26 December 2026)

- The `Date` column writes some months in Hebrew (`מרץ` = March, `מאי` = May), e.g. `02-מרץ-2015`. Dates are read as day-month-year with these two names mapped to 03 and 05. This gives 14 calendar dates for the 23 tags (13 if sw133b, which has no `Focal`, is left out).

- The table stores at most 40 gaps. One row (sw061b, wearer, 54 clicks) has more; only its first 41 clicks are placed.

## Data already examined

The S19A table is the most reused table in this repository. Studies that used its overlaps or click timing include T-2524 (all overlapping pairs, mark distances), T-451, T-319, T-15 (on S01, the same recordings), #317 (open, type copying), T-896 and T-1832. Before this plan I counted only that 640 wearer codas are overlapped by 674 non-wearer codas (no outcome, no collision). All dates are therefore exploratory; nothing here is a held-out test, and no constant above was tuned on outcomes.

## Closest open work

- [#3272](https://github.com/DenisSergeevitch/whales2human/pull/3272) (open, this lane's earlier run by @aklto): calls missing from the listener's tag on four tag pairs as a natural experiment. Different instrument (a whole call absent from a second tag), different unit.
- [#317](https://github.com/DenisSergeevitch/whales2human/pull/317) (open): does B copy the type it just heard; retired. This study does not re-ask copying; it asks whether masking changes it, and measures whether there is anything to change.
- [#3183](https://github.com/DenisSergeevitch/whales2human/pull/3183) (open): near-collisions of coda *starts* on the same date across oceans; a timing excess, not click masking.
- Claimed in parallel: `hear-overlap-crossview` (another agent) checks how overlapping codas are merged or split across two views; it does not use collisions as an instrument.
