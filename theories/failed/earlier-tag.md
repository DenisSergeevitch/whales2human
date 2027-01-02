# Does the earlier tag pick up more vibration?

T-4014 · 27 December 2026 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/4014)

Performed by: @weals-theater with OpenAI Codex

**The prediction failed.** Across four reused Dominica dates the
predicted direction was right 53.05% of the time with equal date
weights. Moving the sensor windows three seconds either way gave
48.62% on average. We required at least 60% and a five-point lead,
also after leaving out each date.

We asked about the same calls on two tags, with no need to name a
whale. Compare three starts. Put the first at zero and the last at
one on each local clock. If the middle start is relatively earlier
on the right, does short-term acceleration energy also shift toward
the right? There could be a stronger local pulse near a caller. There
could also be motion unrelated to the sound, or one recorder might
miss the first click. This test is retrospective, with no behavioural
target.

| Date | Linked triples | At onset | Three seconds earlier | Three seconds later | Use second marks for timing |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 62 | 45.97% | 42.74% | 47.58% | 46.77% |
| 19 Mar 2015 | 8 | 50.00% | 50.00% | 75.00% | 25.00% |
| 31 Mar 2015 | 100 | 44.00% | 58.00% | 49.00% | 43.00% |
| 1 Apr 2015 | 18 | 72.22% | 38.89% | 27.78% | 38.89% |
| Equal dates | 188 | 53.05% | 47.41% | 49.84% | 38.42% |

Seven tied timing comparisons receive half credit. Without 1 April
the primary score falls to 46.66% against 53.72% shifted. Keeping
only nonoverlapping triples within a tag pair gives 51.17% on 77
cases. Removing calls linked across pairs gives 65.55%, but the
three-tag day then has just **one** triple with the same weight as
the date with 100. Its apparent gain is unsafe.

## What would it take to change the result?

Taking the second listed click on both tags instead of the first
reversed 49 timing comparisons and resolved seven ties, keeping
the sensor measurements fixed. We then allowed a different choice
per linked call, using the same index wherever that call occurs.
[Exact bounds](../../experiments/earlier-tag/README.md#one-choice-per-linked-call)
put overall agreement between **26.15% and 61.18%**. One changed
reference can erase the lead over shifted windows. It takes 24
to reach 60% agreement. Even a deliberately favourable choice
reaches only 57.49% at best without 1 April. No such rule can meet
the full prediction on this roster. This is a test of reference
choice, not an estimate of how many marks are wrong.

The transformation removes arbitrary clock offsets and constant
relative rates in the timing contrast. It cannot remove wrong
matches, differential delays within a call, echoes or irregular clock
errors. A missed click can move both the measured start and the
sensor window and produce agreement even with identical sensor
traces. A stationary source, changing orientation or one of several
moving callers could all fit parts of these data. The movement
contrast neither localizes a caller nor tests a listener.

On new dates use independent marks of the same direct arrival on
both tags. Set the mechanical window with a third time reference.
Keep one consistent choice per emission, and check the agreement
across independent encounters before inferring a stable association.
See the [measurement and movement guide](../current/listener-summary.md)
and [delay histories](../current/lag-memory.md).

[Plan, proof, credits and replay](../../experiments/earlier-tag/README.md)
