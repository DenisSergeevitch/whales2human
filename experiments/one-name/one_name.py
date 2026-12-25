"""Does a caller number stand for one whale, and does T-1752 stand without that assumption?
Plan: experiments/one-name/plan.md

  python3 -I one_name.py counts S01 S19A          structure only, no kinds of coda compared
  python3 -I one_name.py synth  S01 S19A [N]      made-up whales on the real timetable
  python3 -I one_name.py score  S01 S19A          the one real score

S01 is sperm-whale-dialogues.csv, S19A is dswp-2014-2016-retagged-maor-2025.csv. Needs NumPy.
"""
import csv, hashlib, itertools, pathlib, statistics as st, sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from agreement_scale import load, plant            # noqa: E402  loader and kinds of T-1560, used by T-1752
from joint_switch import Steps, together           # noqa: E402  the test of T-1752, unchanged

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DAY = "sw061"            # 2 March 2015
LEAD = .089              # correlation T-1752 found on its twelve other dates
LIMIT = .04              # one-sided; .05 gave 7.5% false alarms on made-up whales with real habits
RUNS, BOOT = 2000, 4000


# ---------- the two ways to read a name ----------
def table(path):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA, "other version of the table"
    out = []
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        n = int(float(r["nClicks"]))
        p = [float(r[f"IPI{k}"] or 0) for k in range(1, min(n, 40) + 1)]
        p = [x for x in p if 1 < x < 10]            # 65535 and zeros are missing values
        out.append(dict(tag=r["Tag"].lower(), rec=r["REC"], bout=int(float(r["Bout"])), who=r["Whale"], t=float(r["TsTo"]), n=n,
                        ipi=st.median(p) if len(p) >= 3 else None))
    return out


def read(s01, s19a):
    """T-1752's calls. `rec` is its episode (the file name), `talk` the conversation from the column Bout of S19A."""
    rows, marks = load(s01), table(s19a)
    by, span = defaultdict(list), {}
    for m in marks:
        by[m["tag"]].append(m)
        a, b = span.get((m["tag"], m["bout"]), (m["t"], m["t"]))
        span[m["tag"], m["bout"]] = min(a, m["t"]), max(b, m["t"])
    lost = 0
    for r in rows:
        near = [m for m in by[r["tag"]] if abs(m["t"] - r["t"]) < .002]
        if near:
            m = min(near, key=lambda m: (m["n"] != len(r["gaps"]) + 1, m["who"] != r["who"]))
            assert m["who"] == r["who"]
            r["talk"] = m["bout"]
        else:                                       # 78 calls are in S01 only: the conversation nearest in time
            lost += 1
            r["talk"] = min((max(a - r["t"], r["t"] - b, 0), k) for (t, k), (a, b) in span.items() if t == r["tag"])[1]
        r["file_name"] = r["rec"]
    return rows, marks, lost


def by_talk(rows):
    return [dict(r, rec=f'{r["file_name"]}:{r["talk"]}') for r in rows]


def by_file(rows):
    return [dict(r, rec=r["file_name"]) for r in rows]


def false_cuts(rows, rng):
    """As many cuts as there are real ones, at other moments: the cut times of a file are turned around inside it."""
    out = by_file(rows)
    files = defaultdict(list)
    for r in out:
        files[r["file_name"]].append(r)
    for f, L in files.items():
        L.sort(key=lambda r: r["t"])
        cuts = [i for i in range(1, len(L)) if L[i]["talk"] != L[i - 1]["talk"]]
        if not cuts:
            continue
        s = rng.integers(3, len(L) - 3)
        new = {(c + s) % len(L) for c in cuts}
        k = 0
        for i, r in enumerate(L):
            k += i in new
            r["rec"] = f"{f}:{k}"
    return out


