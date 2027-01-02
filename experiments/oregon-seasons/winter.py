"""The other half of the year: January to March against July to September. The plan is plan-winter.md. The programs are those of plan.md, with other lists and a rule of its own for the hearing

python3 winter.py files ARCHIVE.csv             winter.csv, the files of more.csv under the names of their seasons, and winter-pilot.csv, the order in which files are tried for the pilot. ARCHIVE.csv as for days.py
python3 winter.py lay RAW2024 RAW OUT [K N]     as pilot.py lay, and winter.py pilot OUT as pilot.py tell
python3 winter.py lay-mended RAW2024 RAW OUT2 [K N]    winter 2022 once more, its faulty files mended (mend.py). OUT2 holds the other files of OUT. winter.py pilot-mended OUT2 writes winter-mended-plants.csv
python3 winter.py mend RAW OUT3 [K N]           reads the files of the count that have the fault once more, mended. Prints no result. winter.py mend-table OUT3 writes winter-mended-files.csv
python3 winter.py power                         how often would the rule hold on made-up years?
python3 winter.py count                         the rule, once, from winter-files.csv (measure.py run and table with winter.csv)
python3 winter.py draw RAW OUT BLIND            as judges.py draw, and winter.py answers OUT A.csv B.csv as judges.py tell. OUT is another folder than that of the first plan
python3 winter.py judged                        the rule after the judges
python3 winter.py draw-mended RAW OUT3 BLIND    all recordings with a whale among the mended ones and as many without, or five, for the judges, and winter.py tell-mended OUT3 A.csv B.csv writes winter-judged-mended.csv
python3 winter.py rest RAW OUT BLIND            as judges.py rest: all other recordings with a whale, and winter.py tell-rest OUT A.csv B.csv writes winter-judged-rest.csv
python3 winter.py seen                          only the recordings that both call sperm whale, of all that have a whale by the rule
python3 winter.py monterey MONTEREY.csv HOURS.csv    both places on the days that have an answer for Monterey (monterey.py), and on those with 23 recorded hours there (days.py hours IN SCAN winter.csv). Stops if a day with sound has no answer
"""

import pathlib
import sys

import numpy as np
import pandas as pd

import days
import pilot
import tell
from fetch import outside, pinned, same, save
from more import STRETCHES

HERE = pathlib.Path(__file__).resolve().parent
SEASONS = {  # the parts of a summer before and after the seasons of plan.md, heard by the same hydrophone as the winter between them
    "2016 July to September": "summers 2016 and 2017",
    "2017 January to March": "winter 2017",
    "2017 July to August": "summers 2016 and 2017",
    "2021 August to September": "summers 2021 and 2022",
    "2022 January to March": "winter 2022",
    "2022 July to August": "summers 2021 and 2022",
    "2022 August to September": "summers 2022 and 2023",
    "2023 January to March": "winter 2023",
    "2023 July to August": "summers 2022 and 2023",
}
pilot.LIST, pilot.GATE = "winter-pilot", False
PAIRS = pilot.PAIRS = tell.PAIRS = (("winter 2017", "summers 2016 and 2017"), ("winter 2022", "summers 2021 and 2022"), ("winter 2023", "summers 2022 and 2023"))
tell.SLOTS, tell.HOURS, tell.JUDGED = "winter", None, "winter-judged.csv"
REST, MENDED, FAULT = "winter-judged-rest.csv", "winter-judged-mended.csv", ("2022-01-27", "2022-02-10")


def files(archive):
    q = pd.read_csv(HERE / "more.csv")
    q = q.assign(season=q.season.map(SEASONS))
    save(q, "winter.csv")
    f = days.whole(archive)
    save(days.order(f[f.date.isin(q.date)], [(SEASONS[k], *v) for k, v in STRETCHES.items()], 521), "winter-pilot.csv")
    print(q.groupby("season").agg(days=("date", "nunique"), files=("file", "size")).to_string())


def verdict(low, high, before, after):
    """Shares in percent, one for each year. Summer above winter in all three and by more than 15 points in the mean, and each part of the summers above winter in the mean"""
    return tell.verdict(high - low) and (before - low).mean() > 0 and (after - low).mean() > 0


