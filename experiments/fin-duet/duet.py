"""Does a singing fin whale shift its next note when a neighbour's note reaches it?

usage (Python 3.11+, numpy; about a minute for each command unless said otherwise):
  python3 -I duet.py fetch   NOTES_CSV             # download the open table through the OBIS interface
  python3 -I duet.py counts  NOTES_CSV             # supply and each singer's own rhythm, never the real link
  python3 -I duet.py missing NOTES_CSV             # how many notes the finder loses near another whale's note
  python3 -I duet.py made-up NOTES_CSV CASE RUNS SEED   # the rule on tracks with the link cut, then planted
  python3 -I duet.py score   NOTES_CSV             # the one score
"""
import csv, hashlib, heapq, json, sys, time, urllib.request
from datetime import datetime, timezone
import numpy as np

SHA = "94b25328b7ff60f7687d9f34f7c81c65cc6418c532a2bf4a406a5ee80415e097"
DATASET = "1edde9e5-a9e1-47eb-b509-23c507b2d8d7"
C = 1.5                 # km/s, speed of sound in sea water
DMIN, DMAX = 3.0, 40.0  # km between the two singers at the note
NEXT = 4                # same-place intervals taken on each side for the usual length
LMIN, LMAX = 8, 40      # s, an interval inside a song
TRIM = 5                # s, larger differences are a changed pattern or a lost note
SHIFT = 600             # s, each track is moved by its own amount up to this, to cut the link
LAGS = np.arange(2, 15, 2)   # s after arrival, six bins of 2 s
WORLDS, BOOT = 999, 2000
YES, NO = .15, .20      # s


def fetch(path):
    rows, after = {}, None
    while True:
        u = (f"https://api.obis.org/v3/occurrence?datasetid={DATASET}&size=10000"
             "&fields=id,catalogNumber,eventDate,decimalLatitude,decimalLongitude")
        if after:
            u += "&after=" + after
        for _ in range(6):
            try:
                r = json.load(urllib.request.urlopen(u, timeout=120))["results"]
                break
            except OSError as e:
                print(e)
                time.sleep(5)
        if not r:
            break
        for x in r:
            rows[int(x["catalogNumber"].split("_")[1])] = (x["eventDate"], x["decimalLatitude"], x["decimalLongitude"])
        after = r[-1]["id"]
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["oid", "time_utc", "lat", "lon"])
        for k in sorted(rows):
            w.writerow([k, *rows[k]])
    print(len(rows), "rows")