# ---------- the test of T-1752, read for one date ----------
class Test:
    def __init__(self, rows, runs):
        self.rows, self.s, self.runs = rows, Steps(rows), runs
        i = self.s.pairs[0]
        self.talk = np.array([rows[k]["rec"] for k in self.s.a[i]])
        self.on = self.s.date == DAY

    def no_swap(self, code):
        """Pairs left when joint changes that wrong credits could make are taken out: both voices arrive at one kind,
        or one takes up the kind that the other has just left."""
        i, j = self.s.pairs
        a, b, c, d = code[self.s.a[i]], code[self.s.b[i]], code[self.s.a[j]], code[self.s.b[j]]
        return ~((a != b) & (c != d) & ((b == d) | (b == c) | (d == a)))

    def __call__(self, kinds, rng):
        s = self.s
        code = np.unique(kinds, return_inverse=True)[1]
        z = s.score(code, True)
        parts = {"day": self.on, "rest": ~self.on, "all": np.ones(len(z), bool)}
        null, strict = [], []
        for _ in range(self.runs):
            c = s.rotated(code, rng)
            q = s.score(c, True)
            null.append([q[m].mean() for m in parts.values()])
            strict.append(q[self.on & self.no_swap(c)].mean())
        null, strict = np.array(null), np.array(strict)
        clean = z[self.on & self.no_swap(code)].mean()
        out = {"strict": dict(x=clean, null=strict.mean(), p=(1 + (strict >= clean - 1e-12).sum()) / (self.runs + 1))}
        for k, (name, m) in enumerate(parts.items()):
            x = z[m].mean()
            g = defaultdict(list)
            for v, t in zip(z[m], self.talk[m]):
                g[t].append(v)
            S, N = np.array([sum(v) for v in g.values()]), np.array([len(v) for v in g.values()])
            j = np.random.default_rng(3).integers(0, len(S), (BOOT, len(S)))
            b = S[j].sum(1) / N[j].sum(1)
            out[name] = dict(x=x, null=null[:, k].mean(), p=(1 + (null[:, k] >= x - 1e-12).sum()) / (self.runs + 1),
                             lo=np.quantile(b, .025), hi=np.quantile(b, .975), pairs=int(m.sum()), talks=len(S), shares=N, sums=S, names=list(g))
        return out


def verdict(r):
    d = r["day"]
    if d["p"] < LIMIT and d["x"] - d["null"] >= LEAD / 2:
        return "names hid it"
    if d["p"] >= LIMIT and d["hi"] - d["null"] < LEAD:
        return "names are not the reason"
    return "undecided"


# ---------- made-up whales ----------
def voices_of(rows):
    v = defaultdict(list)
    for i, r in enumerate(rows):
        v[r["rec"], r["who"]].append(i)
    return {k: sorted(x, key=lambda i: rows[i]["t"]) for k, x in v.items()}


def borrowed(rows, rng, share=0.):
    """Every voice takes a stretch of kinds from a voice of another conversation: real habits, no link.
    With `share`, a change of one voice makes the others of the conversation change at their next call."""
    V = voices_of(rows)
    pool = [(k, [rows[i]["kind"] for i in v]) for k, v in V.items()]
    out = [None] * len(rows)
    for k, v in V.items():
        q = []
        while len(q) < len(v):
            (e, _), d = pool[rng.integers(len(pool))]
            if e == k[0]:
                continue
            q += d[rng.integers(0, len(d)):]
        for i, x in zip(v, q):
            out[i] = x
    if share:
        due, last, who = set(), {}, defaultdict(set)
        for e, w in V:
            who[e].add(w)
        shift = {}
        kinds = [r["kind"] for r in rows]
        for i in sorted(range(len(rows)), key=lambda i: (rows[i]["rec"], rows[i]["t"])):
            v = rows[i]["rec"], rows[i]["who"]
            called = v in due
            k = shift.get(v, {}).get(out[i], out[i])
            if called and k == last.get(v):         # moves on to another kind and keeps it in place of the old one
                new = k
                while new == k:
                    new = kinds[rng.integers(len(kinds))]
                shift[v] = {out[i]: new}
                k = new
            elif v in last and k != last[v] and not called and rng.random() < share:
                due |= {(v[0], w) for w in who[v[0]] if w != v[1]}
            due.discard(v)
            out[i] = last[v] = k
    return out


def crossed(rows, kinds, rng, share):
    """Artefact: in a share of overlapping pairs of calls the two are credited the wrong way round."""
    out = list(kinds)
    e = defaultdict(list)
    for i, r in enumerate(rows):
        e[r["rec"]].append(i)
    for L in e.values():
        L.sort(key=lambda i: rows[i]["t"])
        for i, j in zip(L, L[1:]):
            if rows[i]["who"] != rows[j]["who"] and rows[j]["t"] < rows[i]["t"] + sum(rows[i]["gaps"]) and rng.random() < share:
                out[i], out[j] = out[j], out[i]
    return out


