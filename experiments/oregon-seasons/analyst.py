"""Does the rule of T-1778 for one hydrophone agree with a person? Ferguson, Clayton and Sakai (2023) marked April 2018 on the same hydrophone. The plan is analyst.md

python3 analyst.py files SUPPLEMENT.csv ARCHIVE.csv     analyst.csv: every file with a mark of theirs and 900 that they marked "Vocalizations Absent". ARCHIVE.csv as for days.py
python3 fetch.py analyst.csv RAW && python3 measure.py run analyst.csv RAW OUT && python3 measure.py table analyst.csv OUT
python3 analyst.py tell                                 the count, once, from analyst-files.csv
python3 analyst.py draw RAW OUT BLIND                   pictures for two judges: files where the rule hears a sperm whale and the person marked none, among others. The key goes to OUT/analyst-key.csv
python3 analyst.py judged OUT A.csv B.csv               what the two say
"""

import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

from fetch import outside, pinned, same, save

HERE = pathlib.Path(__file__).resolve().parent
SHA256 = "b606276be5a0213b1a32fe4b35067ba0d98a836ee9e542156f700c549cd247d5"  # https://ndownloader.figshare.com/files/39253103, supplement 1 of doi 10.3389/fmars.2023.1025464, CC BY 4.0
NOTHING, WHOLE = 900, 290  # files marked "Vocalizations Absent" that are drawn, seconds
LABELS = {  # the rest: dolphins, alone or with a humpback or fin whale
    "Sperm Whale": "sperm whale",
    "Delphinid species & Sperm Whale": "sperm whale",
    "Vocalizations Absent": "nothing",
    "Ship": "ship",
    "Fin Whale": "humpback or fin whale",
    "Humpback Whale": "humpback or fin whale",
}


def files(supplement, archive):
    if hashlib.sha256(supplement.read_bytes()).hexdigest() != SHA256:
        raise SystemExit("not the supplement that we read")
    a = pd.read_csv(supplement, low_memory=False)
    a = a[a.HYDBBA == 105]
    a = a.assign(at=pd.to_datetime(a.Date + " " + a.Time), label=a.Species.map(LABELS).fillna("dolphins"), calls=a.Call_Count, alone=(a.NumSpecies == 1).astype(int))[["at", "label", "calls", "alone"]]
    f = pd.read_csv(archive, dtype={"time": str})
    f = f[(f.mb >= 30) & f.file.str.startswith("OO-HYEA1--YDH") & f.time.fillna("").str.match(r"\d\d:\d[05]:00")]
    f = f.assign(at=pd.to_datetime(f.date + " " + f.time)).drop_duplicates("at", keep="last")
    q = a.merge(f, on="at").sort_values("at")
    print(f"{len(a)} files of the supplement, {len(q)} of them listed with 30 MB or more on a five-minute mark:", q.label.value_counts().to_dict())
    some = pd.concat([q[q.label != "nothing"], q[q.label == "nothing"].sample(NOTHING, random_state=2018)]).sort_values("at")
    some = some.assign(season="April 2018", stands_for=np.where(some.label == "nothing", (q.label == "nothing").sum() / NOTHING, 1))
    save(some[["season", "date", "time", "file", "label", "calls", "alone", "stands_for"]], "analyst.csv")
    print(len(some), "files,", round(some.mb.sum() / 1000), "GB")


def both():
    """The person's mark and the rule's answer, file by file. What the rule says of a file under 290 s is not known"""
    a, m = pd.read_csv(HERE / "analyst.csv"), pd.read_csv(HERE / "analyst-files.csv")
    assert len(a) == len(m) and (a.date == m.date).all() and (a.time == m.time).all()
    q = pd.concat([a, m.drop(columns=["season", "date", "time"])], axis=1)
    known = q.seconds >= WHOLE
    return q.assign(known=known, yes=q.train * (1 - q.knocks) * known)


def verdict(hits, unknown, held):
    """Open if the files that we do not know could turn it"""
    ends = {bool(held(hits)), bool(held(hits + unknown))}
    return "open" if len(ends) == 2 else "held" if ends == {True} else "not held"


