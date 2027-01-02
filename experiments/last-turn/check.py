"""T-5829, second program. Written from the text of plan.md, shares no code with score.py and does not read worlds.csv.

python3 -IB check.py DATA [WORLDS]     default 200 worlds without an answer and 100 with each share of copies, about ten minutes

Other tools on purpose: pandas for the table, scikit-learn for the ridge, moves drawn block by block, files read by hand."""

import bisect
import math
import random
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
import coda_pairs  # the list of codas on two tags, a tool of the repository


def classes(blob):
    """A pickled list of small whole numbers, read byte by byte: K is followed by the number"""
    out, i = [], 0
    while blob[i : i + 1] != b".":
        c = blob[i : i + 1]
        if c == b"K":
            out.append(blob[i + 1])
        i += {b"\x80": 2, b"\x95": 9, b"K": 2}.get(c, 1)
    return out


def table(folder):
    t = pd.read_csv(folder / "sperm-whale-dialogues.csv")
    t["line"], t["cls"] = np.arange(len(t)) + 2, classes((folder / "rhythms.p").read_bytes())
    t["tag"] = t.REC.str[:6]
    gaps = t[[f"ICI{i}" for i in range(1, 29)]].sum(axis=1)
    t["keep"] = (t.nClicks >= 3) & ((gaps - t.Duration).abs() <= 1e-3)
    q = pd.read_csv(folder / "retag.csv", low_memory=False)
    q["day"] = q.Date.str.replace("מרץ", "03").str.replace("מאי", "05").str.split("-").map(lambda x: "-".join(x[::-1]))
    t["day"] = t.tag.map(q.groupby("Tag").day.first())
    clock = t.TsTo - np.where(t.tag == "sw133a", 7446.3355, 0)
    bouts = []
    by = {k: g.sort_values("TsTo") for k, g in q.groupby("Tag")}
    for tag, now, n, first in zip(t.tag, clock, t.nClicks, t.ICI1):
        g = by[tag]
        near = g[(g.TsTo - now).abs() <= 0.05]
        near = near[(near.nClicks == n) & ((near.ICI1.fillna(0) - first).abs() <= 0.002)]
        bouts.append(near.Bout.loc[(near.TsTo - now).abs().idxmin()] if len(near) else None)
    t["bout"] = pd.Series(bouts, dtype=object)
    t = t.sort_values(["REC", "TsTo", "line"]).reset_index(drop=True)
    down, up = t.groupby("REC").bout.ffill(), t.groupby("REC").bout.bfill()
    talk = []
    for b, x, y, line in zip(t.bout, down, up, t.line):
        talk.append(b if not pd.isna(b) else "none" if pd.isna(x) and pd.isna(y) else y if pd.isna(x) else x if pd.isna(y) or x == y else f"line {line}")
    t["talk"] = t.REC + "/" + pd.Series(talk).astype(str)
    t["twice"] = t.line.isin(list(coda_pairs.second("dialogues")))
    return t[t.keep].reset_index(drop=True)


class Codas:
    """The columns that the lines need, as arrays. `size` is the log length"""

    def __init__(self, t):
        self.start, self.length = t.TsTo.to_numpy(float), t.Duration.to_numpy(float)
        self.clicks, self.cls = t.nClicks.to_numpy(int), t.cls.to_numpy(int)
        self.who, self.twice = t.Whale.to_numpy(int), t.twice.to_numpy(bool)
        self.file, self.talk, self.day = t.REC.to_numpy(str), t.talk.to_numpy(str), t.day.to_numpy(str)
        self.size = np.log(self.length)

    def copy(self):
        new = object.__new__(Codas)
        new.__dict__ = {k: v.copy() for k, v in self.__dict__.items()}
        return new