WORLDS = {
    "no link, real habits": lambda R, g: borrowed(R, g),
    "no link, one mix of kinds in a conversation": lambda R, g: plant(R, g, own=.7, day=.3, episode=.6),
    "no link, a mix that changes every 60 s": lambda R, g: plant(R, g, own=.7, day=.3, episode=.8, mood=60),
    "no link, 5% of overlapping pairs credited crosswise": lambda R, g: crossed(R, borrowed(R, g), g, .05),
    "no link, 20% of overlapping pairs credited crosswise": lambda R, g: crossed(R, borrowed(R, g), g, .20),
    "10% of changes shared": lambda R, g: together(R, g, .1),
    "13% of changes shared": lambda R, g: together(R, g, .13),
    "20% of changes shared": lambda R, g: together(R, g, .2),
    "40% of changes shared": lambda R, g: together(R, g, .4),
    "real habits, 30% of changes shared": lambda R, g: borrowed(R, g, .3),
    "real habits, 60% of changes shared": lambda R, g: borrowed(R, g, .6),
}


def synth(rows, n, only=None):
    """Kinds are made up inside conversations and then read both ways, by conversation and by file name."""
    T, F = by_talk(rows), by_file(rows)
    new, old = Test(T, 400), Test(F, 100)
    print(f"{n} made-up tables of each sort. 2 March 2015 only. Median correlation, share found (2 March p < .04, else .05), planned verdicts")
    for name, make in WORLDS.items():
        if only and only not in name:
            continue
        a, b, v = [], [], Counter()
        for k in range(n):
            g = np.random.default_rng([len(name), ord(name[0]), k])
            kinds = make(T, g)
            x, y = new(kinds, g), old(kinds, g)
            a.append((x["day"]["x"] - x["day"]["null"], x["day"]["p"] < LIMIT, x["rest"]["x"], x["all"]["p"] < .05))
            b.append((y["day"]["x"] - y["day"]["null"], y["day"]["p"] < .05, y["all"]["p"] < .05))
            v[verdict(x)] += 1
            v["found, and also without swap-like changes"] += int(x["day"]["p"] < LIMIT and x["strict"]["p"] < .05)
        a, b = np.array(a), np.array(b)
        print(f"{name:55s} by conversation {np.median(a[:, 0]):+.3f} found {a[:, 1].mean():4.0%} (all dates {a[:, 3].mean():4.0%}, other dates {np.median(a[:, 2]):+.3f}) | "
              f"by file name {np.median(b[:, 0]):+.3f} found {b[:, 1].mean():4.0%} (all {b[:, 2].mean():4.0%}) | {dict(v)}", flush=True)


# ---------- what a number means ----------
def numbering(marks):
    talks = defaultdict(lambda: defaultdict(list))
    for m in marks:
        talks[m["tag"], m["rec"], m["bout"]][int(m["who"])].append(m)
    pooled = {k: v for k, v in talks.items() if k[1] == "sw061b00"}
    for title, T in (("sw061b00, 37 conversations under one file name", pooled), ("all other files", {k: v for k, v in talks.items() if k not in pooled})):
        gapless = first = pairs = several = 0
        for v in T.values():
            o = sorted(w for w in v if w != 1)
            gapless += o == list(range(2, 2 + len(o)))
            several += len(o) > 1
            for a, b in itertools.combinations(o, 2):
                pairs += 1
                first += min(m["t"] for m in v[a]) <= min(m["t"] for m in v[b])
        print(f"{title}: {len(T)} conversations; numbers of the other whales run 2, 3, ... without a gap in {gapless}; "
              f"in {several} with two or more, the lower number starts first in {first} of {pairs} pairs")
    return talks


def same_number(marks, rng):
    """Pulse interval of a number in one conversation against the next one of the same tag: same number or another?"""
    talks = defaultdict(lambda: defaultdict(list))
    ends = {}
    for m in marks:
        if m["ipi"]:
            talks[m["tag"], m["bout"]][int(m["who"])].append(m["ipi"])
        a, b = ends.get((m["tag"], m["bout"]), (m["t"], m["t"]))
        ends[m["tag"], m["bout"]] = min(a, m["t"]), max(b, m["t"])
    cells = {k: {w: st.median(x) for w, x in v.items() if len(x) >= 3} for k, v in talks.items()}
    out = []
    for (tag, k), v in cells.items():
        for (t2, k2), u in cells.items():
            if t2 != tag or k2 <= k:
                continue
            pause = ends[t2, k2][0] - ends[tag, k][1]
            for a in v:
                for b in u:
                    out.append((tag, pause, a, b, abs(v[a] - u[b])))
    return out


def show_same(marks):
    P = same_number(marks, None)
    print("Pulse interval of one number in two conversations of a tag, medians of at least 3 codas; share within 0.10 ms")
    for name, tags in (("sw061b", {"sw061b"}), ("other tags", {p[0] for p in P} - {"sw061b"})):
        for lo, hi, lab in ((-1e9, 30, "pause under 30 s"), (30, 1e9, "pause over 30 s")):
            q = [p for p in P if p[0] in tags and lo <= p[1] < hi]
            row = {"wearer with herself": [p for p in q if p[2] == p[3] == 1], "same other number": [p for p in q if p[2] == p[3] != 1],
                   "different other numbers": [p for p in q if 1 != p[2] != p[3] != 1]}
            print(f"  {name}, {lab}: " + "; ".join(f"{k} {sum(p[4] <= .1 for p in v)}/{len(v)}, median {st.median(p[4] for p in v):.2f} ms" if v else f"{k} none" for k, v in row.items()))


