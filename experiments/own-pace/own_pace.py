"""Does a sperm whale keep its own hunting pace from day to day? See plan.md.

python3 -I own_pace.py IPI_dataset.xlsx PHOTOGRAPHS.xlsx S19A.csv clall.txt [--rehearse | --score]
Without a last word: counts and power on made-up paces. --rehearse: the whole path with the names dealt at random. Needs numpy and openpyxl.
"""
import csv, datetime, hashlib, importlib.util, sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

spec = importlib.util.spec_from_file_location("names", Path(__file__).resolve().parent.parent / "photo-names" / "names.py")
names = importlib.util.module_from_spec(spec); spec.loader.exec_module(names)          # T-2547, unchanged: which whale dived
SHA = ("8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e", "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f",
       "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
YEAR = {"106": 2014, "114": 2014, "119": 2014, "103": 2016, "115": 2016, "133": 2016, "134": 2016}      # all other days: 2015
ALIAS = {"sw16_134a": "sw16_134ad"}                 # sw16_134ad is the clean list of this tag (T-1990)
# spread of log pace, measured before the plan without comparing two days of a whale: between whale-days, and between dives of one whale-day
BETWEEN, WITHIN = {"boat": .122, "tag": .066}, {"boat": .202, "tag": .066}
GRID = np.arange(21) / 20


def pace(t, need=15):
    """Middle log gap among gaps of 0.3 to 1.5 s that stand beside a gap within 12%."""
    t = t[np.r_[True, np.diff(t) > .02]]; d = np.diff(t); ok = (d > .3) & (d < 1.5); g = np.log(np.where(ok, d, 1))
    near = ok[1:] & ok[:-1] & (np.abs(np.diff(g)) < .12); use = np.r_[near, False] | np.r_[False, near]
    return float(np.median(g[use])) if use.sum() >= need else np.nan


def dives(t):
    """Runs of at least 500 clicks without a silence of more than 300 s."""
    t = np.sort(t); b = np.where(np.diff(t) > 300)[0]; s, e = np.r_[0, b + 1], np.r_[b + 1, len(t)]
    return [t[i:j] for i, j in zip(s, e) if j - i >= 500]


def whale_days(paths):
    """[group, whale, date, source, number of dives, pace]"""
    for f, h in zip(paths, SHA):
        with open(f, "rb") as x:
            assert hashlib.file_digest(x, "sha256").hexdigest() == h, f
    W, out = defaultdict(list), []
    clicks = names.read_clicks(paths[0]); named, _ = names.join(clicks, names.read_photos(paths[1]))
    for k, (whale, day, _) in named.items():
        W[f"{k[0]} {day.year}", whale, day.toordinal(), "boat"].append(pace(clicks[k][:, 0]))
    wearer = defaultdict(Counter)
    for r in csv.DictReader(open(paths[2], encoding="utf-8-sig")):
        if r["Focal"] not in ("", "0", "0.0"):
            wearer[r["Tag"]][r["IDN"]] += 1
    want = {}
    for t, c in wearer.items():
        y = YEAR.get(t[2:5], 2015); tag = f"sw{y - 2000}_{t[2:]}"; want[ALIAS.get(tag, tag)] = (c.most_common(1)[0][0], (datetime.date(y, 1, 1) + datetime.timedelta(int(t[2:5]) - 1)).toordinal())
    T = defaultdict(list)
    with open(paths[3]) as f:
        next(f)
        for line in f:
            a = line.split(); t = a[2][1:-1]
            if t in want:
                T[t].append(float(a[1]))
    for t, v in sorted(T.items()):
        if want[t][0] != "9999":                      # 9999: a wearer without a name
            W["tag", *want[t], "tag"] += [pace(d) for d in dives(np.array(v))]
    for k, v in sorted(W.items()):
        v = [x for x in v if np.isfinite(x)]
        if v:
            out.append((*k, len(v), float(np.mean(v))))
    return out


class Study:
    def __init__(s, W):
        s.W = W; s.whale = np.unique([x[1] for x in W], return_inverse=True)[1]; s.day = np.array([x[2] for x in W]); s.src = np.array([x[3] for x in W])
        n = np.array([x[4] for x in W]); s.pace = np.array([x[5] for x in W]); g = np.array([x[0] for x in W]); s.groups = [np.where(g == q)[0] for q in np.unique(g)]
        s.b = np.array([BETWEEN[x] for x in s.src]); s.n = np.array([WITHIN[x] for x in s.src]) / n ** .5; rel = s.b ** 2 / (s.b ** 2 + s.n ** 2)
        i, j = np.triu_indices(len(W), 1); k = s.day[i] != s.day[j]; s.i, s.j = i[k], j[k]; s.v = (rel[s.i] * rel[s.j]) ** .5

    def z(s, p):
        o = np.zeros(len(p))
        for g in s.groups:
            sd = p[g].std(); o[g] = (p[g] - p[g].mean()) / sd if sd > 0 else 0
        return o

    def score(s, z, whale, use=True):
        """Weighted mean product over pairs of one whale on two dates, less the same over pairs of two whales on two dates."""
        r, m = z[s.i] * z[s.j] * s.v, whale[s.i] == whale[s.j]; a, b = m & use, ~m & use
        return r[a].sum() / s.v[a].sum() - r[b].sum() / s.v[b].sum() if a.any() and b.any() else np.nan

    def deal(s, rng, groups=None):
        o = s.whale.copy()
        for g in groups or s.groups:
            o[g] = s.whale[rng.permutation(g)]
        return o

    def p(s, z, whale, rng, deals, use=True, groups=None):
        x = s.score(z, whale, use); c = [s.score(z, s.deal(rng, groups), use) for _ in range(deals)]
        return x, (1 + np.sum(np.array(c) >= x - 1e-12)) / (1 + deals)

    def made(s, h, rng):
        """Paces of which the share h of what lasts through a day is the whale's own."""
        k = s.whale.max() + 1
        return s.z(s.b * (h ** .5 * rng.normal(size=k)[s.whale] + (1 - h) ** .5 * rng.normal(size=len(s.whale))) + s.n * rng.normal(size=len(s.whale)))


def families(path, s):
    """Groups for dealing in which a tag's name can only go to a tag of the same family."""
    unit = defaultdict(Counter)
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        if r["Focal"] not in ("", "0", "0.0"):
            unit[r["IDN"]][r["Unit"]] += 1
    key = np.array([x[0] + (unit[x[1]].most_common(1)[0][0] if x[3] == "tag" and unit[x[1]] else "") for x in s.W])
    return [np.where(key == k)[0] for k in np.unique(key)]


def job(a):
    W, kind, h, runs = a; s, rng = Study(W), np.random.default_rng([2, int(round(100 * h)), kind == "power"])
    if kind == "power":
        r = [s.p(z := s.made(h, rng), s.whale, rng, 199) for _ in range(runs)]; return h, np.mean([x[1] <= .05 for x in r]), np.array([x[0] for x in r])
    return h, None, np.array([s.score(s.made(h, rng), s.whale) for _ in range(runs)])


def curve(W, kind, grid, runs):
    with ProcessPoolExecutor(6) as ex:
        return list(ex.map(job, [(W, kind, h, runs) for h in grid]))


def reading(x, C):
    """Range: shares h under which x is not in the outer 2.5% on either side. Best: the h with the nearest middle score."""
    low = np.array([np.mean(c <= x) for _, _, c in C]); high = np.array([np.mean(c >= x) for _, _, c in C]); ok = [h for (h, _, _), a, b in zip(C, low, high) if a > .025 and b > .025]
    return C[int(np.argmin([abs(np.median(c) - x) for _, _, c in C]))][0], (min(ok), max(ok)) if ok else (np.nan, np.nan), low


def main():
    mode = sys.argv[5] if len(sys.argv) > 5 else ""; W = whale_days(sys.argv[1:5]); s = Study(W); m = s.whale[s.i] == s.whale[s.j]; tag = s.src == "tag"; both = tag[s.i].astype(int) + tag[s.j]
    print(f"{len(W)} whale-days ({(~tag).sum()} boat, {tag.sum()} tag), {sum(x[4] for x in W)} dives, {len(set(s.whale))} whales, {len(set(s.day))} dates, groups " + ", ".join(f"{W[g[0]][0]} {len(g)}" for g in s.groups))
    print(f"pairs of one whale on two dates: {m.sum()} ({(m & (both == 0)).sum()} boat with boat, {(m & (both == 1)).sum()} boat with tag, {(m & (both == 2)).sum()} tag with tag) of {len(set(s.whale[s.i[m]]))} whales; pairs of two whales: {(~m).sum()}")
    if mode not in ("--rehearse", "--score"):
        C = curve(W, "power", (0, .25, .5, .75, 1), 600); cut = np.percentile(C[3][2], 2.5)
        for h, f, c in C:
            print(f"own share {h:.2f}: YES in {100 * f:.0f}% of 600 made-up studies, NO in {100 * np.mean(c < cut):.0f}%, middle score {np.median(c):+.2f}")
        return
    rng, fam = np.random.default_rng(1), families(sys.argv[3], s)
    if mode == "--rehearse":
        print("REHEARSAL: names dealt at random"); s.whale = s.deal(rng); W = [(a, str(k), *r) for (a, _, *r), k in zip(W, s.whale)]; s = Study(W)
    z = s.z(s.pace); C = curve(W, "range", GRID, 8000); x, p = s.p(z, s.whale, rng, 9999); best, r, low = reading(x, C)
    print(f"main: score {x:+.3f}, p {p:.4f}, own share {best:.2f} ({r[0]:.2f} to {r[1]:.2f}); made-up studies with share 0.75 that score as low: {100 * low[15]:.1f}%")
    print("VERDICT", "YES" if p <= .05 else "NO" if low[15] <= .025 else "OPEN")
    tag = s.src == "tag"; both = tag[s.i].astype(int) + tag[s.j]; gap = np.abs(s.day[s.i] - s.day[s.j])
    print("side lines, no vote")
    for label, use in (("boat with boat", both == 0), ("boat with tag", both == 1), ("tag with tag", both == 2), ("dates more than 7 days apart", gap > 7), ("dates in two years", gap > 200)):
        a, b = s.p(z, s.whale, rng, 1999, use); print(f"  {label}: score {a:+.3f}, p {b:.3f}, {(use & (s.whale[s.i] == s.whale[s.j])).sum()} pairs of one whale")
    a, b = s.p(s.z(np.argsort(np.argsort(s.pace)).astype(float)), s.whale, rng, 1999); print(f"  ranks in place of paces: score {a:+.3f}, p {b:.3f}")
    a, b = s.p(z, s.whale, rng, 1999, groups=fam); print(f"  names of tags dealt only inside a family: score {a:+.3f}, p {b:.3f}, tag families of {sorted(len(g) for g in fam if s.src[g[0]] == 'tag')} whale-days")
    left = [s.score(z, s.whale, (s.whale[s.i] != k) & (s.whale[s.j] != k)) for k in np.unique(s.whale[s.i[s.whale[s.i] == s.whale[s.j]]])]
    print(f"  one whale left out: score {min(left):+.3f} to {max(left):+.3f}")


if __name__ == "__main__":
    main()
