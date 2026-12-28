#!/usr/bin/env python3
"""A second program for the own-pace plan, written from the words of plan.md alone.

The first program, its power table and its score were not opened. Only read_clicks, read_photos and
join of ../photo-names/names.py are reused, because the plan says the naming is that program unchanged.
Lines marked OPEN are places where the plan's words allow another reading.

Needs numpy and openpyxl. Usage (run with -I):
  second.py IPI_dataset.xlsx PHOTOGRAPHS.xlsx S19A.csv clall.txt
"""
import collections, csv, datetime as dt, importlib.util, pathlib, sys
import numpy as np

sys.dont_write_bytecode = True                 # leave no files beside names.py

BETWEEN = {"boat": 0.122, "tag": 0.066}       # step 4: spread between whale-days
WITHIN = {"boat": 0.202, "tag": 0.066}        # step 4: spread between dives
YEAR = {106: 2014, 114: 2014, 119: 2014, 103: 2016, 115: 2016, 133: 2016, 134: 2016}
CLEAN = {"sw16_134a": "sw16_134ad"}           # 13 May 2016, letter a: the clean list
DEALS, STUDIES = 9999, 8000
SHARES = np.round(np.arange(0, 1.001, 0.05), 2)

Day = collections.namedtuple("Day", "kind group whale date family pace n")


def pace(t):
    """step 1: middle log gap, over gaps that stand beside a gap of nearly the same length"""
    t = np.sort(np.asarray(t, float))
    t = t[np.r_[True, np.diff(t) > 0.020]]                       # OPEN: the one before, kept or not
    g = np.diff(t)
    if len(g) < 2:
        return np.nan
    near = np.abs(np.diff(g))
    left = np.r_[False, near <= 0.12 * g[1:]]                    # OPEN: the neighbour may be any gap
    right = np.r_[near <= 0.12 * g[:-1], False]
    x = g[(g >= 0.3) & (g <= 1.5) & (left | right)]
    return float(np.median(np.log(x))) if len(x) >= 15 else np.nan   # OPEN: 15 counted after the filter


def dives(t):
    """step 2: runs of 500 clicks or more without 300 s of silence"""
    t = np.sort(np.asarray(t, float))
    return [r for r in np.split(t, np.flatnonzero(np.diff(t) >= 300) + 1) if len(r) >= 500]


def boat_days(names, ipi, pix):
    clicks = names.read_clicks(ipi)
    named, _ = names.join(clicks, names.read_photos(pix))
    d = collections.defaultdict(list)
    for k, (whale, date, _) in named.items():
        p = pace(clicks[k][:, 0])
        if np.isfinite(p):
            d[(k[0], whale, date)].append(p)
    return [Day("boat", (s, date.year), w, date, s, np.mean(p), len(p)) for (s, w, date), p in d.items()]


def tag_days(retag, clall):
    idn, unit = collections.defaultdict(collections.Counter), {}
    with open(retag, newline="") as f:
        for r in csv.DictReader(f):
            if float(r["Focal"] or 0) != 0:
                idn[r["Tag"]][r["IDN"]] += 1
                unit[r["Tag"]] = r["Unit"]
    want = {}
    for tag, c in idn.items():
        whale, doy = c.most_common(1)[0][0], int(tag[2:5])
        if whale != "9999":
            y = YEAR.get(doy, 2015)
            full = f"sw{y % 100}_{tag[2:]}"
            want[CLEAN.get(full, full)] = (whale, dt.date(y, 1, 1) + dt.timedelta(doy - 1), unit[tag])
    times = {k: [] for k in want}
    with open(clall) as f:
        next(f)
        for line in f:
            _, s, tag, _ = line.split()
            if (tag := tag.strip('"')) in times:
                times[tag].append(float(s))
    out = []
    for k, (whale, date, fam) in want.items():
        p = [x for x in map(pace, dives(times[k])) if np.isfinite(x)]
        if p:
            out.append(Day("tag", "tags", whale, date, fam, np.mean(p), len(p)))
    return out


