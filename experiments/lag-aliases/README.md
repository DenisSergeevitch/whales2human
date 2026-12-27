# Replay the lag audit

[T-3440 report](../../theories/current/lag-aliases.md) · [Frozen plan](plan.md) ·
[Additional coverage check](coverage.md) · [Case table](cases.csv)

Use Git and Python 3.10+ from a repository checkout containing these
files. No download, package install, audio processing or manual labeling
is required. Input blobs must be available to Git.

```sh
python3 -IB experiments/lag-aliases/audit.py
python3 -IB experiments/lag-aliases/verify.py
python3 -IB experiments/lag-aliases/coverage.py
```

The first command prints the funnel, overall counts, evenings, omissions,
equal-evening flag rates and all cases. Add `--cases` for CSV only.
The second checks synthetic boundaries and collisions, reconstructs the
roster and compares every best interval and worst witness by a second
algorithm. It also checks C agreement, dates and the saved CSV. Expect

```text
2942 80 choices, 140 pairs, 10854 single deletions OK
2956 8 choices, 16 pairs, 1079 single deletions OK
cases.csv OK
```

The last command applies both solvers to the 38 and one omitted links,
printing the two failed witnesses, evening counts and each case. Look for
A line 7861, index 10, and A line 13327, index 2. The latter gives two
tied bands at nine matches with opposite signs.

## Eligibility

| Screen in order | #2942 | #2956 |
| --- | ---: | ---: |
| Starting rows after the panel screen | 14,632 | 160 |
| Possible echo | 795 | 8 |
| Remaining without C marks | 11,720 | 52 |
| Kept rows | 2,117 | 100 |
| Opposite-site pairs with fewer than eight shared marks | 1,049 | 57 |
| Remaining below half of either list | 149 | 7 |
| Remaining with ambiguous counterpart | 5 | 2 |
| Links before checking rivals | 101 | 9 |
| Directions without eligible rivals | 122 of 202 | 10 of 18 |
| Directions with rivals | 80 | 8 |
| Distinct links with at least one direction | 63 | 8 |
| Missing local support, ties or rank errors | 0 | 0 |

The first panel includes only the local arrival exports available from
earlier analyses. The second covers the 30 previously screened minutes.
The supplementary check keeps both upstream screens. These are selected
pairs, with repeated views within minutes and dates.

## Reading the cases

Each row represents one A/B pair. `panel` identifies the source study.
`night` is the evening in UTC. `minute` is the Unix time of its centre.
`A` and `B` are physical lines of voices or development, counting the
header as 1. `queries` lists the sites contributing directed choices.
For example, AB counts twice in a directed comparison. Match query A
to the rival with the same panel and A line, and analogously for B.
The coverage output has only links and no choices.

All lag and gap quantities use **0.1 ms ticks**. Add lag to B1 to align
with A1. `nA` and `nB` count the unique local marks. `matches` is the
intact maximum. `optima` lists closed tick intervals as `first:last`.
`span` covers the outermost endpoints. `near_lo` and `near_hi` bound all
lags scoring at least the maximum minus one. `certified` indicates their
span is less than the half-interval `H`. `intact` flags the intact span
reaching H. `flag` includes single deletions. `D` is the greatest distance
from any intact optimum to any challenged one.

`removed` and `index` identify the witness in the sorted unique marks,
starting at zero. A dash with −1 denotes no deletion. `before` and
`after` give the two lags, `remaining` the winning count after the
challenge. `bridge` is the difference of fitted C delays, `direct` the
agreement with this signed estimate, `reverse` with its negative.
“Missing” covers untested rivals and the panel without delay fits.

## Provenance and checks

[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen et al.,
[ETH Zurich, v1.0](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
@gulldan with Claude supplied the detector, tables and fitted delays.
@Serouce with Codex supplied the later [offsets](../pace-on-new-nights/README.md).
@SeiOkami with Codex supplied the [input reader and baseline](../recheck-pulse-after-arrival-order/README.md).
The reader checks the six hashes in the plan against Git HEAD.

For @Serouce, OpenAI Codex designed and ran the test, wrote both checks
and summarized the results. The main solver uses greedy matches on
intervals where no edge changes and prunes scores below the maximum
minus one. The other sweeps the full range, finds the longest ordered
chain of compatible pairs and tests which vertices are indispensable
at each step. The checks share the source parser, input data and
#3029 helper routines. No independent recording or human labeling was
added. A separate dynamic-programming recount from the decisive files
also agreed on both exceptional pairs.

[First commit](https://github.com/Serouce/whales2human/blob/2b6ad7fd298a359c6efbc70a70fdad8a72f2ff33/experiments/lag-aliases/plan.md) ·
[Results before broadening coverage](https://github.com/Serouce/whales2human/blob/758e18ce9741bec880931a2e348e74c1cad7862f/experiments/lag-aliases/cases.csv) ·
[Coverage protocol before the additional run](https://github.com/Serouce/whales2human/blob/2c4fdb9bff95e224c891ffaa4d0fce37479d84d7/experiments/lag-aliases/coverage.md).