def rule(q, w, part=None, decides=True):
    """Winter, summer, and the part of the summer before and after the winter, percent, with the winter's ears and after the judges. decides=False: the numbers alone, for what has no verdict"""
    a = tell.shares(q)
    middle = {b: q[q.season == x].date.min() for x, b in PAIRS}
    arm = q[q.season.isin(middle)]
    arm = tell.shares(arm.assign(season=np.where(arm.date < arm.season.map(middle), "before ", "after ") + arm.season))
    part = pd.Series(1.0, a.index) if part is None else part
    low, high, before, after = (np.array(v) for v in zip(*((a[x] * part[x], *(w[y] * part[y] * v for v in (a[y], arm["before " + y], arm["after " + y]))) for x, y in PAIRS)))
    for n, (x, y) in enumerate(PAIRS):
        print(f"{x} {low[n]:.1f}%, {y} {high[n]:.1f}% ({before[n]:.1f} before the winter, {after[n]:.1f} after it), {high[n] - low[n]:+.1f} points")
    held = np.isfinite(high).all() and verdict(low, high, before, after)
    print(f"mean {(high - low).mean():+.1f} points, the summers before {(before - low).mean():+.1f}, after {(after - low).mean():+.1f}" + (": holds" if held else ": does not hold") * decides)
    return held


def lay_mended(*a):
    pilot.MEND, pilot.ONLY = True, ("winter 2022",)
    pilot.lay(*a)


def faulty():
    """The files of the count from the days of the fault"""
    q = pd.read_csv(HERE / "winter.csv")
    return q[q.date.between(*FAULT)]


def mend_files(raw, out, k=0, n=1):
    import measure

    pilot.MEND, out, pins = True, outside(out), pinned(HERE / "winter.csv")
    out.mkdir(parents=True, exist_ok=True)
    for r in faulty().iloc[int(k) :: int(n)].itertuples():
        stem = f"{r.date}T{r.time[:5].replace(':', '')}"
        path = out / f"{stem}.csv"
        if not path.exists():
            row = measure.one(same(raw / r.file.replace(":", ""), pins[r.file]), out, stem)
            pd.DataFrame([row | dict(sha256=pins[r.file])]).to_csv(path.with_suffix(".part"), index=False)
            path.with_suffix(".part").rename(path)
        print(stem, flush=True)


def mend_table(out):
    q, pins = faulty(), pinned(HERE / "winter.csv")
    rows = pd.concat([pd.read_csv(out / f"{r.date}T{r.time[:5].replace(':', '')}.csv") for r in q.itertuples()], ignore_index=True)
    assert (rows.pop("sha256").to_numpy() == q.file.map(pins).to_numpy()).all()
    save(pd.concat([q[["season", "date", "time"]].reset_index(drop=True), rows], axis=1), "winter-mended-files.csv")
    print(
        f"{len(rows)} files, {int((rows.mended > 0).sum())} with the fault, {rows.mended.min()} to {rows.mended.max()} samples mended in each, {rows.far_left.sum()} far ones left. The station's ping is found in {rows.ping_s.notna().sum()}, at {rows.ping_s.min():.4f} to {rows.ping_s.max():.4f} s, in {rows.ping_in.min():.0%} or more of its cycles"
    )


def mended(q, show=print):
    """The count and the ears of the winter with the faulty files mended. Nothing is left out"""
    m, v, first = pd.read_csv(HERE / "winter-mended-files.csv"), pd.read_csv(HERE / "winter-mended-plants.csv"), pilot.laid_in()
    out, faulty = q[q.ping_s.isna()], set(zip(m.date[m.mended > 0], m.time[m.mended > 0]))
    out = set(zip(out.date, out.time))
    assert len(faulty) == len(m) and faulty <= out, "a file with the fault is not among those without a ping"
    show("files without a ping that do not have the fault, they stay as they are:", sorted(out - faulty))
    assert m.ping_s.notna().all() and v.ping_s.notna().all(), "the ping is not found in a mended file"
    old, new = (t[t.season != "winter 2022"].reset_index(drop=True)[first.columns] for t in (first, v))
    assert new.equals(old), "the test of hearing of another season than winter 2022 has changed"
    k = q.set_index(["season", "date", "time"])
    m = m.assign(yes=m.train * (1 - m.knocks), whole=m.seconds >= pilot.WHOLE, sea=True).set_index(["season", "date", "time"])
    k = pd.concat([k.drop(m.index), m[k.columns]]).sort_index().reset_index()
    assert len(k) == len(q) and k.whole.all()
    return k, pilot.ears(show, new=v)


