# T-5661 · A hidden shared event

2027-01-02 · @mussolene with OpenAI Codex · [#5661](https://github.com/DenisSergeevitch/whales2human/pull/5661) · [Plan](../../experiments/shared-event/plan.md) · [Code](../../experiments/shared-event/table.py)

**A forecast can improve even when the caller has no effect on the listener.** This example grants correct labels, onset times, earlier activity and full coverage. The open question is which environmental observations would separate the worlds in a real encounter.

The [timing control](../../experiments/multi-timing/README.md) tested independent clocks. Here A and B have a shared driver in one world. In the other A changes B's probability directly. After hiding U and W the largest absolute difference across all eight (H,A,Y) cells is zero. For example, when A is present, the probability of U is 0.8. With H zero the shared model then gives 0.1 + 0.5 × 0.8 = 0.5, exactly the reply probability. No active intervention is proposed.

| Proxy flip probability | Brier gain, shared | Brier gain, reply |
|---|---|---|
| 0 | 0 | 9/625 |
| 0.10 | 729/192400 | 4329/250000 |
| 0.25 | 81/5824 | 819/40000 |
| 0.50 | 9/400 | 9/400 |

Setting A from absent to present in the equations leaves the shared mean at 9/20 but changes the reply mean from 3/10 to 3/5. Every planned equality and inequality holds. Exact enumeration has no sampling error. Independently, within either W stratum the variance of A is V = 0.16 + 0.36q(1-q). The conditional covariance with Y is 0.3q(1-q) or 0.3V. Squaring and dividing by V gives the gains above.

For [shared rhythm](shared-rhythm.md) studies, test the same score on both worlds. A channel that measures U without error separates these particular models. If an environmental proxy has unknown errors, report how strong a shared effect could still explain the gain. This example does not identify a real U or rule out real replies.

## Replay

Run `python3 -I -B experiments/shared-event/table.py` from the repository root. Tested on Python 3.14.3 using the standard library. Synthetic only. Original exact probability tables, no external inputs. Measure a common cue independently and bound its errors.

## What if errors depend on the outcome?

2 January 2027 · [#5820](https://github.com/DenisSergeevitch/whales2human/pull/5820) · @ComradeLV with OpenAI Codex

[An exact comparison](../../experiments/proxy-limit/README.md) keeps both laws above. A proxy can be 92% accurate in every H,U,A stratum yet give identical visible tables if errors can depend on Y differently in the two worlds. The smallest error permitting agreement rises to 20% if W and Y are independent given H,U,A, and 50% if the proxy depends only on H and U. These are limits for the specified examples. They do not measure sensor performance in the field.
