"""How long are visits heard, larger class against smaller? Default 2010-2013; --later opens 2014-2017."""
import argparse, hashlib, sys, xml.etree.ElementTree as ET, zipfile
import numpy as np

PIN = "df0703b558ea9c68c70cd8ce35d6b381145b519450ac861477002f956a071ec0"
SITES = ("DT", "GC", "MC")
FIELDS = ("AdultFemale_Offspring", "Mid-size", "Adult_Male")     # codes 1, 2, 4
SMALL, MIDDLE, LARGE = 1, 2, 4
slot = lambda s: int((np.datetime64(s, "s") - np.datetime64("2010-01-01", "s")).astype(int)) // 300
month = lambda i: (np.datetime64("2010-01-01", "s") + np.asarray(i) * 300).astype("datetime64[M]").astype(int)
CUT = slot("2014-01-01")
GAP = 36                                                         # 36 slots of five minutes = 3 h


def read(path):
    """{site: (clicks per slot, -1 = not fully recorded; class code, 0 = unlabelled)}"""
    digest, out = hashlib.sha256(), {s: [] for s in SITES}
    with zipfile.ZipFile(path) as z:
        for name in sorted(n for n in z.namelist() if n.endswith(".xml")):
            data = z.read(name)
            digest.update(name.encode() + b"\0" + hashlib.sha256(data).digest())
            for v in ET.fromstring(data).findall("./OnEffort/Detection"):
                f = {a.tag: a.text for a in v.find("./Parameters/UserDefined")}
                n = int(v.findtext("Count"))
                code = sum((f.get(k) == "1") << i for i, k in enumerate(FIELDS))
                full = float(f.get("Bin_Effort_sec") or "nan") == 300
                out[name[:2]].append((slot(v.findtext("Start")[:19]), n if n or full else -1, code))
    if digest.hexdigest() != PIN:
        raise ValueError("other release")
    grids = {}
    for s, r in out.items():
        i, n, c = np.array(r).T
        N, C = np.full(i.max() + 1, -1), np.zeros(i.max() + 1, int)
        N[i], C[i] = n, c
        grids[s] = N, C
    return grids


def visits(N, C, gap=GAP, need=.9):
    """Rows: start, class, slots heard, end seen (1) or cut short (0), clicks, slots with clicks."""
    p = np.flatnonzero(N > 0)
    if not len(p):
        return np.zeros((0, 6), int)
    cut = np.flatnonzero(np.diff(p) > gap)
    seen = np.r_[0, np.cumsum(N >= 0)]
    rows = []
    for x, y in zip(np.r_[0, cut + 1], np.r_[cut, len(p) - 1]):
        s, e = p[x], p[y]
        if s < gap or seen[s] - seen[s - gap] < need * gap:
            continue                                             # the silence before was not recorded
        q = p[x:y + 1]
        c = C[q]
        lab = c[c > 0]
        if not len(lab) or lab[0] not in (SMALL, MIDDLE, LARGE):
            continue
        other = np.flatnonzero((c > 0) & (c != lab[0]))
        if len(other):                                           # another class: follow only up to it
            last, end = q[other[0] - 1], 0
        else:
            last, end = e, int(e + gap < len(N) and seen[e + 1 + gap] - seen[e + 1] >= need * gap)
        w = q[q <= last]
        rows.append((s, lab[0], last - s + 1, end, N[w].sum(), len(w)))
    return np.array(rows).reshape(-1, 6)


def cox(L, d, g, strata, cluster):
    """Log hazard ratio of g = 1 (above 0 = ends sooner) and its error, whole clusters together."""
    b = 0.
    groups = [m for m in (strata == s for s in np.unique(strata)) if 0 < g[m].sum() < m.sum()]
    for _ in range(30):
        U = V = 0.
        res = np.zeros(len(L))
        for m in groups:
            l, e, h = L[m], d[m] == 1, g[m]
            w = np.exp(b * h)
            r = np.zeros(m.sum())
            for x in np.unique(l[e]):
                risk, k = l >= x, (l == x) & e
                p = (w * h)[risk].sum() / w[risk].sum()
                U += (h[k] - p).sum()
                V += k.sum() * p * (1 - p)
                r[k] += h[k] - p
                r[risk] -= w[risk] * (h[risk] - p) * k.sum() / w[risk].sum()
            res[m] = r
        if V <= 0:
            return np.nan, np.nan
        step = np.clip(U / V, -1, 1)
        b += step
        if abs(step) < 1e-6:
            break
    j = np.unique(cluster, return_inverse=True)[1]
    k = j.max() + 1
    return b, (np.square(np.bincount(j, res)).sum() * k / (k - 1)) ** .5 / V


def table(grids, later, gap=GAP, keep=1., seed=0, drop0=False):
    """Visits of one period at all sites, last column = site. keep < 1 thins clicks of the small class."""
    rng, out = np.random.default_rng(seed), []
    for s, name in enumerate(SITES):
        N, C = (x.copy() for x in grids[name])
        lo, hi = (CUT, len(N)) if later else (0, min(CUT, len(N)))
        N, C = N[lo:hi], C[lo:hi]
        if keep < 1:
            m = (N > 0) & ((C == SMALL) | (C == 0))
            N[m] = rng.binomial(N[m], keep)
        if drop0:
            N[(N > 0) & (C == 0)] = 0
        v = visits(N, C, gap)
        v[:, 0] += lo
        out.append(np.c_[v, np.full(len(v), s)])
    return np.vstack(out)


def compare(v, big=LARGE):
    v = v[np.isin(v[:, 1], (SMALL, big))]
    m = month(v[:, 0])
    return (*cox(v[:, 2], v[:, 3], (v[:, 1] == big) * 1., v[:, 6] * 12 + m % 12, m),
            (v[:, 1] == big).sum(), ((v[:, 1] == big) & (v[:, 3] == 1)).sum())


def show(name, r):
    b, se, n, k = r
    print(f"{name:34s} ratio {np.exp(b):.2f} ({np.exp(b-1.96*se):.2f} to {np.exp(b+1.96*se):.2f}), {n} visits, {k} ends seen")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("zip")
    a.add_argument("--later", action="store_true")
    a = a.parse_args()
    G = read(a.zip)
    print("2014-2017" if a.later else "2010-2013", "| ratio above 1 = the class ends sooner than the small class")
    v = table(G, a.later)
    for c, name in ((SMALL, "small"), (MIDDLE, "middle"), (LARGE, "large")):
        for s, site in enumerate(SITES):
            w = v[(v[:, 1] == c) & (v[:, 6] == s)]
            print(site, name, len(w), "visits,", w[:, 3].sum(), "ends seen, median hours heard %.1f" % (np.median(w[:, 2]) / 12))
    show("MAIN large", compare(v))
    show("CONTROL small thinned to 1 in 6", compare(table(G, a.later, keep=1 / 6)))
    for s, site in enumerate(SITES):
        show(site + " alone", compare(v[v[:, 6] == s]))
    show("middle class", compare(v, MIDDLE))
    show("gap 1 h", compare(table(G, a.later, 12)))
    show("gap 6 h", compare(table(G, a.later, 72)))
    show("unlabelled clicks dropped", compare(table(G, a.later, drop0=True)))
