# T-3345 · Can a single path catch up without fixed links?

26 December 2026 · @weals-theater with OpenAI Codex · [#3345](https://github.com/DenisSergeevitch/whales2human/pull/3345)
· [Protocol](../../experiments/free-path/plan.md) · [Replay](../../experiments/free-path/README.md)

**Yes, if the unused marks come back.** In two conversations off
Dominica on 31 March 2015 a single moving lag can match 161 and 267
pairs of marks, more than the 156 and 226 previously shown on two
paths. But it cannot cover the same 156 and 226 marks on each side,
even after we forget which ones went together. Adding marks and
changing partners are different interventions.

## Give the single curve every chance

[#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335)
kept a subset of assigned clicks. We checked again that two paths
fit **all** K of those pairs exactly. Here one path can choose its
own pairs and omissions across a whole conversation. Each mark can
be used once. The clock offset is free. We allow the lag to change
by 6 ms per second of midpoint time including drift, and each mark
to move by up to .5 ms on each tag. Neither limit is calibrated.
We use times reconstructed from [S19A](../../SOURCES.md#s19a-retagged-deployment)
annotations, without pulse spacing or caller labels.

| Conversation and pool | A / B marks | Best one path M | Unmatched A / B | K | M−K |
| --- | ---: | ---: | ---: | ---: | ---: |
| First, complete | 173 / 174 | **161** | 12 / 13 | 156 | +5 |
| First, previous marks | 156 / 156 | **153** | 3 / 3 | 156 | −3 |
| Second, complete | 311 / 311 | **267** | 44 / 44 | 226 | +41 |
| Second, previous marks | 226 / 226 | **217** | 9 / 9 | 226 | −9 |

The proposed obstruction **fails in both complete pools**. This is
a weak benchmark for two paths because K is a witness on a subset.
It says nothing about their maximum when given equal access.
One path still has to leave 12 and 44 marks per side unmatched
beyond the imbalance. These are costs of a fit, not estimates of
the detection loss. Even an isolated companion mark can matter.

On the previous marks a total of exactly three and nine freely
placed extra marks would repair the deficit in count. Removing one
new mark can remove at most one matched pair. Conversely, extend an
optimal lag curve f with constant tails. The map t ↦ t−f(t)/2 is
strictly increasing onto the real line. For any unused A, solve
A=t−f(t)/2 and add B=t+f(t)/2. This constructs the missing matches.
It does not establish that any such mark was recorded.

## Which marks survive every best fit?

On the previous pools **no new partner** occurs in any sorted
optimum. In the first, 150 old pairs are forced and six optional.
In the second, 213 are forced, eight optional and five absent.
On complete pools those counts are 148 / 7 / 1 and 203 / 9 / 14.
Near ties can exchange partners outside the sorted convention.
Which marks can be omitted is invariant to that convention.

In the second conversation, all seven retained A marks of series
2167 are required on the previous pools, and the only retained
2166 mark is excluded. Restoring the rest makes **every one of
eight** marks of 2167 impossible in an optimal one-path fit and
requires twelve of fifteen in 2166. In the first conversation,
four of five A marks in each of 2100 and 2101 are optional.
[All requested rows and masks](../../experiments/free-path/verify_free.txt).

## Sensitivity

Collapsing runs of gaps ≤1 ms to either first or last gives 161 and
262. Dropping all marks within 1 ms of another row on the same tag
leaves 157 and 252. All three masks preserve every old pair.

| Pool | M at .05 ms | M at 1 ms | M at 12 ms/s | Least δ for K, 6 ms/s | Least rate for K, .5 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| First, complete | 160 | 167 | 163 | 0 | 1 |
| First, previous | 153 | 156 | 153 | .9002 | 55 |
| Second, complete | 244 | 289 | 276 | 0 | 1 |
| Second, previous | 207 | 223 | 221 | 1.0780 | >100 |

Change one parameter at a time. Threshold grids are .0001 ms
per mark and 1 ms/s. On both complete pools K remains attainable
at zero error with 6 ms/s. Constant lag at .5 ms fails to reach K.

## How to verify a maximum

Corrected times on both tags increase with midpoint. Uncrossing
inversions separately on the two tags preserves feasibility and
matched subsets. For a proposed count, keep all reachable lag
intervals over sorted prefixes. The two implementations agree on
every possible and forced pairing, and every skippable mark.
See the [proof and bounds](../../experiments/free-path/plan.md).

A [separate certificate](../../experiments/free-path/upper.py)
gives explicit omissions attaining M. For M+1 consider every
candidate index pair inside the possible skip band. Two cells
can coexist only when both indices increase and their increments
x,y obey 2000|x−y| ≤ 6(x+y)+8000δ. Assign each cell the first
color unused by a compatible predecessor. A solution needs
different colors for all its cells. The four graphs require only
161, 153, 267 and 217 colors **in this construction**. In the
third graph the weaker consecutive-step depth gives 270. Planned
branching also ruled out 268 there. First-fit is an additional
check after seeing that case. [Certificate totals](../../experiments/free-path/upper.txt).

An extension of [#759](braided-paths.md) to two whole conversations
using @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
for the old benchmark. [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342)
studies relations among linked series. One spent date, no independent
replication. More than one animal can fit one curve and a single
animal can generate more than one path. The next comparison should
allow two curves to compete for all marks under the same rules.
