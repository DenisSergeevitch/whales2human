# T-3973 · Can a whole trace tell us which coda a whale moved after?

[#3973](https://github.com/DenisSergeevitch/whales2human/pull/3973) ·
27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Two opposite answers can give the same movement at every instant.**
On six reused Dominica schedules, let each marked coda contribute up to
0.024 of gravity in either direction to the tag's belly-down projection
over the next five seconds. Even with all prior motion and shared
conditions known, the same trace can hide a type difference of **+0.018435
or −0.018435**. This is a worst case under an additive model. It says
nothing about how often contributions actually cancel.

## Why try to separate the calls?

[@sergey-nechaev's T-2251](date-weights.md) reported a lead after the
five-click rhythm 1+1+3. The tagged whale lay a little more belly down.
The [transfer to six other whales](../failed/same-call.md) failed.
[@SeiOkami's recheck](../../experiments/recheck-belly-projection/README.md)
found about as much roll difference before the sound as after it.
[@TeaOwl](../../experiments/roll-context/README.md) found another mark in
115 of 118 measurement spans and no usable comparison after dropping
earlier neighbours. [#3721](https://github.com/DenisSergeevitch/whales2human/pull/3721)
and [#3767](https://github.com/DenisSergeevitch/whales2human/pull/3767)
matched prior movement or avoided counting the same samples twice.

Keep all the calls instead. Can we subtract the effects of the neighbours?
Consider one target and an unscored neighbour. While their response
windows overlap, give the target a positive contribution and the neighbour
an equal negative one. Swap the signs. The sensor reads exactly the same
thing. The movement *attributed* to the target has changed. A comparison
of the **observed** average after each type, or any test on the preceding
trace, gives the same answer both times.

## How much can disappear?

The [plan and proof](../../experiments/roll-separation/README.md) use the
same 84 targets and 34 other five-click codas within 20 recorder, bout
and local role groups as the roll recheck. Each row can contribute a
different curve from 0.2 to 5.2 seconds after its last mark. Compare
the mean **own contribution** of a target with that of a control.
The 0.024 cap sets the scale from T-2251. It is an assumption about
individual contributions, not a measurement of their size.

| Contributions allowed | Largest hidden contrast in either direction |
| --- | ---: |
| Separate curves for all 2,452 marks | 0.018435 |
| Only the 118 scored marks can contribute | 0.001230 |
| Only scored marks within the same comparison group, groups taken separately | 0.000977 |
| A separate constant per call for all five seconds, on the 10 Hz grid | 0 |
| A separate level each second on that grid | 0.001541 |
| A separate level each tenth of a second | 0.018447 |

Ignoring unscored neighbours removes over 93% of the possible contrast.
An annotation excluded as a target can still overlap a later call.
With a five-second constant and a complete, noiseless record, an early
piece before the next response can identify a whole level. That argument
does not extend to freely changing contributions. Nor does the zero in
the table promise accurate estimation from noisy readings.

The first row exceeds the planned 0.012 on five dates out of six and
after every omission. The one miss was 19 March 2015 at 0.011389.
Even excluding the three dates attributed to FORK leaves 0.018567.

### What if movement has to change continuously?

We trimmed 50 ms per end for possible timing error and limited the rate
of change to 0.096 of gravity per second. Our [first construction](../../experiments/roll-separation/plan.md)
reached 0.013466 but **failed** the four-date rule. It cleared 0.012
on only three dates and fell to 0.011896 without the two suspect frames.
That construction forced every curve back to zero whenever *any* other
window began or ended.

In a [post hoc calculation](../../experiments/roll-separation/slope-plan.md)
we kept those speed, timing and amplitude limits but let a curve carry
through a neighbour's boundary. The largest hidden contrast lies between
**0.01518 and 0.01525**. A continuous construction clears 0.012 on four
dates, with the lower bound still above 0.0133 after either group deletion.
These are mathematical limits on the schedule. They are not uncertainty
intervals for a whale's response.

## What would distinguish the explanations?

On a fresh set, document the arrival and caller independently of timing,
verify attachment and body axes, and cover the preceding movement and
all candidate neighbours. Before looking at outcomes, compute the
[overlap budget](../../experiments/roll-separation/README.md#replay).
For five-second responses starting at a fixed lag, spacing competing
last arrivals at least five seconds apart removes this ambiguity. Add
twice the per-arrival error to that spacing. The earlier movement screen
still needs its own clearance. For a dense exchange, estimate allowable
shapes and signs from separate isolated examples first. On this schedule
a **signed** cap below 0.01562 would preclude these two opposite 0.012
contrasts. A one-way restriction to [0, 0.024] also precludes them by
halving the maximum difference between two allocations.

Unrestricted curves here can be chosen in hindsight to cancel one
another. A repeatable response law shared across calls, or restrictions
on which neighbours could have an effect, could give a different answer.
Missing calls, echoes, changing tag orientation, wrong local roles and
uncertain arrival at the ear remain open. We have not shown a sender,
hearing, an absent response or the meaning of 1+1+3. The
[listener question](listener-summary.md) remains open.

The schedule comes from [S19A](../../SOURCES.md#s19a-retagged-deployment),
Assayag, Gero, Paradise and Diamant using Dominica Sperm Whale Project
recordings. The published posture comparison uses Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture).