def pairs(c, where):
    """Rule 2, inside one file or one conversation. Rows: second coda, coda just before, own coda before. Groups as lists of places"""
    seen, rows, change = {}, [], np.zeros(len(c.start))
    for i in range(len(c.start)):
        own = seen.get((where[i], c.who[i]))
        if own is not None:
            change[i] = c.size[i] - c.size[own]
            j = i - 1
            if where[j] == where[i] and c.who[j] != c.who[i] and c.start[i] - c.start[j] - c.length[j] <= 10:
                rows.append((i, j, own, (where[i], c.who[j], c.who[i])))
        seen[where[i], c.who[i]] = i
    return whole(rows), change


def whole(rows):
    count = pd.Series([r[3] for r in rows]).value_counts() if rows else {}
    return [r for r in rows if count[r[3]] > 1]


def groups(rows):
    box = {}
    for k, r in enumerate(rows):
        box.setdefault(r[3], []).append(k)
    return list(box.values())


def move(boxes, n, rnd, block=4):
    """Rule 5: blocks of four from a start among 0 to 3, the codas of a block turn by 1 to 3 places"""
    place = list(range(n))
    for box in boxes:
        edge = [0] + [e for e in range(rnd.randrange(block), len(box), block) if e > 0] + [len(box)]
        for a, b in zip(edge, edge[1:]):
            if b - a > 1:
                k = rnd.randrange(1, b - a)
                for x in range(b - a):
                    place[box[a + x]] = box[a + (x - k) % (b - a)]
    return np.array(place)


def parts_by_file(c, rows):
    sizes = pd.Series([c.file[r[0]] for r in rows]).value_counts()
    order = sorted(sizes.index, key=lambda f: (sizes[f], f), reverse=True)
    load, part = [0] * 5, {}
    for f in order:
        k = load.index(min(load))
        part[f], load[k] = k, load[k] + sizes[f]
    return np.array([part[c.file[r[0]]] for r in rows])


def parts_by_day(c, rows):
    return pd.factorize(np.array([c.day[r[0]] for r in rows]))[0]


def left(x, y, part):
    """Squared error of ridge forecasts of each part from the rest"""
    out = np.zeros(len(y))
    for k in np.unique(part):
        a, b = part != k, part == k
        m, s = x[a].mean(0), x[a].std(0)
        s[s < 1e-7] = 1
        fit = Ridge(alpha=1.0, solver="cholesky").fit((x[a] - m) / s, y[a])
        out[b] = (y[b] - fit.predict((x[b] - m) / s)) ** 2
    return out.sum()


def columns(c, change, at):
    return np.column_stack([np.eye(18)[c.cls[at]], c.clicks[at], c.size[at], np.log(c.length[at] / (c.clicks[at] - 1)), change[at]])


def gain(c, rows, change, part, rnd, moves):
    two, other, own = (np.array([r[k] for r in rows]) for k in range(3))
    y = c.size[two] - c.size[own]
    mine, theirs = columns(c, change, own), columns(c, change, other)
    base, spread = left(mine, y, part), ((y - y.mean()) ** 2).sum()
    boxes = groups(rows)
    real = (base - left(np.hstack([mine, theirs]), y, part)) / spread
    drawn = [(base - left(np.hstack([mine, theirs[move(boxes, len(rows), rnd)]]), y, part)) / spread for _ in range(moves)]
    return len(rows), real, np.mean(drawn), (real - np.mean(drawn)) / np.std(drawn, ddof=1)


def nearness(c, rows, rnd, moves, cap=0.2):
    two, other = (np.array([r[k] for r in rows]) for k in range(2))
    boxes, far = groups(rows), lambda at: np.minimum(abs(c.size[two] - c.size[other[at]]), cap).mean()
    drawn = [far(move(boxes, len(rows), rnd)) for _ in range(moves)]
    real = far(np.arange(len(rows)))
    return len(rows), real, np.mean(drawn), (np.mean(drawn) - real) / np.std(drawn, ddof=1)


