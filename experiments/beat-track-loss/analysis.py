"""Deletion sensitivity of the printed #1624 one-minute phase score."""
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal as Dec
from pathlib import Path

import numpy as np
from scipy.optimize import LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

PATH = Path(__file__).resolve().parents[1] / "norway-beat/pair-minutes.csv"
JAN = "2024-01-11"
TARGET = Dec("4.9")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read():
    check(hashlib.sha256(PATH.read_bytes()).hexdigest() ==
          "1da4efa7f9c8ff597036ba9e3b6ef968f2c2f513a4d764b3f8a6320d8e477a89", PATH)
    rows, seen = [], set()
    changes = 0
    with PATH.open(newline="") as stream:
        for r in csv.DictReader(stream):
            date = r["encounter"]
            minute = int(r["minute"])
            a, b = [(date, int(r["track_"+key])) for key in "ab"]
            count = int(r["n_changes"])
            n, d = 2*(Dec(r["score"])-Dec(r["expected"])), Dec(r["information"])
            key = minute, a, b
            check(key not in seen and a != b and d > 0 and
                  count >= 15 and float(r["gap_samples"]) >= 5, key)
            rows.append((a, b, minute, n, d))
            seen.add(key)
            changes += count
    check(len(seen) == 2601 and changes == 61380, "support")
    return rows


def centered_samples(data):
    path = PATH.with_name("shifts.csv")
    check(hashlib.sha256(path.read_bytes()).hexdigest() ==
          "689cf31d199e58e5fb5a3be3f5005f6599460f771556e18f7f53b8b45969f24b", path)
    with path.open(newline="") as stream:
        shifts = list(csv.DictReader(stream))
    check(len(shifts) == 999, "shift count")
    samples = {}
    for drop in [None, *totals(data)[1]]:
        rows = [r for r in data if r[0][0] != drop]
        dates = list(totals(rows)[1])
        ratios = []
        for s in shifts:
            x = sum(Dec(s["beat_num_" + d]) for d in dates)
            y = sum(Dec(s["beat_info_" + d]) for d in dates)
            if drop is None:
                check(abs(x/y - Dec(s["beat_pooled"])) <= Dec(".00001"), "shift ratio")
            ratios.append(x/y)
        mu = sum(ratios)/len(ratios)
        raw = sum(r[3] for r in rows)/sum(r[4] for r in rows)
        if drop in (None, JAN):
            check(abs(raw-mu-Dec("3.19" if drop else "-.84")) <= Dec(".01"), "excess")
        print("omit", drop or "none", "raw, fixed mean, excess",
              *(f"{v:+.8f}" for v in (raw, mu, raw-mu)))
        samples[drop] = [(a, b, m, n - mu*d, d) for a,b,m,n,d in rows]
    return samples


def totals(rows):
    edges = defaultdict(lambda: [Dec(0), Dec(0)])
    files = defaultdict(Dec)
    for a, b, m, n, d in rows:
        pair = min(a, b), max(a, b)
        edges[pair][0] += n
        edges[pair][1] += d
        files[a[0]] += d
    return dict(sorted(edges.items())), dict(sorted(files.items()))


def recount(rows, dropped, value=None, hit=False):
    """Revisit every printed row, without collapsing pair directions."""
    keep, loss = [], []
    for row in rows:
        (loss if row[0] in dropped or row[1] in dropped else keep).append(row)
    n = sum(row[3] for row in keep)
    d = sum(row[4] for row in keep)
    minutes = set((row[0][0], row[2]) for row in loss)
    info = []
    for date in sorted({k[0] for k in dropped}):
        before = sum(r[4] for r in rows if r[0][0] == date)
        after = sum(r[4] for r in keep if r[0][0] == date)
        check(2*after >= before, "information loss")
        info.append(f"{date} {100*(before-after)/before:.4f}%")
    if hit:
        check(n >= TARGET*d, "missed threshold")
    if value is not None:
        check(abs(float(n/d)-value) < 1e-10, "independent recount")
    print("  drop", " ".join(f"{day}/{i}" for day, i in sorted(dropped)) or "none")
    print("  lost minutes", len(minutes), "rows", len(loss), "D", sum(r[4] for r in loss),
          *info, "retained centered N,D", n, d, "estimate", f"{n/d:+.8f}")


