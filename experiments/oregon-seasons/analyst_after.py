"""After the count of analyst.py, with its answers known: are the trains that the person did not mark sperm whales? By the pulses inside their clicks

python3 analyst_after.py pulses OUT     pulses.py on all trains of April 2018: analyst-pulses.csv
python3 analyst_after.py others RAW     the same measure on the 40 loudest sounds of 101 files without a train: analyst-others.csv
python3 analyst_after.py tell           what comes of the two tables
"""

import pathlib
import sys

import numpy as np
import pandas as pd

import pilot
import pulses as m
from analyst import both
from fetch import pinned, same, save

HERE = pathlib.Path(__file__).resolve().parent
pilot.MEND = False  # as in the count of April 2018
OTHERS = {"dolphins": 15, "humpback or fin whale": 15, "nothing": 60, "ship": 11}
NEAR = 0.05  # ms: how close two spacings must be to be called the same
HOURS = (0, 0.5, 2, 6, 24, 999)


def files():
    """The files of the count: 290 s or more, as the plan has it"""
    q = both()
    return q[q.known].reset_index(drop=True)


def pulses(out):
    q = files()
    q = q[q.yes == 1]
    save(m.table(q, out).merge(q[["date", "time", "label"]], on=["date", "time"]), "analyst-pulses.csv")


def others(raw):
    q, pins, rows = files(), pinned(HERE / "analyst.csv"), []
    q = q[(q.trains == 0) & (q.knocks == 0)]
    for label, n in OTHERS.items():
        k = q[q.label == label]
        for r in k.sample(min(n, len(k)), random_state=11).sort_values(["date", "time"]).itertuples():
            x = pilot.read(same(raw / r.file.replace(":", ""), pins[r.file]))[0]
            t, level = pilot.hear(x, pilot.ping(r.date))[:2]
            at = np.sort((t[np.argsort(level)[-40:]] * pilot.FS).astype(int))
            rows.append((r.label, r.date, r.time, *m.measure(np.pad(x, 2048)[at[:, None] + 2048 + np.arange(-256, 1408)].astype("f4"))))
    save(pd.DataFrame(rows, columns=["label", "date", "time", *m.COLUMNS]).round(3), "analyst-others.csv")


def tell(times=10000):
    p, o = (pd.read_csv(HERE / f"analyst-{n}.csv") for n in ("pulses", "others"))
    for name, t in (("trains, by what the person marked", p), ("the 40 loudest sounds of files without a train", o)):
        t = t.assign(enough=t.loud_clicks >= m.w.CLICKS, spacing=t.spacing_ms.notna(), large=t.spacing_ms >= m.LARGE)
        print(f"---- {name}\n" + t.groupby("label").agg(all=("enough", "size"), with_16_loud_clicks=("enough", "sum"), with_a_spacing=("spacing", "sum"), of_5_ms_or_more=("large", "sum")).to_string())
    big = p[p.spacing_ms >= m.LARGE]
    print(f"of {len(big)} trains with a spacing of {m.LARGE} ms or more the first and the last half of the clicks agree, too, in {(np.ptp(big[['spacing_ms', 'first_ms', 'last_ms']], axis=1) < m.w.AGREE).sum()}")
    n, left = big.drop_duplicates(["date", "time"]).label.value_counts(), 4182 / 900  # each file marked with nothing stands for so many
    print(
        f"weighted to all files of the table: of 100 with such a spacing the person marked about {100 * n['sperm whale'] / (n.sum() + n['nothing'] * (left - 1)):.0f} with sperm whales ({n['sperm whale']} of an estimated {n.sum() + n['nothing'] * (left - 1):.0f})"
    )
    print("files with a train of 5 ms or more:", big.drop_duplicates(["date", "time"]).label.value_counts().to_dict(), "of", p.drop_duplicates(["date", "time"]).label.value_counts().to_dict())
    q = files()
    q["at"], q["flag"] = pd.to_datetime(q.date + " " + q.time), q.yes
    marked, k = np.sort(q["at"][q.label == "sperm whale"].to_numpy()), q[q.label == "nothing"]
    far = np.abs(k["at"].to_numpy()[:, None] - marked[None]).min(axis=1) / np.timedelta64(1, "h")
    enough, large = (set(zip(t.date, t.time)) for t in (p[p.loud_clicks >= m.w.CLICKS], big))
    k = k.assign(hours=pd.cut(far, HOURS, include_lowest=True), enough=[x in enough for x in zip(k.date, k.time)], large=[x in large for x in zip(k.date, k.time)])
    print(
        "---- files marked with nothing, by the hours to the nearest file that the person marked with sperm whales\n"
        + k.groupby("hours", observed=True).agg(files=("flag", "size"), flagged=("flag", "sum"), with_16_loud_clicks=("enough", "sum"), of_5_ms_or_more=("large", "sum")).to_string()
    )
    a, b = (big[big.label == n].groupby("date").spacing_ms.apply(np.array) for n in ("nothing", "sperm whale"))
    days = [d for d in a.index if d in b.index]
    hits = np.array([[(np.abs(a[d][:, None] - b[e][None]) < NEAR).any(axis=1).sum() for e in b.index] for d in days])  # day of the unmarked trains, day of the marked ones
    n, r = sum(len(a[d]) for d in days), np.random.default_rng(1230)
    own = sum(hits[i, b.index.get_loc(d)] for i, d in enumerate(days))
    drawn = np.array([hits[np.arange(len(days)), r.permutation(len(b))[: len(days)]].sum() for _ in range(times)])
    print(
        f"unmarked trains on {len(days)} days on which the person marked sperm whales, too: {own} of {n} lie within {NEAR} ms of a marked train of the same day. Of a day drawn at random: {100 * drawn.mean() / n:.0f}%, as many or more in {(drawn >= own).sum()} of {times:,} drawings"
    )


if __name__ == "__main__":
    {"pulses": pulses, "others": others, "tell": tell}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:]))