def blocks(labels):
    return [np.array([i for i, x in enumerate(labels) if x == g]) for g in sorted(set(labels), key=str)]


def standard(x, groups):
    """step 3: mean 0 and spread 1 inside each group; x may hold many studies as rows"""
    z = np.zeros_like(x, float)
    for i in groups:
        v = x[..., i] - x[..., i].mean(-1, keepdims=True)
        s = v.std(-1, keepdims=True)                             # OPEN: n or n - 1 below the line
        z[..., i] = np.divide(v, s, out=np.zeros_like(v), where=s > 1e-12)   # OPEN: a group of one gives 0
    return z


def deal(rng, who, groups, k=DEALS):
    """step 5: names dealt among the whale-days of each group; row 0 holds the true names"""
    out = np.tile(who, (k + 1, 1))
    for i in groups:
        out[1:, i] = rng.permuted(np.tile(who[i], (k, 1)), axis=1)
    return out


class Study:
    def __init__(self, days):
        self.days = days
        self.kind = np.array([d.kind for d in days])
        self.n = np.array([d.n for d in days])
        self.who = np.unique([d.whale for d in days], return_inverse=True)[1]
        self.date = np.array([d.date.toordinal() for d in days])
        self.year = np.array([d.date.year for d in days])
        self.groups = blocks([d.group for d in days])
        b, w = (np.array([s[k] for k in self.kind]) for s in (BETWEEN, WITHIN))
        self.b, self.e = b, w / np.sqrt(self.n)
        self.rel = b**2 / (b**2 + self.e**2)                     # reliability of a mean of n dives
        self.z = standard(np.array([d.pace for d in days]), self.groups)
        i, j = np.triu_indices(len(days), 1)
        k = self.date[i] != self.date[j]
        self.i, self.j = i[k], j[k]
        self.w = np.sqrt(self.rel[self.i] * self.rel[self.j])

    def score(self, z, who, keep=None):
        """step 4, for one row of names per result"""
        k = np.ones(len(self.i), bool) if keep is None else keep
        i, j, w = self.i[k], self.j[k], self.w[k]
        same = who[..., i] == who[..., j]
        v = w * z[i] * z[j]
        a, b = same @ w, (~same) @ w
        with np.errstate(invalid="ignore", divide="ignore"):
            return (same @ v) / a - ((~same) @ v) / b

    def test(self, deals, z=None, keep=None):
        s = self.score(self.z if z is None else z, deals, keep)
        real, null = s[0], s[1:][np.isfinite(s[1:])]
        return real, (1 + np.sum(null >= real - 1e-12)) / (len(null) + 1)

    def planted(self, rng, share, k=STUDIES):
        """step 6: whale part share, day part 1 - share, dive noise on top"""
        whale = rng.normal(size=(k, self.who.max() + 1))[:, self.who]
        day = rng.normal(size=(k, len(self.n)))                  # OPEN: own draw for each whale-day
        x = self.b * (np.sqrt(share) * whale + np.sqrt(1 - share) * day) + self.e * rng.normal(size=day.shape)
        z = standard(x, self.groups)
        same = self.who[self.i] == self.who[self.j]
        m = self.w * np.where(same, 1 / self.w[same].sum(), -1 / self.w[~same].sum())
        return (z[:, self.i] * z[:, self.j]) @ m


def ranks(x, groups):
    r = np.zeros(len(x))
    for i in groups:
        r[i] = np.argsort(np.argsort(x[i]))
    return standard(r, groups)