def lines(c, rnd, moves, wanted):
    out = {}
    by_file, change = pairs(c, c.file)
    close = lambda rows: whole([r for r in rows if 0 <= c.start[r[0]] - c.start[r[1]] - c.length[r[1]] <= 2])
    if "published" in wanted:
        out["published"] = gain(c, by_file, change, parts_by_file(c, by_file), rnd, moves)
    if "quick published" in wanted:
        some = close(by_file)
        out["quick published"] = gain(c, some, change, parts_by_file(c, some), rnd, moves)
    rows, change = pairs(c, c.talk)
    if "renamed" in wanted:
        out["renamed"] = gain(c, rows, change, parts_by_file(c, rows), rnd, moves)
    rows = whole([r for r in rows if not c.twice[r[0]]])
    if "repaired" in wanted:
        out["repaired"] = gain(c, rows, change, parts_by_day(c, rows), rnd, moves)
    if "without" in wanted:
        some = [r for r in rows if c.day[r[0]] != "2015-03-02"]
        out["without"] = gain(c, some, change, parts_by_day(c, some), rnd, moves)
    if "quick repaired" in wanted:
        some = close(rows)
        out["quick repaired"] = gain(c, some, change, parts_by_day(c, some), rnd, moves)
    if "nearness" in wanted:
        out["nearness"] = nearness(c, rows, rnd, moves)
    return out


def made_up(c, rnd, copies):
    """A world without an answer, then a share of copies. Conversations stand in one piece because the table is sorted by file and time"""
    c = c.copy()
    talks = {}
    for i, k in enumerate(c.talk):
        talks.setdefault(k, []).append(i)
    for at in talks.values():
        at = np.array(at)
        if rnd.random() < 0.5:
            end = c.start[at] + c.length[at]
            turned = c.start[at].min() + end.max() - end
            order = np.argsort(turned, kind="stable")
            for name in ("length", "clicks", "cls", "who", "twice", "size"):
                getattr(c, name)[at] = getattr(c, name)[at][order]
            c.start[at] = turned[order]
        boxes = [list(np.flatnonzero(c.who[at] == w)) for w in np.unique(c.who[at])]
        place = move(boxes, len(at), rnd)
        for name in ("length", "clicks", "cls", "size"):
            getattr(c, name)[at] = getattr(c, name)[at][place]
        for a, b in zip(at, at[1:]):
            if copies and c.who[a] != c.who[b] and 0 <= c.start[b] - c.start[a] - c.length[a] <= 10 and rnd.random() < copies:
                c.clicks[b], c.cls[b], c.size[b] = c.clicks[a], c.cls[a], c.size[a] + rnd.gauss(0, 0.04)
                c.length[b] = math.exp(c.size[b])
    return c


def main(folder, count=200):
    c, rnd = Codas(table(Path(folder))), random.Random(5829)
    six = ["published", "quick published", "renamed", "repaired", "without", "quick repaired"]
    print(f"{len(c.start)} codas")
    real = lines(c, rnd, 1000, six + ["nearness"])
    none = [lines(made_up(c, rnd, 0), rnd, 60, six + ["nearness"]) for _ in range(count)]
    p = {}
    for name, (n, value, mean, height) in real.items():
        above = sorted(w[name][3] for w in none)
        p[name] = (1 + len(above) - bisect.bisect_left(above, height)) / (1 + len(above))
        print(f"{name}: {n} pairs, {value:+.10f}, after the local move {mean:+.4f}, height {height:+.2f}, as high in {p[name]:.3f} of {count} worlds without an answer", flush=True)
    low, high = 0.03, 0.07
    first = "the gain holds" if max(p["renamed"], p["repaired"]) <= low and p["without"] <= 0.2 else "no excess detected" if min(p["renamed"], p["repaired"]) > high else "undecided"
    print("READING:", first, "·", "the quick gain holds" if p["quick repaired"] <= low else "no quick excess detected" if p["quick repaired"] > high else "quick undecided")
    for share in (0.05, 0.1, 0.15, 0.2):
        h = [lines(made_up(c, rnd, share), rnd, 99, ["nearness"])["nearness"][3] for _ in range(100)]
        print(f"copies in {share:.0%} of codas: nearer than the real table in {np.mean(np.array(h) > real['nearness'][3]):.0%} of 100 worlds, height 2.5% {np.quantile(h, .025):.2f}, middle {np.median(h):.2f}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], *map(int, sys.argv[2:3]))