def beside_mended(q, part=None):
    print("\nBeside it, no verdict. Added after the test of hearing was read and before the count: the faulty files of early 2022 mended")
    k, w = mended(q)
    print("as counted")
    rule(k, dict.fromkeys(w, 1), part, decides=False)
    print("with the ears of the winter")
    rule(k, w, part, decides=False)


def count():
    every, q = tell.heard()
    w, _ = pilot.ears(), mended(q)  # stops here if one of the tables is not what it should be
    tell.counted(every, q)
    print("as counted")
    rule(q, dict.fromkeys(w, 1))
    print("with the ears of the winter")
    held = rule(q, w)
    print("THE RULE:", "held, if it does after the judges too" if held else "open")
    beside_mended(q)
    tell.beside(every, q)


def judged():
    q, w = tell.heard()[1], pilot.ears(lambda *_: None)
    part = tell.confirmed(q)
    print("both judges say sperm whale:", {k: f"{v:.0%}" for k, v in part.items()})
    held = rule(q, w)
    print("and after the judges")
    print("THE RULE, before the judges and after them:", "held" if rule(q, w, part) and held else "open")


def seen():
    """Every recording with a whale looked at by both, not ten of a season, the mended ones too. No verdict"""
    q, w = mended(tell.heard()[1])
    old, new = pd.concat([pd.read_csv(HERE / f) for f in (tell.JUDGED, REST)]), pd.read_csv(HERE / MENDED)
    for name, k in (("recordings", old), ("mended recordings", new)):
        print(f"of {(k.yes == 0).sum()} {name} without a whale both call {((k.yes == 0) & (k.a == 'sperm whale') & (k.b == 'sperm whale')).sum()} sperm whale")
    k = pd.concat([old[~old.date.between(*FAULT)], new])  # of a mended recording only what was said of its mended sound
    k, whales = k[k.yes == 1], q[q.yes == 1]
    assert sorted(zip(k.date, k.time)) == sorted(zip(whales.date, whales.time)), "not every recording with a whale was looked at once"
    both = k[(k.a == "sperm whale") & (k.b == "sperm whale")]
    print("both call sperm whale:", ", ".join(f"{s} {(both.season == s).sum()} of {n}" for s, n in k.groupby("season").size().items()))
    ok = set(zip(both.date, both.time))
    g = q.assign(yes=[int(x in ok) for x in zip(q.date, q.time)])
    print("only what both call sperm whale, as counted")
    rule(g, dict.fromkeys(w, 1), decides=False)
    print("with the ears of the winter")
    rule(g, w, decides=False)
    r = np.random.default_rng(7)
    a = {s: after.redrawn(r, v.to_numpy()) for s, v in g.groupby(["season", "date"]).yes.mean().groupby("season")}
    after.spread("the days redrawn", w, a, dict.fromkeys(a, 1))


def monterey(name, hours):
    m, h, q = pd.read_csv(name).set_index("date").yes, pd.read_csv(hours).set_index("date").hours, mended(tell.heard()[1])[0]
    assert m.index.is_unique and m.isin([0, 1]).all() and h.index.is_unique and h.between(0, 24.01).all()
    late = [d for d in q.date.unique() if h[d] > 0 and d not in m.index]
    assert not late, f"{len(late)} days with sound off Monterey have no answer, the first is {late[0]}"
    middle = {b: q[q.season == a].date.min() for a, b in PAIRS}
    part = [s if s not in middle else f"{s}, {'before' if d < middle[s] else 'after'} the winter" for s, d in zip(q.season, q.date)]
    q = q.assign(part=part, sea=q.date.map(h), there=q.date.map(m)).dropna(subset=["there"])
    for title, k in (("the days with an answer for Monterey", q), ("those of them with 23 recorded hours or more there", q[q.sea >= 23])):
        day = k.groupby(["season", "part", "date"]).agg(oregon=("yes", "mean"), monterey=("there", "first")).reset_index()
        t = pd.concat([day.groupby(by).agg(days=("date", "size"), oregon=("oregon", "mean"), monterey=("monterey", "mean")) for by in ("season", "part")]).sort_index()
        print(f"{title}, the faulty files mended: days, percent of the files off Oregon, percent of the days off Monterey")
        print(t.assign(oregon=(100 * t.oregon).round(1), monterey=(100 * t.monterey).round(1))[~t.index.duplicated()].to_string())


