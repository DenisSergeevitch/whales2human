"""Do two click types of one dolphin keep apart at the same recorder?

python3 -I apart.py worlds DATA 400   made-up dolphins only: false alarms, power, artefacts
python3 -I apart.py rule DATA 800 the whole decision rule on made-up dolphins
python3 -I apart.py supply DATA   counts of each type taken alone
python3 -I apart.py score DATA    the real comparison (run once, after the plan is public)
"""
import csv, datetime as dt, hashlib, sys, zlib
from pathlib import Path
import numpy as np

SITES = ["SCB_H", "SCB_N", "SCB_M", "SCB_P", "SCB_T"]
SHA = {"SCB_H_LoA": "5539569f0712", "SCB_H_LoB": "779d6f4aca29", "SCB_N_LoA": "4ceb9e3316f1",
       "SCB_N_LoB": "6abcdad1ada4", "SCB_M_LoA": "3e20ea57ba62", "SCB_M_LoB": "51343045df00",
       "SCB_P_LoA": "0c13088d4438", "SCB_P_LoB": "1f6f51e17a85", "SCB_T_LoA": "cef507f577aa",
       "SCB_T_LoB": "7f1a5b65fec8"}
EPOCH = dt.datetime(2008, 1, 1)
NH = 24 * 5000                    # hours from 1 January 2008, past the last file
REACH, GUARD, GAP = 24, 1, 24     # window, hours left out around B, gap that ends a visit
REF = list(range(7, 29))          # reference shifts in days, on both sides
MINSIDE, MINHOURS = 5, 24
BLOCK = 28 * 24
NBOOT = 1000


