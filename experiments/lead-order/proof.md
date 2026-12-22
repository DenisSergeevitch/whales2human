# Order within a minute: evidence and counterexamples

[T-1368](../../theories/current/buzz-leads.md) · [Replay](README.md)
· [Local plan](plan.md) · [Post hoc timing controls](challenge.md)
· [Timing of the public submission](scope.md)

Exploratory. There are three distinct tests: alternatives that fit the
observed flags, a model in which even the distribution of the observations
is identical, and actual event times on different recordings. The known
offsets motivated the model. The 2019 schedules are not empirical events.
A and B are local labels, not identities inferred across deployments.

## Constructive test on four records

Use `fitBool_baseline` and known binary `BUZZ_pres` for the four distinct-wearer
pairings in [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). Exclude dual devices 248 and 250: assuming one start
per marked minute need not fit a second simultaneous recording of the same
animal ([T-742](../../theories/failed/buzz-cap.md), [S164F](../../SOURCES.md#s164f-double-deployments)). Here one start is just an admissible completion of **one binary
stream per wearer**, not an assumption about the real count. Keep complete
minutes within the intersection of the two baseline coverage spans. Do not fill
unknown minutes. Of 8,774 tag minutes, 7,105 passed the baseline and flag
checks; 4,034 were inside the shared spans, including 1,200 marked minutes.
A and B follow the order in the table, not dominance or sex.

| 2019 dates · A/B | Known A/B | Marked A/B | B offset mod 60 s | Overlapping marked bins by diagonal | Pairs reversed |
|---|---:|---:|---:|---:|---:|
| Aug 29–30 · 241a/241b | 997/997 | 284/267 | 25 | 120 + 121 | 121 |
| Sep 1–3 · 244a/245a | 308/307 | 68/61 | 53.8 | 10 + 11 | 11 |
| Sep 12–13 · 255b/255c | 472/473 | 118/198 | 16.8 | 39 + 34 | 39 |
| Sep 16–17 · 259a/259b | 240/240 | 98/106 | 24 | 64 + 63 | 64 |

Two equal-width minute grids have at most two possible differences between
the starts of overlapping bins. Each difference gives a disjoint matching:
a bin has at most one partner at that difference. Pick the larger matching
on each deployment. This guarantees at least half of all overlaps, not a
maximum over all possible event schedules. Here that gives **235 of 462**.

For the selected signed difference d = start(B) − start(A), choose B’s central
phase p inside both `[5,55)` and `[−d,60−d)` seconds. Put A at phase p+d.
Use independent irregular jitter for each mark, fixed across worlds (up to
1.5 seconds, restricted further by available space). Put every B mark five
seconds later or five seconds earlier than its central position. The selected
lags then have opposite signs and magnitudes 2–8 s. Other index differences
add whole minutes. Moving B by 25 seconds from its central position toward the
roomier side eliminates all matches. Each change is a rigid translation of B;
A is unchanged. The code verifies every mark returns to its original bin,
checks all interval differences and pair identities, then recounts by binary
search. Clocks are fixed; these are *different possible times of the events*.
A classifier using the same flags and grids must return the same output for
all three, even if it can predict minute activity very well.

## Could this be just an artifact of choosing phases near a grid?

There is a second, distributional obstruction **without grid locking**. Give
an observer even the pairing of events. Let A have uniform phase U on `[0,W)`
independent of the signed lag D = B − A, W = 60 seconds. B’s grid starts at
δ relative to A’s grid, 0 ≤ δ < W. Conditional on A’s bin, B’s relative bin
is floor((U + D − δ)/W). If all D lie in `[δ−W,δ]`, only −1 and 0 have
positive probability, and

    P(B in relative bin −1) = (δ − E[D]) / W.

This follows by measuring the interval U < δ − D. **Only the mean lag
survives on this segment**, not the probability that A leads.

Compare +1 s four times in five and −4 s otherwise, its mirror image, and
zero lag. All have mean zero. On all four 2019 grids, A can lead **80% or
20%** of the linked pairs, or all pairs can be simultaneous, with precisely
the same observed bin-pair law. These numbers define counterexamples, not
estimated frequencies. With independent pairs, a common distribution for A’s
bin indices and independent uniform phases, the entire array of paired bin
indices has the same law for any sample size. Summing into counts or flags
cannot restore the lost distinction. More of that same design cannot resolve
it without further assumptions. Correlated phases, additional measurements
of the same event or a different lag distribution need not obey this result.

**Where it breaks.** We integrated the intervals and independently enumerated
all 60,000 millisecond phases. Integer breakpoints make this exact. Four older
pair grids (28, 25, 41.2 and 7 s) gave the same equivalence. The 199b/c grid
at 57 s cut through the support: the two mirror distributions differ in total
variation by 1/150. Perfectly aligned bins separate simultaneity from the
mixtures but still do not distinguish the two mirrors. A one-second stagger
distinguishes the mirrors (total variation 1/50). These are pairwise checks,
not a claim for joint observation of three whales.

**A design that recovers the sign fraction.** In the same uniform-phase model,
for linked pairs with 1 ≤ |D| ≤ 4 s let G(s) be the chance that B enters
relative bin +1 at stagger s seconds. For s = 0 or 1,
`G(s) = E[max(D−s,0)] / 60`. Thus `60 × (G(0) − G(1)) = P(D > 0)`.
The code recovers 4/5 and 1/5 exactly. This involves population probabilities
and known links, not arbitrary unpaired binary flags. Small positive lags
under one second would receive fractional weight. It cannot be applied
retroactively by relabeling coarse bins.

## Challenge against measured start times

Use baseline [S148M](../../SOURCES.md#s148m-norwegian-minute-records) bins with known `nBUZZ` on the three earlier deployments;
join [S101B](../../SOURCES.md#s101b-buzz-tables) on tag and elapsed `sfromtot` in half-open bins, to milliseconds.
Use `Start_UTC` plus elapsed phase per [T-119](../../theories/failed/buzz-peaks.md),
[T-216](../../theories/failed/regular-time.md) and [T-495](../../theories/failed/stroke-transfer.md).
The 2005 discrepancy is shared; in 2017 alignment remains uncertain. Apply
baseline end caps 1 July 22:18 and 6 July 04:12 UTC. No adjustment to optimize
agreement. Counts disagree in the bins below. Rebin only the S101B labels,
not a blend of two annotations. All cross-wearer pairs with `0 < |D| ≤ 10 s`
count, including repeats. No conditioning on an acoustic response.

| Pair | S101B marks A/B | Bins disagreeing A/B | A first / B first | Same direction and within 10 s throughout ±2 s |
|---|---:|---:|---:|---:|
| 199a/b · 18–19 Jul 2005 | 82/191 | 5/0 | 3/5 | 1/8 |
| 199a/c · same deployment | 77/215 | 5/3 | 8/5 | 10/13 |
| 199b/c · same deployment | 170/212 | 0/3 | 2/2 | 3/4 |
| 182a/b · 1 Jul 2017 | 52/41 | 0/0 | 1/0 | 0/1 |
| 186a/b · 5–6 Jul 2017 | 39/122 | 2/1 | 2/2 | 3/4 |

The same tags recur in the trio; do not sum label denominators as unique
records. **The rigid-shift challenge failed on the actual schedules:** to
preserve every event's minute, a stream with phases p admits shifts from
−min(p) inclusive to 60−max(p) exclusive. The widths here were just 0.4–3.1 s.
None permitted a 10 s translation. The two artificial schedules are not
reconstructions of these real trains. Duration data can also expose particular
starts across a minute edge, as shown in [T-884](../../theories/current/buzz-cross-time.md).

| Width on original origins | Forced ordered pairs | Individually possible ordered pairs | Forced for every origin choice |
|---|---:|---:|---:|
| 60 s | 0 | 424 | 0 |
| 10 s | 0 | 97 | 0 |
| 1 s | 28 | 30 | 17 |
| 0.1 s | 30 | 30 | 30 |

For width w and bin-start difference d, true lag lies in the open interval
`(d−w,d+w)`. A directed pair is forced when this interval is inside `(0,10]`,
possible when they intersect. Multiply by bin counts. These are outer counts;
424 is **not** a jointly achievable estimate or an event count. For all
independent choices of the two grid origins at fixed event times, certification
requires `2w ≤ D ≤ 10−2w`. The original 1 s result passed the planned 80%
criterion but **failed** this stronger post hoc test (17/30). In a separate
stress on exact timestamps, staying in the same direction throughout a ±2 s
relative clock error requires `2 < D ≤ 8`; 17/30 survived. This is a stress,
not a bound on actual clock error. Finer reporting does not correct clocks.

The counterexamples to one-second certification in `IsojunnoMiller_2018_btab.csv`
are (199a, 199b) data records (222, 338), B−A = +9.7 s, and (262, 411),
B−A = −9.2 s. The header counts as record 1. The respective one-second
bin-start differences are +10 and −10 s. Neither forces the upper cutoff.

| Extra exclusions on nominal grids | Close pairs | Certified at 60 / 10 / 1 / 0.1 s |
|---|---:|---:|
| Neither event in a minute with disagreeing start counts | 27 | 0 / 0 / 25 / 27 |
| Omit all three 2005 pairings instead | 5 | 0 / 0 / 5 / 5 |

These separate, post hoc exclusions do not change the primary analysis.
The first removes whole minutes per stream before forming pairs. Counts
can agree without the annotations being independent. The second fails
the minimum of ten close pairs. The original 80% rule applied to the
pooled fraction on the original grids, not each individual date.

## Are 30 close pairs unusual?

**No excess in either post hoc control.** In 9,999 draws we shifted each tag’s
phases together within its minutes, preserving every S101B minute count and
reusing the same shift in all appearances of a tag. The mean was **31.18**
(central 95% of draws 23–40); 6,281 draws reached 30 or more, add-one upper
tail .6282. Rigid whole-train shifts preserve every inter-start interval but
move minutes and potentially edges. Their mean was **31.93** (24–40), tail
.7156. The observed counts were 25, 1 and 4 versus within-bin means 23.84,
3.14 and 4.20. Two groups lacked even ten cases. Neither reference is an
exchangeability guarantee or a test of no communication. Shared prey, tag
coverage, repeated animals, annotation and existing activity remain plausible.

**Use in the repository:** separate *order known*, *close in time*, *could have
arrived* and *predicted a change beyond prior behavior*. Report an interval
for each lag and abstain when the order is ambiguous. If available, retain
fine onset counts and independent clock uncertainty, not just presence flags.
This audit does not revise minute forecasts such as [T-1295](../../theories/failed/buzz-agreement.md).
No verified propagation path, hearing, effect, coda interpretation, or new
listener-stage check follows.

## Credit and scope

[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags): Paul J. Wensveen, Saana Isojunno, Petter H. Kvadsheim, Frans-Peter A.
Lam, Charlotte Curé, Alexander M. von Benda-Beckmann, Patrick J. O. Miller,
3S-2019-OPS field crews, click annotation and processing teams. Exclude double devices per Kvadsheim, Lam and the 3S cruise team.
[S148M](../../SOURCES.md#s148m-norwegian-minute-records): Saana Isojunno et al., 2005 Norwegian and 3S teams, University of St
Andrews (CC BY 4.0). [S101B](../../SOURCES.md#s101b-buzz-tables): Saana Isojunno and Patrick J. O. Miller,
Mark Johnson, Peter Madsen, the 3S crews, acoustic auditors and annotators;
see the article DOI 10.3389/fevo.2018.00200 and source ledger.
Deployment clocks follow Teloni et al. [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and Lam et al. [S101T](../../SOURCES.md#s101t-paired-tag-times) via the studies above.
No separate redistribution license assumed for S160W or S101B. No source
rows or inferred schedules are distributed. S101B and S148M overlap; this
is a resolution test, not independent biological replication.
