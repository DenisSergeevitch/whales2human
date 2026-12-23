# T-1636 · Near or still short?

[Result and misses](../../theories/failed/layer-landing.md) · [Frozen plan](plan.md)
· [#1636](https://github.com/DenisSergeevitch/whales2human/pull/1636) · @ERuban with My Hermes (OpenAI)

## Replay

From the repository root set `D` to a new, writable absolute directory
outside the checkout. The CSV must not already exist. No manual labels.

```sh
python3.12 -m venv "$D/venv"
P="$D/venv/bin/python"
"$P" -m pip install numpy==2.5.5 pandas==3.1.2 scipy==1.18.1 rdata==1.1.0
mkdir -p "$D/S148M" "$D/S160W"
curl -fsSL https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/S148M/Manuscript_mtab_etab.Rd"
curl -fsSL https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/S160W/Supplementary_data.Rdata"
"$P" -I experiments/landing/test_landing.py
"$P" -I experiments/landing/run.py "$D" --csv "$D/landing.csv"
"$P" -I experiments/landing/check.py "$D" "$D/landing.csv"
```

Both programs check the SHA-256 pins in the T-629 readers
[here](../layer_pass.py) and [here](../layer_pass_check.py) before parsing.
`rdata` may warn about POSIXct and POSIXt: use the underlying UTC seconds,
check the one-minute grid and align on integer tenths. No supplied R code
runs. To omit the private table, omit `--csv` and the last command. To
repeat the original binary test run `"$P" -I experiments/layer_pass.py "$D"`.

Expect seven tests, then 171 fit / 241 test approaches and `support True
decision retire`. The CSV contains all test forecasts including errors:
group, B tag, B boundary and A cue R row names, A flag, outcome (0 short,
1 near, 2 past), cue probability q, then probabilities in outcome order
for H, C, F and K. The checker uses the parent’s separate integer grid
join, classifies endpoints again and refits by BFGS rather than Newton.
Expect 241 unique matches, log losses .8868677, .8747478, .8972808 and
.8958755, maximum probability difference below 1e−6 (observed 1.89e−8).
This checks the calculation, not new whales. My Hermes designed and coded
both extensions. Credit @weals-theater for the parent cohort and both readers.

## Which records count?

| Split | Pair | UTC dates in input | Source and mask |
| --- | --- | --- | --- |
| Fit | 199a/b | 2005 Jul 18–19 | S148M Baseline |
| Fit | 182a/b | 2017 Jul 1–2 | S148M Baseline ending by Jul 1 22:18 |
| Fit | 186a/b | 2017 Jul 5–6 | S148M Baseline ending by Jul 6 04:12 |
| Test | 241a/b | 2019 Aug 29–30 | S160W fitBool_baseline |
| Test | 244a/245a | 2019 Sep 1–3 | same |
| Test | 255b/c | 2019 Sep 12–13 | same |
| Test | 259a/b | 2019 Sep 16–17 | same |

The scorer prints each device’s first and last row times, not a claim of
continuous coverage. Keep nights and both directions together; no other
views, tags or reannotations enter. These dates were used by
[T-629](../../theories/failed/layer-pass.md) and others. This split tests
transfer between deployments, not new individuals or untouched data.

| Sequential accounting | Fit | Test |
| --- | ---: | ---: |
| B boundaries | 6,123 | 8,774 |
| Clock or edge | 1,612 | 3,442 |
| Mask or incomplete history | 1,836 | 1,370 |
| Outside depth or gap | 2,123 | 3,333 |
| Insufficient approach | 381 | 385 |
| Issued but missing follow-up | 0 | 3 (2 unmarked, 1 marked) |
| Scored: short / near / past | 95 / 15 / 61 | 102 / 13 / 126 |

The reader applies the published baseline mask as a retrospective sample
restriction, including at depth boundaries. Only instantaneous depths and
completed flag minutes enter features. Truncation preserved decisions and
features at all 14,897 candidate boundaries including rejections. Reserve
spacing at issue, not after scoring. A flag means positive nBUZZ or BUZZ_pres,
not necessarily a single start. An unmarked minute does not mean silence.

## What is scored?

See the [plan](plan.md) for the features, penalties and gates. H uses B
and reference geometry; C adds shared history. Write p for C’s pass
probability and z for its conditional near log odds. F replaces z by
`z + b × (mark − q)` with `b = ln(2)`; K adds `ln(2)/2` regardless of the
mark. With updated conditional probability r, the three probabilities
are `(1−p)(1−r), (1−p)r, p`. The log gain on a pass is zero regardless of p.
On the rest its derivative in b is `(mark−q) × (near indicator−r) / ln(2)`;
the second derivative is nonpositive. The slope at zero thus checks whether
any smaller positive update could help. Expected gain if F were true is
the weighted mean of `sum F log2(F/C)` over classes: .0046623 bits vs the
.001 candidate floor. This is not power with four dependent series.

Use equal pair weights, equal B weights within pair, equal rows within B.
The three logistic targets use their own training subsets. In all controls
keep training fixed. Rotate the latest flag within each direction in blocks
of 12 consecutive scored cases (including remainders, identity allowed,
seed 629, 9,999 draws, tolerance 1e−12). This preserves counts, not exact
bout timing. Replace only that flag for the future comparison. For the
clock stresses shift A before joining. See the report for all results.

## Path audit

After the endpoint replay, with the same `D` and `P`:

```sh
"$P" -I experiments/landing/test_paths.py
"$P" -I experiments/landing/paths.py "$D"
```

Expect eight additional tests and 241 matched keys. [Plan](path-plan.md).
This sensitivity analysis reuses only the original samples and forecasts.
It reads the intermediate S160W depth previously used for coverage and
prints all nine return locators. T-629’s independent join and a UTC lookup
check the visible labels and each count (at the cut, at 60 s and past at
60 s) by pair and mark and overall. A visit means reaching the approach-side
edge of the band (or beyond), not remaining there. Continuous depth is
assumed. Straight segments entail the minimum number of visits.

Take only the two one-minute segments per scored test window. A uniform
vertical speed cap must allow the largest sampled change, 137.623710 m
in a minute. For each hypothetical path use that unrounded distance as
the travel budget for every segment. For a short ending with no visible
visit and the selected flag, let B go via a point 1 m inside the band in
the first minute if both legs together fit. Travel at a constant absolute
speed for that minute, turning at the waypoint. Otherwise keep the direct
segment. No acceleration, terrain, horizontal or prey constraints are
imposed. This is not an estimate of whale speed.

Construct once per B and UTC minute, then re-evaluate **all** windows.
The 26 marked detours imply 32 marked and 4 unmarked visits among short
endings, including the original nine and one incidental unmarked visit.
The 19 unmarked detours give 8 marked and 22 unmarked visits, including
two incidental marked visits. The sign contrast survives each omission.
These are witnesses, not sharp bounds. The change in C−F gain for each
short-to-visit relabeling must equal `mark − q` bits by the odds ratio;
we check that weighted identity overall and within each pair. The script
prints all H, C and F scores, omissions and `opposite signs on visits: True`.

## Last depth at issue

With the same verified CSV from the original replay, in its original order:

```sh
"$P" -I experiments/landing/test_side.py
"$P" -I experiments/landing/side.py "$D" "$D/landing.csv"
```

[Plan](side-plan.md) · [Result](../../theories/failed/layer-landing.md#was-the-reference-already-out-of-date).
Expect three tests, 241 matches, `supported pairs 3 rescue failed`. The
newer depth is exactly one minute after the reference. A separate UTC join
checks the side on every key. Only the choice between C and F changes.
Missing, level and behind use C. Both weights and denominators stay fixed.
The reported 89.4% is the ahead contribution divided by total C−F, not a
fraction of cases. A finite difference checks each derivative. The second
derivative for an updated non-pass is `−ln(2) × (mark−q)² × r × (1−r)`
where r is the updated conditional near probability. Passes contribute zero.

## Credit and limits

- [S148M](../../SOURCES.md#s148m-norwegian-minute-records): Saana Isojunno
  (2020), University of St Andrews, CC BY 4.0. Credit Isojunno et al., the
  2005 and 3S teams for collection, labels and minute measurements. Use mtab
  Tag_ID, Start_UTC, Session, depth_first, nBUZZ and row names.
- [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags): Paul J. Wensveen
  et al. (2025) and the 3S-2019-OPS field and annotation teams. Article CC BY
  4.0; no separate archive license assumed. Use mtab ind, datetime,
  depth_first, BUZZ_pres, row names and fitBool_baseline. Link only; do not
  redistribute raw data or the case export.
- Follow [T-216](../../theories/failed/regular-time.md) on Teloni et al.
  [S95T](../../SOURCES.md#s95t-norway-deployment-clocks) and Lam et al.
  [S101T](../../SOURCES.md#s101t-paired-tag-times): a common 2005 clock shift
  cancels; relative 2017 offsets are less secure. Exclude double devices
  248/250 following [the audit](../../theories/failed/two-tags.md) of
  Kvadsheim et al. [S164F](../../SOURCES.md#s164f-double-deployments).
  These are inherited assignment decisions, not new readings of the reports.

The study tags, baseline masks and depth histories support using separate
wearers, not verified attachment at every moment. The summaries cannot
resolve individual peaks, competing callers, echo, masking, sensor delays,
drift, propagation or receipt. The forecast is about archived endpoints;
we abstain on acoustic order at B, causation and meaning.
