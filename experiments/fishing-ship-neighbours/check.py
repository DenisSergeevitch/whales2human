"""A second count, written from plan.md by a reviewer, before stay.py was read. It shares no code with stay.py or lines.py.
Changed after reading stay.py: (1) the lines in the 48 h before need not be watched themselves (my first reading gave 106 and 127 arrivals
instead of 107 and 128, missing share 11%), (2) the mirror uses the rule of stay.py, which plan.md does not give: no killer whales in the
72 h before, one or more lines 24 to 72 h before with sperm whales at one of them (my first reading gave 69 arrivals, 12% missing), (3) the two extra rows at the end.

python3 -I check.py dwca-asipa_demersales-v1.5.zip > check.txt        reads the archive itself, about 3 minutes, needs numpy

Every number is given under two readings of the source: "all rows" takes every row of a species as a sighting, as lines.py does;
"present only" leaves out the rows that the archive itself marks occurrenceStatus = absent.
"""
import csv, io, math, sys, zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
import numpy as np

OBS = "Pesq.Dem.S-A  Esp.Bacalao"
H = 3600.0


def read(path):
    z = zipfile.ZipFile(path)
    def table(name):
        with z.open(name) as f:
            head, *_ = [next(csv.reader(io.TextIOWrapper(io.BytesIO(f.readline()), "utf-8"), delimiter="\t"))]
            for raw in f:
                yield dict(zip(head, raw.decode("utf-8", "replace").rstrip("\r\n").split("\t")))
    ev = {}
    for r in table("event.txt"):
        if r["datasetName"] == OBS:
            t = datetime.strptime(r["eventDate"], "%m/%d/%Y %H:%M:%S").replace(tzinfo=timezone.utc).timestamp() / H
            ev[r["eventID"]] = [r["eventID"].split("_")[2], t, float(r["decimalLatitude"]), float(r["decimalLongitude"]), []]
    for r in table("occurrence.txt"):
        if r["id"] in ev and r["class"] in ("Mammalia", "Aves"):
            ev[r["id"]][4].append((r["class"], r["genus"], r["occurrenceStatus"]))
    return ev


def trips(ev, present_only):
    ships = defaultdict(list)
    for e in sorted(ev):
        ship, t, la, lo, occ = ev[e]
        o = [(c, g) for c, g, s in occ if s != "absent" or not present_only]
        ships[ship].append((t, la, lo, any(g == "Physeter" for _, g in o), any(g == "Orcinus" for _, g in o),
                            any(c == "Mammalia" for c, _ in o), any(c == "Aves" for c, _ in o)))
    out = []
    for s in sorted(ships):
        run = []
        for x in sorted(ships[s], key=lambda x: x[0]):
            if run and x[0] - run[-1][0] > 168:
                out.append((s, run)); run = []
            run.append(x)
        out.append((s, run))
    return out


def km(a, b):
    p, q = math.radians(a[1]), math.radians(b[1])
    h = math.sin((p - q) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(a[2] - b[2]) / 2) ** 2
    return 12742 * math.asin(min(1, math.sqrt(h)))


def watched_flags(L):
    seen, out = False, []
    for x in L:
        out.append(seen or x[5]); seen = seen or x[5]
    return out


def index(T, sperm=True):
    """(trip, line, arrival?) for every index line, and the arrivals with a watched past, with or without sperm whales."""
    out, past_any = [], 0
    for n, (_, L) in enumerate(T):
        W = watched_flags(L)
        for i, x in enumerate(L):
            past = [j for j in range(i) if x[0] - L[j][0] <= 48]
            if len(past) < 2 or any(L[j][4] for j in past):
                continue
            past_any += x[4] and W[i]
            if W[i] and (not sperm or any(L[j][3] for j in past)):
                out.append((n, i, bool(x[4])))
    return out, past_any


def build(T, idx, part, stop=False):
    """Rows: trip, case, arrival, sperm, killer, km, bird, weight ... then the regressors of the plan."""
    rows = []
    for case, (n, i, arr) in enumerate(idx):
        L, x = T[n][1], T[n][1][i]; W = watched_flags(L)
        if part == "mirror":
            judged = [j for j in range(i) if x[0] - L[j][0] <= 24]
            t0 = x[0] - 24
        else:
            lo, hi = {"next": (0, 72), "same": (None, None), "late": (72, 144)}[part]
            judged = [i] if part == "same" else [j for j in range(i + 1, len(L)) if lo < L[j][0] - x[0] <= hi or (part == "next" and L[j][0] == x[0])]
            t0, later = x[0], judged
        past = [j for j in range(i) if (L[j][0] < t0 if part == "mirror" else True) and t0 - L[j][0] <= 48]
        early = [j for j in range(i) if (L[j][0] < t0 if part == "mirror" else True)]
        if part == "mirror" and (not past or not any(L[j][3] for j in past) or any(L[j][4] for j in past + judged)):
            continue
        if stop and not arr:        # a comparison line stands for "no killer whales yet": its window ends where they come
            judged = judged[:next((q for q, j in enumerate(judged) if L[j][4]), len(judged))]
        if not judged or (part == "next" and len(later) < 2):
            continue
        ref = x if part != "mirror" else L[past[-1]]
        for j in judged:
            y = L[j]
            rows.append([n, case, arr, y[3], y[4], km(ref, y), y[6], 1 / len(judged),
                         L[past[-1]][3], np.mean([L[k][3] for k in past]), (lambda q: math.log(q / (1 - q)))((sum(L[k][3] for k in early) + 4 * .28) / (len(early) + 4)),
                         math.log(len(past)), abs(y[0] - t0) / 24, math.log1p(km(ref, y)), max(0, -54 - y[1]), max(0, y[1] + 54), y[6]])
    return np.array(rows, float)


