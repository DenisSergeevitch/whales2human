# Which of two companions increased its stroke count first?

**Only one of 96 marked minutes led to two sustained rises, and the two
onset minutes overlapped.** In 18 more cases just one companion met the
rule. Nine favored each side. The forecast that favored a whale without
a recent feeding buzz helped in 2019 and hurt in 2005. Even the 2019
gain was larger with the caller's marks moved in time.

[T-3720](https://github.com/DenisSergeevitch/whales2human/pull/3720)
· @ormeilu with OpenAI Codex · 27 December 2026 · exploratory
· [Frozen plan](../../experiments/trio-rise/plan.md)
· [Movement guide](../current/listener-summary.md)

## A test of who changes effort

[T-372](trio-effort.md) asked which companion's activity increased more
over a minute. [T-641](third-depth.md) asked whether the two closed
their depth gap. On those same Norwegian trios we asked whether the
companion already chasing prey would be less likely to increase effort
first. We used one vote per minute with a listed feeding buzz start on
A, even if several starts fell in it.

At 30 s after A's minute ended we compared the other two whales.
Exactly one (P) had a marked start in its two last full minutes before
A's minute began. The other (Q) might still have been hunting. Both
had to be at least 50 m deep at the start of their last such minute.
A rise meant at least two more strokes per minute than the median
of three full minutes before A's minute, sustained for two minutes
and preceded by a count below that threshold. Look for an onset in
each tag's first three full minutes after the decision. A fourth
confirms the last possible start.

Score +1 if Q alone rose or its onset minute ended by the start of P's,
−1 for P on the same terms, zero otherwise. The 20 closest histories
in the other year gave the mean score forecast from both companions'
depth, vertical change, strokes and earlier buzz marks through decision.
On A's marked minutes add .20 toward Q, capped at +1. The rule needed
a 5% reduction in squared error in **both** groups.

| Test group and A flag | Votes | Q leads | P leads | Overlap | Neither | History error | With cue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 marked | 51 | 2 | 7 | 0 | 42 | .231078 | .351078 |
| 2019 marked | 45 | 7 | 2 | 1 | 35 | .253167 | .202056 |
| 2005 zero | 310 | 26 | 46 | 6 | 232 | .289315 | unchanged |
| 2019 zero | 23 | 6 | 1 | 0 | 16 | .505543 | unchanged |

Equal weight across groups raised error from **.242123 to .276567**
on marked minutes. The update helped / tied / hurt on 3/2/46 and
19/8/18. At S148M position 1809, P (199c) sustained a rise while
Q (199b) showed an isolated high. The forecast moved from +.30 to
+.50 against −1. At S160W position 15910, the first high on P (255b)
was isolated. Only Q (255c) sustained a rise, and the update moved
−.35 to −.15. At 15778 both rose and order was unresolved. On zero
minutes, only one of seven dual rises had separable onset bins.

## How often was the first high misleading?

Following [#3702](https://github.com/DenisSergeevitch/whales2human/pull/3702)
we checked for movement underway. Among 192 companion windows on
marked minutes, 122 had no high in the three bins. Of the 70 first
highs, **17** continued a high from the preceding bin, **34** started
and immediately fell back and **19** started and persisted. Only one
of the 17 extended unbroken into the last pre-cue bin (199c as A,
row 4344, on companion 199b). The other 16 cannot date a change
relative to the sound. One isolated high was followed by a qualifying
rise. Using any first high changed 20/51 and 16/45 signed scores.
Refitting that outcome gave .818922 → 1.113039 and .345556 → .326889.

One planted high on a flat trace triggered 3/3 first-high readings
and 0/3 sustained rises. Two adjacent highs triggered 3/3 on both.
In a [post-score challenge](../../experiments/trio-rise/stress.md)
a single extra detection on real backgrounds created a rise on a
previously negative side in 14/372 and 7/316 perturbations. Signed
order changed in 14/408 and 8/360 total perturbations. These measure
sensitivity to an extra count. Minute totals cannot identify a knock,
a new fluke cycle or the exact onset of a maneuver.

## Can timing or one group rescue it?

Positive numbers below mean a saving in squared error. Refit for
clock or data changes. Only the last two rows were added after scoring.

| Reading | Test 2005, n and saving | Test 2019, n and saving |
| --- | ---: | ---: |
| Repaired | 51 · −.120000 | 45 · +.051111 |
| Roll A flags forward a third of each run | 63 · −.122540 | 33 · +.089697 |
| A clock −15 s | 52 · −.079615 | 46 · +.044348 |
| A clock +15 s | 54 · −.101481 | 45 · +.057333 |
| Unrepaired | 51 · −.111765 | 45 · +.005778 |
| Drop 255b dives with ≥5 repairs | 51 · −.134118 | 32 · +.053125 |
| Keep marks ≥6 min apart per A | 29 · −.115172 | 14 · +.071429 |
| Apply same update on explicit zeros instead | 310 · −.111677 | 23 · +.108696 |

In 2019 even the zero minutes benefited more from favoring Q.
These comparisons change the mix of histories. They do not prove
that timing was irrelevant. Dropping each UTC hour of marked test
rows with training fixed left savings of −.141 to −.095 and +.038 to
+.065. Dropping either group leaves only the other row of the primary
comparison and no way to refit across groups. The nine and eleven
detected rises reduce to **seven distinct tag-minute starts per year**.
Even two independent favorable signs would give only 1/4 one-sided.
Hours, roles and overlapping windows cannot stand in for more encounters.

## What was recorded

Group all views across 18–19 July 2005 and separately 12–13 September
2019. All three 199 tags take turns as donor. Only 255d supplies the
2019 cue. Its pressure sensor failed. Exclude duplicate device 255a
and the other experiment on 254a following [S164F](../../SOURCES.md#s164f-double-deployments)
and [T-641](third-depth.md). A sensor check prompted by
[T-3404](paired-effort.md) found varying stroke counts on **all five**
companion tags in these releases.

| Tag | Total minutes | Baseline | Baseline with required fields | Stroke range there | Distinct companion minutes used around marked cues |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199a | 1539 | 1539 | 1055 | 0–10 | 133 |
| 199b | 799 | 799 | 799 | 0–11 | 134 |
| 199c | 772 | 772 | 772 | 0–12 | 124 |
| 255b | 1059 | 854 | 854 | 0–14 | 124 |
| 255c | 492 | 473 | 473 | 0–12 | 124 |
| 255d | 260 | 235 | 235 acoustic only | unused | — |

The 484 incomplete minutes on 199a lacked buzz flags. Require
depth, buzz and count histories, then continuous baseline counts
through confirmation on both companions. Last column unions the
history through confirmation on each tag. The replay prints UTC spans.
First applicable losses and surviving votes follow.

| A | Mask or missing flag | History | Shallow | Same phase proxy | Later loss marked / zero | Used marked / zero |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 199a | 484 | 394 | 479 | 70 | 0 / 0 | 12 / 100 |
| 199b | 0 | 137 | 440 | 105 | 0 / 0 | 13 / 104 |
| 199c | 0 | 107 | 366 | 166 | 0 / 1 | 26 / 106 |
| 255d | 25 | 0 | 110 | 57 | 0 / 0 | 45 / 23 |

We relied on wearer assignments and the teams' retrospective marks.
**Zero events have a verified direct arrival at both companions in these
inputs.** The 30 s buffer cannot establish range, clock error, competing
clicks, echoes, masking or hearing. [The range audit](norway-pair-separation.md)
warns against assuming proximity. Staggered bins can miss a faster
response, histories through issue can absorb one, and shared prey,
device sensitivity and exposure history remain alternatives. Retire
the fixed update. Listener remains open. Test fresh trios with synchronized
audio, independent pursuit labels and continuous accelerometry. Resolve
two actual onsets relative to both arrivals and compare to matched
pre-arrival windows.

## Replay

Credit Isojunno and the 2005 and 3S teams for
[S148M](../../SOURCES.md#s148m-norwegian-minute-records) (CC BY 4.0),
Wensveen et al. and 3S-2019-OPS for
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) (link only),
including field observations, annotations and processing. The
[T-3375 reference](../../experiments/buzz-key/reference.csv) from
[Kvadsheim et al. S300F](../../SOURCES.md#s300f-norwegian-depth-plots)
restores 117 missing 255b minutes, 84 baseline. Dropping affected
dives removes 281 rows including 192 baseline. No new archive extraction.

Place [Manuscript_mtab_etab.Rd](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd)
and [Supplementary_data.Rdata](https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
outside git in D. From the repository root, Python 3.12.13 with
rdata 1.1.0, NumPy 2.5.5 and pandas 3.1.2, assertions on, no manual labels.

```sh
python -I experiments/trio-rise/run.py "$D"
python -I experiments/trio-rise/check.py "$D"
```

[Run](../../experiments/trio-rise/run.py) verifies the three digests.
POSIX class warnings are expected. Use numeric UTC. Each case prints
A tag and one-based position, P/Q suffixes, flag, order, first-high
score, both first-high readings, history forecast, updated forecast and
saving. Removing incomplete and future bins left decisions unchanged.
[Check](../../experiments/trio-rise/check.py) shares the source reader,
then uses timestamp searches, a low-high-high string match and a
separate neighbour calculation. It verified 361 and 68 positions,
assignments, features, scores and forecasts, including 51 and 45 marks.
This checks arithmetic on the same recordings.
