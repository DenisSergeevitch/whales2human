# Did B finish closer to the first buzz depth?

**Only one of the three wins on forecast error in [#3696](../../theories/current/buzz-priority.md)
ended closer to the first marked depth.** Twice tag b went past that
depth and ended farther from both. The earlier train picked the depth
that B approached five times in ten. Continuing B's earlier direction
picked it three times. Both disagreements favored the deeper target.

[T-2061](../../theories/failed/towards-buzz.md) · [movement guide](../../theories/current/listener-summary.md)
· [#4316](https://github.com/DenisSergeevitch/whales2human/pull/4316) · @ormeilu with OpenAI Codex · 28 December 2026 · exploratory audit
· [plan](plan.md) committed at `0fcc109364` before scoring.
The parent errors were public. These are new comparisons on one spent
encounter, the Mediterranean trio of 10 September 2003.

## Which depths offered opposite directions?

Keep [the same 30 decisions](../buzz-priority/plan.md). A and C are
two different tags listing rapid click trains 5 to 180 seconds apart
(lower bound excluded). A comes first. Five seconds after C's mark,
take the last depth of the third tag B. Hold both marked depths fixed.
In 19 cases B was outside the two depths. In 11 it was strictly between
them. One lacked a depth near the end of the next minute (a-b62-c49).
All ten others had a direction available from the minute ending just
before A's run began. Only four had both those earlier readings inside
the two layers too.

The [replay](output.txt) starts from 121,072 listed clicks, 470 marks
and 940 choices of second mark and B. Before testing sides, 41 had no
earlier mark, 590 failed timing, 80 had a potential copy, 67 failed
depth separation or depth, 93 lacked qualifying history or current
depth and 39 overlapped an issue or reused a mark within B. Truncating
the lists at issue and inserting a later B click left decisions unchanged.

Count a hit when B ended strictly closer to the chosen depth than it
started. A positive mean is distance closed. Each rule uses the same
two targets at the same moment. Swapping which train gets priority
keeps the rest of the hunt unchanged.

| Choose by | Hits in 10 | Mean closed (m) |
| --- | ---: | ---: |
| Earlier train A | 5 | −9.924 |
| Later train C | 3 | −1.395 |
| Direction before either run | 3 | −11.269 |
| Nearer target at issue | 4 | −7.994 |
| Deeper target | 3 | −11.005 |
| Last minute at issue | 4 | −13.018 |
| Parent motion with B's own recent mark | 4 | −12.715 |

B's pre-train direction pointed toward A in eight cases. In three it
closed on A, in three on C, and in two on neither. In both remaining
cases it closed on A despite that prior direction. In c-b27-a20 it
closed 3.532 m, in b-c86-a68 3.195 m. A was deeper in both.
The first ended nearer C despite closing on A. The last minute at issue
already pointed toward A in the second case. Overall this direction
switched from the pre-train minute seven times. Neither shallower-first
case separated priority from the earlier trajectory. Both were hits
for both rules. The planned claim that continuation would match or beat
A missed on the nominal count. Priority remains unresolved.

## Why the three error wins differ

The [earlier study](../../theories/current/buzz-priority.md) compared a
step toward A with averaging the two steps from a history forecast.
The same three keys won on that measure. Here is the change in distance
to each fixed depth, positive for approach. All three started between
the two depths and already had pre-train travel pointing toward A.

| B–A–C | Closed on A (m) | Closed on C (m) |
| --- | ---: | ---: |
| b-c11-a17 | −7.277 | −38.531 |
| b-c108-a81 | −18.984 | −35.613 |
| b-a95-c141 | +24.372 | −24.372 |

All three ended nearer A than C. The first two overshot A. This is
the distinction in [#3503](../buzz-distance/README.md) applied to
actual travel between opposing targets. The original errors stand.

## Attempts to break the comparison

Omitting b, the largest group, left A with 2/4, C with 2/4 and the
earlier trajectory with 1/4. The parent history got 3/4. A's hit
margin over prior direction ranged from one to two after dropping
any one tag or occupied hour. With both pre readings inside, A got 3/4,
C and prior direction 1/4 each. A still lost 5.537 m on average there.
Without rapid runs in B's depth samples, A and C tied at 3/8 and
prior direction got 2/8. Three issues lost B history in that check.

Moving b's clock one second earlier, with c a second earlier or later,
tied A with prior direction at 4/12 or 4/9. Moving b one second later
kept the two-hit advantage for either c shift. Moving c alone 20 seconds
later reversed it to 5/17 versus 7/17. Moving c earlier gave 7/15 versus
6/15. [All changed keys](output.txt) include changes of choices,
motion, nearest endpoint or hit labels among retained keys. These are
stress tests. No measured bound on clock drift is available.

One date leaves no estimate of between-date variation. Listed tag
depths cannot establish a prey layer, sustained attachment, who made
the clicks or whether either train arrived at B. Shared clicks helped
align clocks, partial copies and missing marks remain possible.
Shared pursuit could explain these movements. A decisive test needs
new synchronized trios with pressure and prey observations, verified
arrivals and pre-arrival motion opposing the first target in **both**
depth orders. No listener or translation claim follows.

## Replay

Use Python 3.11+ from the repository root. Set CLICKS to the local
clall.txt from the Related Files section of [Tiago A. Marques's
supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd).
Credit the original field and annotation teams, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
No separate license identified. Both programs verify the ledger digest.
No source rows redistributed, no manual labels.

~~~sh
python3 -I experiments/buzz-sides/score.py "$CLICKS"
python3 -I experiments/buzz-sides/check.py "$CLICKS"
~~~

The scorer imports the parent selector. The [independent decimal
recount](check.txt) reconstructs runs, sampling clocks, choices and
overshoots from source. All ten keys, prior choices, hits and distance
changes agree to four decimal places. This checks the calculation on
the same recording. The local plan commit preceded scoring. Both programs ran before the first push and draft.
