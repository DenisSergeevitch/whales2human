# Plan · Is "the other tag did not log it" a natural experiment?

@aklto with Claude Code · 25 December 2026 · **exploratory** (all four tag pairs have been used before, see below) · committed before any count of this study was computed.

## Stage and check

**Stage 5, Cause, check "found"** (currently 0 of 4). It would pass only if (1) a natural experiment that removes a call for one listener, for a reason that is not the whales' behavior, survives every balance test below, **and** (2) the listener then behaves differently after calls it got than after calls it missed, in the expected direction, with the bout-bootstrap 95% interval excluding zero and at least 3 of 4 dates with the same sign. If the balance tests fail, the check does not pass and the result is a documented failure of this natural experiment, which the lane accepts as a full result.

## The tempting natural experiment

On a day with two tagged whales A and B, A's own coda (credited to A by `Focal` on A's tag) is sometimes written down on B's tag too and sometimes not. If B's tag did not record it, perhaps B was out of range, behind a body, or under louder sound, and did not hear it. Comparing what B does after **logged** and **unlogged** A codas would then be like a playback where a coin decided whether B heard the call.

That only holds if logging on B's tag is as-if random with respect to B's own behavior and the shared situation. Strong reasons it may not be:

- **B's own calling.** B's clicks dominate B's tag. An A coda that arrives while B is calling may be missed by the annotator, and B calling is itself what we would score as a response.
- **Distance and depth.** Far apart whales are less likely to be logged on each other's tag, and far apart whales are doing different things (one foraging deep, one resting).
- **Annotation effort.** Annotators of B's tag may have logged other voices only in busy passages. Missing annotation is not silence ([AGENTS.md](../../AGENTS.md#evidence-we-can-review)); S19A logs few codas near the surface ([T-1487](../../theories/current/deaf-surface.md)).

The assumptions are therefore tested first, and the response is interpreted only if they hold.

## Data

