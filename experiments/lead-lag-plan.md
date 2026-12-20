# Plan · Does another whale's coda come before or after the tag wearer's next move?

Owner @HiGal. Agent: Claude Code (Claude Opus 5.5), following the bundled autoresearch skill. This file is the plan commit. It is written before any relation between other whales' codas and the wearer's movement was computed. Later changes go below the line at the end, with dates and reasons. This revision stays in the history.

## Why this question

Every listener test so far asked whether a coda *forecasts* the wearer's next move. They failed or stayed inconclusive, and several found the "response" had already started before the call ([F02](../theories/failed/descent-command.md), #2, #14, #53). Nobody has measured the opposite direction on the same footing. If other whales' codas tend to follow the wearer's moves, the clicks are better described as *reacting to* or *accompanying* a move than as predicting it, and the repeated forward failures have a positive explanation. If codas lead moves, the forward question deserves another look. If neither, the archive shows no fine-timescale coupling between a heard coda and the wearer's body movement.

## Two explanations that predict different timing

- **Cue (H_C).** Another whale's coda raises the chance that the wearer starts a move in the next 10 s, beyond its own recent movement and the ongoing exchange.
- **Reaction (H_R).** Another whale's coda is more likely in the 10 s *after* the wearer starts a move. The wearer's move predicts the coda, not the other way round.
- **Shared situation (H_0).** Codas and moves both rise and fall with the slow context (surface socializing, dive phase) but have no lead or lag on a 10 s scale.

My expectation, from the earlier "already underway" cases, is H_R over H_C. I will try to disprove H_R with the jitter null, the movement-aware forecast, the later dates and the artifact checks below.

## Definitions, fixed now