def runs(r, old, n, part, block, kept=1.0):
    """A share for each of the days of n, the files of each day: runs of days, a part of them from the second season of old and the rest from the first. Of the files with a whale a part is kept"""
    p = []
    while len(p) < len(n):
        v = old[int(r.random() < part)]
        p += v[(r.integers(len(v)) + np.arange(block)) % len(v)].tolist()
    return r.binomial(n, kept * np.array(p[: len(n)])) / n


def recovered(r, chance, files=24):
    """A pilot: two trains at each level in each file, found with this chance, and some files are louder than others"""
    return r.binomial(2, np.clip(r.beta(4, 4, (files, 1)) * 2 * chance, 0, 1)) / 2


FOUND = np.array([0.1, 0.45, 0.8, 0.95])  # chance at 50, 54, 58 and 62 dB, about as in three files of 2024
MADE_UP = (  # part of the days taken from the second season, in the first and in the second of a pair, the part of the whales that is heard in the first, and if it is another one, the part of the trains that we lay in
    ("no difference, half and half", 0.5, 0.5, 1),
    ("no difference, both like the second season", 1, 1, 1),
    ("no difference, but a quarter of the files with a whale missed in the first season", 1, 1, 0.75),
    ("no difference, but half of them missed", 1, 1, 0.5),
    ("half of the difference of 2023 to 2024", 0.25, 0.75, 1),
    ("the difference of 2023 to 2024", 0, 1, 1),
    ("the same, and a quarter missed in the first season", 0, 1, 0.75),
    ("no difference, but half of the whales missed in the first season, and none of the trains that we lay in", 1, 1, 0.5, 1),
    ("the same, and a quarter of the trains", 1, 1, 0.5, 0.75),
)


def before(first, last):
    """T-1778's shares day by day between two dates, hydrophone 105 alone"""
    f = pd.read_csv(HERE.parent / "oregon-pair" / "files.csv")
    f = f[(f.seconds >= pilot.WHOLE) & f.date.between(first, last)]
    v = (f.train_105 * (1 - f.knocking_105)).groupby(f.date).mean().to_numpy()
    print(f"T-1778 from {first} to {last}: {100 * v.mean():.1f}% on {len(v)} days")
    return v


def power(times=2000):
    """How often does the rule hold, before the judges? Days and files as many as in winter.csv"""
    old = before("2023-10-01", "2023-12-31"), before("2024-07-01", "2024-08-31")
    q, arms = pd.read_csv(HERE / "winter.csv"), []
    for x, y in PAIRS:
        n, m = (q[q.season == v].groupby("date").size() for v in (x, y))
        arms.append((n.to_numpy(), m[m.index < n.index[0]].to_numpy(), m[m.index > n.index[0]].to_numpy()))
    for name, a, b, kept, *trains in MADE_UP:
        held = []
        for block in (5, 10, 20):
            r, k = np.random.default_rng([521, block]), 0
            for _ in range(times):
                v = []
                for x, y, z in arms:
                    low, one, two = runs(r, old, x, a, block, kept), runs(r, old, y, b, block), runs(r, old, z, b, block)
                    w = pilot.handicap(recovered(r, (trains or [kept])[0] * FOUND), recovered(r, FOUND))
                    v.append((low.mean(), w * np.r_[one, two].mean(), w * one.mean(), w * two.mean()))
                v = 100 * np.array(v)
                k += np.isfinite(v).all() and verdict(*v.T)
            held.append(100 * k / times)
        print(f"{name}: holds in " + ", ".join(f"{h:.1f}" for h in held) + "% with runs of 5, 10 and 20 days", flush=True)


if __name__ == "__main__":
    import after
    import judges

    todo = {"files": files, "lay": pilot.lay, "pilot": pilot.tell, "power": power, "count": count, "draw": judges.draw, "answers": judges.answers, "judged": judged, "monterey": monterey, "seen": seen}
    todo |= {"lay-mended": lay_mended, "pilot-mended": lambda out: pilot.tell(out, "winter-mended-plants.csv"), "mend": mend_files, "mend-table": mend_table}
    todo |= {"rest": judges.rest, "tell-rest": lambda *a: judges.answers(*a, "key-rest.csv", REST), "draw-mended": judges.mended, "tell-mended": lambda *a: judges.answers(*a, "key-mended.csv", MENDED)}
    todo[sys.argv[1]](*[pathlib.Path(a) for a in sys.argv[2:5]], *sys.argv[5:])
