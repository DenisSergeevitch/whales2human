# Plan: does another whale's coda predict that a deep, non-rising tag wearer starts to rise?

Frozen before any rise outcome is computed. Status: **exploratory**. Every recording below has been used before for other questions (see "Data already examined"). No setting below was chosen after seeing an outcome.

## Question

Sperm whales in Dominica make many codas while still deep, often well below 50 m. If a coda from another whale works as a cue to regroup, a wearer that is deep and not yet rising should start to climb sooner after it hears one. Here we ask:

> When the wearer of a tag is at least 50 m deep and is not rising, does a coda **from another voice** that ended on the same tag in the last 30 s predict that the wearer rises by at least 10 m within the next 60 s? The comparison is the wearer's own depth, vertical speed and own recent codas at the same moment.

Expected direction: more rises after another voice's coda (positive Brier gain from adding the cue).

**Strongest rival.** Codas come from whales that are already in a shared state, such as a group ascent or a social phase. The cue would then mark the situation rather than prompt the move. The wearer's own speed captures part of this. The lagged-cue and rotation checks below can be *consistent with* this rival. They cannot identify a cause.

## Units, roles and sources

- **Listener.** The tag wearer. Its depth comes from its own S06 pressure record ([S06](../SOURCES.md#s06-depth-and-posture)) on the tag's own clock.
- **Cue.** An S01 dialogue row ([S01](../SOURCES.md#s01-dominica-dialogues)) on the same tag (`REC` characters 3–6) with `Whale != 1`. Role 1 is treated as the wearer, as in W02 and F05. A non-wearer role is a local voice number. It is not an identity. A sound on the tag shows that the tag's microphone recorded it. It does not show that the wearer attended to it.
- **Unit of a case.** One 10 s grid time t0 on one tag. Grid times on one tag are strongly correlated, so **dates** are the unit for uncertainty and splitting. Tags on the same date are kept in the same fold.
- **Dates** come from the S01 `DominicaCodas.csv` `Date` column, joined through `codaNUM2018` in the S19A retagged table ([S19A](../SOURCES.md#s19a-retagged-deployment)) (Tag → codaNUM2018 → Date). We require a single date per tag.
- **Tags.** All S06 10 Hz tags that have local files and S01 rows: 106a, 106b, 119a, 119b, 078a, 078b, 078c, 090a, 090b, 091a, 091b, 100a, 100b. **Excluded before scoring, with reasons:** 133a and 133b (#295 reports a +7,446.3 s S01/S06 shift on sw133a, and 133b samples at 12.5 Hz). 061b, 085a and 114b are listed in `inputs.sha256`, but the archive returned HTTP 403 to this run, so they count as "input unavailable". Their S01 rows are counted as excluded.

## Depth and movement (per tag, own clock)

- Raw pressure `p` at 10 Hz, with the first sample replaced by the second. Depth at index i is the **trailing** median of samples i−4..i, undefined for i < 4. Indexes are `k(t) = floor(10 t)`. **Never round.**
- t0 runs over multiples of 10 s. i = k(t0).
- `v30 = (depth[i] − depth[i−300]) / 30` and `v10 = (depth[i] − depth[i−100]) / 10` in m/s. Positive means deeper.
- **Coverage end.** Use W02's release flags minus 30 s (106a 30655, 106b 32175, 119a 33470, 119b 31620, 078a 35600, 090b 32485). Every tag's record also ends where a final uninterrupted stretch at ≤10 m begins. Otherwise a floating tag would look like a whale at the surface.
- **Outcome (rise).** `min(depth[i+1 .. i+600]) ≤ depth[i] − 10`. The wearer climbs at least 10 m within 60 s. This uses only samples after t0 and is computed only for retained cases.

## Eligibility (first failing reason is recorded; every grid time is counted)

1. `coverage`: i ≥ 304 and i + 600 < coverage end.
2. `shallow`: depth[i] < 50 m or not finite.
3. `rising`: v30 < −0.1 m/s (already climbing).
4. `no recent annotation`: no unflagged S01 row on this tag, of any role, has its **last click** in (t0 − 120, t0]. This keeps the comparison inside annotated stretches. A grid time without recent annotation is not evidence of silence and is not scored.
5. `duplicate`: a cross-view-flagged row (below) overlaps the history window. That means any part of its span [first click, last click] lies in [t0 − 120, t0], whether or not it has ended.

Only rows whose last click is ≤ t0 count for steps 4 and the features. A row still in progress at t0 is invisible. The one exception is the duplicate block, which rejects flagged rows regardless of window boundaries. The flag depends only on click counts and gaps, not on anything after t0.

## Cross-view duplicates (maintainer rule)

Before any selection, flag every role-1 row that matches a role-1 row on another tag on the same date. A match needs equal click count and every gap within 2 ms. Both sides are flagged. Flagged rows never count as activity or as cues. A case whose history window touches one is blocked. The target is a sensor depth, not a coda, so no target can touch a row. We report how many flagged rows there are and how many grid times are blocked.

## Features and model

- Base: `depth[i]/100`, `v30`, `v10`, and `own` (1 if an unflagged role-1 row on this tag has its last click in (t0 − 30, t0]).
- Cue model: base + `cue` (1 if an unflagged row with `Whale != 1` has its last click in (t0 − 30, t0]).
- L2-penalized logistic regression. Standardize the features using training-fold means and SDs. Minimize Σ log-loss + (λ/2)·Σ w_j², λ = 1, with the intercept not penalized. Solve with Newton–Raphson to a step norm below 1e−12.
- **Split.** Leave one date out. Fit on all other dates, predict the held-out date.

## Score and decision

- **Primary score.** Equal-date mean of the held-out Brier gain, Brier(base) − Brier(cue). Positive favours the cue. We also report the case-pooled gain.
- A held-out date is **scorable** if it has at least 5 cue and 5 non-cue cases, and at least one rise and one non-rise.
- **Supported** requires all of the following:
  - equal-date gain > 0 over scorable dates;
  - gain > 0 on more than half of the scorable dates;
  - the observed equal-date gain exceeds the 95th percentile of 999 rotations. Each rotation shifts every tag's non-wearer last-click times by one offset drawn uniformly from [600 s, span − 600 s] modulo that tag's annotated span, where the span runs from the first S01 start on the tag to its last end. Eligibility stays fixed, only `cue` is recomputed, and the full leave-one-date-out score is refit. Seed 20261220.
- **Refuted** if the equal-date gain is ≤ 0 or the cue wins on half or fewer of the scorable dates.
- **Evidence gap** if fewer than 3 dates are scorable.
- **Dominant-date sensitivity.** Drop each date from both training **and** testing, refit and report the equal-date gain. A supported result that changes sign under any single deletion is called **fragile**.

## Rival and placebo checks (reported, do not change the verdict)

- **Already rising.** Among rises after a cue, the share with v10 < 0 at t0. Repeat the primary score on the subset with v10 ≥ 0.
- **Lagged cue.** Replace the 30 s cue window with (t0 − 90, t0 − 60]. A similar gain is *consistent with* a shared state, not a prompt.
- **Conflict-free cue.** Count as cues only non-wearer rows with no click within 2 ms of a click of another S01 row on the same tag.
- **Development versus later dates.** Report the 2014-04-16 … 2015-03-31 dates separately from 2015-04-01 and 2015-04-10. All have been used before.
- Per-date table: eligible, cue, rise rate with and without cue.

## Independent check

A separate script reimplements the selection, features, outcome and the same penalized logistic model with the same λ, standardization and loss. It uses a different code path: pure-Python loops, a bisect-based time search and its own Newton solver with Gaussian elimination. Counts must match exactly. Brier gains must agree to within 1e−6.

## Self-tests

- Changing any pressure sample after index i leaves depth, v10 and v30 at i unchanged.
- A row whose last click is after t0 changes neither eligibility, `own` nor `cue`.
- A flagged row blocks a case even when it began before t0 − 120 and ended inside the window, or began inside and ended after t0.
- The duplicate flagger marks both sides and ignores same-tag matches.

## Data already examined

- Depth quantiles at the last click of all S01 rows per tag. Many codas occur deeper than 100 m.
- Per-tag counts of eligible grid times and cue times, under a draft of these rules, without any outcome. Draft totals were 556 eligible and 208 with a cue.
- The same recordings were used by W02, F05, T01 work and many open PRs listed below. None computed this outcome.

## Prior work checked

- **#1 / F05, #30, #53, #227:** cue is a fast opening and the listener is **shallow**. The outcomes are a 20 s depth change, pitch, a return to shallow water and vertical pace. Here the listener is ≥50 m deep and not rising, the cue is any other voice's coda, and the outcome is the start of a climb.
- **#244 (vowel → vertical move), #286 (sudden movement at coda end), #325 (fast opening → other tag stays down):** different cues (vowel, coda end timing, fast opening) and outcomes (jerk, 20 min away, short vertical move). Our own local runs include near relatives of #244, #286 and #325. This plan asks a different question: whether *deep* listeners regroup upward after a coda, not whether they flinch or stay down.
- **#155, #128, #94:** call rates around dive **starts** at the surface, not rises from depth.
- **#351, #174, #289:** ascent forecasts from click range or feeding clicks on other archives (S299R, Gulf, calf tags). They use no codas and no S01/S06 data.
- **#37 (T-37):** quieter acceleration within 2 s after an entry. That is a different outcome and horizon.
