# T-1180 · Replay the five-minute order test

[Report](../../theories/current/buzz-order.md) · [plan](plan.md)
· [decision log](decisions.md) · [parent forecast](../buzz-within/plan.md)
· [PR #1180](https://github.com/DenisSergeevitch/whales2human/pull/1180).

## Reproduce

Use Python 3.11 (tested on 3.11.9) and the two **original** files
from [S148M](../../SOURCES.md#s148m-norwegian-minute-records) and
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). Below is a
POSIX shell replay from the repository root. If already downloaded,
put the two named inputs in an external directory and skip the curls.
Both readers check the [pinned SHA-256 values](../buzz-direction/score.py)
before decoding the R tables as data. No manual joins or R execution.

```sh
D=$(mktemp -d)
python3.11 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==1.26.4 pandas==2.2.3 rdata==1.0.0 xarray==2024.11.0
curl -fLsS --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
curl -fLsS --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
"$P" -I experiments/buzz-order/score.py "$D" --rows "$D/order.csv"
"$P" -I experiments/buzz-order/check.py "$D" "$D/order.csv"
"$P" -I experiments/buzz-order/clocks.py "$D/order.csv"
"$P" -I -c 'import pandas as p,sys; d=p.read_csv(sys.argv[1]); d[(d.offset==0)&(d.gain<0)].to_csv(sys.argv[2],index=False)' "$D/order.csv" "$D/misses.csv"
```

Expect `INCONCLUSIVE on controls`, gain +.001449210 at 0 s,
+.001720151 at −15 s and −.000357007 at +15 s. The checker verifies
2,874, 2,879 and 2,872 rows respectively within 1e−9. The post hoc
clock comparison prints 9/81 nonpositive scenarios on 2,871 common
targets. The last command selects all 603 losses relative to count.
Keep the CSVs private. Each row carries the tag suffixes and original
R row names (`a,ar,b,br`), number of marked A minutes `k`, newest A flag
`x`, B outcome `y`, gap in seconds `lag`, pre-cue B flag `pre`, and
`clear` for no starts in B's last two minutes. Lowercase model letters
are probabilities. The gain is M loss minus D loss.

## Split and coverage

We reuse [T-547](../../theories/current/buzz-within.md) with its
[T-368](../../theories/failed/buzz-direction.md) reader. All views
of a deployment stay together, including both directions and all
midnight crossings. No untouched encounters. No join to excerpts or
reannotated clicks. The scorer prints every tag's full UTC extent
and baseline minutes. The ranges below include all dates in the source
series, even outside shared coverage. Masks and clock values come from
the tables. We inherit the assignments in [S95T](../../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../../SOURCES.md#s101t-paired-tag-times) and
[S164F](../../SOURCES.md#s164f-double-deployments) through the parent.
No new visual attachment or acoustic path audit is possible here.
Exclude 248a/b and 250a/b double tags and all other unlisted devices.

| Source and full UTC dates | Tags | B history or depth missing / outside mask | Shallow B | A history unavailable | Outside target mask | Missing Y after mask | Scored / distinct B |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S148M 2005-07-18–19 | 199a/b/c | 996 | 1,756 | 593 | 0 | 0 | 2,875 / 1,607 |
| S148M 2017-07-01–02 | 182a/b | 1,241 | 300 | 2 | 0 | 0 | 408 / 408 |
| S148M 2017-07-05–06 | 186a/b | 762 | 203 | 443 | 1 | 0 | 425 / 425 |
| S160W 2019-08-29–30 | 241a/b | 621 | 673 | 69 | 6 | 0 | 1,291 / 1,291 |
| S160W 2019-09-01–03 | 244a/245a | 528 | 693 | 1,151 | 5 | 0 | 471 / 471 |
| S160W 2019-09-12–13 | 255b/c | 245 | 358 | 220 | 1 | 0 | 727 / 727 |
| S160W 2019-09-16–17 | 259a/b | 379 | 313 | 637 | 1 | 0 | 385 / 385 |

Exclusions are sequential, per possible ordered pair and B minute.
Of 8,774 evaluation opportunities, 13 failed only the target mask
(6 with a cue and 7 without). No other missing target after screening.
Study baseline masks are retrospective eligibility filters. Use
`Session == Baseline` and positive `nBUZZ` on S148M, `fitBool_baseline`
and `BUZZ_pres` on S160W, with first depth and stroke rate/count
(`fl_rate` and `fluken` respectively). Fit on 3,708 earlier pair rows,
weighting each of 2,440 distinct B minutes once. Only the four 2019
groups contribute to the reported mean. The data cannot establish
independence of animals across deployments.

## Calculation

Use [the parent fits](../buzz-within/score.py), including training-only
standardization and ridge penalty 10 on slopes. H uses B's current
first depth, depth changes over one and five minutes, last and mean
stroke measures, two latest start flags and five-minute count. C adds
A's motion, pre-cue history, depth separation and clock lag. The same
features as C predict A's latest flag X with probability q. A's earlier
four-flag sum and penultimate flag are the only inputs to q that vary
with order. A's last included minute ended 35–85 s before B's target.
The first depth at the boundary is assumed available immediately.

- D = logistic(logit(H) + log(1.5) × (X − q)). With k marked minutes,
  a particular final two flags (X, V), newest first, have weight
  `(k if X else 5-k) × (k-X if V else 4-k+X) / 20`. This is sampling
  without replacement. Recompute q with earlier sum k−X and previous
  flag V. The four `qXV` columns include zero-weight states for ease
  of checking. M is the weighted mean of D over those possibilities.
  The association between flag order and movement can change under
  reordering. Uniform mixing is a specified forecast, not a fitted
  distribution for plausible orders given the movement.
- For probability p and outcome y, loss is −log(p) for a start and
  −log(1−p) otherwise. The saving from mixing D into M with weight w
  has derivative `(D−M)(y−M)/(M(1−M))` at zero. The second derivative
  is nonpositive because this saving is a log of a positive affine
  function plus a constant. Mean slopes by pair in table order were
  +.003822, −.000815, +.002537, +.006925.
- Shifting A by −15/+15 s changed the selected A minute on 1,189/2,874
  and 1,211/2,871 shared B targets versus nominal, flipping 262 and 277
  latest flags respectively. Rebuild evaluation histories and lags only.
  Keep training fixed. The nominal run flips all observed flags from
  one decision time onward in each direction, including the outcome,
  and checks that every forecast input for that decision stays fixed.

Codex designed and ran the analysis for @SeiOkami. The [recount](check.py)
uses the other T-368 reader, unrounded timestamps, a forward search
from A, weighted least squares iterations and all 120 permutations
explicitly. It checks source keys, counts, flags, model probabilities,
mean randomized loss, gains and slopes on all three clocks. Both
implementations share the R decoder, definitions and records. The
[relative clock check](clocks.py) is a sensitivity analysis of the
verified rows. Neither check is biological replication.

Credit Saana Isojunno, the 2005 field teams and 3S crews, Paul J.
Wensveen and coauthors for collection, wearer assignments, annotation
and minute summaries. S148M is CC BY 4.0. S160W's paper is CC BY 4.0,
with no separate repository license identified. Only original analysis,
derived summaries and row locators are included.
