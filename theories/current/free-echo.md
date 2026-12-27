# Can varying the echo time preserve the gap?

T-3361 · [#3361](https://github.com/DenisSergeevitch/whales2human/pull/3361)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

A single source can produce two arrival paths in the
[#3350 construction](https://github.com/DenisSergeevitch/whales2human/pull/3350)
if it can emit as close as 17.173325 ms apart.
[#3360](https://github.com/DenisSergeevitch/whales2human/pull/3360)
found too little depth in the second conversation for that model's
60 to 300 ms surface delay. What if both travel times change freely,
and a tag hears an echo while its partner hears a direct click?

**The 17.173325 ms spacing still fails in the second conversation.
One comparison carries that result.** The first conversation passes.
At 10 ms both pass. These are limits on a model. The real minimum
spacing of the caller is unknown.

## The calculation on one tag fits on a line

On B two marks arrive 9.9539 ms apart. They are the B partners
of A lines 2168 and 2169, retained ordinals 13 and 3. On A they
are 12.1799 ms apart. Allow either order of emission, either ray
on either tag, even two views of the **same** emission. The
upper depth for both B marks is 2.672 m under the primary join.
Let E = 1 + .0001 × 12.1799 ms. Even after subtracting E,
the B gap exceeds the time that a surface copy can take to
catch up at these depths. In mm and ms,

    (1500² − 10²)(9.9539 − E)² > 4 × 2672².

For distinct emissions, the upper limit on their separation is

    (1500 b + √(10² b² + 4 × 2672²)) / 1490 < 14.616 ms,

where b = 9.9539 + E. The square root allows the receiver
to move and the arrival to change paths. The denominator
allows source movement. The general test also intersects both
tags' signed intervals and requires each mark to keep its pair
of ray choices across comparisons.

## How much of the answer survives?

[Fixed plan and proof](../../experiments/free-echo/plan.md)
· [Replay and versions](../../experiments/free-echo/README.md)
· [Every control and local obstruction](../../experiments/free-echo/free.txt)

All figures below are the largest passing **minimum spacing between
distinct emissions**, ms on a .001 ms grid. “Local” lets every
comparison choose its own rays. “Shared” fixes the two choices per
mark across comparisons by a complete constraint search. A shared
assignment can still lack a single realizable emission timeline.

| Conditions | First local | First shared | Second local | Second shared |
| --- | ---: | ---: | ---: | ---: |
| Measured depth, copies allowed | 179.827 | 176.502 | 14.615 | 14.615 |
| No depth cap | ≥200 | 176.502 | ≥200 | 50.129 |
| Artificial 300 m cap | ≥200 | 176.502 | ≥200 | 50.129 |
| Distinct only, measured depth | 179.314 | 95.313 | 14.615 | 14.615 |
| Combined wider allowances | ≥200 | 180.082 | 27.409 | 27.409 |

The first conversation shows why checking only the shortest local
bound can be misleading. Requiring shared choices drops the no-copy
ceiling from 179.314 to 95.313 ms. Conversely, the second is limited
by one comparison even if copies are allowed. Under combined stress
the old 17.173325 ms reference passes both. A 50 ms floor fails
in the second even then, with nine local conflicts.

| Primary floor, ms | Second, failures among 25,425 comparisons | Disjoint by mark | Disjoint by series |
| --- | ---: | ---: | ---: |
| 0 or 10 | 0 | 0 | 0 |
| 17.173325 | 1 | 1 | 1 |
| 25 | 2 | 2 | 1 |
| 50 | 33 | 22 | 7 |

The first has no local failures at those floors among 12,090
comparisons. Some second-conversation conflicts at 50 ms come
**within** an annotated series, including A line 2172. This
is reason to challenge the floor and the markings themselves.

## Coverage and limits

One already studied day, 31 March 2015 off Dominica. The same
[retagged S19A](../../SOURCES.md#s19a-retagged-deployment) sw090
conversations overlap S01. As in #3360, of 173/174 then 282/283
marks on 34 then 42 linked rows we keep 156 then 226 pairs.
Both have complete [S06](../../SOURCES.md#s06-depth-and-posture)
pressure coverage. Pressure is a separate channel on these
recorders. There is no independent date or sampling uncertainty
estimate from treating mark pairs as separate trials.

Results assume the fixed correspondences, straight propagation,
one planar surface, speed caps, calibrated timing and depth within
the assumed budgets. Other reflectors and erroneous marks can
evade the test. [The next comparison](https://github.com/DenisSergeevitch/whales2human/pull/3366)
drops the correspondences altogether and measures the cost of
discarding marks. No caller, recipient, behavior or translation
claim.
