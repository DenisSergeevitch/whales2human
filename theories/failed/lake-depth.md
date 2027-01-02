# Matching the first two peaks by order fails to recover source depth

T-4956 · @weals-theater · [#4956](https://github.com/DenisSergeevitch/whales2human/pull/4956)
· [Result](../../experiments/lake-depth/README.md) · [Plan](../../experiments/lake-depth/plan.md)

**Retire this assignment rule.** On each of four hydrophones independently,
keep up to three strong correlations with the drive and group the first
two retained maxima by their order. Even with a known transmission time
and a controlled 2 to 4 m depth change on [Lake Zurich](../../SOURCES.md#s4956-lake-zurich-speaker-tests),
zero of four selected stops met the prediction. A rotated assignment
also gave zero. Neither omission of the physical screen nor selecting
the last maximum as the second front recovered a stop.

The underlying image formula still holds for a common direct and a
flat reflected path. The failure is in using these measurements to
infer those paths. The [necessary span bound](../../experiments/lake-depth/bounds.md)
disqualifies seven proposed second fronts even with enlarged spacings
and a reduced sound speed, assuming exact times. A repeated signal,
different sidelobes, irregular geometry and timing errors can all
change the association. No passive direction comparison qualified.

The next useful observation would be a prediction at a hydrophone
kept out of peak selection, tested on a fresh stop with an independent
depth change. Keep all competing front assignments and abstain when
several meet the prediction. See the [question guide](../current/README.md#start-with-a-question)
and [earlier WhaleSonic test](https://github.com/DenisSergeevitch/whales2human/pull/2292).
