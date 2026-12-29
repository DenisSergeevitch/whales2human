# T-4246 · Does a pending second click have to wait?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Shared rhythm](../current/shared-rhythm.md) · [Plan](../../experiments/pending-copy/plan.md) · [Derivation and replay](../../experiments/pending-copy/README.md)

**My prediction failed.** A compulsory 30% adjustment of an originally shorter, still pending interval is compatible with the selected marks at some common latencies. At 25 ms it conflicts with four of 136 pairs, and with one of 97 after excluding linked or suspect records. Choosing the latency after seeing the marks would change the verdict.

## What can one interval tell us?

A *coda* is a series of clicks. [#3770](https://github.com/DenisSergeevitch/whales2human/pull/3770) by @crimeacs reported that the first intervals in overlapping codas of the same kind often agree. Such agreement can arise before one interval is known. Here the proposed listener B has already started between the first two clicks of A. Can B still have moved its second click toward the first interval of A?

Suppose B starts 100 ms after A. If B needs 20 ms after A's second click, and always closes at least half the remaining difference whenever a shorter interval is still pending, its second click cannot arrive from 20 up to but excluding 60 ms after A's second. Either the click was already made, or the earliest possible update puts it at least 60 ms behind. This applies no matter how B formed its initial schedule. The [exact argument](../../experiments/pending-copy/README.md#model-and-observable-constraint) also describes all the schedules that can escape this test.

## How much adjustment remains possible?

The [S19A table](../../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project via Assayag, Gero, Paradise and Diamant supplies 138 such starts. At ±1 ms per timestamp 136 have enough separation to preserve the required order, across 13 recording dates. Dropping every pair with a registered second view, shared click, suspect train or close match of both first intervals leaves 97 pairs on 12 dates. These are annotations of an outside role followed by the assigned wearer. The roles have not been independently localized.

With one common latency anywhere in 0–50 ms, the largest compulsory fraction that fits all pairs is 25031/64550, about **38.78%**. The restricted view gives the same answer. Allowing a different latency per pair raises both ceilings to 152074/283125, about **53.71%**.

| Minimum adjustment on a pending short interval | Fewest exceptions among 136, common latency | Among 97, common latency | Among 97, separate latencies |
|---|---:|---:|---:|
| 30% | 0 | 0 | 0 |
| 50% | 3 | 1 | 0 |
| 100% | 43 | 34 | 34 |

Omitting one date at a time gives common ceilings from 38.78% to 47.10% on the full panel, and 38.78% to 53.71% on the restricted one. A single date can therefore change the half-adjustment conclusion on the restricted panel. See [all timing settings](../../experiments/pending-copy/pending.txt). A no-update schedule always fits.

## The trip to the tag matters

The first calculation cannot justify its own timing precision. In a [planned follow-up after the first result](../../experiments/pending-copy/path-plan.md), suppose both B's hearing and emission points lie within 15 m of its recorder. Allow up to 10 m/s movement, constant sound speed of at least 1,450 m/s and a further ±2 ms per mark. The two lag corrections need not agree, but their difference is bounded by the travel of both sources, ear and recorder.

With larger margins we retain 114 pairs on 12 dates or 83 on 11 after exclusions. For a common 0–50 ms latency the following upper limits agree between panels. Each is a supremum that cannot itself be reached.

| How the correction changes between clicks | Upper limit on the compulsory fraction | Fewest exceptions to complete adjustment among 83 |
|---|---:|---:|
| Identical on both clicks | 52.36% | 28 |
| Bounded by movement | 55.89% | 16 |
| Free inside each timing range | 61.43% | 10 |

With movement bounds, the half adjustment now fits both panels. Complete adjustment still requires 20 exceptions among 114 pairs and 16 among 83. Omitting any one date leaves at least 12 and 10 respectively. Extending the common latency range to 100 ms leaves at least 13 and 11 before any date omission. See [other path scales](../../experiments/pending-copy/paths.txt). These conditional error sets may allow combinations that no actual trajectory realizes.

No positive response has been established. A misplaced click, echo or wrong role may make an apparent contradiction. A weaker, intermittent or later update can escape. To distinguish these explanations, collect independently localized first arrivals on new encounters, measure the recording path relative to the listener, and obtain a latency range independently of the comparison. Preserve aborted attempts before asking how often the response occurs.
