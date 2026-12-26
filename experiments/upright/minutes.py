"""Which minutes stand behind test 1 and test 2 with either vertical, and what is lost. Asked for by @DenisSergeevitch in review of #3016, after the scores.

    python3 minutes.py table PUBLISHED_PLAIN NEW_PLAIN      from the tracks: writes the three tables in minutes/
    python3 minutes.py score                                both tests from these tables, and once more on the pair-minutes that both verticals have

minutes/whales.csv.gz   every whale of the nine recorders of test 2. `side` tells whose vertical, `same` is the number of the same whale on the other side,
                        `halves` how many whole half minutes the recording has. Test 1 also takes a last minute that is half there, test 2 does not
minutes/depths.csv.gz   one row per whale and minute: speed down (m/s) and depth (m), here for whales up to 4,000 m away. Both tests stop at 3,500 m
minutes/pairs.csv.gz    two whales that are apart by the rule of ../adeon/heading.py, with the angle between them
The same whale: two tracks that share half of the clicks of the shorter one or more, each the best match of the other."""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "minutes"
for d in ("adeon", "moves-together"):
    sys.path.insert(0, str(HERE.parent / d))
FIRST = ("ble705", "sav679", "wil532")                                                                  # test 1
ALL = FIRST + ("ble501", "ble508", "sav505", "sav510", "wil379", "wil511")                              # test 2
SIDES, FAR, KEPT = ("published", "new"), 3500, 4000                                                     # vertical.move gives no depth beyond 3,500 m


def partner(a, b):
    """for every whale of a the number of the same whale in b, or None"""
    k = [{round(t, 4) for t in x["t"]} for x in a], [{round(t, 4) for t in x["t"]} for x in b]
    n = np.array([[len(p & q) / min(len(p), len(q)) for q in k[1]] for p in k[0]]).reshape(len(a), len(b))
    return [int(n[i].argmax()) if n.shape[1] and n[i].max() >= 0.5 and n[:, n[i].argmax()].argmax() == i else None for i in range(len(a))]


def table(*folders):
    import heading
    import moves
    import vertical

    heading.STEP = vertical.STEP = 30.0                  # as in test 1. moves.py sets 60, which leaves out a last minute that is not whole
    move = vertical.move
    vertical.move = lambda x, a, b: move(dict(x, far=0) if x["far"] <= KEPT else x, a, b)
    OUT.mkdir(exist_ok=True)
    o = {k: csv.writer(gzip.open(OUT / f"{k}.csv.gz", "wt", newline="")) for k in ("whales", "depths", "pairs")}
    o["whales"].writerow("side recorder recording station_day halves whale same range bearing".split())
    o["depths"].writerow("side recorder recording whale minute speed depth".split())
    o["pairs"].writerow("side recorder recording whale_a whale_b degrees".split())
    for name in ALL:
        both = [{f["name"].split("/")[-1]: f for f in vertical.load([str(Path(p) / f"{name}.pkl")])} for p in folders]
        for side, mine, other in zip(SIDES, both, both[::-1]):
            for n, f in sorted(mine.items()):
                same = partner(f["whales"], other[n]["whales"]) if n in other else [None] * len(f["whales"])
                a = [moves.bearing(x) for x in f["whales"]]
                for i, (x, m) in enumerate(zip(f["whales"], f["minutes"])):
                    o["whales"].writerow([side, name, n, f["day"], len(f["v"][i]), i, "" if same[i] is None else same[i], f"{x['far']:.0f}", f"{a[i]:.2f}"])
                    o["depths"].writerows([side, name, n, i, k, f"{v:.4f}", f"{z:.2f}"] for k, (v, z) in enumerate(m) if np.isfinite(z))
                    o["pairs"].writerows([side, name, n, j, i, f"{abs((a[i] - a[j] + 180) % 360 - 180):.2f}"] for j in range(i) if f["apart"][i, j])


def read(name):
    return csv.DictReader(gzip.open(OUT / f"{name}.csv.gz", "rt"))


