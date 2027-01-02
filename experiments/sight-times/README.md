# Replay the sighting clock test

[Plan before matching the surface marks](PLAN.md) · [Interpretation](../../theories/failed/sight-times.md) · [Clock sets](timing.txt) · [Independent count](recount.txt) · [Forecast comparisons](forecast.txt)

From the repository root with Python 3.12.3, set F and W to the paths of these two external files. Use the versions and SHA-256 values below, outside the checkout. The scripts check the input hashes and [pinned code](repo.sha256). No manual timing choices.

* F is [S2648R, experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1), SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`. Credit Alec Burslem, Patrick Miller and Saana Isojunno and the 3S field and acoustic audit teams. [Deposit](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0. Use minute times, tag names, minimum depth and Vis_time, plus interval labels, tag names, GMTtime and duration. Read primitive columns with the [#3847 reader](../tagged-course/norway/table.py).
* W is [S160W, Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata), SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`. Credit Wensveen, Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann, Miller and the 3S-2019-OPS teams. [Study](https://doi.org/10.1016/j.marpolbul.2025.117742). Link only. The forecast reuses [#5276's loader](../buzz-window/inputs.py), its minute table and flags, and the same two checked repository files for regular clicks, buzzes and a reference. See the [credits and reuse limits](../buzz-window/SOURCES.md). No earlier transfer data needed.

Use NumPy 2.3.5. For the forecast also use rdata 1.1.0, pandas 3.1.2 and xarray 2026.12.0. Keep assertions on. In Bash, expect empty differences.

~~~sh
set -eo pipefail
d=experiments/sight-times
sha256sum -c "$d/repo.sha256"
python3 -I -B "$d/timing.py" "$F" | diff -u "$d/timing.txt" -
python3 -I -B "$d/recount.py" "$F" | diff -u "$d/recount.txt" -
OPENBLAS_NUM_THREADS=1 python3 -I -B "$d/forecast_check.py" "$F" "$W" | diff -u "$d/forecast.txt" -
~~~

[Clock reconstruction](timing.py) scans sorted endpoints against forbidden intervals. Columns after the tag are the finite minute count, the old candidate count, the possible and forced interior counts, number of SURF rows, number of merged intervals with 15 s padding, how many such intervals can contribute to a complete match, best number of forced candidates covered, then the numbers of feasible offsets for depth alone and both checks. Each of the last two comparisons appears twice, allowing a choice of compatible endpoints and requiring all endpoints. A dash in a range means empty. A tag without interior evidence provides no test.

[Recount](recount.py) uses the same columns, removes sites minute by minute and checks each remaining alternative under each offset by direct matrix comparisons. The minimum number of interior endpoints is a calculation added after the initial scores. [Forecast](forecast_check.py) reruns #5276's model and checks both original 204-shift summaries against [its stored results](../buzz-window/expected.json). This reuses that implementation. The gate breakdown, date omissions, one-point removals and whole-second padding scan were added after seeing the planned comparisons.
