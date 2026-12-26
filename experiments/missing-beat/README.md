# T-3580 · Recount clicks at the missing beat

[Result](../../theories/current/missing-beat.md) · [Plan](plan.md) · [Input versions](inputs.sha256)

From the repository root with curl and Python 3.12.13 in an isolated
environment, run the following. Use a fresh external directory for the
four [release files](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
and local case table. No manual selection.

```sh
D=$(mktemp -d)
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install numpy==2.5.5 duckdb==2.0.1
for id in BLE2018-384 2022 2023 2024; do
  curl -fLsS --retry 3 "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$id.parquet" -o "$D/$id.parquet"
done
X=experiments/missing-beat
"$D/env/bin/python" -I "$X/score.py" "$D" > "$D/score.txt"
"$D/env/bin/python" -I "$X/check.py" "$D" > "$D/check.txt"
diff "$X/score.txt" "$D/score.txt"
diff "$X/check.txt" "$D/check.txt"
diff "$X/days.csv" "$D/days.csv"
```

Expect no differences. [Score](score.txt) gives +4.1578 and +9.7381
percentage points. The [SQL check](check.txt) compares all 204,891 rows
in both directions including multiplicities, and recomputes the primary
week intervals. It reads the same release independently of the Python
scoring logic. An additional audit found no repeated list of assigned
non-echo times among 4,732 files with at least four such marks. This
cannot detect shifted excerpts. The independent split rests on site
and year.

[days.csv](days.csv) gives start dates with eligible cases. The local
cases.csv has one row per included gap and angle, including misses.
The focal track and endpoint samples b,c locate the gap within its file.
l, mid, r mark hits 100 ms before centre, at centre and 100 ms after.
The 40° rows are a subset checked again. Never add them to the 20° rows.

| File screen, in order | BLE2018-384 | 2022 | 2023 | 2024 |
| --- | ---: | ---: | ---: | ---: |
| Listed | 1861 | 3654 | 3030 | 2695 |
| Exclude unknown or other day | 832 | 375 | 249 | 559 |
| Then missing or poor fit | 1 | 174 | 119 | 122 |
| Then slow-click file | 2 | 334 | 277 | 245 |
| Then fewer than two eligible tracks | 526 | 2421 | 2019 | 1553 |
| Keep | 500 | 350 | 366 | 216 |

In [score.txt](score.txt), marks count assigned non-echo clicks on
retained tracks. From quartets subtract flanks (bad surrounding gaps),
ratio (neither class) and unbracketed gaps for the chosen angle. The
file screen never treats an unlisted track as silence.

The [source ledger](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
credits the original teams. This replays derived measurements from
[T-2986](../../tools/whale-minutes.md), including their retrospective
track assignment. Raw audio, individual click tables and local case rows
are excluded from the submission.