- **S19A** retagged table of Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project recordings ([SOURCES.md](../../SOURCES.md#s19a-retagged-deployment)), SHA-256 `17b37605…069856`, listed in [inputs.sha256](../inputs.sha256). Columns used: `Tag`, `TsTo`, `nClicks`, `ICI1…`, `Focal`, `REC`.
- **S06** prh10 movement records of Jacobs and colleagues ([SOURCES.md](../../SOURCES.md#s06-depth-and-posture)), read through [tools/s06.py](../../tools/s06.py) with its default repair `faults,end,compass` (depth faults bridged, records cut where the tag came off). **Only depth `p` is used**; no pitch, roll or heading, so the compass repair ([compass-repair](../../discoveries/compass-repair.md)) and drifting posture ([drifting-posture](../../discoveries/drifting-posture.md)) do not enter. sw15_091a skips 11.23 s at 6,432 s (unrepaired, listed in `tools/s06.py`); no window that contains 6,420–6,450 s on sw15_091a is used.
- **Pairs and clocks**, copied from [experiments/unanswered_turn.py](../unanswered_turn.py) (`PAIRS`): sw14_119a/b 2014-04-29 offset −1870.161 s, sw15_078a/c 2015-03-19 −2466.838 s, sw15_090a/b 2015-03-31 −1449.715 s, sw15_091a/b 2015-04-01 −2000.202 s, with t_A = t_B + offset. The offset is re-estimated here by the same rule (median of start differences of ICI-matched codas of ≥3 clicks, within 2 s of the 1-s mode) and must agree within 0.1 s, else stop.
- `TsTo` is used as seconds on the S06 record clock, as in [unanswered_turn.py](../unanswered_turn.py) and [SOURCES.md](../../SOURCES.md#s19a-retagged-deployment) ("`TsTo` fits the S06 movement on both tags").

**Already seen:** these four pairs were used by T-1317 (unanswered), the unanswered-turn and identity-coda-turn studies, hear-who-cross-view and others. I have not computed logged/unlogged counts, balance or responses for this question.

## Units

- **Row:** one call: an A-own coda (`Focal` = 1 on A's tag), in both directions (A→B and B→A) on each date. One date contributes both directions; a date is the top-level cluster (4 dates).
- **Bout:** consecutive A-own codas on A's tag with gaps ≤ 60 s. Bouts are the resampling unit inside a date×direction.

## Eligibility (in order, counts reported at each step)

1. A-own coda with ≥ 2 clicks and positive intervals. s = `TsTo` on A; e = s + sum of intervals; arrival on B's clock a = s − offset_dir, where offset_dir converts A time to B time.
2. **Double credit removed:** skip if B's tag has a `Focal` = 1 row with the same click count, all intervals within 2 ms, starting within 2 s of a (rule of `same_call` in unanswered_turn.py).
3. **Annotated span:** B's first logged row (any `Focal`) ≤ a − 60 and B's last logged row ≥ a + 30; same for A around s.
4. **Movement available:** both S06 records cover [t − 60, t + 30] on their clocks (t = end time e on A, e − offset_dir on B). sw15_091a 6,420–6,450 s excluded.
5. **Depth gate:** both whales ≥ 5 m at s (A) and a (B) (gate copied from unanswered_turn.py `depth_gate=5.0`), because S19A logs few codas at the surface.

## Exposure

**L = 1 (logged)** if B's tag has a row with `Focal` ≠ 1 whose start lies within ±1.0 s of a. Otherwise L = 0.
Sensitivity **L-strict**: the row must also match click count and every interval within 2 ms.

## Balance tests (assumption of as-if randomness)

At the call, compare L = 1 and L = 0 on:

| Covariate | Definition |
| --- | --- |
| B depth | p_B at a (m) |
| B vertical speed | (p_B(a) − p_B(a − 10)) / 10, m/s, positive = descending |
| Depth gap | abs(p_A(s) − p_B(a)) (m), the only separation proxy available |
| B own calls, 60 s | number of B-own (`Focal` = 1 on B) codas starting in [a − 60, a) |
| B heard calls, 60 s | number of non-Focal rows on B starting in [a − 60, a − 1), excluding the copy window |
| B overlapping | 1 if a B-own coda is in progress anywhere in [a − 1, a + (e − s) + 1] |
| Coda length | click count of the A coda |
| **Placebo** | 1 if B starts an own coda in [a − 10, a) (pre-call "response") |

**Assumptions pass** only if every covariate has |standardized mean difference| ≤ 0.25 (pooled SD) **and** the placebo difference P(L=1) − P(L=0) has a bout-bootstrap 95% interval that includes zero. Any failure means the natural experiment is not usable on these data.

## Response (interpreted only if assumptions pass; always reported)

**Y = 1** if B starts an own coda (`Focal` = 1 on B, not double-credited) in (e_B, e_B + 10 s], where e_B = e − offset_dir is the end of the A coda on B's clock (prediction time). Score: difference in Y rate, L=1 minus L=0, raw and adjusted (logistic regression of Y on L plus all covariates above including the placebo, fitted on all rows; average marginal difference). Expected direction: positive (a heard call is answered more often).

Rival explanation that the balance tests target: **proximity and ongoing exchange**. Whales close together and already calling are both more often logged on each other's tag and more likely to call next. Matching on the covariates cannot remove unmeasured distance (horizontal separation is not recorded).

## Uncertainty

- 2,000 bout-bootstrap draws (seed 20261225): resample bouts with replacement inside each date×direction, recompute SMDs, placebo difference and response differences. 95% percentile intervals.
- Leave-one-date-out for every quantity; per date×direction table.

## What would make the prediction fail

- Any balance failure → natural experiment rejected; Cause "found" not passed.
- Balance holds but response difference ≤ 0, interval includes 0, or fewer than 3 of 4 dates positive → no causal pattern found; Cause stays 0.

## Abstention

Rows failing steps 1–5 are excluded and counted. A date with fewer than 5 rows in either L group is reported but cannot carry a date sign.

## Closest work (open PRs and claims checked 25 Dec 2026)

- **#3033** (T-2569, @SeiOkami): whether the other tag's records forecast which rhythm targets go missing — a missingness forecast, not a balance test of a natural experiment, no listener response.
- **#3005** (T02 coverage audit): which prior caller the next mark names across two tags; found no pre-cue match in 497 focal marks. Different question (caller mapping).
- **#3060** and **#3054**: order of interior clicks and clock anchors between two tags — instrument questions.
- hear-who-cross-view (claims file, 2026-12-22) uses codas logged on both tags as caller ground truth; unanswered-own-coda-turn uses the same pairs for heading after unanswered codas. Neither asks whether logging on the listener's tag is exogenous.
- [T-1409 weekend](../../theories/failed/weekend.md) is the only earlier natural-experiment page; it concerned human noise, not a listener.
- Shared encounters: all four dates are reused (see [encounter register](../../tools/encounter-register.md)); the distinguishing observation is the balance of B's pre-call state between logged and unlogged calls.

## Commands

    python3 -I experiments/cause-logged-listener/score.py ~/whales-data/S19A/dswp-2014-2016-retagged-maor-2025.csv ~/whales-data/S06
    python3 -I experiments/cause-logged-listener/recount.py ~/whales-data/S19A/dswp-2014-2016-retagged-maor-2025.csv ~/whales-data/S06

The recount is separately written and recomputes counts, SMDs, placebo and raw response difference.
