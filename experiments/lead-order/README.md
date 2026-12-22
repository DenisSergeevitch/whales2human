# Reproduce T-1368: can we tell which buzz came first?

[Question and limits](../../theories/current/buzz-leads.md) · [Proof](proof.md)
· [Plan](plan.md) · [Further controls](challenge.md) · [Public scope](scope.md)

Run from the repository root with `uv`, `curl` and Python 3.12 (tested 3.12.16).
Both scripts verify the [three SHA-256 values](plan.md) before parsing.
No manual selection. Do not use `-O`. The rdata warnings about POSIXct and
POSIXt mean we get numeric seconds, as intended. No source data in Git.

```sh
set -eu
D="$(mktemp -d)"
uv venv --python 3.12 "$D/env"
P="$D/env/bin/python"
uv pip install --python "$P" numpy==2.5.5 scipy==1.18.1 pandas==3.1.2 rdata==1.1.0 xarray==2026.12.0
curl -fsSL --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
curl -fsSL --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
curl -fsSL --retry 2 https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1 -o "$D/feed1.zip"
A="$D/Supplementary_data.Rdata"
B="$D/Manuscript_mtab_etab.Rd"
C="$D/feed1.zip"
"$P" -I experiments/lead-order/test_audit.py "$A" "$B" "$C"
"$P" -I experiments/lead-order/check.py "$A" "$B" "$C"
```

The test file runs small fixtures, then runs [audit.py](audit.py) in isolation.
For just the fixtures, omit its three file arguments. [check.py](check.py)
uses a separate parser and elapsed-time join to recount the overlaps, fine
pairs, annotation discrepancies and pooled envelopes. It also runs the timing
controls. This is a code check, not an independent sample.

Expected lines include:

```text
construction totals 4 4034 1200 462 235
stress agreement [27, 0, 0, 25, 27] True
stress omit199 [5, 0, 0, 5, 5] too few
pooled 30 [(60000, 0, 424), (10000, 0, 97), (1000, 28, 30), (100, 30, 30)]
independent reference checks passed
```

`coverage`: source and baseline/known minutes per tag before intersection.
`grid`: B stagger in ms, equality of the mirror models, equality of the first
model and zero lag, then mirror total variation. `world`: known and positive
minutes on each side, overlaps, reversible count, signed displacement and
jitter radius (ms), then both directional counts under the three schedules.
`labels`: minutes, S148M starts, S101B starts, disagreeing bins, allowable
shift endpoints and width (ms). `fine`: directed counts with B shifted −2,
0 and +2 s. `envelope`: observed, then (forced, possible) at 60, 10, 1 and
0.1 s. `stress`: observed then forced at those widths. `wrap` and `rigid`:
observed, reference mean, central 95% of draws, number at least as large
and add-one upper tail. See [the additional plan](challenge.md) for shifts.