def tell():
    n = dict(list(both().groupby("label")))
    r = np.random.default_rng(418)
    for name in ("sperm whale", "dolphins", "humpback or fin whale", "ship", "nothing"):
        g = n[name]
        d = g[g.known].groupby("date").yes.agg(["sum", "size"]).to_numpy()
        i = r.integers(len(d), size=(4000, len(d)))
        low, high = np.percentile(100 * d[i, 0].sum(1) / d[i, 1].sum(1), (2.5, 97.5))
        print(
            f"the person marked {name}: the rule hears a sperm whale in {g.yes.sum()} of {len(g)} files, {100 * g.yes.sum() / g.known.sum():.1f}% ({low:.1f} to {high:.1f} if the days are drawn again), "
            f"every day alike {100 * (d[:, 0] / d[:, 1]).mean():.1f}%. On {(d[:, 0] > 0).sum()} of {len(d)} days. Under {WHOLE} s: {(~g.known).sum()}. A train, but the station knocks: {int((g.train * g.knocks).sum())}"
        )
    g = n["nothing"]
    every, drawn = round(g.stands_for.sum()), len(g)
    most = next(k for k in range(g.yes.sum(), every) if hypergeom.cdf(g.yes.sum(), every, k + 1, drawn) <= 0.05)
    print(f"files marked with nothing: the rule hears a sperm whale in at most {most} of all {every:,}, {100 * most / every:.2f}% (one-sided 95% limit)")
    for title, name, held in (
        ("at most 2% of the files with nothing, by this limit", "nothing", lambda k: hypergeom.cdf(k, every, int(0.02 * every) + 1, drawn) <= 0.05),
        ("at most 17 of the 175 with dolphins", "dolphins", lambda k: k <= 17),
        ("151 or more of the 215 with sperm whales", "sperm whale", lambda k: k >= 151),
    ):
        print(f"THE PLAN, {title}:", verdict(n[name].yes.sum(), (~n[name].known).sum(), held))
    s = n["sperm whale"][n["sperm whale"].known]
    one, two, rest = s[s.alone == 1], s[s.alone == 0], s[s.date != "2018-04-16"]
    third = pd.qcut(one.calls, 3, labels=False)
    print("sperm whales alone, by the number of clicks in the person's table:", ", ".join(f"{one.calls[third == k].min():.0f} to {one.calls[third == k].max():.0f} clicks {one.yes[third == k].sum()} of {(third == k).sum()}" for k in range(3)))
    print(f"with dolphins: {two.yes.sum()} of {len(two)}. Without 16 April, the day with most files: {rest.yes.sum()} of {len(rest)}")
    hits = pd.Series({k: (g.yes * g.stands_for).sum() for k, g in n.items()})
    print(f"weighted to all files of the table: of 100 in which the rule hears a sperm whale the person marked one in about {100 * hits['sperm whale'] / hits.sum():.0f}")


def draw(raw, out, blind):
    import judges
    import pilot

    q = both()
    r = np.random.default_rng(2018)
    take = lambda g, n: g.sample(min(n, len(g)), random_state=int(r.integers(1 << 30)))  # noqa: E731
    some = pd.concat([take(q[(q.yes == 1) & (q.label != "sperm whale")], 20), take(q[(q.yes == 1) & (q.label == "sperm whale")], 10), take(q[(q.trains + q.knocks == 0) & q.known & (q.label == "nothing")], 10)])
    some = some.sample(frac=1, random_state=int(r.integers(1 << 30))).reset_index(drop=True)
    pins, out, blind = pinned(HERE / "analyst.csv"), outside(out), outside(blind)
    blind.mkdir(parents=True)
    for n, s in enumerate(some.itertuples(), 1):
        x, _ = pilot.read(same(raw / s.file.replace(":", ""), pins[s.file]))
        judges.picture(x, *judges.shown(x, s, out), blind / f"{n:02d}.png")
    some.assign(number=range(1, len(some) + 1))[["number", "date", "time", "label", "yes"]].to_csv(out / "analyst-key.csv", index=False)
    print(len(some), "pictures")


def judged(out, a, b):
    import judges

    key = pd.read_csv(out / "analyst-key.csv")
    A, B = (pd.read_csv(f).set_index("number").answer.str.strip() for f in (a, b))
    assert all(set(v.index) == set(key.number) and v.index.is_unique and v.isin(judges.ANSWERS).all() for v in (A, B)), "an answer is missing"
    key = key.assign(a=key.number.map(A), b=key.number.map(B))
    save(key, "analyst-judged.csv")
    kind = np.where(key.yes == 0, "neither", np.where(key.label == "sperm whale", "rule and person", "only the rule"))
    print("called sperm whale by both judges\n" + ((key.a == judges.ANSWERS[0]) & (key.b == judges.ANSWERS[0])).groupby(kind).agg(["sum", "size"]).to_string())


if __name__ == "__main__":
    {"files": files, "tell": tell, "draw": draw, "judged": judged}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:]))