- **Sources.** [S01](../SOURCES.md#s01-dominica-dialogues) dialogue table at 7228c8e for coda times and local roles. [S06](../SOURCES.md#s06-depth-and-posture) v2 processed tag files for depth, pitch, roll and heading. One later 2016 tag, sw103a, is not in S01; its codas come from the [S14](../SOURCES.md#s14-retagged-dialogues) retagged table at aab40e2, using its `Focal` flag. All SHA-256 values are in [lead_lag.py](lead_lag.py).
- **Recipient.** The tag wearer. Role 1 on a tag is the wearer, following [W02](../discoveries/dive.md). sw133b has no role-1 assignment and is excluded. sw133a has no S06 file.
- **Caller and cue.** Any coda on the same tag from a role other than 1. Its onset (`TsTo`, tag clock) is the cue time. The wearer's tag recorded it, so the wearer was within earshot, but a recorder hearing a sound does not prove the wearer attended to it.
- **Move.** Orientation is pitch, roll and heading after a 2 s running median. Reorientation speed ω(t) is the rotation angle between the body orientation at t and at t + 1 s, in degrees per second. A **move onset** is a sample where ω reaches 20°/s after at least 3 s below 20°/s, with the tag at least 2 m deep and sensors valid. Threshold, smoothing and the 3 s rule were chosen from movement data alone (rates and quantiles, listed below).
- **Eligibility.** A time is usable when depth ≥ 2 m and orientation is valid at every sample of the window. This removes surface intervals where the tag can leave the water and codas can go unrecorded.
- **Coverage.** The dialogue table is a partial annotation. Within each REC segment, codas closer than 30 s form a bout. Only Analysis 2 treats "no coda" as real, and only inside bouts. Analysis 1 never needs a coda absence: it anchors on recorded codas and counts moves, which the tag records continuously.

## Analysis 1 · lead and lag around each heard coda (primary)

For every other-whale coda onset c with the window [c − 10 s, c + 10 s] eligible, count move onsets in [c − 10, c) ("before") and (c, c + 10] ("after"). The null moves the anchor uniformly by u in [−60, 60] s on a 0.5 s grid, keeping only offsets whose window is eligible, and averages the same two counts. This keeps the slow context (dive phase, social bout) and breaks timing at the 10 s scale.

- excess_before = observed before − jitter expectation. Positive supports H_R.
- excess_after = observed after − jitter expectation. Positive is required for H_C.
- Unit of inference: the recording **date**. Per-anchor excess is averaged within a date, then dates are weighted equally. One-sided exact p from flipping the sign of whole dates (2^n arrangements). Multiple tags on one date stay together.

## Analysis 2 · forecasts in both directions (primary)

On a 1 s grid inside bouts, from 5 s after the bout start to 10 s before its end, with [t − 30, t + 10] eligible. Logistic regression, standardized features, ridge penalty 1, fit on the other dates and scored on the held-out date. Score: mean log-loss in bits per grid second. Gain = baseline minus full, reported in millibits.

- **Forward (H_C).** Outcome: a move onset in (t, t + 10]. Baseline: mean ω over the last 5 s and over the 25 s before that, log time since the last move onset (cap 120 s), log depth, vertical speed over 5 s, wearer coda onsets and other coda onsets in the last 30 s. Added: any other-whale coda onset in (t − 5, t].
- **Reverse (H_R).** Outcome: an other-whale coda onset in (t, t + 10]. Baseline: log time since the last other-whale coda (cap 30 s), other and wearer coda onsets in the last 30 s, any wearer coda onset in the last 5 s, mean ω over the last 30 s, log depth, vertical speed. Added: any move onset in (t − 5, t].

## Decision rules on the seven development dates

- **H_R supported** if excess_before > 0 with sign-flip p ≤ 0.05 **and** the reverse gain is positive on the equal-date mean, positive on at least 5 of the scorable dates, and still positive after removing the date with the largest gain.
- **H_C supported** by the same two conditions with excess_after and the forward gain.
- If one condition passes and the other fails, the direction is **inconclusive**. If neither passes, the direction is **not supported**. A raw count above the jitter expectation without the forecast gain is association only.
- **Fail condition for my expectation.** H_R fails if excess_before ≤ 0 or its p > 0.05 or the reverse gain fails the rule.

## Later dates, scored once after freezing

Five later S01 dates with S06 files and a wearer (2015-04-01, 04-07, 04-10, 2016-04-24, 05-13), plus sw103a on 2016-04-12 from S14, six dates in all. These dates were used by [F04](../theories/failed/dive-state.md) and other PRs for other questions, so they are **not a pristine holdout**. They are untouched by this question and no setting will be chosen on them. Same statistics. A direction "transfers" if its excess has the same sign with p ≤ 0.05 and its forecast gain is positive on the equal-date mean and on at least two thirds of scorable dates. The later stage is run once, whatever the development result.

## Checks and sensitivity (secondary, reported in full, cannot rescue a failed primary)

1. Horizon 5 s and 20 s. 2. Jitter 30 s and 120 s. 3. Onset threshold 15 and 30°/s. 4. Drop moves from 2 s before to 2 s after each wearer coda (own calling or tag vibration). 5. Only anchors with no other-whale coda in the previous 10 s. 6. Leave out the date with the most anchors. 7. A synthetic positive control in which moves follow codas, and one in which codas follow moves, run through the same code before scoring ([lead_lag_synthetic.py](lead_lag_synthetic.py)). 8. Independent recount of the decisive per-date counts by a second implementation.

## Strongest rivals and what this cannot exclude

- **Detection.** Fast movement adds flow noise and can turn the tag's hydrophone away from a caller. That would hide codas *during* moves. It would bias against H_R in the first seconds after an onset, not create it. I will show counts by 2 s lag.
- **Shared stimulus with different delays.** If one event triggers a move after 1 s and a coda after 5 s, codas follow moves with no link between them. Lead or lag alone cannot exclude this. The claim will be about prediction, not cause.
- **The wearer's own calls.** The wearer may call while moving, and others reply. The reverse baseline includes wearer coda timing, and check 4 removes moves near wearer codas.
- **Role labels.** Role 1 may occasionally not be the wearer (#21). Duplicate tags on one date record overlapping codas; they stay in one date.

## Data examined before this plan

- S01 and S14 row counts by tag and role, REC segment spans and internal gaps.
- From S06 only: reorientation-speed quantiles (median 2–3°/s, 90th percentile about 12°/s), onset rates for several definitions on seven development tags (one 20°/s upcrossing rule gave about 25–60 onsets per hour at 2–50 m), and depth at all coda onsets (median 50 m, 5% shallower than 2 m).
- The wearer's own coda onsets against ω, to check for click vibration. The 1 s bins from −5 to +5 s were flat (no jump at the coda), with and without smoothing.
- Nothing about other whales' codas relative to the wearer's movement. Many open PRs on the same development dates report forward failures; those results motivated H_R.

## Commands

```sh
D="$HOME/whales2human-inputs"   # S01/, S06/, S14/ as in experiments/README.md
python -I experiments/lead_lag_synthetic.py
python -I experiments/lead_lag.py "$D" --stage dev
python -I experiments/lead_lag.py "$D" --stage later   # once, after the development result is recorded
```

---

## Changes after this commit

None yet.