def main():
    here = pathlib.Path(__file__).resolve().parent.parent / "photo-names" / "names.py"
    spec = importlib.util.spec_from_file_location("names", here)
    names = importlib.util.module_from_spec(spec); spec.loader.exec_module(names)
    ipi, pix, retag, clall = sys.argv[1:5]
    assert names.sha(ipi) == names.SHA["ipi"] and names.sha(pix) == names.SHA["pix"], "different file version"
    days = boat_days(names, ipi, pix) + tag_days(retag, clall)
    st = Study(days)
    boat, tag = st.kind == "boat", st.kind == "tag"
    same = st.who[st.i] == st.who[st.j]
    bb, tt = boat[st.i] & boat[st.j], tag[st.i] & tag[st.j]
    bt = ~bb & ~tt
    print("whale-days", len(days), "| boat", boat.sum(), "| tag", tag.sum())
    print("dives", st.n.sum(), "| boat recordings", st.n[boat].sum(), "| tag dives", st.n[tag].sum())
    print("whales", len(set(st.who)), "| dates", len(set(st.date)), "| whales on two dates or more", len(set(st.who[st.i[same]])))
    print("groups", sorted(len(g) for g in st.groups), "whale-days")
    print("pairs of one whale on two dates", same.sum(), "| boat-boat", (same & bb).sum(), "| boat-tag", (same & bt).sum(), "| tag-tag", (same & tt).sum())

    deals = deal(np.random.default_rng(1), st.who, st.groups)
    real, p = st.test(deals)
    rng = np.random.default_rng(2)
    low, high, mid = [], [], []
    for s in SHARES:
        x = st.planted(rng, s)
        low.append(np.mean(x <= real)); high.append(np.mean(x >= real)); mid.append(np.median(x))
    low, high = np.array(low), np.array(high)
    inside = SHARES[(low > 0.025) & (high > 0.025)]
    best = SHARES[np.argmin(np.abs(np.array(mid) - real))]       # OPEN: the plan names no point value
    at75 = low[np.argmin(np.abs(SHARES - 0.75))]
    verdict = "YES" if p <= 0.05 else "NO, pace is not mostly the whale's own" if at75 <= 0.025 else "OPEN"
    print(f"\nSCORE {real:+.3f} | one-sided p {p:.4f} from {DEALS} deals")
    print(f"own share {best:.2f}, range", f"{inside.min():.2f} to {inside.max():.2f}" if len(inside) else "empty")
    print(f"made-up studies with own share 0.75 that score this low: {at75:.4f}")
    print("VERDICT", verdict)

    print("\nSide lines, no vote: score, one-sided p, pairs of one whale")
    apart = np.abs(st.date[st.i] - st.date[st.j])
    lines = [("boat with boat", bb), ("boat with tag", bt), ("tag with tag", tt),
             ("more than 7 days apart", apart > 7), ("dates in two years", st.year[st.i] != st.year[st.j])]
    for name, k in lines:                                        # OPEN: both kinds of pair are cut alike
        r, q = st.test(deals, keep=k)
        print(f"  {name:32s} {r:+.3f}  p {q:.4f}  {(same & k).sum()}")
    r, q = st.test(deals, z=ranks(np.array([d.pace for d in days]), st.groups))
    print(f"  {'ranks inside each group':32s} {r:+.3f}  p {q:.4f}  {same.sum()}")
    fam = blocks([d.group if d.kind == "boat" else ("tags", d.family) for d in days])
    r, q = st.test(deal(np.random.default_rng(3), st.who, fam))
    print(f"  {'tags dealt inside a family':32s} {r:+.3f}  p {q:.4f}  {same.sum()}")
    out = []
    for w in sorted(set(st.who[st.i[same]])):                    # OPEN: made standard again without the whale
        s2 = Study([d for d, x in zip(days, st.who) if x != w])
        out.append(s2.test(deal(np.random.default_rng(4), s2.who, s2.groups)))
    out = np.array(out)
    print(f"  each of {len(out)} whales left out: score {out[:, 0].min():+.3f} to {out[:, 0].max():+.3f}, p {out[:, 1].min():.4f} to {out[:, 1].max():.4f}")


if __name__ == "__main__":
    main()
