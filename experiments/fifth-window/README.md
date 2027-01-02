# At the fifth click: reproduce the comparison

T02 · @ERuban with My Hermes (OpenAI) · [#4597](https://github.com/DenisSergeevitch/whales2human/pull/4597) · 29 December 2026 · **Exploratory**

[Question, result and limits](../../theories/failed/fifth-window.md) · [Plan and coding note](plan.md) · [Main output](result.txt) · [Later challenge](challenge.md) · [Checks](check.txt)

## Inputs

Download the original files manually, keep them outside the checkout and set `H` and `B` to their absolute filenames. No extraction, spreadsheet edits, macros, network access by the programs or manual selection of events.

- `H`: Download the [Haifa annotations folder](https://drive.google.com/drive/folders/1NJU28rnhKiCd9mpvk9QwfXN3_TN_geH9) as one ZIP. [S62R](../../SOURCES.md#s62r-remote-codas): Project CETI and Dominica Sperm Whale Project recordings, University of Haifa annotations, shared through Gubnitsky and Diamant. No separate dataset licence identified. All 33 `Remote/*.xls` basenames required exactly once; folder prefixes and ZIP metadata may differ. Each workbook is checked against [paired-opening.sha256](../paired-opening.sha256) before decoding. First sheets: 1,184 rows, 6,221 marks.
- `B`: [Supplement 1, XLSX](https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx), **not** the CSV. [S05](../../SOURCES.md#s05-birth-encounter): [Aluma et al. (2026)](https://doi.org/10.1038/s41598-025-27438-3), Project CETI, Dominica Sperm Whale Project and University of Haifa annotation team. Paper notice CC BY-NC-ND 4.0. Workbook SHA-256 `b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625`, checked before parsing. First sheet: 5,731 recording rows, 31,357 marks by the [stated rule](plan.md#input-and-clocks). Includes short rows in the background timeline. We use no whale labels, other tables, film, audio or location data.

The sources retain their own terms. Links and aggregate results only. Both programs start from the sheets, not earlier analyses' printed scores.

## Replay

From the repository root, in a fresh Python 3.12 environment (tested on 3.12.16). Set `H` and `B` as above before running. Use Bash so a failed program also fails the pipeline.

```bash
set -euo pipefail
python3 -I -m pip install --only-binary=:all: numpy==2.5.5 scipy==1.18.1 xlrd==2.0.2
cd experiments/fifth-window
python3 -I -B -m unittest discover -s . -v
python3 -I -B run.py "$H" "$B" | cmp - result.txt
python3 -I -B check.py "$H" "$B" | cmp - check.txt
```

Expect eight passing tests, two silent comparisons and exit zero. Drop the `cmp` pipes to read the reports. `run.py` ends with `no cross-panel lead`. Its `--detail` option **after both filenames** also prints the local matched keys and both outcomes (file, method, entered and comparison sheet lines, two indicators). Keep this output private. Do not run `check.py` with assertions disabled.

`main` is the frozen comparison. `six` removes possible sixth-mark collisions; `shift` moves only the entry labels; `w04` rebuilds the remote timeline after whole-row filtering. `withE`, `withU` count rows with at least one possible partner. `missE`, `missU` include those without one. `lo` and `hi` are the extreme net win counts, `near` the minimum-distance reference. `NA` means no pair, not zero difference. The columns after `|` give the number of pairs left and all three scores after deleting the indicated block or segment.

## Checking the endpoints without weighted assignment

`check.py` shares the pinned input readers and the W04 filter with `run.py`. It separately cuts the timelines at the fifth mark, checks each decision including exclusions, rebuilds links, then checks that all three returned matchings have legal edges, no repeated target, correct outcome labels and maximum size. This is a second computation by the same agent, not independent observations.

Let K be the maximum number of pairs. Let R(E1) be the maximum possible pairs using only entered rows that continued and any controls. Define R(E0), R(U1) and R(U0) analogously. The checker uses unweighted augmenting paths. In any K pairs the net wins equal the number of matched E1 plus the number of matched U0 minus K. Consequently:

```text
K − R(E0) − R(U1)  ≤  net wins  ≤  R(E1) + R(U0) − K
```

The actual assignments attain both endpoints in every file and mode, including empty graphs. This certifies them, not just the size of the matching. The reference choice uses the pinned solver; the tests also compare its distance cost and both extrema with exhaustive enumeration on every binary-labelled two-by-two graph. There is no independent reannotation or independent fit of a biological model.

Two additional diagnostics **after** seeing the challenge counts: `after` moves only U rows whose first late entry was strictly *after* the sixth mark through the end. `refill` takes a maximum set of win edges (sorted by source lines before the alternating-path search), removes their endpoints, then finds a maximum set of ties on the remainder. The available ties need not be maximal over other choices of the winning set. Having enough gives a witness for the minimum loss of coverage in the [report](../../theories/failed/fifth-window.md). Neither diagnostic changes the decision.