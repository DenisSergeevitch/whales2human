# T-1286 · Reproduce the two-tag forecast

[Report](../../theories/failed/buzz-side.md) · [plan](plan.md)
· [decisions](decisions.md) · [#1286](https://github.com/DenisSergeevitch/whales2human/pull/1286)

For the corrected flags and timing checks see the
[one-second replay](clock.md). It uses the same fit and decision rule
with a third source, S2648R. The original replay below is unchanged.

## Run from the repository root

POSIX shell, tested analysis with Python 3.11.1. Keep the originals and
generated files outside the checkout. If the files are already in D,
skip the downloads. The [T-368 reader](../buzz-direction/score.py)
checks each SHA-256 digest before decoding that R file as data.
The scorers need no R runtime, manual matching or network access.

```sh
D=$(mktemp -d)
python3.11 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.2.6 pandas==2.3.3 scipy==1.15.3 rdata==1.1.0 xarray==2026.9.0
curl -fLsS --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
curl -fLsS --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
"$P" -I experiments/buzz-side/score.py "$D" --details "$D/cases.csv"
"$P" -I experiments/buzz-side/check.py "$D" "$D/cases.csv"
"$P" -I experiments/buzz-side/audit.py "$D"
"$P" -I -c 'import pandas as p,sys; d=p.read_csv(sys.argv[1]); d[(d.yL!=d.yR) & ((d.F_L>=d.F_R)!=d.yL)].to_csv(sys.argv[2],index=False)' "$D/cases.csv" "$D/misses.csv"
```

Expect **RETIRE**, 729 training windows and 1,121 evaluation windows.
On 510 with just one positive tag, mean log losses H/C/F/D are
.434510/.443723/.443092/.431977 nats. The independent implementation
checks the exact set of target rows, four flags and eight probabilities
per window to absolute tolerance 1e−9. The post hoc audit gives 263
reused transitions, an optimal side loss of .442204 for the update to C
and the forecast errors for individual examples.

The CSV identifies each pair by group, then the two original R **target**
row names. xL/xR are latest history flags, yL/yR target flags. Remaining
columns give marginal probabilities, left then right for each model.
The larger marginal also wins conditionally given a single. The last
command selects all 103 F misses. Substitute H, C or D in both places
for the other lists. `--dev` exercises the first scorer on earlier data
only, fitting on 199 and 182 and scoring 186.

## Views and screening

[Saana Isojunno, the 2005 field team and 3S crews](../../SOURCES.md#s148m-norwegian-minute-records)
supplied `Manuscript_mtab_etab.Rd` (2020, CC BY 4.0). Use `mtab`
row names, Tag_ID, Start_UTC, depth_first, fl_rate, nBUZZ > 0 and
Session = Baseline. [Wensveen et al. and 3S-2019-OPS](../../SOURCES.md#s160w-norway-2019-paired-tags)
supplied `Supplementary_data.Rdata` (2025 study, revision
`0a36e4c7cccc514bf19796b3ae5f087bda9d4904`). Use row names, ind,
datetime, depth_first, fluken, BUZZ_pres and fitBool_baseline.
The article is CC BY 4.0. No separate repository license identified.
Link only. No source rows or positions distributed.

Full minute-grid spans on the published clocks, rounded down to the
minute at each end, including time outside the analysis masks. Times
after midnight remain in the same group. See [plan](plan.md) for
field assignments and exclusions. No other files add encounters.

| Split | Tag | Start | End | Minutes |
| --- | --- | --- | --- | ---: |
| Fit | 199a | 2005-07-18 11:35 | Jul 19 13:14 | 1539 |
| Fit | 199b | 2005-07-18 13:13 | Jul 19 02:32 | 799 |
| Fit | 182a | 2017-07-01 17:36 | Jul 02 13:44 | 1208 |
| Fit | 182b | 2017-07-01 17:36 | Jul 02 05:59 | 743 |
| Fit | 186a | 2017-07-05 19:00 | Jul 06 11:44 | 1004 |
| Fit | 186b | 2017-07-05 23:40 | Jul 06 13:30 | 830 |
| Score | 241a | 2019-08-29 08:33 | Aug 30 07:59 | 1406 |
| Score | 241b | 2019-08-29 09:43 | Aug 30 06:37 | 1254 |
| Score | 244a | 2019-09-01 19:20 | Sep 03 05:55 | 2075 |
| Score | 245a | 2019-09-02 19:23 | Sep 03 08:16 | 773 |
| Score | 255b | 2019-09-12 07:11 | Sep 13 00:50 | 1059 |
| Score | 255c | 2019-09-12 08:04 | Sep 12 16:16 | 492 |
| Score | 259a | 2019-09-16 09:25 | Sep 16 15:28 | 363 |
| Score | 259b | 2019-09-16 10:28 | Sep 17 09:00 | 1352 |

Each left-grid row enters once. Exclude in column order. History
includes missing first depth, missing earlier marks or stroke counts,
nonbaseline minutes and incomplete histories. Shallow means either
boundary depth below 20 m. Later mask means a gap or target minute
outside baseline. No further targets lacked marks.

| Tags | Left rows | No match | History | Shallow | Later mask | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 199a/b | 1539 | 740 | 6 | 374 | 0 | 419 |
| 182a/b | 1208 | 465 | 466 | 132 | 0 | 145 |
| 186a/b | 1004 | 280 | 459 | 98 | 2 | 165 |
| 241a/b | 1406 | 152 | 278 | 467 | 6 | 503 |
| 244a/245a | 2075 | 1443 | 338 | 109 | 4 | 181 |
| 255b/c | 1059 | 567 | 23 | 210 | 0 | 259 |
| 259a/b | 363 | 63 | 63 | 59 | 0 | 178 |

Later exclusions in 00/10/01/11 cue order were 2/0/0/0 on 186,
2/2/1/1 on 241 and 0/3/0/1 on 244a/245a. Masks can include
post-exposure activity. The reported clock discrepancy for 2005 in
[T-401](../../theories/failed/norway-pair-separation.md) is common to
both tags. We use only relative times on one release per pair.

We take the teams' attribution of buzz starts to wearers and use tag
motion summaries as recorded. Detected stroke counts can [differ across
devices](../../theories/failed/stroke-clock.md). The 0.1 s timestamp grid
and regular 60 s spacing do not bound drift, filtering delay or sound
travel time. No waveforms, pulse picks or range series entered the test.
Echoes, competing sources, masking and attachment throughout cannot be
checked from these tables. The scoring code removes all later marks
and verifies the same input features. Future coverage affects scoring
only. Code written and checked by OpenAI Codex for @storozhukkk. The
second calculation shares data and decoding. It checks computation
on the same observations.
