"""Checks chosen after the score.

python3 -I after.py PHOTOGRAPHS.xlsx DIVES.csv DEPLOYMENTS.csv S19A.csv
"""
import csv, importlib.util, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

spec = importlib.util.spec_from_file_location("tag_names", Path(__file__).resolve().parent / "tag_names.py")
m = importlib.util.module_from_spec(spec); sys.modules["tag_names"] = m; spec.loader.exec_module(m)
SOUND = [("sw15_061b", "sw15_061c", 3833.84), ("sw15_090a", "sw15_090b", 1449.80), ("sw15_078a", "sw15_078b", 1224.22)]      # shared clicks (shared.txt), the last from shared codas (T-1229)
TRIES = 600


def chance(x):
    """How often does the rule name some whale when the tag's dives come in another order, their gaps stretched by up to a tenth?"""
    tag, down, d, on, seen, seed = x; rng = np.random.default_rng(seed); g, n = np.diff(d[:, 0]), np.zeros(2, int)
    for _ in range(TRIES // 6):
        s = d[0, 0] + rng.uniform(-600, 600) + np.r_[0, np.cumsum(rng.permutation(g) * rng.uniform(.9, 1.1, len(g)))]
        w, o, T, rest = m.name(tag, down, {tag: np.stack([s, s + 1], 1)}, on); n += (T[0][0] >= 3 and T[0][0] > rest, T[0][0] >= seen and T[0][0] > rest)
    return n


def once(down):
    """The two cameras of early 2015 sometimes took one lift of the tail both, 149 or 155 s apart. Count it once: a whale cannot dive twice in three minutes."""
    out = {}
    for day, W in down.items():
        out[day] = {}
        for w, s in W.items():
            x = m.moments(s, 20); keep = [k for k, t in enumerate(x) if not (day in m.TWO and (abs(t - x[:k] - m.TWO[day]) <= 6).any())]; out[day][w] = list(x[keep])
    return out


def strange(x):
    """Real dives of a tag against the photographs of another day: does the rule name a whale there?"""
    tag, day, down, d, on = x; m.DAY[tag[5:8]] = day; w, o, T, rest = m.name(tag, {day: down}, {tag: d}, on) if any(len(v) for v in down.values()) else (0, 0, [(0,)], 0)
    return T[0][0] >= 3 and T[0][0] > rest, T[0][0] >= 4 and T[0][0] > rest


def people(path, on, START):
    """Who else is in the picture? The tails that name sw15_061a, and what was photographed as the tag went on sw16_133b."""
    rows = m.openpyxl.load_workbook(path, read_only=True, data_only=True).active.iter_rows(values_only=True); h = list(next(rows)); c = [h.index(x) for x in ("DateTime", "Part", "IDN", "Class", "Adults", "Calves")]; alone, calf = {}, set()
    for r in rows:
        t, part, whale, kind, adults, calves = (r[k] for k in c); s = t.hour * 3600 + t.minute * 60 + t.second; day = t.strftime("%Y-%m-%d"); part = str(part).upper()
        if day == "2015-03-02" and str(whale) == "5719" and part in m.DIVE and on["sw15_061a"][0] - m.FIT < s + 149 - START["sw15_061a"] < on["sw15_061a"][1]:
            alone[s] = (adults, calves)
        if day == "2016-05-12" and part == "TAG" and abs(s - START["sw16_133b"] - on["sw16_133b"][0]) < 60:
            calf.add((s - START["sw16_133b"] - on["sw16_133b"][0], kind))
    print("adults and calves in the pictures of the tails that name sw15_061a: " + ", ".join(f"{a} and {b}" for a, b in alone.values()))
    print("photographs of a tag being put on, near the start of sw16_133b: " + ", ".join(f"{s:+.0f} s, age class {k}" for s, k in sorted(calf)))


def main():
    down, up, D, on, wearer = m.load(*sys.argv[1:5]); N = {t: m.name(t, down, D, on) for t in D}; clock = lambda o: f"{o // 3600}:{o % 3600 // 60:02d}:{o % 60:02d}"
    START = {t: N[t][1] for t in D}; START["sw15_061a"] += 149                    # its four fits are by the camera that reads early
    print("the table holds dives from 10 m on, the plan said 100 m; the same rule on dives to 100 m only")
    deep, every = {}, {}
    for r in csv.DictReader(open(sys.argv[2])):
        every.setdefault(r["tag"], []).append((float(r["start_s"]), float(r["end_s"]), float(r["max_depth_m"])))
        if r["tag"] in D and float(r["max_depth_m"]) >= 100:
            deep.setdefault(r["tag"], []).append((float(r["start_s"]), float(r["end_s"])))
    deep = {t: np.array(v) for t, v in deep.items()}; yes = {}
    for t in sorted(deep):
        w, o, T, rest = m.name(t, down, deep, on)
        if T[0][0] >= 3 and T[0][0] > rest:
            yes[t] = w
            if t in m.NEW:
                print(f"  {t}: {w}, {T[0][1]} of {T[0][2]} dives fit, begins {clock(o)}, next best score {rest}")
    known = [t for t in yes if t[5:] in wearer]; print(f"  tags with a known wearer: {len(known)} named, {sum(yes[t] == wearer[t[5:]] for t in known)} as in S19A; named before and no longer: " + ", ".join(t for t in sorted(D) if N[t][2][0][0] >= 3 and N[t][2][0][0] > N[t][3] and t not in yes))
    print("bouts of surface photographs that fall in a dive, clock of the camera that reads late, a photograph may read 149 or 155 s early")
    for t in ("sw15_061a", "sw15_061b", "sw15_061c", "sw15_078a", "sw15_078b", "sw15_085a"):
        two = m.TWO[m.DAY[t[5:8]]]; x = np.unique(up[m.DAY[t[5:8]]][N[t][0]]) - START[t]; x = x[(x > on[t][0] - two) & (x < on[t][1])]; d = D[t]
        dive = np.all([((x[:, None] + c > d[None, :, 0] + 60) & (x[:, None] + c < d[None, :, 1] - 60)).any(1) for c in (0, two)], 0); b = np.cumsum(np.r_[0, np.diff(x) > 60])
        print(f"  {t} {N[t][0]}: {sum(dive[b == k].mean() > .5 for k in range(b[-1] + 1))} of {b[-1] + 1}")
    A = [[m.under(up[m.DAY[t[5:8]]][N[t][0]], t, START[t] + q, D, on, 0)[1] for q in [k * v for k in (-1, 1) for v in range(600, 7201, 30)]] for t in m.NEW]; rng = np.random.default_rng(1)
    print(f"the planned check passes with all three clocks wrong by 10 to 120 min in {100 * np.mean(sum(rng.choice(a, 20000) for a in A) <= 1):.0f}% of tries")
    print("seconds between the starts of two records, by photographs and by sounds on both tags")
    for a, b, s in SOUND:
        print(f"  {a} and {b}: {START[b] - START[a]} and {s:.1f}, {START[b] - START[a] - s:+.1f}")
    print("new pairs of tags on one clock")
    for a, b in (("sw15_061a", "sw15_061b"), ("sw15_061a", "sw15_061c"), ("sw15_090a", "sw15_090c"), ("sw15_090b", "sw15_090c")):
        s = START[b] - START[a]; lo, hi = max(on[a][0], on[b][0] + s), min(on[a][1], on[b][1] + s); n = [int(((z > lo) & (z < hi)).sum()) for z in (deep[a][:, 0], deep[b][:, 0] + s)]
        print(f"  {a} {b}: time on the second = time on the first less {s} s; both on a whale for {(hi - lo) / 3600:.1f} h; dives to 100 m {n[0]} and {n[1]}")
    print("rests of a minute or more that two whales share, between a dive to 50 m and one to 200 m, and how much later the second leaves")
    for a, b in (("sw15_061a", "sw15_061b"), ("sw15_061a", "sw15_061c"), ("sw15_090a", "sw15_090c"), ("sw15_090b", "sw15_090c")):
        s = START[b] - START[a]; A, B = [[(x[1] + q, y[0] + q) for x, y in zip(v, v[1:]) if y[2] >= 200] for v, q in (([d for d in every[a] if d[2] >= 50], 0), ([d for d in every[b] if d[2] >= 50], s))]
        print(f"  {a} {b}: " + (", ".join(f"{y[1] - x[1]:.0f} s" for x in A for y in B if min(x[1], y[1]) - max(x[0], y[0]) >= 60) or "none"))
    print("records begin, by the camera that reads late: " + ", ".join(f"{t} {N[t][0]} {clock(START[t])}" for t in ("sw15_061a", "sw15_061b", "sw15_061c", "sw15_090a", "sw15_090b", "sw15_090c")))
    print("one lift of the tail counted once, also if both cameras took it"); ones = once(down); right = []
    for t in sorted(D):
        w, o, T, rest = m.name(t, ones, D, on); yes = T[0][0] >= 3 and T[0][0] > rest
        if yes and t[5:] in wearer:
            right.append(w == wearer[t[5:]])
        if t in m.NEW:
            print(f"  {t}: {w}, {T[0][1]} of {T[0][2]}, next best score {rest}, {'named' if yes else 'open'}")
    print(f"  tags with a known wearer: {len(right)} named, {sum(right)} as in S19A")
    sure = [t for t in sorted(D) if t[5:] in wearer and N[t][2][0][0] >= 3 and N[t][2][0][0] > N[t][3]]; print(f"  these are {len({wearer[t[5:]] for t in sure})} whales on {len(sure)} tags; the new names in S19A: " + (", ".join(f"{w} on {t}" for t, w in sorted(wearer.items()) if w in [N[q][0] for q in m.NEW]) or "none"))
    people(sys.argv[1], on, START)
    print("last photograph of a whale with a number in the 30 s before the tag went on, clock from the rule")
    photo = [(d, w, x) for q in (down, up) for d, W in q.items() for w, v in W.items() for x in v]
    for t in sorted(D):
        T, rest = N[t][2], N[t][3]
        if T[0][0] >= 3 and T[0][0] > rest:
            day = m.DAY[t[5:8]]; at = START[t] + on[t][0]; q = sorted((at - x, w) for d, w, x in photo if d == day and 0 <= at - x <= 30)
            if q:
                print(f"  {t}: {q[0][1]}, {q[0][0]:.0f} s before; rule {N[t][0]}, S19A {wearer.get(t[5:], '-')}")
    calf = [x - START["sw15_090c"] for d, w, x in photo if d == "2015-03-31" and w == "6219"]; z = [v for v in every["sw15_090c"] if v[2] >= 100]
    print(f"  the calf 6219: {len({int(x // 60) for x in calf if any(a + 60 < x < b - 60 for a, b, _ in z)})} minutes with a photograph of it while the tag was deep")
    with ProcessPoolExecutor(6) as ex:
        print(f"the rule names some whale when the dives of the tag come in another order, of {TRIES} tries; one lift counted once")
        for t in m.NEW:
            w, o, T, rest = m.name(t, ones, D, on); seen = T[0][0]; day = m.DAY[t[5:8]]; n = sum(ex.map(chance, [(t, {day: ones[day]}, D[t], on, seen, k) for k in range(6)]))
            print(f"  {t}: {n[0]}, with a score as high as the real one ({seen}) {n[1]}")
        print("real dives of a tag against the photographs of each other day")
        for name, q in (("as planned", down), ("one lift counted once", ones)):
            J = [(t, d, dict(q[d]), D[t], on) for t in sorted(D) for d in sorted(set(m.DAY.values())) if d != m.DAY[t[5:8]]]; r = np.array(list(ex.map(strange, J, chunksize=8))); two = np.array([j[1] == "2015-03-02" for j in J])
            print(f"  {name}: a whale is named in {r[:, 0].sum()} of {len(J)}, {r[two, 0].sum()} of {two.sum()} on 2 March 2015; with a score of 4 or more in {r[:, 1].sum()}")

if __name__ == "__main__":
    main()
