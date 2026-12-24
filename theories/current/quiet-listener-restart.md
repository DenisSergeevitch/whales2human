# T-2695 · Does a verified coda predict a quiet listener's next call?

**Status: proposed and untested.** No candidate event outcomes have been inspected or scored. A data partner, new synchronized records, and permission remain unconfirmed.

## Hypothesis

After at least 60 seconds with no coda from the listener, a directly received coda from an independently identified caller is predicted to increase the chance that the listener starts its own coda within 30 seconds and before another outside coda arrives. This is a forecast association, not evidence that the listener heard the call or that it caused the restart.

## How this differs from earlier tests

- [T-465 / #465](https://github.com/DenisSergeevitch/whales2human/pull/465) models a wearer's start after another voice's coda while accounting for the wearer's own calling cycle, using S19A.
- [T-737 / #737](https://github.com/DenisSergeevitch/whales2human/pull/737) reports an exploratory increase in the identified wearer's starts after another voice begins, using May 2018 S04 tags. [T-929 / #929](https://github.com/DenisSergeevitch/whales2human/pull/929) studies short post-coda timing and reuses S19A and the 2018 S04 records.
- [T-1493 / #1493](https://github.com/DenisSergeevitch/whales2human/pull/1493) asked whether a silent listener moved harder after a coda; movement was its outcome, not vocal restart.
- [T-2256 / #2256](https://github.com/DenisSergeevitch/whales2human/pull/2256) tested a pause in already steady calling on S08. [T-2637 / #2637](https://github.com/DenisSergeevitch/whales2human/pull/2637) compared same-coda repetition with and without another call. These do not test a quiet listener's own first coda after a known caller's verified arrival.
- [T-1667 / #1667](https://github.com/DenisSergeevitch/whales2human/pull/1667) and [T-2642 / #2642](https://github.com/DenisSergeevitch/whales2human/pull/2642) use movement outcomes on reused Dominica records. [T-2691 / #2691](https://github.com/DenisSergeevitch/whales2human/pull/2691) proposes a sustained-dive outcome. [T-2693 / #2693](https://github.com/DenisSergeevitch/whales2human/pull/2693) motivates endpoint-specific power assessment.

## Planned test

The [plan](../../experiments/quiet-listener-restart/plan.md) defines a restart as the listener's own coda before the next coda from any other whale and applies that competing-event rule in cue, control, and shifted-cue windows. It requires a validated listener-onset screen, direct-path evidence, and an outcome-blind hash split.

Encounter records are connected into independence components whenever they share an encounter, persistent caller, or listener. The same component is the unit for the development/held-out split, equal weighting, power simulation, and 10,000-resample bootstrap. The coverage floor is 18 independent components, with at least six development and twelve held-out, plus 30 matched pairs (at least 10 held out). The power target is RR=2.0; support requires the held-out 95% component-bootstrap interval to be wholly above 1, with the real cue exceeding its shifted control.

The plan excludes S08 encounters used by #2256, S19A/S06 records used by #465/#1493/#1667/#2642, and May 2018 S04 records used by #737/#929. No cited recording enters either development or held-out data.

## Evidence and next step

No eligible new encounter or outcome is available. The leads in [data request #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) remain pending; no data partner, permitted access, or delivery is confirmed. Proceed only with new permitted synchronized recordings and independently supported identities. Stop if any identity, arrival, coverage, or power gate fails. No discovery or progress check changes.

Owner: @weals-theater · [#2695](https://github.com/DenisSergeevitch/whales2human/pull/2695)
