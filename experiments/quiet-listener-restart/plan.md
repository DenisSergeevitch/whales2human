# Plan: does a known caller's coda predict a quiet listener's next call?

Owner: @weals-theater · T-2695 / #2695 · Prepared with OpenAI Codex · 24 December 2026

**Status: plan only. No candidate-source event outcomes have been inspected or scored. Access, identity links, clocks, and continuous coverage remain unconfirmed.**

## Question and prediction

When a sperm whale has not called for at least 60 seconds, does a coda with a verified direct arrival from an independently identified caller predict that the listener starts its own coda within the next 30 seconds and before the next outside coda, beyond its recent calling and movement and shared recording conditions?

**Prediction:** the chance of a listener-initiated coda before the next outside coda is higher after the verified arrival than in matched covered windows with no outside coda at the pseudo-anchor. The same follow-up rule applies in both arms, and a within-recording shifted-cue control should not show the same increase.

This is a forecast association for a restart before the next outside call. A positive result would not prove that the listener heard the coda or that it caused the restart.

## Why this question follows the existing tests

- [T-2256 / #2256](https://github.com/DenisSergeevitch/whales2human/pull/2256) tested a pause in already steady clicking after another whale's coda. Its six reused Hawaiian encounters had 71 pauses versus 74.9 after the frozen shifted-coda control. It did not test a new start after a listener quiet interval. All S08 recordings used there are excluded.
- [T-2637 / #2637](https://github.com/DenisSergeevitch/whales2human/pull/2637) compared same-coda repetition around 81% without another whale's call and 80% with one. It did not isolate the listener's first coda after a quiet interval.
- [T-465 / #465](https://github.com/DenisSergeevitch/whales2human/pull/465) models the wearer's next start after another voice's coda while accounting for the wearer's own calling cycle; its records are S19A.
- [T-737 / #737](https://github.com/DenisSergeevitch/whales2human/pull/737) reports an exploratory increase in the identified wearer's starts after another voice begins, on May 2018 S04 tags. [T-929 / #929](https://github.com/DenisSergeevitch/whales2human/pull/929) examines short post-coda timing and reuses S19A and the 2018 S04 records. They are the closest vocal-start comparisons; all of their source encounters and tags are excluded here.
- [T-1493 / #1493](https://github.com/DenisSergeevitch/whales2human/pull/1493) studied movement after a caller broke a listener's silence. It did not use listener coda restart as its outcome. The S19A/S06 records used there are excluded.
- [T-2627 / #2627](https://github.com/DenisSergeevitch/whales2human/pull/2627) concerns timing consistent with whales calling together versus taking turns. Shared bouts, duplicated codas, and a listener's own calling cycle remain rivals here.
- [T-1667 / #1667](https://github.com/DenisSergeevitch/whales2human/pull/1667) and [T-2642 / #2642](https://github.com/DenisSergeevitch/whales2human/pull/2642) tested movement after a companion's coda on spent Dominica dates, not the listener's next coda after a known caller. [T-2691 / #2691](https://github.com/DenisSergeevitch/whales2human/pull/2691) proposes a different sustained-dive outcome.
- [T-2693 / #2693](https://github.com/DenisSergeevitch/whales2human/pull/2693) shows why detectability must be estimated for the exact endpoint; its sample-size example does not transfer to this restart-before-next-coda endpoint.
- Possible new recording leads in [data request #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) remain pending. No data partner, access, delivery, or reserved data batch is confirmed; no outreach is planned.

## Eligibility and event definition

A cue event qualifies only if every condition is met:

1. The listener has no annotated coda onset during the prior 60 seconds, with continuous listener-side audio coverage across the full interval. This quiet requirement concerns the listener's own calling; other whales may call.
2. A coda is independently assigned to a different, identified caller. Deployment records, visual identity, or independent localization must support the identity crosswalk; a local role number or voice similarity alone is insufficient.
3. The coda's direct arrival at the listener is established by calibrated localization or at least two synchronized receivers that support a direct-path arrival time. A listener-tag waveform alone is insufficient to distinguish a direct path from an echo. Exclude multipath/echo-ambiguous cases; arrival-time uncertainty at the listener must be at most one second.
4. Listener-side sound and depth/movement coverage continue from 60 seconds before through 30 seconds after the anchor, or until the first outside coda as defined below.
5. No overlapping or ambiguous coda, echo, or recording gap prevents deciding the order of the cue, the listener's own coda, and a later outside coda.
6. The event comes from new, permitted records. Exclude the S08 encounters used by #2256, all S19A/S06 encounters used by #465, #1493, #1667 and #2642, and the May 2018 S04 tag records used by #737 and #929. Also exclude every additional S19A or S04 source record used by #929. No tag, encounter, audio excerpt, or movement record from those tests can enter development or held-out data.

A cue anchor is the direct arrival of the first eligible coda from the caller. Use one cue window per listener per 120 seconds. A control uses a pseudo-anchor for the same listener and encounter after the same 60-second listener quiet period; it must have no verified coda arrival from any outside caller within one second of that pseudo-anchor. A coda arriving later in either window is handled by the shared follow-up rule below, not by dropping the window.

## Outcome and comparison

**Outcome:** the listener's first coda begins within 30 seconds after the anchor and before the next coda arrival from any whale other than the listener. For a cue window, exclude the initiating cue coda at time zero from this outside-coda stop rule. The listener's own coda is the event. If another whale's coda arrives first, record a competing event and end follow-up at that arrival; keep the window in the analysis rather than dropping it. If neither occurs within 30 seconds, record no listener restart by the horizon. Apply this exact rule in cue, control, and shifted-cue windows. Thus the estimand is restart before the next outside coda, not an unrestricted 30-second restart.

For every cue window, select one covered control from the same listener and encounter, without reusing a control. Match depth (within 5 m), vertical speed (within 0.10 m/s), time since ascent (within 60 seconds), time since the listener's last coda (within 10 seconds), and pre-window calling rate. Fix matches before reading outcomes. Do not exclude a control because another whale calls after its pseudo-anchor: that outside coda is the same competing event and stops follow-up in both arms. If no eligible control exists, exclude the cue and report it.

Before event coding, two blinded annotators independently label at least 50 coda-positive and 50 coda-negative windows from the same receiver/noise range. Require at least 95% onset sensitivity and at most 5% false-positive rate; adjudicate disagreements without seeing cue/control status. If this detector/annotation check is unavailable or fails, do not treat a missing mark as silence and stop without scoring.

**Dependence and uncertainty unit:** before inspecting outcomes, create a graph whose nodes are encounter-level caller/listener records. Connect two nodes if they share an encounter, the same independently identified caller, or the same independently identified listener. The connected components are the independence clusters. This transitively keeps a recurring pair, a whale appearing in different pairs, and multiple pairs from one encounter together. No encounter or persistent whale identity may occur in more than one component, fold, or data split.

Within each component, calculate the cue and control restart-before-outside-coda risks, giving pairs equal weight within the component. Across components, give each component equal weight. The reported risk ratio is the equal-component mean cue risk divided by the equal-component mean control risk. Its two-sided 95% interval is a 10,000-resample bootstrap of whole independence components (seed 2695); resample neither caller–listener pairs nor encounters separately. Keep the full matched-pair structure in every resample. If control risk is zero, the ratio is undefined and support cannot pass; report the component-level risk difference and interval descriptively.

As a timing control, shift caller-coda times by offsets from 2 to 10 minutes within the same recording, then reapply the same quiet, matching, and competing-event rules. Freeze offsets before held-out scoring. If shifted cues predict restarts as well as real arrivals, local calling rhythm or shared activity remains sufficient.

## Detectability and decision rule

After the permitted encounter inventory and identity crosswalk are locked, build the independence components above without inspecting coda-onset outcomes. Sort components by SHA-256 of `T2695|<canonical component ID>`; assign the first third (rounded up) to development and the rest to held-out. Keep every encounter, tag, caller, listener, recording, and annotation in one component. Require at least 18 independent components total, including at least six development and twelve held-out components; at least 30 matched pairs overall, including at least 10 held-out pairs. These are minimum coverage floors, not evidence of adequate power. If any floor fails, stop without held-out outcome scoring.

Use development components only to estimate baseline restart risk, component sizes, and within-component dependence. Simulate the exact frozen held-out estimator and support rule in 10,000 cluster-level replicates under a twofold restart-risk increase (RR = 2.0). Require at least 80% probability of meeting the support rule below before opening held-out outcomes. This power target is larger than the support boundary: support requires evidence that RR is above 1, not a point estimate of at least 2. If power is below 80%, do not open or score the held-out outcomes; report the detectable effect and assumptions. If permitted records cannot satisfy the power gate, stop without scoring.

- **Supports the forecast association:** the held-out cue/control RR has a two-sided 95% component-bootstrap interval wholly above 1, and the real-cue increase exceeds the shifted-cue increase with a two-sided 95% component-bootstrap interval wholly above zero.
- **Fails in the opposite direction:** the held-out cue/control RR interval is wholly below 1.
- **Not supported at the planned size:** the real-cue interval includes or falls below 1, or shifted-cue windows show the same positive association.
- **Otherwise:** inconclusive. Any identity, arrival, coverage, or power failure is a coverage stop, not evidence that listeners ignore calls.

The strongest competing explanation is a shared group state or the listener's own calling cycle: a caller may call when the listener was already about to restart. Matching on the listener's earlier state, preserving the outside-coda competing event, and testing shifted cues address parts of this rival but cannot establish perception or causation.

## Data status

No candidate encounter, arrival, or listener outcome has been accessed or scored. The S08 material used by #2256, S19A/S06 records used by #465/#1493/#1667/#2642, and May 2018 S04 records used by #737/#929 are excluded. The leads in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) remain pending; no data partner, permitted access, delivery, or eligible new encounter is confirmed. A future test first needs a partner to supply independently identified callers/listeners, synchronized direct-arrival evidence, and continuous sound/movement records.



No candidate encounter, arrival, or listener outcome has been accessed or scored. The S08 material used by #2256 and the S19A/S06 Dominica material used by #1667 and #2642 are excluded. The pending leads in #1062 are only leads until a steward confirms permitted access, synchronized recordings, identities, and continuous coverage.