def load(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("input differs from the pinned table")
    r = list(csv.DictReader(raw.decode().splitlines()))
    t = np.array([datetime.fromisoformat(x["time_utc"] + "+00:00").timestamp() for x in r])
    x = (np.array([float(q["lon"]) for q in r]) + 159.95) * 102.75
    y = (np.array([float(q["lat"]) for q in r]) - 22.55) * 110.75
    d = np.diff(t)
    cut = np.flatnonzero((d < 0) | (d > 2400) | (np.hypot(np.diff(x), np.diff(y)) > 3)) + 1
    return [(t[q], x[q], y[q]) for q in np.split(np.arange(len(t)), cut)]


def usual(t):
    """Usual length b of each interval: median of up to 4 intervals each side at places k+-2, 4, 6, 8,
    reached without crossing a break. e = actual minus usual; NaN if fewer than 4 are at hand."""
    L = np.diff(t)
    n = len(L)
    ok = (L >= LMIN) & (L <= LMAX)
    bad = np.r_[0, np.cumsum(~ok)]
    V = np.full((n, 2 * NEXT), np.nan)
    k = np.arange(n)
    for m in range(1, NEXT + 1):
        j = k + 2 * m
        g = j < n
        g[g] &= bad[j[g] + 1] - bad[k[g] + 1] == 0
        V[g, m - 1] = L[j[g]]
        j = k - 2 * m
        g = j >= 0
        g[g] &= bad[k[g]] - bad[j[g]] == 0
        V[g, NEXT + m - 1] = L[j[g]]
    V[~ok] = np.nan            # an interval outside the song has no usual length
    have = (~np.isnan(V)).sum(1)
    b = np.full(n, np.nan)
    g = have >= NEXT
    b[g] = np.nanmedian(V[g], axis=1)
    return b, L - b


def overlaps(tr, slack=0):
    st = np.array([q[0][0] for q in tr])
    en = np.array([q[0][-1] for q in tr])
    return [(i, j) for i in range(len(tr)) for j in np.flatnonzero((st < en[i] + slack) & (en > st[i] - slack)) if i != j]


def table(tr, pr, own=None, lo=DMIN, hi=DMAX, off=0):
    """One row per listener interval with a neighbour's note arriving inside its usual length,
    and the count of the listener's notes 2 to 14 s after each arrival, by pair.
    off=1 takes the notes that arrive one usual length later (after the listener's next note), off=-1 one earlier."""
    own = own or {}
    P, E, D, W, H = [], [], [], [], {}
    for i, j in pr:
        ta, xa, ya = tr[i]
        tb, xb, yb = tr[j]
        q = (tb >= ta[0] - 60) & (tb <= ta[-1] + 60)
        if not q.any():
            continue
        tb = tb[q]
        d = np.hypot(np.interp(tb, ta, xa) - xb[q], np.interp(tb, ta, ya) - yb[q])
        q = (d >= lo) & (d < hi)
        if not q.any():
            continue
        arr = np.sort(tb[q] + d[q] / C)
        if i not in own:
            own[i] = usual(ta)
        b, e = own[i]
        # notes after arrival
        a = arr[(arr >= ta[0]) & (arr + LAGS[-1] <= ta[-1])]
        if len(a):
            F = np.array([np.searchsorted(ta, a + z, side="left") for z in LAGS])
            H[i, j] = (F[1:] - F[:-1]).sum(1), int(ta[0] // 86400)
        # interval in which the note arrives, by its usual length
        s = ta[:-1] + off * np.where(np.isnan(b), 0, b)
        k = np.searchsorted(arr, s, side="left")
        g = (k < len(arr)) & (abs(e) <= TRIM)
        u = np.full(len(e), np.inf)
        u[g] = arr[k[g]] - s[g]
        g &= u < np.where(np.isnan(b), 0, b)
        if g.any():
            P.append(u[g] / b[g]); E.append(e[g])
            D.append((ta[:-1][g] // 86400).astype(int)); W.append(np.full(g.sum(), i))
    if not P:
        return None
    return np.concatenate(P), np.concatenate(E), np.concatenate(D), np.concatenate(W), H


def design(p):
    return np.stack([np.ones(len(p)), np.cos(2 * np.pi * p), np.sin(2 * np.pi * p)])


def pull(p, e):
    X = design(p)
    return np.linalg.solve(X @ X.T, X @ e)[1:]


def lagstat(H, M):
    """Shape of the notes after arrival, pair by pair: sum of (observed - due)^2 / due, due from the cut worlds."""
    s = 0
    for key, (o, _) in H.items():
        m = M.get(key)
        if m is None or m.sum() == 0 or o.sum() < 20:
            continue
        x = o.sum() * (m + .5) / (m + .5).sum()
        s += ((o - x) ** 2 / x).sum()
    return s


def cut(tr, rng):
    return [(q[0] + s, q[1], q[2]) for q, s in zip(tr, rng.integers(-SHIFT, SHIFT + 1, len(tr)))]


def judge(tr, rng, worlds, boot=BOOT, **kw):
    own = {}
    pr = overlaps(tr, 2 * SHIFT)
    P, E, D, W, H = table(tr, pr, own, **kw)
    b = pull(P, E)
    R = np.hypot(*b)
    days = np.unique(D)
    XX = np.array([design(P[D == q]) @ design(P[D == q]).T for q in days])
    XE = np.array([design(P[D == q]) @ E[D == q] for q in days])
    w = np.array([np.bincount(rng.integers(0, len(days), len(days)), minlength=len(days)) for _ in range(boot)])
    B = np.linalg.solve(np.tensordot(w, XX, 1), np.tensordot(w, XE, 1)[..., None])[:, 1:, 0]
    hi = np.quantile(np.hypot(B[:, 0], B[:, 1]), .95)
    drop = [np.linalg.solve(XX.sum(0) - XX[q], XE.sum(0) - XE[q])[1:] for q in range(len(days))]
    q = int(np.argmin([np.hypot(*z) for z in drop]))
    keep = D != days[q]
    Rn, Rd, HH, M = [], [], [], {}
    for _ in range(worlds):
        t2 = cut(tr, rng)
        z = table(t2, pr, own, **kw)
        Rn.append(np.hypot(*pull(z[0], z[1])))
        g = z[2] != days[q]
        Rd.append(np.hypot(*pull(z[0][g], z[1][g])))
        HH.append(z[4])
        for key, (o, _) in z[4].items():
            M[key] = M.get(key, 0) + o
    p = (1 + sum(r >= R for r in Rn)) / (worlds + 1)
    pd = (1 + sum(r >= np.hypot(*drop[q]) for r in Rd)) / (worlds + 1)
    T = lagstat(H, M)
    TT = [lagstat(h, {k: M[k] - h[k][0] if k in h else M[k] for k in M}) for h in HH]
    pl = (1 + sum(x >= T for x in TT)) / (worlds + 1)
    plost = np.nan
    if p <= .01 and R >= YES and pd <= .05:      # could lost notes alone give this pull?
        Rl = []
        for _ in range(worlds):
            t3 = lose(cut(tr, rng), rng)
            z = table(t3, overlaps(t3), **kw)
            Rl.append(np.hypot(*pull(z[0], z[1])))
        plost = (1 + sum(r >= R for r in Rl)) / (worlds + 1)
    if plost <= .02:
        v = "yes"
    elif hi < NO and p > .01 and pl > .05:
        v = "no"
    else:
        v = "undecided"
    return dict(verdict=v, pull=R, late=b, p=p, upper=hi, p_without_day=pd, pull_without_day=np.hypot(*drop[q]),
                day=int(days[q]), p_lag=pl, p_lost=plost, T=T, T_due=np.mean(TT), rows=len(P), days=len(days),
                singers=len(np.unique(W)), chance_pull=np.quantile(Rn, [.5, .95, .99])), (P, E, D, W, H, M)


# ---- made-up worlds -------------------------------------------------------------------------------

def sing(tr, eps, angle, mutual=True, rng=None, own_angle=False):
    """Replay the notes in time order. Each heard note moves the listener's next note by eps*sin(2 pi phase + angle)."""
    pr = overlaps(tr)
    near = {}
    for i, j in pr:
        near.setdefault(j, []).append(i)
    ang = rng.uniform(0, 2 * np.pi, len(tr)) if own_angle else np.full(len(tr), angle)
    out = [q[0].copy() for q in tr]
    own = [usual(q[0])[0] for q in tr]
    L = [np.diff(q[0]) for q in tr]
    now = [0] * len(tr)              # last note sung
    due = [q[0][1] if len(q[0]) > 1 else np.inf for q in tr]
    Q = [(q[0][0], 0, i, 0) for i, q in enumerate(tr)]
    heapq.heapify(Q)
    while Q:
        t, kind, i, k = heapq.heappop(Q)
        if kind == 0:                # whale i sings note k
            if k and (t != due[i] or now[i] != k - 1):
                continue
            out[i][k] = t
            now[i] = k
            if k + 1 < len(out[i]):
                due[i] = t + L[i][k]
                heapq.heappush(Q, (due[i], 0, i, k + 1))
            for l in near.get(i, ()):
                if not (tr[l][0][0] <= t <= tr[l][0][-1]):
                    continue
                m = now[l]
                d = np.hypot(tr[l][1][m] - tr[i][1][k], tr[l][2][m] - tr[i][2][k])
                if DMIN <= d < DMAX:
                    heapq.heappush(Q, (t + d / C, 1, l, 0))
        else:                        # a note reaches whale i
            k = now[i]
            if k + 1 >= len(out[i]):
                continue
            b = own[i][k]
            if np.isnan(b) or not 0 <= t - out[i][k] < b:
                continue
            new = max(due[i] + eps * np.sin(2 * np.pi * (t - out[i][k]) / b + ang[i]), t + .1)
            due[i] = new
            heapq.heappush(Q, (new, 0, i, k + 1))
    return [(np.round(o), q[1], q[2]) for o, q in zip(out, tr)]


def past_meeting(ta, xa, ya, tb, xb, yb):
    """Seconds between a note and the nearest one of the other whale, less the sound's travel between them.
    Below 0 the two can fall together at some recorder. Also the distance."""
    d = np.hypot(np.interp(ta, tb, xb) - xa, np.interp(ta, tb, yb) - ya)
    k = np.clip(np.searchsorted(tb, ta), 1, len(tb) - 1)
    return np.minimum(abs(ta - tb[k]), abs(ta - tb[k - 1])) - d / C, d


def lose(tr, rng, times=1):
    """Finder that loses notes near another whale's note, at about twice the measured extra loss:
    one in five from 6 s before the end of the meeting zone to 2 s after it, one in ten elsewhere up to 6 s after.
    times=2.5 gives a harsh finder that loses every second such note."""
    gone = [np.zeros(len(q[0]), bool) for q in tr]
    for i, j in overlaps(tr):
        z, d = past_meeting(*tr[i], *tr[j])
        g = (tr[i][0] >= tr[j][0][0] - 30) & (tr[i][0] <= tr[j][0][-1] + 30) & (d < DMAX)
        p = times * np.where((z >= -6) & (z < 2), .2, np.where(z < 6, .1, 0))
        gone[i] |= g & (rng.random(len(z)) < p)
    return [(q[0][~g], q[1][~g], q[2][~g]) for q, g in zip(tr, gone) if (~g).sum() > 20]


def blur(tr, rng):
    """Finder that mistimes notes falling together: one in five notes in the meeting zone, or up to 1 s past it,
    is written 1 s nearer to the other whale's note. The published error is far smaller (0.1 s or less)."""
    move = [np.zeros(len(q[0])) for q in tr]
    for i, j in overlaps(tr):
        ta, tb = tr[i][0], tr[j][0]
        z, d = past_meeting(*tr[i], *tr[j])
        k = np.clip(np.searchsorted(tb, ta), 1, len(tb) - 1)
        near = np.where(abs(ta - tb[k]) < abs(ta - tb[k - 1]), tb[k], tb[k - 1])
        g = (z < 1) & (d < DMAX) & (ta >= tb[0] - 30) & (ta <= tb[-1] + 30) & (rng.random(len(z)) < .2)
        move[i][g] = np.sign(near - ta)[g]
    return [(q[0] + m, q[1], q[2]) for q, m in zip(tr, move)]


def pauses(tr, rng):
    """Shared pauses: everyone in earshot is silent for 2 to 5 minutes, about every 20 minutes."""
    out = []
    t0, t1 = min(q[0][0] for q in tr), max(q[0][-1] for q in tr)
    s = t0 + np.cumsum(rng.uniform(600, 1800, int((t1 - t0) / 1200) + 10))
    e = s + rng.uniform(120, 300, len(s))
    for q in tr:
        k = np.searchsorted(s, q[0], side="right") - 1
        g = (k >= 0) & (q[0] < e[np.maximum(k, 0)])
        if (~g).sum() > 20:
            out.append(tuple(z[~g] for z in q))
    return out


def split(tr, rng, n=6):
    """n lone singers each stand in the table as two whales 4 km apart, notes dealt by the toss of a coin."""
    lone = [i for i in range(len(tr)) if len(tr[i][0]) > 300]
    pick = set(rng.choice(lone, n, replace=False).tolist())
    out = []
    for i, q in enumerate(tr):
        if i not in pick:
            out.append(q)
            continue
        h = rng.random(len(q[0])) < .5
        out.append(tuple(z[h] for z in q))
        out.append((q[0][~h], q[1][~h] + 4, q[2][~h]))
    return out


def make(tr, case, rng):
    t = cut(tr, rng)
    if case == "none":
        return t
    if case == "lost":
        return lose(t, rng)
    if case == "harsh":
        return lose(t, rng, 2.5)
    if case == "blur":
        return blur(t, rng)
    if case == "pauses":
        return pauses(t, rng)
    if case == "split":
        return split(t, rng)
    if case.startswith("own"):                       # each whale has its own angle
        return sing(t, float(case[3:]), 0, rng=rng, own_angle=True)
    if case.startswith("pull"):                      # the same angle for all, drawn anew in each run
        return sing(t, float(case[4:]), rng.uniform(0, 2 * np.pi), rng=rng)
    sys.exit("unknown case")


def missing(tr):
    """How often is a due note missing, by its time from the other whale's note? A note is due one interval
    of the same place in the song after the last; it is missing if the gap equals that interval and the next."""
    edges = np.array([-30, -20, -10, -6, -2, 0, 2, 4, 6, 8, 10, 15])
    N = np.zeros((2, len(edges) - 1))
    base = []
    due = []
    for t, _, _ in tr:
        L = np.diff(t)
        k = np.arange(2, len(L))
        a, b = L[k - 2], L[k - 1]
        fine = (a >= LMIN) & (a <= LMAX) & (b >= LMIN) & (b <= LMAX)
        seen, skip = fine & (abs(L[k] - a) <= 3), fine & (abs(L[k] - a) > 3) & (abs(L[k] - a - b) <= 3)
        g = seen | skip
        due.append((t[k][g] + a[g], skip[g].astype(int)))
        base.append(due[-1][1])
    for i, j in overlaps(tr):
        s, m = due[i]
        g = (s >= tr[j][0][0]) & (s <= tr[j][0][-1])
        if not g.any():
            continue
        s, m = s[g], m[g]
        z, d = past_meeting(s, np.interp(s, tr[i][0], tr[i][1]), np.interp(s, tr[i][0], tr[i][2]), *tr[j])
        g = (d >= DMIN) & (d < DMAX)
        for q in (0, 1):
            N[q] += np.histogram(z[g & (m == q)], edges)[0]
    base = np.concatenate(base)
    print(f"due notes missing, all tracks: {base.mean():.3f} of {len(base)}")
    for a, b, n, k in zip(edges[:-1], edges[1:], *N):
        print(f"  {a:4d} to {b:3d} s past the meeting zone: {k / (n + k):.3f} of {int(n + k)}")


def counts(tr):
    own = [usual(q[0]) for q in tr]
    e = np.concatenate([q[1] for q in own])
    g = ~np.isnan(e)
    print("tracks", len(tr), "notes", sum(len(q[0]) for q in tr), "hours", round(sum(q[0][-1] - q[0][0] for q in tr) / 3600))
    print("intervals", len(e), "with a usual length", g.sum(), "of these within 5 s", (abs(e[g]) <= TRIM).sum(),
          "spread of those (s)", round(e[g][abs(e[g]) <= TRIM].std(), 2))
    pr = overlaps(tr)
    H, n, day, who, mis = 0, 0, {}, set(), []
    for i, j in pr:
        a, b = max(tr[i][0][0], tr[j][0][0]), min(tr[i][0][-1], tr[j][0][-1])
        s = np.arange(a, b, 60)
        d = np.hypot(np.interp(s, tr[i][0], tr[i][1]) - np.interp(s, tr[j][0], tr[j][1]),
                     np.interp(s, tr[i][0], tr[i][2]) - np.interp(s, tr[j][0], tr[j][2]))
        ok = (d >= DMIN) & (d < DMAX)
        if i < j and ok.any():
            n += 1; H += ok.sum() / 60; who |= {i, j}
            q = datetime.fromtimestamp(a, timezone.utc).date().isoformat()
            day[q] = day.get(q, 0) + ok.sum() / 60
            f = [np.nanmedian(own[z][0][(tr[z][0][:-1] >= a) & (tr[z][0][:-1] <= b)]) if
                 (~np.isnan(own[z][0][(tr[z][0][:-1] >= a) & (tr[z][0][:-1] <= b)])).sum() > 10 else np.nan for z in (i, j)]
            mis.append(abs(f[0] - f[1]))
    print("pairs of singers", n, "singers", len(who), "pair-hours", round(H, 1), "starting days", len(day),
          "largest day share", round(max(day.values()) / H, 2))
    print("equal days", round(H ** 2 / sum(v * v for v in day.values()), 1))
    rng = np.random.default_rng(1)
    z = [table(cut(tr, rng), overlaps(tr, 2 * SHIFT)) for _ in range(20)]
    print("with the link cut (mean of 20): intervals that meet the condition", round(np.mean([len(q[0]) for q in z])),
          "singers", round(np.mean([len(np.unique(q[3])) for q in z])))


def show(r):
    d = datetime.fromtimestamp(r["day"] * 86400, timezone.utc).date()
    print(f"verdict {r['verdict']} | pull {r['pull']:.3f} s (cos {r['late'][0]:+.3f}, sin {r['late'][1]:+.3f}), p {r['p']:.3f}, "
          f"upper bound {r['upper']:.3f} | without {d}: {r['pull_without_day']:.3f}, p {r['p_without_day']:.3f} | p against lost notes {r['p_lost']:.3f} | "
          f"lags by pair: {r['T']:.0f}, due {r['T_due']:.0f}, p {r['p_lag']:.3f} | intervals {r['rows']}, "
          f"singers {r['singers']}, days {r['days']} | pull with the link cut: median {r['chance_pull'][0]:.3f}, "
          f"95% {r['chance_pull'][1]:.3f}, 99% {r['chance_pull'][2]:.3f}", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    import warnings
    warnings.simplefilter("ignore")
    if sys.argv[1] == "fetch":
        fetch(sys.argv[2])
        sys.exit()
    tr = load(sys.argv[2])
    if sys.argv[1] == "counts":
        counts(tr)
    if sys.argv[1] == "missing":
        missing(tr)
    if sys.argv[1] == "made-up":
        case, runs, seed = sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
        rng = np.random.default_rng([seed, *case.encode()])
        got = []
        for _ in range(runs):
            r, _x = judge(make(tr, case, rng), rng, 99, 500)
            got.append(r)
        v = [r["verdict"] for r in got]
        print(f"{case:9s} runs {runs}: yes {v.count('yes')}, no {v.count('no')}, undecided {v.count('undecided')} | "
              f"pull mean {np.mean([r['pull'] for r in got]):.3f} s, upper bound mean {np.mean([r['upper'] for r in got]):.3f}, "
              f"p<=.05 in {sum(r['p'] <= .05 for r in got)}, lag p<=.05 in {sum(r['p_lag'] <= .05 for r in got)}, "
              f"lag p<=.01 in {sum(r['p_lag'] <= .01 for r in got)}", flush=True)
    if sys.argv[1] == "score":
        r, x = judge(tr, np.random.default_rng(20261224), WORLDS)
        show(r)
        P, E, D, W, H, M = x
        print("mean shift by sixth of the interval (s):", " ".join(
            f"{E[(P * 6).astype(int) == k].mean() - E.mean():+.3f}" for k in range(6)))
        o = sum(h[0] for h in H.values())
        m = sum(M[k] for k in H if k in M)
        print("notes 2 to 14 s after a heard note, by 2 s:", o, "due", np.round(o.sum() * m / m.sum()).astype(int))
        print("planned rows, none decides")
        day0 = lambda y: datetime(y, 7, 1, tzinfo=timezone.utc).timestamp()
        rows = [("3 to 6 km", dict(lo=3, hi=6), tr), ("6 to 12 km", dict(lo=6, hi=12), tr), ("12 to 40 km", dict(lo=12, hi=40), tr),
                ("note arrives one interval later", dict(off=1), tr), ("note arrived one interval earlier", dict(off=-1), tr)]
        rows += [(f"season {y}-{y + 1}", {}, [q for q in tr if day0(y) <= q[0][0] < day0(y + 1)]) for y in range(2017, 2023)]
        for name, kw, t in rows:
            print(name)
            try:
                print("  ", end="")
                show(judge(t, np.random.default_rng(1), 199, 500, **kw)[0])
            except (TypeError, ValueError, np.linalg.LinAlgError) as e:
                print("too few cases:", type(e).__name__)
