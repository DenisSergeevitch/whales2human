# A reply and a common event can give identical start times

@eugeneasib with OpenAI Codex · [T02](../current/shared-rhythm.md) · [Plan](../../experiments/hidden-starter-plan.md) · [Replay](../../experiments/README.md#hidden-starter)

Suppose a hidden event occurs at time zero. A starts at 400 ms and B
at 1100 ms. B might wait 700 ms after A, or the event might schedule
both starts. If A is delayed by 150 ms, these models predict 1250
and 1100 ms respectively for B. Without that change they agree.

[#737](https://github.com/DenisSergeevitch/whales2human/pull/737),
[#865](https://github.com/DenisSergeevitch/whales2human/pull/865) and
[the comparison of earlier and later onsets](../current/onset-direction.md)
motivate this question. [#1098](https://github.com/DenisSergeevitch/whales2human/pull/1098)
examines another ambiguity in foraging trains. This synthetic test does
not reproduce their fitted models or dispute a reported association.

## A designed failure

Each of 200 independent random draws generates three panels. Each panel
has four simulated dates of 50 episodes separated by 10 s. A latent
start delay U is uniform on integer milliseconds 200 through 800, and
an independent lag V on 200 through 1300. In the two reply panels the
leader emits at U and the follower at actual leader time plus V.
In the shared panel the trigger draws both delays U and U+V up front,
without either voice depending on the other's action. The leader is A
in 100 shared panels and B in 100. Drop each mark with probability .1
independently, sharing masks across worlds for the same draw.

We shuffled the panels and withheld labels from the classifier. The
designers knew the mechanisms. Count B within one second after A minus
B within one second before A, inclusive of 1000 ms, excluding zero.
Divide by observed A starts. Name the direction by sign at absolute
margin ≥.20, else abstain. A full history is available at scoring.
This evaluates retrospective identification, not a live forecast.

| Outcome per 200 panels | Observed timing | Simulated delay |
| --- | ---: | ---: |
| Correct A to B | 200 | 177 |
| Correct B to A | 200 | 177 |
| False direction under common drive | 200 | 22 |

No abstentions. Each date alone gave identical timing decisions, with
100 false calls in each direction on shared panels. Wilson 95% intervals
within each world are 98.1–100% for 200, 83.3–92.2% for 177 and
7.4–16.1% for 22. The three worlds share draws and cannot be pooled
as 600 independent simulations. Results describe this generator only.

Every shared panel exactly equals a directed twin, including missing
marks and all four histories. A fixed rule seeing only one panel must
miss at least one of each such pair. Even counting abstention as correct
for common drive, at most **400/600** can be right. Hitting 90% in both
directions leaves at most 40 directed misses, so at least 160 of the
200 shared panels must be called directional, versus a ceiling of ten
allowed by our plan. More history alone cannot distinguish these twins.

## What breaks the tie?

In simulation delay 25 randomly chosen leader starts per date by 150 ms.
Among observed pairs compare mean follower time relative to the known
trigger between arms. Keep the timing direction if the difference exceeds
75 ms, otherwise call common drive. This needs the true leader, assignment
and event clock. It missed both targets. With perfect observation, timing
still gave 200 false calls and the delay test gave 182 correct each way
and 21 false. A and B have identical scores by construction.

An independent check counted complete episodes directly. The expected
signed margin magnitude conditional on an observed A is .9 × 801/1101.
Even the randomized contrast is noisy. With about 81 complete observations
per arm, the standard deviation of the difference from U and V alone is
about 57 ms. No whale was exposed to any stimulus. For field inference
we would need a defensible external timing change affecting only the leader,
or independent information that excludes the common schedule.