def read(folder, name):
    p = Path(folder) / f"{name}.csv"
    raw = p.read_bytes()
    if hashlib.sha256(raw).hexdigest()[:12] != SHA[name]:
        sys.exit(f"{name}: another version")
    x = np.full(NH, -1.0)
    for t, v in list(csv.reader(raw.decode().splitlines()))[1:]:
        h = int((dt.datetime.strptime(t[:19], "%Y-%m-%dT%H:%M:%S") - EPOCH).total_seconds() // 3600)
        x[h] = float(v)
    return x


def load(folder):
    out = {}
    for s in SITES:
        a, b = read(folder, s + "_LoA"), read(folder, s + "_LoB")
        assert ((a >= 0) == (b >= 0)).all()
        out[s] = (a >= 0, np.maximum(a, 0), np.maximum(b, 0))
    return out


def visits(x, gap=GAP):
    """Runs of hours with clicks; a silence of more than `gap` hours starts a new visit."""
    h = np.flatnonzero(x > 0)
    if len(h) == 0:
        return []
    return np.split(h, np.flatnonzero(np.diff(h) > gap) + 1)


def windows(v, allpos):
    """Hours near a visit (24 h, not within 1 h of any B click hour) and hours inside it."""
    lo, hi = v[0] - REACH, v[-1] + REACH
    t = np.arange(lo, hi + 1)
    d = np.abs(t[:, None] - v[None, :]).min(1)
    dall = d
    near_other = allpos[(allpos >= lo - GUARD) & (allpos <= hi + GUARD)]
    if len(near_other):
        dall = np.abs(t[:, None] - near_other[None, :]).min(1)
    return t[(d <= REACH) & (dall > GUARD)], t[d <= GUARD]


def table(world, part="near", shifts=REF, minmin=0, sites=SITES, flip=False, cross=None):
    """One row per visit: site, block, observed 0/1, expected share."""
    rows, lost = [], {"few hours recorded": 0, "reference": 0}
    for s in sites:
        rec, a, b = world[s]
        if flip:
            a, b = b, a
        if cross:
            rec2, a2, _ = world[cross]
            a, rec_a = a2, rec2
        else:
            rec_a = rec
        pos = np.flatnonzero(b > 0)
        for v in visits(b):
            if b[v].sum() < minmin:
                continue
            near, inside = windows(v, pos)
            t = {"near": near, "inside": inside, "all": np.arange(v[0] - REACH, v[-1] + REACH + 1),
                 "before": near[near < v[0]], "after": near[near > v[-1]]}[part]
            t = t[(t >= 0) & (t < NH)]
            t = t[rec_a[t]]
            need = {"near": MINHOURS, "all": MINHOURS, "inside": 1, "before": 12, "after": 12}[part]
            if len(t) < need:
                lost["few hours recorded"] += 1
                continue
            side = []
            for sign in (-1, 1):
                got = []
                for d in shifts:
                    u = t + sign * 24 * d
                    if u[0] >= 0 and u[-1] < NH and rec_a[u].all():
                        got.append((a[u] > 0).any())
                side.append(got)
            if min(map(len, side)) < min(MINSIDE, len(shifts)):
                lost["reference"] += 1
                continue
            rows.append((SITES.index(s), v[0] // BLOCK, float((a[t] > 0).any()),
                         (np.mean(side[0]) + np.mean(side[1])) / 2))
    return np.array(rows).reshape(-1, 4), lost


def ratio(rows, rng, nboot=NBOOT):
    """Observed / expected, with a 95% interval from drawing 28-day blocks of a site again."""
    if len(rows) == 0 or rows[:, 3].sum() == 0:
        return np.nan, np.nan, np.nan
    key = rows[:, 0] * 10000 + rows[:, 1]
    _, inv = np.unique(key, return_inverse=True)
    o, e = np.bincount(inv, rows[:, 2]), np.bincount(inv, rows[:, 3])
    n = len(o)
    w = rng.multinomial(n, np.full(n, 1 / n), nboot)
    r = (w @ o) / np.maximum(w @ e, 1e-9)
    return o.sum() / e.sum(), *np.quantile(r, [0.025, 0.975])


def verdict(r, lo, hi):
    if hi < 1:
        return "apart"
    if lo > 1:
        return "together"
    return "no halving" if lo > 0.5 else "undecided"


# ---------- made-up dolphins ----------
def seasonal(x, rec):
    """Expected visits per recorded hour by month and year, from one type taken alone."""
    t = np.arange(NH)
    when = np.array([EPOCH + dt.timedelta(days=int(d)) for d in range(NH // 24)])
    mon = np.repeat([d.month - 1 for d in when], 24)
    yr = np.repeat([d.year - 2008 for d in when], 24)
    st = np.array([v[0] for v in visits(x)], int)
    m = (np.bincount(mon[st], minlength=12) + .3) / (np.bincount(mon[rec], minlength=12) + 1)
    m = (np.roll(m, 1) + 2 * m + np.roll(m, -1)) / 4
    y = (np.bincount(yr[st], minlength=14) + .1) / (np.bincount(yr[rec], weights=m[mon[rec]], minlength=14) + .1)
    lam = m[mon] * y[yr]
    return lam * len(st) / lam[rec].sum()


def mood(rng, days):
    """A slow swing in how often animals come, standard normal. `days` is its memory; "real" mixes
    a week and two months, which comes closest to the persistence of the real types."""
    if days == "real":
        return .5 * mood(rng, 5) + .866 * mood(rng, 60)
    n = NH // 24
    k = np.exp(-1 / days)
    e = rng.standard_normal(n) * np.sqrt(1 - k * k)
    z = np.empty(n)
    z[0] = rng.standard_normal()
    for i in range(1, n):
        z[i] = k * z[i - 1] + e[i]
    return np.repeat(z, 24)


def come(x, lam, z, sd, rng, scale):
    """Drop real visits of this type, whole and at their own clock time, on random days."""
    out = np.zeros(NH)
    vs = visits(x)
    lam = lam * np.exp(sd * z - sd * sd / 2) * scale
    day = lam.reshape(-1, 24).sum(1)
    for d in np.flatnonzero(rng.random(len(day)) < 1 - np.exp(-day)):
        v = vs[rng.integers(len(vs))]
        u = v - v[0] // 24 * 24 + d * 24
        ok = u < NH
        out[u[ok]] = np.maximum(out[u[ok]], x[v[ok]])
    return out


def world(real, base, rng, kind="none", size=0.0, days=10, sd=1.0):
    w = {}
    for s in SITES:
        rec, a0, b0 = real[s]
        la, lb, ca, cb = base[s]
        za = mood(rng, days)
        zb = -za if kind == "water" else mood(rng, days)
        a, b = come(a0, la, za, sd, rng, ca) * rec, come(b0, lb, zb, sd, rng, cb) * rec
        if kind == "apart":                  # an A visit with B within 24 h does not happen
            near = np.convolve(b > 0, np.ones(2 * REACH + 1), "same") > .5
            for v in visits(a, 6):
                if near[v].any() and rng.random() < size:
                    a[v] = 0
        if kind == "swallow":                # one label per mixed hour, 1 h around too
            near = np.convolve(b > 0, np.ones(2 * GUARD + 1), "same") > .5
            a[near & (rng.random(NH) < size)] = 0
        if kind == "stray":                  # some hours of A are written as B as well
            h = np.flatnonzero(a > 0)
            b[h[rng.random(len(h)) < size]] = 1
        w[s] = (rec, a, b)
    return w


def presence(x, rec):
    """Of days with this type, the share with it again 1, 2-4, 7-28 days later."""
    d, r = (x.reshape(-1, 24) > 0).any(1), rec.reshape(-1, 24).all(1)
    out = []
    for lags in ([1], [2, 3, 4], range(7, 29)):
        n = k = 0
        for g in lags:
            ok = d[:-g] & r[:-g] & r[g:]
            n += ok.sum(); k += (ok & d[g:]).sum()
        out.append(k / max(n, 1))
    return np.array(out)


def main():
    mode, folder = sys.argv[1], sys.argv[2]
    real = load(folder)
    if mode == "supply":
        return supply(real)
    if mode == "worlds":
        return worlds(real)
    if mode == "rule":
        return rule(real)
    if mode == "score":
        return score(real)
    sys.exit(__doc__)


def supply(real):
    for s in SITES:
        rec, a, b = real[s]
        va, vb = visits(a), visits(b)
        print(f"{s}  hours {rec.sum()}  A visits {len(va)} on {len(set(np.flatnonzero(a)//24))} days"
              f"  B visits {len(vb)} on {len(set(np.flatnonzero(b)//24))} days,"
              f" with 10+ minutes {sum(b[v].sum() >= 10 for v in vb)}")


def calibrate(real, sd, days):
    base = {}
    for s in SITES:
        rec, a, b = real[s]
        la, lb = seasonal(a, rec), seasonal(b, rec)
        c = []
        for x, lam in ((a, la), (b, lb)):       # keep the number of days with the type right
            want = (x.reshape(-1, 24) > 0).any(1).sum()
            k = 1.0
            for step in range(4):
                rng = np.random.default_rng(step)
                got = np.mean([((come(x, lam, mood(rng, days), sd, rng, k) * rec).reshape(-1, 24) > 0).any(1).sum()
                               for _ in range(12)])
                k *= want / max(got, 1)
            c.append(k)
        base[s] = (la, lb, *c)
    return base


def worlds(real):
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 400
    print("persistence of one type alone: share of its days with it again 1, 2-4, 7-28 days later")
    for sd, days in ((0.0, 10), (1.0, 10), (1.0, "real"), (1.4, "real")):
        base = calibrate(real, sd, days)
        rng = np.random.default_rng(5)
        ws = [world(real, base, rng, days=days, sd=sd) for _ in range(20)]
        for s in SITES[:3]:
            for i, t in ((1, "A"), (2, "B")):
                m = np.mean([presence(w[s][i], w[s][0]) for w in ws], 0)
                print(f"  swing {sd}, memory {days}  {s} {t}  real {presence(real[s][i], real[s][0]).round(3)}  made up {m.round(3)}")
    R = "real"
    plans = [("none", 0, 10, 0.0), ("none", 0, R, 1.0), ("none", 0, R, 1.4), ("none", 0, 4, 1.4),
             ("apart", .3, R, 1.0), ("apart", .5, R, 1.0), ("apart", .7, R, 1.0),
             ("swallow", 1, R, 1.0), ("stray", .01, R, 1.0), ("stray", .03, R, 1.0),
             ("water", 0, 4, 1.0), ("water", 0, 10, 1.0), ("water", 0, 30, 1.0), ("water", 0, R, 1.0)]
    print(f"\n{n} made-up worlds each. kind, size, memory in days, swing | visits, expected | median ratio near | "
          "inside | 2-4 days off | % apart, no halving, undecided, together | % apart and 2-4 days clean")
    cache = {}
    for kind, size, days, sd in plans:
        if (days, sd) not in cache:
            cache[(days, sd)] = calibrate(real, sd, days)
        rng = np.random.default_rng(zlib.crc32(f"{kind}{size}{days}{sd}".encode()))
        got = []
        for _ in range(n):
            w = world(real, cache[(days, sd)], rng, kind, size, days, sd)
            rows, _x = table(w)
            r = ratio(rows, rng)
            ins, _x = table(w, "inside")
            off = offdays(w)
            got.append((verdict(*r), r[0], ins[:, 2].sum() / max(ins[:, 3].sum(), 1e-9), off, len(rows), rows[:, 3].sum()))
        v = [g[0] for g in got]
        pc = [100 * v.count(k) / n for k in ("apart", "no halving", "undecided", "together")]
        clean = 100 * sum(g[0] == "apart" and local(g[1], g[3]) for g in got) / n
        med = [np.median([g[i] for g in got]) for i in (1, 2, 3, 4, 5)]
        print(f"{kind:8s}{size:5} {days!s:>4} {sd} | {med[3]:.0f} {med[4]:.1f} | {med[0]:.2f} | {med[1]:.2f} | {med[2]:.2f} | "
              + " ".join(f"{p:5.1f}" for p in pc) + f" | {clean:.1f}", flush=True)


    # real rhythms of both types, B slid against A by whole years and up to 20 days
    rng, v = np.random.default_rng(77), []
    for _ in range(n):
        w = slid(real, rng)
        rows, _x = table(w)
        r = ratio(rows, rng)
        v.append((verdict(*r), r[0], len(rows), rows[:, 3].sum()))
    k = [x[0] for x in v]
    print(f"real rhythms, B slid by whole years: visits {np.median([x[2] for x in v]):.0f}, expected "
          f"{np.median([x[3] for x in v]):.1f}, median ratio {np.median([x[1] for x in v]):.2f} | "
          + ", ".join(f"{q} {100 * k.count(q) / n:.1f}%" for q in ("apart", "no halving", "undecided", "together")))


def full(w, rng):
    """The whole decision rule on one world."""
    rows, _x = table(w)
    r = ratio(rows, rng)
    v = verdict(*r)
    if v == "apart":
        part = [rows[k, 2].sum() / max(rows[k, 3].sum(), 1e-9) for k in (rows[:, 0] == 0, rows[:, 0] > 0)]
        v = "YES" if local(r[0], offdays(w)) and max(part) < 1 else "apart, but"
    return v, r[0]


def rule(real):
    """The whole rule: real rhythms slid by years, and three planted strengths."""
    n = int(sys.argv[3])
    base = calibrate(real, 1.0, "real")
    for size in ("years", 0, .5, .65, .8):
        rng = np.random.default_rng(zlib.crc32(f"rule{size}".encode()))
        got = [full(slid(real, rng) if size == "years" else
                    world(real, base, rng, "apart", size, "real", 1.0), rng) for _ in range(n)]
        v = [g[0] for g in got]
        print(f"{size}: median ratio {np.median([g[1] for g in got]):.2f} | "
              + ", ".join(f"{q} {100 * v.count(q) / n:.1f}%" for q in ("YES", "apart, but", "no halving", "undecided", "together")), flush=True)


def slid(real, rng):
    """Real rhythms of both types, B slid against A by whole years and up to 20 days."""
    w = {}
    for s in SITES:
        rec, a, b = real[s]
        k = int(rng.choice([-1, 1])) * (365 * int(rng.integers(1, 11 if s in ("SCB_H", "SCB_N") else 5))
                                        + int(rng.integers(-20, 21)))
        w[s] = (rec, a, np.roll(b, 24 * k) * rec)
    return w


def offdays(w):
    """The same ratio for A two to four days before and after the B visit."""
    o = e = 0
    for sh in (2, 3, 4):
        for sign in (-1, 1):
            r = shifted(w, sign * sh)
            o += r[0]; e += r[1]
    return o / max(e, 1e-9)


def shifted(w, d):
    """Slide A by d days against B and recorder together, then score as usual."""
    o = e = 0.0
    for s in SITES:
        rec, a, b = w[s]
        pos = np.flatnonzero(b > 0)
        for v in visits(b):
            t = windows(v, pos)[0]
            t = t[(t >= 0) & (t < NH)]
            t = t[rec[t]]
            u = t + 24 * d
            if len(t) < MINHOURS or u[0] < 0 or u[-1] >= NH or not rec[u].all():
                continue
            side = []
            for sign in (-1, 1):
                side.append([(a[t + sign * 24 * g] > 0).any() for g in REF
                             if t[0] + sign * 24 * g >= 0 and t[-1] + sign * 24 * g < NH and rec[t + sign * 24 * g].all()])
            if min(map(len, side)) < MINSIDE:
                continue
            o += (a[u] > 0).any()
            e += (np.mean(side[0]) + np.mean(side[1])) / 2
    return o, e


def local(r, off):
    """The dip belongs to the day itself: two to four days off, at least half of it is gone."""
    return off >= (1 + r) / 2


def show(name, w, rng, **kw):
    rows, lost = table(w, **kw)
    r = ratio(rows, rng)
    o, e = (rows[:, 2].sum(), rows[:, 3].sum()) if len(rows) else (0, 0)
    print(f"{name:46s} visits {len(rows):3d}  heard {o:3.0f}  expected {e:5.1f}  ratio {r[0]:.2f} "
          f"({r[1]:.2f} to {r[2]:.2f})  left out {lost['few hours recorded']}+{lost['reference']}")
    return r


def score(real):
    rng = np.random.default_rng(20261225)
    print("MAIN: type A within 24 h of a visit of type B, without the hours of B and one hour beside them")
    main_r = show("all five sites", real, rng)
    off = offdays(real)
    h = show("  SCB_H", real, rng, sites=["SCB_H"])
    rest = show("  the other four", real, rng, sites=SITES[1:])
    v = verdict(*main_r)
    print(f"two to four days off, ratio {off:.2f}")
    if v == "apart":
        ok = [local(main_r[0], off), h[0] < 1 and rest[0] < 1]
        v = "YES, they keep apart" if all(ok) else f"APART, BUT day itself {ok[0]}, both parts {ok[1]}"
    elif v == "together":
        v = "NO, together more often than expected"
    elif v == "no halving":
        v = "NO, a halving is excluded"
    else:
        v = "UNDECIDED"
    print("VERDICT", v)
    print("\nPLANNED SECOND LOOKS")
    for s in SITES[1:]:
        show("  " + s, real, rng, sites=[s])
    show("hours of B and one hour beside them", real, rng, part="inside")
    show("whole window with those hours", real, rng, part="all")
    show("A in the 24 h before B comes", real, rng, part="before")
    show("A in the 24 h after B has gone", real, rng, part="after")
    show("B visits of 10 minutes or more", real, rng, minmin=10)
    show("turned round: B near a visit of A", real, rng, flip=True)
    for y, n in ((slice(0, 24 * 2374), "until June 2014"), (slice(24 * 2374, NH), "from July 2014")):
        w = {}
        for s in SITES:
            m = np.zeros(NH, bool); m[y] = True
            w[s] = (real[s][0] & m, real[s][1] * m, real[s][2] * m)
        show(n, w, rng)
    print("A at another recorder, 60 km or more away")
    for s, c in (("SCB_H", "SCB_N"), ("SCB_H", "SCB_M"), ("SCB_N", "SCB_H"), ("SCB_N", "SCB_M"), ("SCB_M", "SCB_H"), ("SCB_M", "SCB_N")):
        show(f"  B at {s}, A at {c}", real, rng, sites=[s], cross=c)
    print("days from the B visit: ratio")
    for d in range(-6, 7):
        o, e = shifted(real, d)
        print(f"  {d:+d}: {o:.0f} heard, {e:.1f} expected, {o / e:.2f}")


if __name__ == "__main__":
    main()
