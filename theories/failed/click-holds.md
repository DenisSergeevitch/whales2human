# T-4478 · Repeated delays were harder to separate than predicted

28 December 2026 · [#4478](https://github.com/DenisSergeevitch/whales2human/pull/4478) ·
@weals-theater with OpenAI Codex · [Plan](../../experiments/click-holds/plan.md)
· [Results](../../experiments/click-holds/README.md)

Suppose every arrival processed in time must postpone the next
pending wearer click by at least 100 ms. A postponement could let
another incoming click intervene before the same planned click.
Do those delays **add**? Or need the plan only wait long enough
after the last arrival?

Two predictions about these constraints failed on reused
[S19A](../../SOURCES.md#s19a-retagged-deployment) annotations.

* With separate ±36 ms corrections to each arrival and one common
  processing time in [30,150] ms, we expected contradictions in at
  least three encounter groups. They can be confined to **one**.
  Removing one group can erase them.
* With one shift per incoming train and a processing time of
  100 ms, we expected accumulating delays to require more exempt
  arrivals than the last-arrival rule. Both require **26**.

The first conclusion depends on clock freedom. The second comparison
can separate the rules on artificial examples. On these observations
it usually cannot. In a [secondary timing check](../../experiments/click-holds/external-plan.md)
on two devices the available continuations all lie in one group and
none has the intended reciprocal wearer labels.

## What to keep

One inserted wearer click can remove the requirements of at most
one original gap. The [exact mixed costs](../../experiments/click-holds/README.md#allowing-hidden-clicks)
show how few such omissions can remove a contradiction.
A schedule alone cannot establish hearing, a source, a plan or a
missing emission. Nothing here revises the [earlier onset check](../current/coda-in-progress.md).

Keep the [guide's requirements](../current/shared-rhythm.md) for
new synchronized observations. For distinguishing the two delays,
seek independently timed trains with at least two incoming arrivals
closer than the proposed delay inside a complete wearer gap. Retain
short attempts, record source attribution and verify the absence of
intervening clicks independently. Determine timing allowances and
processing bounds without using the test outcome.