def fit(X, y, w):
    A = np.c_[np.ones(len(X)), X]; b = np.zeros(A.shape[1]); P = np.eye(len(b)); P[0, 0] = 0
    for _ in range(12):
        p = 1 / (1 + np.exp(-np.clip(A @ b, -30, 30)))
        b = b + np.linalg.solve((A * (w * p * (1 - p))[:, None]).T @ A + P, A.T @ (w * (y - p)) - P @ b)
    return b


def missing(D, mult, keep):
    c = D[:, 2] == 0
    m, s = D[c, 8:].mean(0), D[c, 8:].std(0); s[s == 0] = 1
    X = (D[:, 8:] - m) / s; w = mult[D[:, 0].astype(int)]
    b = fit(X[c], D[c, 3], D[c, 7] * w[c])
    p = 1 / (1 + np.exp(-(b[0] + X @ b[1:])))
    a = (D[:, 2] == 1) & keep
    if not a.any():
        return np.nan, 0, 0, 0
    _, inv = np.unique(D[a, 1], return_inverse=True); k = np.bincount(inv)
    v = w[a] / k[inv]; o, e, tot = (v * D[a, 3]).sum(), (v * p[a]).sum(), v.sum()
    return (1 - o / e, o / tot, e / tot, len(k)) if tot else (np.nan, 0, 0, 0)


def main(path, draws=2000):
    ev = read(path)
    print(f"observer lines {len(ev)}; rows of mammals marked present / absent",
          *(sum(1 for v in ev.values() for c, g, s in v[4] if c == "Mammalia" and s == q) for q in ("present", "absent")))
    for genus in ("Physeter", "Orcinus"):
        only = sum(1 for v in ev.values() if (z := {s for c, g, s in v[4] if g == genus}) == {"absent"})
        both = sum(1 for v in ev.values() if {s for c, g, s in v[4] if g == genus} == {"absent", "present"})
        print(f"  {genus}: lines with an absent row beside a present one {both}, lines with an absent row only {only}")
    for name, po in (("all rows (as lines.py)", False), ("present only", True)):
        T = trips(ev, po); idx, past_any = index(T)
        w = sum(map(sum, (watched_flags(L) for _, L in T)))
        A = [x for x in idx if x[2]]
        print(f"\n== {name}: trips {len(T)}, watched lines {w}, sperm whale lines {sum(x[3] for _, L in T for x in L)}, killer whale lines {sum(x[4] for _, L in T for x in L)}")
        print(f"watched arrivals after two or more lines in 48 h {past_any}, with sperm whales in the 48 h before {len(A)}, comparison index lines {len(idx) - len(A)}")
        rng = np.random.default_rng(7)
        for part in ("next", "same", "late", "mirror"):
            D = build(T, idx if part != "mirror" else index(T, False)[0], part); a = D[:, 2] == 1; used = np.unique(D[:, 0]).astype(int)
            print(f"{part:6s} arrivals {len(np.unique(D[a, 1]))} in {len(np.unique(D[a, 0]))} trips, lines {a.sum()}, sperm whales at {int(D[a, 3].sum())}; comparison {len(np.unique(D[~a, 1]))}, lines {(~a).sum()}")
            cuts = {"all": a | True}
            if part == "next":
                cuts |= {"without killer whales": D[:, 4] == 0, "with killer whales": D[:, 4] == 1, "within 20 km": D[:, 5] <= 20, "with a bird": D[:, 6] == 1}
            boot = defaultdict(list)
            for _ in range(draws):
                m = np.bincount(rng.choice(used, len(used)), minlength=len(T)).astype(float)
                for c in cuts:
                    boot[c].append(missing(D, m, cuts[c])[0])
            for c in cuts:
                v, o, e, k = missing(D, np.ones(len(T)), cuts[c]); lo, hi = np.nanpercentile(boot[c], [2.5, 97.5])
                print(f"    {c:24s} arrivals {k:4d} noted {o:.3f} expected {e:.3f} missing {v:+.2f} ({lo:+.2f} to {hi:+.2f})")
        extra(T, idx, draws)


def extra(T, idx, draws):
    """Chosen by the reviewer after the score. The row 'without killer whales' compares arrivals' lines WITHOUT killer whales with an expected share
    learned from comparison lines with AND without them. Here like is set against like."""
    rng = np.random.default_rng(8)
    for name, D in (("without killer whales, expected share learned from such lines only", (lambda D: D[D[:, 4] == 0])(build(T, idx, "next"))),
                    ("all next lines, comparison windows end where killer whales come", build(T, idx, "next", True))):
        yes, used = np.ones(len(D), bool), np.unique(D[:, 0]).astype(int)
        b = [missing(D, np.bincount(rng.choice(used, len(used)), minlength=len(T)).astype(float), yes)[0] for _ in range(draws)]
        v, o, e, k = missing(D, np.ones(len(T)), yes); lo, hi = np.nanpercentile(b, [2.5, 97.5])
        print(f"extra: {name}: arrivals {k} noted {o:.3f} expected {e:.3f} missing {v:+.2f} ({lo:+.2f} to {hi:+.2f})")


if __name__ == "__main__":
    main(sys.argv[1])
