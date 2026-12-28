# How many direct arrivals can the two catalogues account for?

[T-3387](https://github.com/DenisSergeevitch/whales2human/pull/3387)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory
· [Plan](../../experiments/direct-coverage/plan.md)
· [Replay and data](../../experiments/direct-coverage/README.md)

**At least eight direct arrivals lack a possible annotation in the
second exchange under the primary one-source model.** Even granting
an extra millisecond for a merged mark and doubling the motion
budget leaves two. In the first exchange, allowing a mark to serve
two emissions removes the lower bound.

[The smooth fits in #3379](https://github.com/DenisSergeevitch/whales2human/pull/3379)
allow a receiver to register a surface reflection while the direct
arrival goes unmarked. An unused click in the catalogue might already
account for that arrival. We let every compatible mark on the same tag
compete, regardless of caller label, coda or pairing.

## A count of tag arrivals

Each linked pair represents one distinct emission. Its direct signal
could have arrived at each tag, giving 312 and 452 arrivals. One
missing direct on each tag costs two. We fix the links. Allow
arbitrary constant clock offsets, no drift, a stationary source, one
flat surface, sound speed 1,500 m/s, pressure depth within 1 m and
timing within 0.5 ms per mark. The speed bound extends back through
every direct candidate. The extra millisecond extends the early side
of the mark itself only, subject to the physical travel bound.

| Speed | Extra | First, all | First, other retained marks barred | Second, all | Second, other retained marks barred |
| --- | --- | ---: | ---: | ---: | ---: |
| 5 m/s | 0 ms | 0 | 3 | **8** | 8 |
| 5 m/s | 1 ms | 0 | 0 | 3 | 3 |
| 10 m/s | 0 ms | 0 | 3 | 5 | 5 |
| 10 m/s | 1 ms | 0 | 0 | 2 | 2 |

These are exact minima for a necessary pairwise test. Each is
a lower bound for physical paths. The test can allow different
times for the same mark in different comparisons. A zero cannot
certify a complete trajectory. When all direct arrivals may go
unmarked, every setting passes this test.

## Where to check the sound

In the first exchange the first three marks of A line 2101 and
B line 2386 can borrow the corresponding times from 2100 and 2385.
Those earlier marks already belong to other retained emissions.
Removing this freedom raises the bound from zero to three. A 1 ms
allowance for a merged arrival removes the conflict entirely.

In the second exchange **none** of the 226 retained pairs gains a
second useful free interval from any other mark. At 5 m/s without
extra width, 19 comparisons fail if both emissions must have both
direct arrivals accounted for. Eight comparisons share no emission.
One involves A lines 2166 and 2167, three involve 2168 and 2169,
and four involve 2180 and 2181. At least one tag arrival per
comparison must be left without a counterpart. An assignment of
cost eight passes every pair test. At 10 m/s with 1 ms extra, the
two remaining disjoint conflicts both involve 2180 and 2181
(B lines 2467 and 2468). Check the waveforms there first.

[Source rows and zero-based ordinals](../../experiments/direct-coverage/check.txt)
· [One minimizing assignment per setting](../../experiments/direct-coverage/results.txt).
These counts cannot identify which individual marks were reflections.
[#3389](https://github.com/DenisSergeevitch/whales2human/pull/3389)
asks how many linked pairs must leave a fixed ray under acceleration
and range bounds.

## Limit

The 34 and 42 series come from the same previously studied 31 March
2015 deployment off Dominica, sw090a/b, overlapping S01.
[Assayag et al. / DSWP](../../SOURCES.md#s19a-retagged-deployment),
[Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) and
[@lemonleks' links](https://github.com/DenisSergeevitch/whales2human/pull/3074)
give different views of that day. Omit it and no sample remains.
Movement of the emitter, other propagation paths, a wrong link, clock
drift or depth or timing errors can change the bounds. No missing
rate, silence, listener response or animal count was estimated.
See the [joining guide](joining-summary.md) for the independent
recordings needed to address hearing.
