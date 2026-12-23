# T-442 · Reproduce the depth comparison

[Result](../../theories/failed/buzz-layer.md) · [Plan and decisions](plan.md)
· [Scorer](score.py) · [Independent calculation](check.py)

Run from the repository root with uv. Both scripts specify Python 3.13
and pinned packages. The inputs are [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
and [S148M](../../SOURCES.md#s148m-norwegian-minute-records). Each program
checks SHA-256 before decoding numerical tables with rdata. No R code,
manual matching or location data are needed.

~~~sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
curl -fsSL --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
uv run --script experiments/buzz-layer/score.py "$D/Supplementary_data.Rdata" --transfer "$D/Manuscript_mtab_etab.Rd" --details > "$D/run.txt"
grep -v '^row ' "$D/run.txt"
uv run --script experiments/buzz-layer/check.py "$D" "$D/run.txt"
~~~

Expect `RETIRE` twice. The checker starts at A's minute instead of B's,
joins in seconds, fits by Newton steps and compares every locator, flag,
gap and forecast with the ledger (absolute tolerance 0.000001).
It shares the R decoder. Codex wrote both calculations.

~~~text
Verified 1097 rows, 314 starts, saving +0.00089842, ceiling 0.00270539
Verified 584 rows, 99 starts, saving +0.00001920, ceiling 0.00088920
~~~

Each `row` gives the pair, A and B tags and original R row names
(`ar`, `br`), buffer in seconds, gap in metres, A and B starts (`x`, `y`),
three-minute B screen, B-only forecast, context forecasts for B and A
(`p`, `q`), updated, constant and reversed forecasts, and saving.
Negative means the cue hurt. To list those misses run
`awk '$1=="row" && $2!="pair" && $NF<0' "$D/run.txt"`.

## Coverage

Screen once per B minute, left to right. History failures include edges,
unavailable measurements and nonbaseline bins. A also needs the correct
clock slot. Follow-up losses were outside baseline. No unknown target
remained after these exclusions. Each of the 1,681 minutes on each side
occurs only once in its role. Adjacent histories overlap.

| Pair | All B | B history | B shallow | B recent start | A history | A shallow | Follow-up | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241 | 2660 | 621 | 752 | 565 | 36 | 203 | 2 | 481 |
| 245 | 2848 | 528 | 782 | 503 | 717 | 105 | 1 | 212 |
| 255 | 1551 | 245 | 432 | 345 | 148 | 117 | 0 | 264 |
| 259 | 1715 | 379 | 399 | 437 | 332 | 28 | 0 | 140 |
| 199 | 2338 | 493 | 913 | 233 | 153 | 284 | 0 | 262 |
| 182 | 1951 | 1241 | 428 | 68 | 1 | 107 | 0 | 106 |
| 186 | 1834 | 762 | 257 | 180 | 343 | 75 | 1 | 216 |

Use [Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags)
§2.3 and Tables 1–3 for wearer attribution, start flags and bin definitions.
They identified trains by listening and inspecting spectrograms, judging
starts by amplitude and click spacing. The paper and
[cruise report](../../SOURCES.md#s164f-double-deployments) Table 3.8
differ over which 241 whale was focal for vessel approaches. Neither
designation assigns A or B. We use both directions, excluding the
double deployments 248 and 250, retag 253 and pressure failure 255d.

Use [Isojunno's](../../SOURCES.md#s148m-norwegian-minute-records) baseline
minutes and recording timestamps. Clip positive counts to one. Missing
values stay missing. The common two-hour offset in the
[2005 attachment labels](../../SOURCES.md#s95t-norway-deployment-clocks)
cancels for 199a/b. Do not shift the 2017 pairs to
[attachment times](../../SOURCES.md#s101t-paired-tag-times).
See the [recording clock audit](../../theories/failed/search-time.md#recording-origins).

## Checks against other explanations

The [plan](plan.md) fixes the five-minute histories, training groups
and criteria for retiring the rule. Both panels met the support floors. Rotate the
unexpected part of A's mark, x−q, along each direction within depth
bands. The actual saving was matched or beaten in 1/999 shifts in
2019 and 465/999 earlier (add-one tails .002 and .466). Moving between
dives can disrupt shared activity. The local ten-minute control in
the report instead rotates raw flags among close-depth cases. It counts
all offsets including zero by convolving block counts. Only 106/246
and 61/189 minutes had both cue values available in their block and
direction. Neither control is a population confidence test.

| Pair | Close B starts with / without A start | Drop one ten-minute block, range of savings | Three-minute screen, saving |
| --- | --- | ---: | ---: |
| 241 | 36/59 vs 24/102 | +.000222 to +.001087 | +.000540 |
| 245 | 2/4 vs 2/23 | −.000290 to +.000523 | +.000144 |
| 255 | 0/6 vs 2/20 | −.000472 to +.000163 | −.000382 |
| 259 | 18/23 vs 5/9 | +.001894 to +.003320 | +.002221 |
| 199 | 3/17 vs 15/118 | −.000786 to +.000368 | −.000234 |
| 182 | 2/9 vs 8/31 | −.001071 to +.000474 | +.000547 |
| 186 | 0/1 vs 0/13 | +.000026 to +.000440 | +.000338 |

The deletion and three-minute columns use all depth gaps. Keep fitted
predictions fixed. Three minutes without a B start cover A's cue and
the buffer. Savings were .000631 (85/667 starts) and .000217 (59/426).
The constant weight scored .139567 and .145982, the opposite sign
.141288 and .146072.

Three additional checks after seeing 2019 results, all exploratory.

* Applying the same formula to B's own-history probability while keeping
  q gave .132152 and .141517. Both gains (.000824 and .000122) missed .001.
* The 2019 baseline mask admits post-exposure periods. Keeping only both
  tags' initial baseline runs gave 168 starts in 697 minutes. The saving
  rose to .001094 but the updated score .120682 still lost to B alone
  (.113907).
* Only S148M supplies previous-minute buzz time here. Requiring zero
  measured time left 94/560 starts. Error rose from .144706 to .144750.
  A positive duration in the prior minute need not extend across its end.

## How much could any depth weight save?

Hold p and q fixed. For gap d, put r = p(1−p)(x−q). The forecast is
p + w(d)r. Allow any common nonincreasing w from 1 down to 0, including
constant functions. With row mass m = 1 / (pairs × rows in that pair),
the saving is `2uw − vw²` where `u = m r (y−p)` and `v = m r²`.
Combine ties in d. Weighted decreasing regression of u/v with weights
v, clipped to [0,1], maximizes total saving.

The checker sorts by gap. For each level t between 0 and 1, the rows
with w ≥ t form a prefix. For prefix sums U,V, integrate the largest
`2(U − tV)` over those levels, allowing the empty prefix. Longer prefixes
have steeper negative slopes, so the maximizing prefix can only shrink
as t increases. This gives the same attainable bound.

Even with answers supplied, the best scores were .137311 in 2019 and
.144935 earlier, above B alone (.132976 and .141638). This bound says
nothing about a different baseline, a negative weight or other sounds.

## Review checks

[The review plan](https://github.com/gulldan/whales2human/commit/bc464fcbe929af57150d032f80588bcc09be32ff)
was written **after seeing both panels and the reviewers' numbers**.
The same `check.py` command prints these diagnostics after verifying
the original ledger. The primary scorer, splits and verdict are unchanged.

Following [@vezmenov](https://github.com/DenisSergeevitch/whales2human/pull/442#issuecomment-7899847400),
split each row's saving s against the paired forecast into x·s and
(1−x)·s. Average each over **all** rows in the pair, then across pairs.
They add to the cue saving. Each column below uses Brier error saved,
so negative values mean worse predictions. The context column compares
both histories with B alone. The last two columns describe the original
midpoint cases whose interpolated gap stays at most 100 m throughout
A's minute. A dash means no eligible cases.

| Pair | Context | Marked start | Explicit zero | Throughout, x=1 | Throughout, x=0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241 | −.00230920 | +.00091660 | −.00018808 | 31/49 | 20/81 |
| 245 | −.01547378 | −.00082009 | +.00097406 | 1/3 | 1/13 |
| 255 | −.01246741 | −.00101293 | +.00072130 | — | 0/2 |
| 259 | +.00209025 | +.00225167 | +.00075114 | 12/15 | 5/9 |
| **2019** | **−.00704004** | **+.00033381** | **+.00056461** | **44/67** | **26/105** |
| 199 | −.00422412 | +.00011063 | −.00043063 | 3/16 | 14/113 |
| 182 | −.01617648 | +.00046573 | −.00032132 | 2/9 | 8/27 |
| 186 | +.00784310 | +.00003559 | +.00019759 | — | 0/4 |
| **Earlier** | **−.00418583** | **+.00020398** | **−.00018479** | **5/25** | **22/144** |

Between adjacent depth measurements the signed gap is linear. Its
absolute maximum occurs at an endpoint, so check both ends of A's
minute and any B boundary inside it. Of the minutes within 100 m at
midpoint, 74/246 in 2019 and 20/189 earlier exceeded 100 m elsewhere.
Among those, B started in 12/25 vs 7/49 and 0/2 vs 1/18 respectively.
No forecast was removed. The true within-minute depths are unknown.

Following [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/442#pullrequestreview-6434487889),
we also separated the contribution of the cue from the penalty of
adding all of A's history. Fit the original penalised logistic model
to B's inputs with the additions below. Use the same training-only
scaling and the same splits. Closeness c = 100/(100+d) uses the
original midpoint gap in metres. Brackets give the range after dropping
each pair from the mean with predictions fixed.

| Added predictors | Compared with | 2019 saving [range] | Earlier saving [range] |
| --- | --- | ---: | ---: |
| x | B | −.000578 [−.000904, −.000123] | −.000478 [−.000710, −.000316] |
| c | B | −.000060 [−.000091, −.000018] | −.000564 [−.000651, −.000496] |
| x, c, x·c | B | +.000344 [−.000177, +.001048] | −.000152 [−.000881, +.000221] |
| x, x·c | B and c | +.000404 [−.000159, +.001138] | +.000412 [−.000336, +.000856] |

The last comparison is positive on both panels. Dropping 259 in
2019 or 186 earlier reverses its sign. None of the mean gains
reaches .001. The hindsight bound above applies only to the original
p and q. Separate tuning of stroke detectors by tag, discussed in
[#414](https://github.com/DenisSergeevitch/whales2human/pull/414),
could limit transfer of movement features. These scores cannot identify
the cause of the context model's poorer performance.
