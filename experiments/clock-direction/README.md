# Independent rhythms and the direction of short gaps

T-4035 · [Summary](../../theories/current/clock-direction.md)
· [#4035](https://github.com/DenisSergeevitch/whales2human/pull/4035)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/33710a84a93782b2df36234cc8b4b92b7218292e/experiments/clock-direction/plan.md)
· [Second plan after the shared-phase result](https://github.com/weals-theater/whales2human/blob/44380c45757ba20ba7876bd39c74f1dc29f8fa31/experiments/clock-direction/coupling-plan.md)

## Replay

Python 3.12.14, standard library only. Run from the project root.
The first command uses constructed examples. For the next two,
provide the original [CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
as S19A.csv outside the project. The script checks its SHA-256
against the [plan](plan.md). Assayag, Gero, Paradise and Diamant,
field recordings by the Dominica Sperm Whale Project. The dataset
terms are unclear, so we supply links and aggregate counts only.
See [S19A](../../SOURCES.md#s19a-retagged-deployment).

```sh
python3 -I experiments/clock-direction/check.py
python3 -I experiments/clock-direction/score.py ../S19A.csv
python3 -I experiments/clock-direction/recount.py ../S19A.csv
```

## Exact result for a random phase

On a circle of length C take two fixed schedules with m and n
distinct starts respectively, both nonempty. Shift the second
schedule by a continuous uniform phase modulo C. Write xᵢ and yⱼ
for each start's gap to the next start in its own schedule, including
the wraparound. Each list sums to C. For a single start use gap C.
Ties between schedules have probability zero.

Fix one W start i and one O start j. The clockwise distance from i
to j is uniform on [0,C). They are consecutive in that order just
when the distance is less than xᵢ and less than the gap *preceding*
j. Endpoints have measure zero. For a threshold t ≥ 0, add over
all pairs and reindex the preceding gaps. In the other direction
the two gap lists exchange jobs. Thus

    E N(W→O, gap ≤ t) = E N(O→W, gap ≤ t)
                      = Σᵢⱼ min(xᵢ, yⱼ, t) / C.

Taking t=C and adding both directions gives

    E switches = m+n − Σᵢⱼ |xᵢ−yⱼ| / C.

Divide by m+n for the expected switch fraction. Under a uniform
permutation of the same label counts the expected number is
2mn/(m+n−1), by sampling two distinct labels for each circular edge.
With m=n equally spaced starts per clock on the same period, the
first expression is 2m and the permutation reference is only
2m²/(2m−1). No renewal assumption within either schedule is needed.

[Direct enumeration](check.py) merges all 3,969 pairs of nonempty
subsets of the six integer positions. Integer thresholds make every
indicator constant on each open unit interval of offset. Its midpoint
therefore integrates it exactly. All 55,566 comparisons agree.

### Extension to independent stationary streams

This is an analytical extension after the circle comparison. Suppose
two independent, stationary, simple, locally finite point processes
on the real line have finite positive intensities and almost surely
have points arbitrarily far in both directions. Let gᵢ(u) count in
expectation per unit time the starts of stream i whose next own
gap exceeds u. The same intensity counts starts whose preceding own
gap exceeds u. Over an interval the two counts differ by at most
one by telescoping. Apply stationarity, divide by the interval
length and let it grow.

The expected count of W→O neighboring pairs with W in a unit interval
and separation at most t is

    ∫ from 0 to t of g_W(u) g_O(u) du.

To see this, mark W points with their following own gaps and O
points with their preceding own gaps. For any set of gap marks the
expected point count in an interval is length times a fixed rate
by stationarity. Independence factors the expected pair count on
products of such marked intervals. Extending from rectangles by
nonnegative integration, count a pair at positions s and s+u only
when both gap marks exceed u. This yields the integral. The position
measure is proportional to ordinary area, so shared points have
expected count zero on every bounded interval. Reversing the roles
gives the same integral. Correlated simultaneous starts, atoms on
a common sampled clock and selection by joint activity fall outside
this argument.

Two infinite periodic grids of period 2 s with **independent uniform
origins** on [0,2) satisfy the assumptions. Each g is 1/2 for u < 2
and zero thereafter. Their relative phase is uniform but fixed in
time. With probability .45 the W→O gap falls in (.1,1] throughout
and with probability .45 the reverse gap does. A single indefinitely
long record need not approach the ensemble directional difference.
Fixed origins without phase randomization do not supply this model.

## Conditional comparison in the recorded blocks

This exploratory calculation uses the same 14 dates as
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
Of 3,933 rows, exclude 1,037 outside the selected views, four tied
starts on each of two tags and no other invalid roles. Keep
singletons. The [panel rules](plan.md#fixed-panel) give 2,888 marks,
221 blocks and 2,667 edges, including 635 W→O and 643 O→W switches.
All dates are reused. The commands generate the detailed breakdown locally.

Dates come from the [encounter register](../../tools/encounters.csv).
Use @abarsegov's [linked units and deployments](https://github.com/abarsegov/whales2human/blob/bc30a481b511e4d647ccd76c0cbd3b34c7a7f1b3/experiments/role-mixture.md)
and [explicit assignments](https://github.com/abarsegov/whales2human/blob/bc30a481b511e4d647ccd76c0cbd3b34c7a7f1b3/experiments/role_mixture.py).
The group calculation drops 103a because its wearer is unknown.
No independence of outside callers across groups is established.
The full listed intervals on these tags are used as published.
They do not establish continuous acoustic coverage.

Following @abarsegov's [phase comparison](https://github.com/abarsegov/whales2human/blob/bc30a481b511e4d647ccd76c0cbd3b34c7a7f1b3/experiments/stream-phase.md),
translate O as a whole by integer milliseconds with fixed decimal
residues, connectedness, two-second span bin and cross-role overlap
count. We recover 247,691 allowed offsets summed over 109 mixed
blocks and 1,288.159350 expected switches. The primary comparison
also fixes the switch count and both endpoint credits. Since switch
directions alternate, their totals are then fixed. Across blocks
there are 111,636 admissible offsets, ranging from 21 to 7,317 per
mixed block. Each block contributes one draw, regardless of this size.

**Why this is conditional.** We use uniform weights on the allowed
offsets given both schedules and the filters. Excerpt selection,
post hoc boundaries, missed calls, gaps in coverage or shared
activity can give different weights even for animals acting
independently. Keeping overlap can also retain part of a response.
The circle and line formulas do not imply this conditional law.

[shifts.py](shifts.py) sums contributions on integer intervals.
For a W onset at w and an O onset at o+d let z=o+d−w. They contribute
one W→O switch when z is positive and strictly less than the next W
gap and the preceding O gap. Use infinity at missing boundaries.
The opposite orientation exchanges the roles. Count the contribution
as short only for .1 < z ≤ 1 s. Exclude ties and cross-role neighbor
gaps above ten seconds. Each longer within-role gap must contain a
start of the other role. Count intersections of the two half-open
duration intervals. Partition at all changes of these counts, endpoint
roles and span eligibility. [recount.py](recount.py) instead parses
fractions, enumerates integer offsets and sorts the merged starts.
It agrees on both full score histograms and the broader switch sum
in every block. Twenty further synthetic boundary comparisons also
agree. These checks concern implementation on the same records.

## Measuring the direction

The score D counts short W→O gaps minus short O→W gaps. With center
μ the tail includes every outcome whose distance from μ is at least
the observed distance. Independent blocks give the exact convolution
of the offset histograms. We require at least 20 variable blocks on
six dates, at least one absolute excess per 100 switches and tail
at most .05. The specified tests of robustness are additional.

| Reference | D | μ | Residual per 100 switches | Variable blocks | Independent tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Broader | −5 | 15.528 | −1.606 | 102 | .4967 |
| Primary | −5 | 13.270 | −1.430 | 99 | .4667 |
| Primary without the largest tag | 12 | 10.338 | +.232 | 68 | .9348 |
| Primary without 103a | −5 | 12.625 | −1.431 | 93 | .4705 |

The primary 99 variable blocks cover 13 dates. The size and support
criteria pass, the tail and robustness criteria fail. Residuals in A,
UF, S and J are −15.70, +8.51, −9.63 and −.81. Under independent
blocks the chance to pass the size and tail criteria is .04973 in
the reference. Tilting each shift by 2 raised to its block score
or to the negative score multiplies total weights by 2ᴰ or 2⁻ᴰ.
The probabilities of **missing** these deliberately strong effects
are 1.02 × 10⁻²¹ and 3.85 × 10⁻²³. This says nothing about power
for plausible animal responses or shared phases.

## Protecting against a shared phase

Keep each block's marginal score distribution. Within a cluster
put every score at its own increasing quantile of a common uniform
rank. Sort each list by score. One can
realize this dependence by drawing uniformly among offsets for each
selected score. Use independent ranks across clusters.

For any threshold a the resulting sum S* maximizes E[(S−a)₊]
within one cluster. To see this, find the first quantile jump
where the sum crosses a. Choose thresholds aᵢ between the two
neighboring values for each score, summing to a. Below the jump
all scores are at most their thresholds and above it all are at
least their thresholds. Thus

    E[(S−a)₊] ≤ Σᵢ E[(Xᵢ−aᵢ)₊] = E[(S*−a)₊].

The middle term uses only the marginals. Outside the range of S*
the claim follows directly by linearity or zero loss. Every convex
function on a finite integer range is affine plus a nonnegative sum
of these hinges, using the increments of its slopes. Conditioning on
all other independent clusters permits replacement one cluster at a
time. This proves the bound for their sum as well.

For an integer upper cutoff k, the indicator of S ≥ k is at most
(S−a)₊/(k−a) for every a < k. Minimize the resulting bound over
integers from the minimum feasible sum minus one to k−1. Apply the
same method to −S for the lower tail. Use k = ceil(μ+|D−μ|) and
the lower cutoff floor(μ−|D−μ|). Add and cap at 1. The bound
decreases weakly as distance grows, so testing it at .05 controls
the rejection probability under the specified marginal and cluster
assumptions. [laws.py](laws.py) uses exact integer weights. The
small checks compare 1,890 hinge and tail inequalities by enumeration.

**A shared score rank need not maximize the actual tail.** For
one rank per date its tail is .84627. For one rank per linked group
after excluding 103a it is .86524. Both conservative bounds are 1.
An upper bound of 1 gives no useful exclusion.

## How badly can counting the same phase sixteen times go?

Take the 16 [planned](plan.md#controls-and-verification) regular
blocks. The allowed O delay ranges from 50 to 1,950 ms. The 50 ms
series can touch. Delays from 101 through 999 give D=10, one
second gives 1, and 1,001 through 1,899 give −9. The remaining 102
offsets give zero. Each offset has probability 1/1,901.

At 400 ms in all 16, D=160 with independent-block tail .000006258.
If the phase is shared the tail is 899/1,901. When all copies use
one uniform phase, the nominal independent test flags 1,798/1,901
phases. The cluster bound flags none.

The [second plan](coupling-plan.md) fixes two more couplings. Each
of the 16 marginal distributions was checked at all 1,901 offsets.

| Dependence | Sum range | Smallest to largest nominal tail | Nominal flags | Cluster flags |
| --- | ---: | ---: | ---: | ---: |
| Spread ranks around the grid | −2 to 17 | .80067 to 1 | 0/1,901 | 0 |
| Align directions with a shared random sign | −144 to 160 | .00000626 to .00003546 | 3,802/3,802 | 0 |

The spread ranks are a common uniform integer plus floor(1901j/16)
modulo 1,901 for j from 0 through 15. For the aligned construction
use the first 103 ranks for the low-magnitude offsets. Use the
remaining 1,798 ranks to select one of 899 extreme offsets twice
each, on the side chosen by a single fair sign. Every block keeps
its uniform marginal. Mixing the two constructions attains every
false alarm rate between zero and one under unrestricted dependence.
These are exact conditional examples. They do not establish how
often any such dependence occurs in the recordings.
