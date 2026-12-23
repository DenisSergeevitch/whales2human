# Reproduce the two-minute buzz gap forecast

[T-175 result](../../theories/current/buzz-gap.md) ·
[Transfer #363](https://github.com/DenisSergeevitch/whales2human/pull/363) ·
[Original comparison #175](https://github.com/DenisSergeevitch/whales2human/pull/175)
· @9yocat-rgb with OpenAI Codex

## Commands and inputs

Run from the project root. Keep the three original files and all output
outside the checkout. The links and hashes in
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
[S148M](../../SOURCES.md#s148m-norwegian-minute-records) and
[S101B](../../SOURCES.md#s101b-buzz-tables) identify the exact releases.
The scripts verify SHA-256, decode R data with `rdata` and read one
CSV member of the ZIP. No R code, inferred state labels or manual
edits to the observations. These commands use a POSIX shell.

```sh
D="$HOME/whales2human-inputs/buzz-gap"
mkdir -p "$D"
curl -fLsS https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
curl -fLsS https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
curl -fLsS https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1 -o "$D/Data_Sheet_1.ZIP"
python3 -m venv "$D/env"
PY="$D/env/bin/python"
"$PY" -m pip install rdata==1.0.0 numpy==2.3.5 pandas==2.3.3 scipy==1.16.3
"$PY" -I experiments/buzz-gap/score.py "$D" --replay --details "$D/replay.csv"
"$PY" -I experiments/buzz-gap/score.py "$D" --transfer --details "$D/transfer.csv"
"$PY" -I experiments/buzz-gap/check.py "$D" "$D/replay.csv" "$D/transfer.csv"
```

On Windows use the environment’s `Scripts/python.exe`. Python 3.11.15 and
3.13.13 gave identical CSVs. Expect `verified 451 forecasts, 22 fields`
and `verified 129 forecasts, 22 fields`. The two CSVs contain **all**
predictions and errors, including the misses. The SHA-256 of
`transfer.csv` with the writer’s CRLF endings is
`4ab4ea30490029d668e3ba193ab50585b865a9102f78b1996c01f9427691ec91`.

- `Arow` and `Brow` are one-based positions before filtering `mtab`.
  Inspect Arow−1 to Arow and Brow−3 to Brow+1. The clock gap
  `buffer_s` is from the end of A’s cue bin to the start of B’s last
  positive bin. Require the scheduled bins even when another nearby
  bin is available.
- `cue` is one after a break, `gap` is one for two minutes without a new
  start. `p` and `r` are the gap and break fractions among the 25 nearest
  training histories. `adjusted` clips `p + .10 × (cue − r)` to [0,1].
  `p_B` uses B-only distances in the same pool. See the [fixed scales,
  eligibility and decision rule](plan.md).
- `B_only`, `base`, `actual`, `rotated` and `future` are squared probability
  errors or their shift mean. `loss0` and `loss1` give both possible cue
  losses. `guard` marks starts on B in both preceding minutes, `rise10`
  a rise of at least 10 m in the last one. A blank `later` or `future`
  means the diagnostic was unavailable.

## Decisions before looking

[Plan](https://github.com/9yocat-rgb/whales2human/commit/747cb87f3652cf6edb9151d101c76d0458926e3b) →
[2019 replay and frozen transfer code](https://github.com/9yocat-rgb/whales2human/commit/126175059df1e839f74222f26e9a7f9f86959373).
I had read [@TeaOwl’s method](../../SOURCES.md#s363p-buzz-gap-forecast),
earlier findings, study methods, session times and missingness. The
transfer outcomes had not been computed. A preliminary
[channel check](../../SOURCES.md#s363a-channel-check) supplied no
forecast data. The manual choices were the tag groups, the field
mapping and the published clock conventions. No tuning on the transfer.

In 2019 [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
experiments 1, 3, 8 and 9 contain 241a/b, 244a/245a, 255b/c and
259a/b. Hold each out in turn. Use `datetime`, `fitBool_baseline`
by position, `BUZZ_pres`, `depth_first` and `fluken`. Exclude all other
deployments, especially [two devices on one wearer](../../SOURCES.md#s164f-double-deployments)
on days 248 and 250 and the faulty pressure record 255d.
From 17,710 minutes, the 8,774 selected lost 1,723 to incomplete or
nonbaseline B history, 5,176 to no B start, 687 to A coverage, 733
to no prior A start, zero to other required fields and four to follow-up.
No abstentions. All four groups’ counts and published primary losses
matched. A synthetic clock check covered the 30 s boundary and a tenth
of a second either side, missing bins, invalid follow-up and unchanged
features when changing B’s outcome and future strokes.

| 2019 | Cases | B only | Both histories | With break | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: |
| All, 20/128 gaps after a break vs 38/323 after a repeat | 451 | .103509 | .106263 | .104917 | .107559 |
| B positive twice | 319 | .094636 | .096886 | .095978 | .097714 |
| Later control available, its loss .148787 | 267 | .133918 | .145399 | .136104 | .144366 |
| Exclude B rises ≥10 m | 268 | .067423 | .063760 | .062976 | .065249 |

## Transfer and exclusions

Fit only on those 451 histories. Of 26,165 [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
rows, seven wearers contribute 6,895. Of 4,910 Baseline rows, 486 lack
`nBUZZ`. A missing value cannot establish a gap. Each recorded B boundary
starts one check per possible A. Of 10,005 checks, the first failure
was missing or nonbaseline B history for 2,979, no required B start
for 5,918, A coverage for 166 and no prior A start for 813. No additional
field losses, missing follow-up or abstentions. The 129 checks that
remain use 470 distinct tag-minutes with 346 marked starts. They include
120 distinct A cue minutes and 118 distinct B decisions. The unit is a
minute boundary, never each click in a buzz.

| A → B by tag suffix | B gaps after A repeat | B gaps after A break |
| --- | ---: | ---: |
| 199a → 199b | 1/5 | 2/11 |
| 199a → 199c | 0/8 | 1/12 |
| 199b → 199a | 3/5 | 2/7 |
| 199b → 199c | 0/6 | 2/12 |
| 199c → 199a | 9/18 | 2/3 |
| 199c → 199b | 9/16 | 1/3 |
| 182a → 182b | 0/1 | 1/1 |
| 182b → 182a | 1/1 | 3/6 |
| 186a → 186b | 1/3 | 0/2 |
| 186b → 186a | 3/5 | 2/4 |

Average losses across A tags for each B decision, then across B decisions
within a deployment, then equally across deployments. This gives
95, 9 and 14 decisions respectively. The update lowered error against both
histories on all three. Two groups missed the minimum of 20. The [primary
comparison](../../theories/current/buzz-gap.md#what-happened-on-the-other-dates)
is **inconclusive**. The update also lost to B alone and failed the
consecutive-positive guard. Keep all dates marked as used.

| Transfer check | Ordered / distinct B | B only | Both histories | With break | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 129 / 118 | .265351 | .292920 | .285974 | .288230 |
| B positive twice | 63 / 56 | .247904 | .254878 | .270929 | .241299 |
| Later control available, its loss .366506 | 50 / 49 | .227510 | .380936 | .350315 | .364409 |
| Exclude B rises ≥10 m | 91 / 84 | .289044 | .301922 | .296677 | .297522 |

The impossible control substitutes A’s flag six minutes later, requiring
another positive prior A minute. The substituted minute starts after
the outcome and eligibility depends on future activity. Just **one**
decision on 1 July had this control and the two flags agreed. The
rotated column uses the primary shifts, restricted to retained rows.
Keeping the weights and clipping fixed, even an oracle choosing a
shared coefficient from 0 to .10 saves at most .006947, at .10. Check
the endpoints and each quadratic minimum between clipping thresholds.

## Timing and calibration

[First scores and follow-up plan](https://github.com/9yocat-rgb/whales2human/commit/433faff982cbe22b121b8ef9e2455ecea792d68f)
· [B-only sensitivity](https://github.com/9yocat-rgb/whales2human/commit/fb5f548228c946d9eb774d25740cd88ea5c2eb4f)
· [Boundary check](https://github.com/9yocat-rgb/whales2human/commit/60cf849fc4c309e19e33b285d506311f323943c8).
All checks below are exploratory. They cannot change the gate or promote
a new rule. They address a striking mismatch between the predicted and
observed gap rates.

[score.py](score.py) averages loss over all nonzero shifts of the break
sequence within each ordered pair. [check.py](check.py) rebuilds the
windows from positive B rows, searches on integer milliseconds, uses
vectorized distances, stable sorts and explicit shifts. Both use the same
decoder. All 22 exported fields agreed on every row within 1e−12.
For a separate reference, allow the original phase too. Sum the
per-direction contributions in two halves and count every combination
with loss ≤ the original. Multiplying squared errors by 250² and using
common integer weights preserves ties. This counts 8,434,138,082 of
17,374,694,400 (48.54%). By date the counts were 5,350,410/27,578,880,
9/14 and 23/45. Directions share targets and cues, and the shifts ignore
elapsed gaps between eligible bins. These are descriptive ranks.

To hide timing while keeping break frequency, average the **probabilities**
over all phases before calculating loss. Do this within a direction
and separately within a direction and ten-minute UTC block of B times.
A singleton stays fixed. These checks use later observations. Repeat
with both p and r taken from B-only neighbors.

| Peer selection | No update | With break | Mean shifted loss | Hide minute | Hide within block |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019, both | .106263 | .104917 | .107559 | .105610 | .106055 |
| 2019, B alone | .103509 | .104060 | .106418 | .104440 | .105178 |
| Transfer, both | .292920 | .285974 | .288230 | .283859 | .284210 |
| Transfer, B alone | .265351 | .262202 | .263447 | .258915 | .259895 |

The B-only update helped on the two small deployments and hurt on the
largest. In its transfer test 10,135,260,571 combinations also matched
or beat the original alignment. Omitting one whole deployment from the
primary score gave gains +.009956, +.004097 and +.006787 in date order.
Dropping any single B boundary gave +.002632 to +.011524. Dropping each
ten-minute UTC block touched by A inputs, B inputs or B outcomes gave
+.006475 to +.007394 in 38 deletions on the largest deployment. Including
the 18 smaller-day deletions widened this to +.002353 to +.018468.
Remove only affected comparisons, reweight surviving donors and leave
the separate 2019 training set intact. With three groups, none of these
ranges is a population confidence interval.

## Clocks and buzz boundaries

Use the researchers’ assignments from tag audio inspected by listening
and spectrograms. The [2005](../../SOURCES.md#s95t-norway-deployment-clocks)
and [2017](../../SOURCES.md#s101t-paired-tag-times) tables document
distinct wearers. Use `Start_UTC` on each grid, never align by matching
behavior. Subtracting elapsed time gives one recording origin per tag.
Compared with the attachment tables the 2005 origins are all two hours
earlier, which cancels in pair differences. The 2017 differences for
182a/b and 186a/b are −282, 0, 0 and +5 seconds. Use the
[recording-time convention](../../SOURCES.md#s148m-norwegian-minute-records)
from [#148](https://github.com/DenisSergeevitch/whales2human/pull/148).
No scored window ran beyond the first Baseline period on either tag.
Storing the timestamps to 0.1 s places no bound on relative clock
error or travel time.

Count all [S101B](../../SOURCES.md#s101b-buzz-tables) btab onsets by
`ind` and `sfromtot` inside the half-open elapsed intervals in S148M.
Among the 470 used minutes, eight counts differed, only two across
zero. At rows 2011 and 2015 S148M reports starts while btab has an
earlier buzz spanning the boundary and no new entry. We cannot
distinguish segmentation differences from missing annotations.
Discarding all seven-row windows touching either disputed flag kept
114 comparisons, 110 B decisions and 39 gaps (.294614 → .287676).

Two donors qualified for 11 B decisions. They disagreed at B rows
2011, 2015 and 4122. At 4122 the repeat on 199a uses A row 2012
and needs the disputed 2011 as its prior start. After the exclusions
only four dual-donor decisions remain and the cues agree each time.

In 16 of 58 distinct A breaks and 12 of 40 distinct B gaps,
`BUZZ_prop` was positive. Use only its sign. For those same windows,
an S101B interval started before and ended strictly after the boundary.
None spanned the end of an A break. Among all 118 B decisions,
26 had a B interval in progress at prediction time, including those
12 gaps. On this retrospective subset the update narrowly beat B only
(.270700 vs .272133, baseline .275533), with just 20, 2 and 4 decisions.
Using a future annotated endpoint here checks interpretation. It plays
no part in making the forecast.