def load(names, whole, limit=FAR):
    """for each side: recording -> as in vertical.load, with the partner of every whale. whole: only whole minutes. limit: of the distance on the new side"""
    out = {s: {} for s in SIDES}
    for r in read("whales"):
        if r["recorder"] in names:
            f = out[r["side"]].setdefault(r["recording"], dict(name=r["recording"], station=r["recorder"][:3], day=r["station_day"], whales=[], minutes=[], same=[], pairs={}))
            f["whales"].append(dict(far=float(r["range"])))
            f["minutes"].append([(np.nan, np.nan)] * ((int(r["halves"]) + (not whole)) // 2))
            f["same"].append(int(r["same"]) if r["same"] else None)
    for r in read("depths"):
        if r["recorder"] in names:
            f = out[r["side"]][r["recording"]]
            m = f["minutes"][int(r["whale"])]
            if int(r["minute"]) < len(m) and f["whales"][int(r["whale"])]["far"] <= (limit if r["side"] == "new" else FAR):
                m[int(r["minute"])] = float(r["speed"]), float(r["depth"])
    for r in read("pairs"):
        if r["recorder"] in names:
            out[r["side"]][r["recording"]]["pairs"][int(r["whale_a"]), int(r["whale_b"])] = float(r["degrees"])
    return out


def has(f, i, k):
    return 0 <= k < len(f["minutes"][i]) and np.isfinite(f["minutes"][i][k][1])


def test1(D):
    """side -> {(recording, a, b, minute) in the numbers of the published side where there is one: (day, product)}"""
    import vertical

    out = {}
    for s, files in D.items():
        scale, rows = vertical.standard(list(files.values())), {}
        for n, f in files.items():
            mean, sd = scale[f["station"]]
            for (i, j) in f["pairs"]:
                key = tuple(sorted((str(q) if s == "published" else f"new{q}" if f["same"][q] is None else str(f["same"][q])) for q in (i, j)))
                for k in range(len(f["minutes"][i])):
                    if has(f, i, k) and has(f, j, k):
                        rows[(n, *key, k)] = f["day"], (f["minutes"][i][k][1] - mean) * (f["minutes"][j][k][1] - mean) / sd ** 2
        out[s] = rows
    return out


def test2(D):
    """the same for the products of up and down of minutes up to three apart. The key holds both minutes, with the whale each belongs to"""
    import moves

    out = {}
    for s, files in D.items():
        moves.usual(list(files.values()))
        rows = {}
        for n, f in files.items():
            for (i, j), d in f["pairs"].items():
                if d < moves.APART:
                    continue
                a, b = [(str(q) if s == "published" else f"new{q}" if f["same"][q] is None else str(f["same"][q])) for q in (i, j)]
                x, y = f["rate"][i], f["rate"][j]
                for p in np.flatnonzero(np.isfinite(x)):
                    for q in np.flatnonzero(np.isfinite(y)):
                        if abs(p - q) <= 3:
                            rows[(n, *sorted(((a, int(p)), (b, int(q)))))] = f["day"], x[p] * y[q]
        out[s] = rows
    return out


def why(D, lost):
    """what is missing on the new side for each lost pair-minute"""
    A, B = D["published"], D["new"]
    n = dict.fromkeys(("a whale lies beyond 3,500 m now", "a whale has no track that is the same", "too few clicks with an echo in that minute, or no steady line", "the two are not apart any more"), 0)
    for name, i, j, k in lost:
        f, g = A[name], B.get(name)
        q = [f["same"][int(w)] for w in (i, j)]
        if g is None or None in q:
            n["a whale has no track that is the same"] += 1
        elif any(g["whales"][w]["far"] > FAR for w in q):
            n["a whale lies beyond 3,500 m now"] += 1
        elif not all(has(g, w, k) for w in q):
            n["too few clicks with an echo in that minute, or no steady line"] += 1
        else:
            n["the two are not apart any more"] += 1
    return n


def score():
    import heading
    import moves

    def one(rows, keys):
        day, z = np.array([rows[k][0] for k in keys]), np.array([rows[k][1] for k in keys])
        e, (lo, hi), days = heading.boot(day, z, np.ones(len(z)))[:3]
        return f"{e:+.3f} ({lo:+.3f} to {hi:+.3f}), {len(z):6d} on {days} days"

    def two(rows, keys):
        """pairs weigh by their minutes, days by the square root of that, as in moves.score"""
        P = {}
        for k in keys:
            P.setdefault((rows[k][0], k[0], k[1][0], k[2][0]), []).append(rows[k][1])
        day, n, y = np.array([k[0] for k in P]), np.array([len(v) for v in P.values()], float), np.array([np.mean(v) for v in P.values()])
        w = n / np.sqrt(np.bincount(np.unique(day, return_inverse=True)[1], n)[np.unique(day, return_inverse=True)[1]])
        e, lo, hi, days = moves.boot(day, w * y, w)
        return f"{e:+.3f} ({lo:+.3f} to {hi:+.3f}), {int(n.sum()):6d} on {days} days"

    for title, names, make, text in (("TEST 1, depth of two whales in one minute", FIRST, test1, one), ("TEST 2, up and down within three minutes", ALL, test2, two)):
        D = load(names, make is test2)
        R = make(D)
        p, q = (R[s] for s in SIDES)
        common = sorted(p.keys() & q.keys())
        print(title)
        print("  published vertical, all        ", text(p, sorted(p)))
        print("  vertical of #2986, all         ", text(q, sorted(q)))
        print("  both have them, published      ", text(p, common))
        print("  both have them, #2986          ", text(q, common))
        if make is test1:
            day, z = np.array([p[k][0] for k in common]), np.array([q[k][1] - p[k][1] for k in common])
            e, (lo, hi), _ = heading.boot(day, z, np.ones(len(z)))[:3]
            print(f"    difference                    {e:+.3f} ({lo:+.3f} to {hi:+.3f})")
        print("  published only                 ", text(p, sorted(p.keys() - q.keys())))
        print("  #2986 only                     ", text(q, sorted(q.keys() - p.keys())))
        if make is test1:
            lost = sorted(p.keys() - q.keys())
            print(f"  why {len(lost)} of {len(p)} are lost:")
            for k, n in why(D, lost).items():
                print(f"    {n:5d}  {k}")
            for far in (3700, 3850, 4000):
                r = test1(load(names, False, far))["new"]
                print(f"  vertical of #2986, limit {far} m  {text(r, sorted(r))}, {len(r.keys() & p.keys())} of them published")
            for day in ("ble20200626", "ble20200706"):
                print(f"  {day}: {sum(v[0] == day for v in p.values())} published, {sum(v[0] == day for v in q.values())} with #2986")
            a, b = D["published"], D["new"]
            r = [(f["whales"][i]["far"], b[n]["whales"][m]["far"], f["station"]) for n, f in a.items() if n in b for i, m in enumerate(f["same"]) if m is not None]
            for s in ("ble", "sav", "wil"):
                x = np.array([(u, v) for u, v, t in r if t == s])
                print(f"  {s}: {len(x)} whales on both sides, new range over published, middle {np.median(x[:, 1] / x[:, 0]):.3f}, moved out over 3,500 m {((x[:, 0] <= FAR) & (x[:, 1] > FAR)).sum()}, moved in {((x[:, 0] > FAR) & (x[:, 1] <= FAR)).sum()}")


if __name__ == "__main__":
    table(*sys.argv[2:4]) if sys.argv[1] == "table" else score()