def counts(rows, marks, lost):
    print(f"{len(rows)} calls of T-1752, {lost} not in S19A and placed by time")
    numbering(marks)
    n = defaultdict(set)
    for r in rows:
        n[r["file_name"]].add(r["talk"])
    print("files that hold several conversations:", {f: len(v) for f, v in sorted(n.items()) if len(v) > 1})
    for name, R in (("by file name", by_file(rows)), ("by conversation", by_talk(rows))):
        t = Test(R, 1)
        print(f"{name}: {len(t.s.voices)} voices, {len(t.s.a)} steps, {len(t.on)} pairs, {t.on.sum()} on 2 March 2015 in {len(set(t.talk[t.on]))} units, "
              f"largest {[(str(k), v) for k, v in Counter(t.talk[t.on]).most_common(3)]}; by date { {str(k): v for k, v in t.s.n.items()} }")
    t = Test(by_file(rows), 1)
    cross = np.array([rows[i]["talk"] != rows[j]["talk"] for i, j in zip(t.s.a, t.s.b)])
    i, j = t.s.pairs
    print(f"by file name, steps that run from one conversation into another: {cross.sum()} of {len(cross)}; pairs with such a step {(cross[i] | cross[j]).sum()} of {len(i)}")


def line(name, d):
    return f'{name:28s} {d["pairs"]:5d} pairs in {d["talks"]:3d} units, correlation {d["x"]:+.3f} [{d["lo"]:+.3f}, {d["hi"]:+.3f}], after rotation {d["null"]:+.3f}, p {d["p"]:.4f}'


def score(rows, marks):
    show_same(marks)
    kinds = [r["kind"] for r in rows]
    old = Test(by_file(rows), RUNS)(kinds, np.random.default_rng(1))
    new = Test(by_talk(rows), RUNS)(kinds, np.random.default_rng(1))
    for name, r in (("by file name, as T-1752", old), ("by conversation", new)):
        print(name)
        for k, lab in (("all", "all dates"), ("day", "2 March 2015"), ("rest", "other dates")):
            print("  " + line(lab, r[k]))
    q = new["strict"]
    print(f'  2 March 2015 without joint changes that wrong credits could make: {q["x"]:+.3f}, after rotation {q["null"]:+.3f}, p {q["p"]:.4f}')
    print("VERDICT for 2 March 2015:", verdict(new))
    print("T-1752 planned test, all dates, by conversation:", "joint change found" if new["all"]["p"] < .05 else "not shown")
    d = new["day"]
    print("2 March by conversation, pairs and mean:", ", ".join(f"{n.split(':')[1]} {k} {s / k:+.2f}" for n, k, s in sorted(zip(d["names"], d["shares"], d["sums"]), key=lambda x: int(x[0].split(":")[1]))))
    loo = [(d["sums"].sum() - s) / (d["shares"].sum() - k) for k, s in zip(d["shares"], d["sums"])]
    print(f"leaving out one conversation: {min(loo):+.3f} to {max(loo):+.3f}")
    fake = []
    for k in range(200):
        g = np.random.default_rng([9, k])
        t = Test(false_cuts(rows, g), 1)
        z = t.s.score(np.unique(kinds, return_inverse=True)[1], True)
        fake.append((z[t.on].mean(), t.on.sum()))
    fake = np.array(fake)
    print(f'control, as many cuts at other moments (200 draws): correlation {fake[:, 0].mean():+.3f}, 95% {np.quantile(fake[:, 0], .025):+.3f} to {np.quantile(fake[:, 0], .975):+.3f}, '
          f'pairs {np.median(fake[:, 1]):.0f}; at or above the real cuts {(fake[:, 0] >= d["x"]).sum()}')


def main():
    mode, s01, s19a = sys.argv[1:4]
    rows, marks, lost = read(s01, s19a)
    if mode == "counts":
        counts(rows, marks, lost)
    elif mode == "synth":
        synth(rows, int(sys.argv[4]) if len(sys.argv) > 4 else 100, sys.argv[5] if len(sys.argv) > 5 else None)
    elif mode == "score":
        score(rows, marks)


if __name__ == "__main__":
    main()
