"""Are clicks that fit large male sperm whales heard off Oregon in most summers? The plan is plan.md

python3 summers.py files ARCHIVE.csv        summers.csv: the files of five summers, those of the grid and those that are read if a day with a whale has given no large one yet. ARCHIVE.csv as for ../oregon-seasons/days.py
python3 summers.py power OUT                how often would the rule hold if every summer were like that of 2024, and if there were no large whale? OUT as for lengths.py open
python3 summers.py measure RAW OUT [K N]    fetches and reads them, day by day. OUT is a folder outside the repository, a small table for each file. Prints no length. With K and N a worker takes the K-th of every N days
python3 summers.py tell OUT                 the count, once. files.csv and trains.csv go beside the other temporary files
python3 summers.py again                    the same verdict from files.csv and trains.csv in this folder, without any sound
"""

import hashlib
import itertools
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "oregon-seasons"))
import days  # noqa: E402
from fetch import outside, save  # noqa: E402

import lengths  # noqa: E402

pilot = lengths.pilot
pilot.PINGS |= {("2015-08-03", "2016-07-21"): 2.1500, ("2018-06-25", "2019-06-19"): 1.8808}  # s from one ping of the station to the next, by ../oregon-seasons/period.py tell period.csv RAW, see period.txt
SWAPS = ("2015-08-03", "2016-07-22", "2017-08-10", "2018-06-25", "2021-08-23", "2022-08-20")  # the first days of the instruments of these summers, by OOI's list of deployments
YEARS, WINDOWS = (2016, 2017, 2018, 2022, 2023), {"July": ("07-05", "07-18"), "August": ("08-02", "08-15")}
STEPS = (0, 260, 130, 390)  # minutes after a slot of the grid of 520 minutes, in the order in which they are read
ORIGIN = {"2016-08": "2016-07-23"}  # the grid of ../oregon-seasons begins there on this day, else on 1 July
DAYS, APART, LEFT = 4, 3, 2  # a summer counts with so many days with a large one, and if so many are left that lie so many days apart, whichever 0.16 ms are left out for each instrument


