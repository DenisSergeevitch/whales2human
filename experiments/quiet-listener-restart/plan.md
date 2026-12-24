# Plan: does a known caller's coda predict a quiet listener's next call?

Owner: @weals-theater · T-2695 / #2695 · Prepared with OpenAI Codex · 24 December 2026

**Status: plan only. No candidate-source event outcomes have been inspected or scored. Access, identity links, clocks, and continuous coverage remain unconfirmed.**

## Question and prediction

When a sperm whale has not called for at least 60 seconds, does a coda with a verified direct arrival from an independently identified caller predict that the listener starts a coda of its own within the next 30 seconds, beyond its own recent calling and movement and shared recording conditions?

**Prediction:** the chance of a listener-initiated coda within 30 seconds is higher after the verified arrival than in matched covered windows with no coda arrival. A within-recording shifted-cue control should not show the same increase.

This would be a forecast association. A positive result would not prove that the listener heard the coda or that it caused the restart.

## Why this question follows the existing tests

- [T-2256 / #2256](https://github.com/DenisSergeevitch/whales2human/pull/2256) tested a pause in a whale's already steady clicking after another whale's coda. Its six reused Hawaiian encounters had 71 pauses versus 74.9 after the frozen shifted-coda control. That test found no pause increase; it did not ask whether a listener that had been quiet starts calling after a verified arrival. Those recordings are excluded here.
- [T-2637 / #2637](https://github.com/DenisSergeevitch/whales2human/pull/2637) found same-coda repetition around 81% without another whale's call and 80% with one. This plan targets the first listener coda after a sustained quiet interval, with independent caller identity and received-arrival timing.
- [T-2627 / #2627](https://github.com/DenisSergeevitch/whales2human/pull/2627) concerns timing consistent with whales calling together versus taking turns. Shared bouts, duplicated codas, and a listener's own calling cycle remain rivals here.
- [T-1667 / #1667](https://github.com/DenisSergeevitch/whales2human/pull/1667) and [T-2642 / #2642](https://github.com/DenisSergeevitch/whales2human/pull/2642) tested movement after a companion's coda on spent Dominica dates, not the listener's next coda after a known caller. The related [T-2691 / #2691](https://github.com/DenisSergeevitch/whales2human/pull/2691) tests a sustained dive as the listener outcome; this plan has a different vocal-restart outcome.
- [T-2693 / #2693](https://github.com/DenisSergeevitch/whales2human/pull/2693) shows why detectability must be estimated for the exact endpoint. Its sample-size example does not transfer to a 30-second coda-restart outcome.
- Possible new recording leads in [data request #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) remain pending. No access is assumed, no data batch is reserved, and no outreach is planned.

## Eligibility and event definition

A cue event qualifies only if every condition is met:

1. The listener has no annotated coda onset for the prior 60 seconds, with continuous listener-side audio coverage across that full interval.
2. A coda is independently assigned to a different, identified caller. Deployment records, visual identity, or independent localization must support the identity crosswalk; a local role number or voice similarity alone is insufficient.
3. The coda's direct arrival at the listener is established by calibrated localization or at least two synchronized receivers that support a direct-path arrival time. A listener-tag waveform alone is insufficient to distinguish a direct path from an echo. Exclude multipath/echo-ambiguous cases; arrival-time uncertainty at the listener must be at most one second.
4. Listener-side sound coverage and depth/movement coverage continue from 60 seconds before through 30 seconds after the arrival.
5. No overlapping or ambiguous coda, echo, or recording gap prevents deciding whether the listener starts its own coda.
6. The event comes from a new, permitted encounter not used in the cited Dominica or Hawaiian tests. All recordings, tags, and excerpts from one encounter stay in one split.

Each listener contributes at most one cue window per 120 seconds. A coda by the caller is not counted as the listener's outcome.

## Outcome and comparison

**Outcome:** the listener's first coda onset occurs within 30 seconds after the verified arrival. The onset must be marked on the listener's own tag or independently localized to that listener. Missing annotations in an uncovered interval are not silence.

For every cue window, select one covered no-coda control from the same listener and encounter, without reusing any control. A control must also have at least 60 seconds of continuous listener-side silence before its anchor, the same 30-second post-window coverage, no coda arrival from another whale during its 30-second outcome window, and matched depth (within 5 m), vertical speed (within 0.10 m/s), time since ascent (within 60 seconds), time since last listener coda (within 10 seconds), and pre-window calling rate. Apply the same quiet and coverage rules to real cue windows and shifted-cue windows. Fix matches before reading outcomes; if no eligible match exists, exclude the cue and report it.

Before event coding, two blinded annotators independently label at least 50 coda-positive and 50 coda-negative windows from the same receiver/noise range. Require at least 95% onset sensitivity and at most 5% false-positive rate; adjudicate disagreements without seeing cue/control status. If this detector/annotation check is unavailable or fails, do not treat a missing mark as silence and stop without scoring.

For each independently identified caller–listener pair cluster, pool its eligible matched windows and calculate cue and control restart risks. Give each pair cluster equal weight to obtain the two arm risks, the risk difference, and the risk ratio. The 95% interval is a 10,000-resample bootstrap over pair clusters (seed 2695); all encounters and views for a recurring pair stay together. For cross-validation and uncertainty, do not split one caller–listener pair across folds. If the control risk is zero, the risk ratio is undefined and the support rule cannot pass; report the risk difference and interval as descriptive.

As a timing control, shift caller-coda times by offsets from 2 to 10 minutes within the same recording, then reapply the quiet, coverage, and matched-control rules. Freeze offsets before held-out scoring. If shifted cues predict restarts as well as real arrivals, local calling rhythm or shared activity remains sufficient.

## Detectability and decision rule

At least 30 matched pairs, six independent encounters, and three independently assigned caller–listener pair clusters are coverage floors only. They do not establish adequate power. The twofold increase is the predeclared design sensitivity target, guided by the doubling scale used in prior listener detectability work; it is not a claim that smaller effects are biologically unimportant or absent. Using development pair clusters only, simulate the exact frozen matching, equal-cluster weighting, bootstrap interval, and decision rule. Do not open held-out outcomes unless the design has at least 80% power to detect this twofold increase. Report the detectable effect and assumptions. If permitted records cannot reach that threshold, stop without scoring the held-out set.

- **Supports the forecast association:** the held-out risk ratio is at least 2, its encounter-clustered 95% interval is wholly above 1, and the shifted-cue control does not satisfy the same rule.
- **Not supported at the planned size:** the upper interval is below 2, or the shifted-cue control meets the support rule too.
- **Otherwise:** inconclusive. Any identity, arrival, coverage, or power failure is a coverage stop; it is not evidence that listeners ignore calls.

The strongest competing explanation is a shared group state or the listener's own calling cycle: a caller may call when the listener was already about to restart. Matching on the listener's earlier state, retaining shared conditions, and testing shifted cues address parts of this rival but cannot establish perception or causation.

## Data status

No candidate encounter, arrival, or listener outcome has been accessed or scored. The S08 material used by #2256 and the S19A/S06 Dominica material used by #1667 and #2642 are excluded. The pending leads in #1062 are only leads until a steward confirms permitted access, synchronized recordings, identities, and continuous coverage.