def sweep(rows, omit=None):
    sample = [r for r in rows if r[0][0] != omit]
    edges, files = totals(sample)
    tracks = sorted({v for pair in edges for v in pair})
    idx = {v:i for i,v in enumerate(tracks)}
    cap = np.array([float(files[v[0]]) / 2 for v in tracks])
    dates = np.array([v[0] for v in tracks])
    n, d = np.array(list(edges.values()), float).sum(axis=0)
    tn, td = np.zeros((2, len(tracks)))
    common = defaultdict(dict)
    for (a, b), (x, y) in edges.items():
        i, j = idx[a], idx[b]
        tn[[i,j]] += float(x)
        td[[i,j]] += float(y)
        common[i][j] = float(x), float(y)
    print("omitted", omit or "none", "tracks", len(tracks), "pairs", len(edges),
          "rows", len(sample), "estimate", f"{n/d:+.8f}")
    if omit in (None, JAN):
        check(abs(n/d - (3.19 if omit else -.84)) <= .01, "published score")
    ok = td <= cap
    one = np.where(ok, (n-tn)/(d-td), -np.inf)
    hits = {1:int(sum(one >= 4.9)), 2:0}
    count = {1:int(ok.sum()), 2:0}
    best = (n/d, ())
    if one.max() > best[0]:
        best = (one.max(), (tracks[one.argmax()],))
    if omit is None:
        print("one track, hit/eligible/all", hits[1], count[1], len(tracks))
        recount(sample, best[1], best[0])
    paired = (-np.inf, ())
    eligible_pair = 0
    for i in range(len(tracks)-1):
        # Every unordered pair appears exactly once. Shared edge lost once.
        x, y = tn[i] + tn[i+1:], td[i] + td[i+1:]
        connected = np.zeros_like(x, bool)
        for j, (u, v) in common[i].items():
            x[j-i-1] -= u
            y[j-i-1] -= v
            connected[j-i-1] = True
        possible = np.where(dates[i+1:] == dates[i], y <= cap[i], ok[i] & ok[i+1:])
        estimates = np.where(possible, (n-x)/(d-y), -np.inf)
        count[2] += int(possible.sum())
        hits[2] += int((estimates >= 4.9).sum())
        eligible_pair += int((possible & connected).sum())
        if estimates.max() > best[0]:
            best = estimates.max(), (tracks[i], tracks[i+1+estimates.argmax()])
        adjacent = np.where(connected, estimates, -np.inf)
        if adjacent.max() > paired[0]:
            paired = adjacent.max(), (tracks[i], tracks[i+1+adjacent.argmax()])
    print("two tracks, hit/eligible/all", hits[2], count[2], len(tracks)*(len(tracks)-1)//2)
    print("at most two, reference change to equality", f"{best[0]-4.9:+.8f}")
    recount(sample, best[1], best[0])
    if omit is None:
        print("one observed edge, eligible/all", eligible_pair, len(edges))
        recount(sample, paired[1], paired[0])


def minimum(rows, label, allow):
    edges, files = totals(rows)
    tracks = sorted({v for pair in edges for v in pair if allow(v[0])})
    idx = {v:i for i,v in enumerate(tracks)}
    pairs = [p for p in edges if allow(p[0][0])]
    nt, ne = len(tracks), len(pairs)
    deficit = {p:TARGET*d-n for p,(n,d) in edges.items()}
    need = sum(deficit.values())
    credit = [sum(max(0, deficit[p]) for p in pairs if v in p) for v in tracks]
    covered = Dec(0)
    bound = 0
    for c in sorted(credit, reverse=True):
        if covered >= need:
            break
        covered += c
        bound += 1
    print(label, "deficit", need, "simple lower bound", bound if covered >= need else "unreachable")
    cells, upper = [], []

    def add(weights, ub):
        cells.extend((len(upper), j, x) for j,x in weights.items())
        upper.append(float(ub))

    # z_e = max(x_a,x_b). Only edges in files allowing deletion need variables.
    for k, (a,b) in enumerate(pairs, nt):
        add({idx[a]:1, k:-1}, 0)
        add({idx[b]:1, k:-1}, 0)
        add({k:1, idx[a]:-1, idx[b]:-1}, 0)
    for date, d in files.items():
        if allow(date):
            add({k:edges[p][1]*1000/d for k,p in enumerate(pairs,nt) if p[0][0] == date}, 500)
    add({k:-deficit[p]*1000 for k,p in enumerate(pairs, nt)}, -need*1000)
    i, j, v = zip(*cells)
    lhs = coo_matrix((np.asarray(v,float),(i,j)),shape=(len(upper),nt+ne)).tocsc()
    fit = milp(c=np.r_[np.ones(nt), np.zeros(ne)], integrality=np.ones(nt+ne),
               bounds=(0,1), constraints=LinearConstraint(lhs,-np.inf,upper),
               options={"mip_rel_gap":0.0})
    # Secondary certificate after the primary sweep. Price each constraint
    # nonnegatively. The remaining linear terms take their upper bound
    # over the entire unit box, independently of the integer solver.
    budget = nt if fit.status == 2 else round(fit.fun)-1
    charge = np.r_[np.ones(nt),np.zeros(ne)]
    cost = np.r_[np.zeros(nt),[float(deficit[p]) for p in pairs]]
    lim = lhs.tolil()
    lim[-1] = charge
    lim = lim.tocsr()
    rhs = np.array([*upper[:-1],budget])
    relaxed = linprog(-cost, A_ub=lim, b_ub=rhs, bounds=(0,1), method="highs")
    price = np.maximum(0.,-relaxed.ineqlin.marginals)
    weights = list(map(Dec,map(str,price)))
    extra = [-weights[-1]]*nt + [deficit[p] for p in pairs]
    for row, col, v in cells:
        if row < len(weights)-1:
            extra[col] -= weights[row]*v
    ceiling = sum(w*int(r) for w,r in zip(weights, rhs)) + sum(max(0,x) for x in extra)
    check(ceiling < need - Dec("0.0001"), "fractional bound failed")
    print("  fractional upper bound on deficit removed", f"{ceiling:.6f}",
          "budget", budget, "required", f"{need:.6f}")
    if fit.status == 2:
        print("  infeasible")
        return
    check(fit.success and fit.mip_gap <= 1e-9, "solver certificate")
    chosen = {v for v in tracks if fit.x[idx[v]] > .5}
    check(len(chosen) >= bound and abs(fit.mip_dual_bound-len(chosen)) < 1e-6, "bound")
    print("  minimum", len(chosen), "solver bound", round(fit.mip_dual_bound))
    recount(rows, chosen, hit=True)


if __name__ == "__main__":
    samples = centered_samples(read())
    for omitted, sample in samples.items():
        sweep(sample, omitted)
    data = samples[None]
    minimum(data, "all six", lambda d: True)
    minimum(data, "11 January only", lambda d: d == JAN)
    minimum(data, "other files only", lambda d: d != JAN)