def files(archive):
    f, out = days.whole(archive), []
    n = f.date.value_counts()
    for year in YEARS:
        for window, (first, last) in WINDOWS.items():
            g = f[f.date.between(f"{year}-{first}", f"{year}-{last}")]
            g = g[g.date.map(n) >= 100]
            origin = pd.Timestamp(ORIGIN.get(f"{year}-{first[:2]}", f"{year}-07-01"))
            minute = ((g.index - origin).total_seconds() // 60).astype(int) % days.STEP
            g = g.assign(year=year, window=window, step=minute)[np.isin(minute, STEPS)]
            grid = g[g.step == 0].date.value_counts()
            out.append(g[g.date.isin(grid.index[grid >= 2])])
    q = pd.concat(out)
    q["order"] = q.step.map({s: k for k, s in enumerate(STEPS)})
    q = q.sort_values(["date", "order", "time"])
    save(q[["year", "window", "date", "order", "time", "file"]], "summers.csv")
    print(q[q.order == 0].groupby(["year", "window"]).agg(days=("date", "nunique"), files=("file", "size")).assign(more_if_needed=q[q.order > 0].groupby(["year", "window"]).size()).to_string())


def day(slots, read):
    """The files of a day that are read: those of the grid, and if one of them has a whale and none a large one, the others in their order up to the first large one. read gives: is there a whale, and the times of the large ones, ms"""
    out, heard, large = [], False, []
    for r in slots:
        if r.order and (large or not heard):
            break
        whale, ms = read(r)
        heard, large = heard or whale, large + ms
        out.append(r)
    return out, heard, large


def seen(t):
    """Of the table of one file"""
    return bool(t.whales.iloc[0] > 0 and t.knocks.iloc[0] == 0), t.all_ms[lengths.large(t)].tolist()


def measure(raw, out, k=0, n=1):
    raw, out = outside(raw), outside(out)
    out.mkdir(parents=True, exist_ok=True)
    q = pd.read_csv(HERE / "summers.csv")

    def read(r):
        path = out / f"{r.date}T{r.time[:5].replace(':', '')}.csv"
        if not path.exists():
            sound = pilot.known(HERE / "summers.csv", raw, r)
            x, odd = pilot.read(sound)
            rows, whales, knocks = lengths.trains(x, r.date) if odd["seconds"] >= pilot.WHOLE else ([], 0, 0)
            t = pd.DataFrame(rows or [[np.nan] * len(lengths.COLUMNS)], columns=lengths.COLUMNS)
            t.assign(date=r.date, time=r.time, order=r.order, whales=whales, knocks=knocks, **odd, sha256=hashlib.sha256(sound.read_bytes()).hexdigest()).to_csv(path.with_suffix(".part"), index=False)
            path.with_suffix(".part").rename(path)
        return seen(pd.read_csv(path))

    for date, g in list(q.groupby("date"))[int(k) :: int(n)]:
        day(g.itertuples(), read)
        print(date, flush=True)


def apart(dates):
    """How many of the days lie three days or more after the last one that was counted"""
    n, last = 0, None
    for d in sorted(dates):
        if last is None or (d - last).days >= APART:
            n, last = n + 1, d
    return n


def verdict(got):
    """got: a row for each day: year, date, instrument, the times of its large trains. A fixed echo, from the frame or the sea floor, would give every train the same time as long as an instrument stands there.
    So the trains of any 0.16 ms may be left out for each instrument, and enough days have to be left whichever they are. In millionths of a ms, so that nothing hangs on rounding"""
    rows, width = [], round(2 * lengths.two.AGREE * 1e6)
    for year in YEARS:
        g = [(date, instrument, [round(v * 1e6) for v in ms]) for y, date, instrument, ms in got if y == year and ms]
        begins = {k: sorted({v for _, i, ms in g if i == k for v in ms}) for k in sorted({i for _, i, _ in g})}
        left = [(apart({d for d, i, ms in g if any(not b[i] <= v <= b[i] + width for v in ms)}), b) for b in (dict(zip(begins, x)) for x in itertools.product(*begins.values()))]
        worst, band = min(left, key=lambda v: v[0], default=(0, {}))
        rows.append((year, len(g), apart({d for d, *_ in g}), worst, ", ".join(f"{b / 1e6:.6f} to {(b + width) / 1e6:.6f} since {k}" for k, b in band.items())))
    t = pd.DataFrame(rows, columns=["year", "days", "apart", "left", "without_ms"]).set_index("year")
    return t.assign(counts=(t.days >= DAYS) & (t.left >= LEFT))


def which(date):
    """The instrument of a day"""
    return max(d for d in SWAPS if d <= date)


def power(out, times=1000):
    """The days and hours of summers.csv, filled with days of 2024 as they follow each other, from a day drawn for each summer (after the last day comes the first). T-1778 read a file every 130 minutes in July and August 2024.
    Where both hydrophones together found no whale, we take that one hears none. Then only some of the summers are so, drawn each time. In the others each file with a whale gives a large time with a chance that we make up, any time from 7 to 10 ms.
    One hydrophone gave a large train in 3 of the 179 files of 2023 and 2024 in which two gave none"""
    f = pd.read_csv(HERE.parent / "oregon-pair" / "files.csv")
    f = f[(f["sample"] == "third") & f.date.between("2024-07-05", "2024-08-15")]
    known, like = {p.stem: seen(pd.read_csv(p)) for p in (out / "open").glob("*.csv")}, {}
    for r in f.itertuples():
        like.setdefault((pd.Timestamp(r.date) - pd.Timestamp("2024-07-05")).days, []).append((int(r.time[:2]) * 60 + int(r.time[3:5]), known.get(f"{r.date}T{r.time[:5].replace(':', '')}", (False, []))))
    q = pd.read_csv(HERE / "summers.csv")
    q["minute"] = [int(t[:2]) * 60 + int(t[3:5]) for t in q.time]
    groups = [(y, pd.Timestamp(d), (pd.Timestamp(d) - pd.Timestamp(f"{y}-07-05")).days, which(d), list(g.itertuples())) for (y, d), g in q.groupby(["year", "date"])]
    print("summers like that of 2024, false ones in files with a whale of the other summers: a summer counts, four or five do")
    for real, false in ((5, 0), (0, 3 / 179), (0, 0.05), (2, 3 / 179), (2, 0.05), (3, 3 / 179), (3, 0.05)):
        r, n = np.random.default_rng(2024), []
        for _ in range(times):
            first, true, got = {y: r.integers(42) for y in YEARS}, set(r.permutation(YEARS)[:real]), []
            for y, date, k, instrument, slots in groups:
                old = like.get((first[y] + k) % 42, [])

                def read(s, y=y, old=old, true=true):
                    near = min(old, key=lambda v: abs(v[0] - s.minute)) if old else None
                    whale, ms = near[1] if near and abs(near[0] - s.minute) <= 65 else (False, [])
                    return whale, ms if y in true else [r.uniform(*lengths.LARGE)] if whale and r.random() < false else []

                got.append((y, date, instrument, day(slots, read)[2]))
            n.append(int(verdict(got).counts.sum()))
        n = np.array(n)
        print(f"{real} of 5, {false:.1%}: {n.mean() / len(YEARS):.1%}, {(n >= 4).mean():.1%}", flush=True)


def tell(out):
    q, there, got, parts = pd.read_csv(HERE / "summers.csv"), {f.stem: f for f in out.glob("*.csv")}, [], []
    name = lambda r: f"{r.date}T{r.time[:5].replace(':', '')}"  # noqa: E731
    must, only_grid = set(), []
    for (year, window, date), g in q.groupby(["year", "window", "date"]):
        tables = {}

        def read(r, tables=tables):
            tables[r.order, r.time] = t = pd.read_csv(there[name(r)])  # stops if one is missing
            return seen(t)

        files_, heard, large = day(g.itertuples(), read)
        must |= {name(r) for r in files_}
        got.append((year, pd.Timestamp(date), which(date), large))
        only_grid.append((year, pd.Timestamp(date), which(date), [v for (order, _), t in tables.items() if order == 0 for v in seen(t)[1]]))
        parts += [t.assign(year=year, window=window) for t in tables.values()]
    assert must == set(there), f"files that nobody asked for: {sorted(set(there) - must)[:5]}"
    t = pd.concat(parts, ignore_index=True)
    t["large"], t["heard"] = lengths.large(t), (t.whales > 0) & (t.knocks == 0)
    five = t[lengths.FIVE]
    t["agree"] = five.notna().all(axis=1) & (five.max(axis=1) - five.min(axis=1) < lengths.two.AGREE) & (t.knocks == 0)
    f = (
        t.groupby(["year", "window", "date", "time"])
        .agg(grid=("order", lambda v: int(v.iloc[0] == 0)), seconds=("seconds", "first"), heard=("heard", "max"), clicks_enough=("all_ms", lambda v: v.notna().any()), agree=("agree", "max"), large=("large", "max"), sha256=("sha256", "first"))
        .reset_index()
    )
    save(f, "files.csv")
    save(t[t.all_ms.notna()].drop(columns=["heard", "sha256"]), "trains.csv")
    for title, k in (("the files of the grid", f[f.grid == 1]), ("with the other files of days with a whale", f)):
        d = k.groupby(["year", "window", "date"])[["heard", "clicks_enough", "agree", "large"]].max().groupby(["year", "window"]).sum().astype(int)
        print(f"{title}: files, those under 290 s, days, and days with a whale, a train of 16 clean clicks, one whose readings agree, a large one")
        n = k.groupby(["year", "window"]).agg(files=("time", "size"), short=("seconds", lambda v: int((v < pilot.WHOLE).sum())), days=("date", "nunique"))
        print(n.join(d).reindex(pd.MultiIndex.from_product([YEARS, WINDOWS]), fill_value=0).to_string())
    v = verdict(got)
    print("days with a large one, how many of them lie three days apart, and how many of these are left without the worst 0.16 ms of each instrument")
    print(v.to_string())
    print(f"THE RULE, in four of the five summers a large one on {DAYS} days or more, and on {LEFT} days that lie {APART} days apart whichever 0.16 ms are left out: {int(v.counts.sum())} of {len(YEARS)},", "held" if v.counts.sum() >= 4 else "open")
    print("Beside it, no verdict. Summers that count")
    print("   by the files of the grid alone:", int(verdict(only_grid).counts.sum()))
    print("   without 8.28 ± 0.08 ms, three times 2.76 ms, the distance of the pulses in a ping:", int(verdict([(*g[:3], [x for x in g[3] if abs(x - 8.28) >= lengths.two.AGREE]) for g in got]).counts.sum()))
    first = t[t.large].sort_values(["date", "clean_clicks"], ascending=[True, False]).drop_duplicates("date")
    metres = 5.736 + 1.258 * first.all_ms
    print("   length by the clearest large train of a day, middle and range in metres:", {int(y): f"{g.median():.1f} ({g.min():.1f} to {g.max():.1f}) on {len(g)} days" for y, g in metres.groupby(first.year)})
    print("   and the times of all large trains, ms:", {int(y): sorted(g.all_ms.round(2).tolist()) for y, g in t[t.large].groupby("year")})


def again():
    """Works everything on the page out again from files.csv and trains.csv, and stops if the two do not fit each other, summers.csv or summers-inputs.csv"""
    q, f, t = (pd.read_csv(HERE / x) for x in ("summers.csv", "files.csv", "trains.csv"))
    pins = pd.read_csv(HERE / "summers-inputs.csv").set_index("file").sha256
    key = ["date", "time"]
    assert not f.duplicated(key).any() and f.sha256.tolist() == f.merge(q, on=key, validate="one_to_one").file.map(pins).tolist(), "a recording is not one of summers.csv, or not the file of summers-inputs.csv"
    five = t[lengths.FIVE]
    t["agree_"], t["large_"] = five.notna().all(axis=1) & (five.max(axis=1) - five.min(axis=1) < lengths.two.AGREE) & (t.knocks == 0), lengths.large(t)
    assert (t.agree == t.agree_).all() and (t.large == t.large_).all(), "a train is not what its times say"
    g = f.merge(t.groupby(key).agg(n=("all_ms", "size"), agree_=("agree_", "max"), large_=("large_", "max")).reset_index(), on=key, how="outer", validate="one_to_one")
    assert g.seconds.notna().all() and (g.clicks_enough == g.n.notna()).all() and all((g[c] == g[f"{c}_"].fillna(False)).all() for c in ("agree", "large")), "files.csv and trains.csv do not fit"
    for (_, _, date), d in q.groupby(["year", "window", "date"]):  # nothing left out and nothing read that was not asked for
        k = f[f.date == date].set_index("time")
        asked = day(d.itertuples(), lambda r, k=k: (bool(k.heard[r.time]), [1.0] if k.large[r.time] else []))[0]
        assert {r.time for r in asked} == set(k.index), f"{date}: not the recordings that the plan asks for"
    big = t[t.large_]
    v = verdict([(y, pd.Timestamp(d), which(d), big.all_ms[big.date == d].tolist()) for y, d in f.groupby(["year", "date"]).groups])
    days_ = f.groupby(["year", "date"])[["heard", "clicks_enough", "agree", "large"]].max().groupby("year").sum()
    first = big.sort_values(["date", "clean_clicks"], ascending=[True, False]).drop_duplicates("date")
    metres = (5.736 + 1.258 * first.all_ms).groupby(first.year)
    n = f.groupby("year").agg(recordings=("time", "size"), on_the_grid=("grid", "sum"), days_read=("date", "nunique"))
    n = n.join(days_.rename(columns={"heard": "with_whales", "clicks_enough": "with_16_clean_clicks", "agree": "readings_agree"})).join(pd.DataFrame({"metres": metres.median(), "from": metres.min(), "to": metres.max()}).round(1))
    print(f"{n.to_string()}\n\n{v.to_string()}\nsummers that count: {int(v.counts.sum())} of {len(YEARS)}, four were asked")


if __name__ == "__main__":
    step, *a = sys.argv[1:]
    {"files": files, "power": power, "measure": measure, "tell": tell, "again": again}[step](*[pathlib.Path(x) for x in a[:2]], *a[2:])
