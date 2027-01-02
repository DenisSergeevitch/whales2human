"""The other months of the same three years, told beside the count as a curve (plan.md). One file of five minutes every 520 minutes, counted from the first midnight of each stretch, and the same rule for a day off Oregon. What MBARI has does not matter here

python3 more.py ARCHIVE.csv     more.csv. ARCHIVE.csv as for days.py
"""

import pathlib
import sys

import pandas as pd

from days import FULL, STEP
from fetch import save

# whole days between two replacements of the hydrophone, without the seasons of slots.csv
STRETCHES = {
    "2016 July to September": ("2016-07-23", "2016-09-30"),
    "2017 January to March": ("2017-01-01", "2017-03-31"),
    "2017 July to August": ("2017-07-01", "2017-08-09"),
    "2021 August to September": ("2021-08-24", "2021-09-30"),
    "2022 January to March": ("2022-01-01", "2022-03-31"),
    "2022 July to August": ("2022-07-01", "2022-08-18"),
    "2022 August to September": ("2022-08-21", "2022-09-30"),
    "2023 January to March": ("2023-01-01", "2023-03-31"),
    "2023 July to August": ("2023-07-01", "2023-08-14"),
}

if __name__ == "__main__":
    f = pd.read_csv(pathlib.Path(sys.argv[1]))
    f = f[(f.mb >= FULL) & f.file.str.startswith("OO-HYEA1--YDH") & f.time.str.match(r"\d\d:\d[05]:00")]
    f = f.assign(at=pd.to_datetime(f.date + " " + f.time)).drop_duplicates("at", keep="last").set_index("at").sort_index()
    out = []
    for name, (first, last) in STRETCHES.items():
        q = f[(f.index >= first) & (f.index < pd.Timestamp(last) + pd.Timedelta(days=1))]
        grid = q[((q.index - pd.Timestamp(first)).total_seconds() // 60) % STEP == 0]
        n, g = q.date.value_counts(), grid.date.value_counts()
        good = sorted(set(n.index[n >= 100]) & set(g.index[g >= 2]))
        out.append(grid[grid.date.isin(good)].assign(season=name))
        print(f"{name}: {len(good)} days, {len(out[-1])} files, {out[-1].mb.sum() / 1000:.0f} GB")
    save(pd.concat(out)[["season", "date", "time", "file"]], "more.csv")
