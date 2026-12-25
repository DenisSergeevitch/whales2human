"""Checks chosen AFTER the score of gulf.py.   python3 -I after.py gulf-5min.csv.xz"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gulf as G
import masking as M

path = sys.argv[1]
data = G.Gulf(path)
rows = G.read(path)
rng = np.random.default_rng(5)
usual, got = data.usual(data.first)
keep = got >= M.LEAST
real = data.window(data.first)
seen = real > 0
c, size, span = data.clicks, data.size, data.span[None, :]
week = data.first % data.bins // (7 * M.DAY)
WEEKS = week.max() + 1
d = c > 0


def show(name, which, visits=True, m=seen):
    v = keep & visits
    if not (which & v[:, None]).any():
        return print(f"  {name:58s} none")
    s = G.share(data, m, usual, data.first, v, which, rng)
    print(f"  {name:58s} {s[0]:+.3f} ({s[1]:+.3f} to {s[2]:+.3f})   pieces {int((which & v[:, None]).sum())}, with whale {s[3]}, expected {s[4]:.0f}")


def ranged(parts, f, wk, draws=2000):
    w = [np.bincount(wk, weights=np.asarray(p, float), minlength=wk.max() + 1) for p in parts]
    pick = rng.multinomial(len(w[0]), np.ones(len(w[0])) / len(w[0]), draws)
    with np.errstate(all="ignore"):
        lo, hi = np.nanpercentile(f(*[pick @ x for x in w]), [2.5, 97.5])
    return f"{f(*[x.sum() for x in w]):+.3f} ({lo:+.3f} to {hi:+.3f})"


print("1. Loss by dolphin clicks, finer")
for lo, hi in ((1, 25), (25, 75), (75, 200), (200, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 1e9)):
    show(f"{lo:.0f} to {hi:.0f}", (c >= lo) & (c < hi))

print("2. 1,000 or more dolphin clicks, by recorder and kind")
heavy = c >= M.HEAVY
for j, s in enumerate(G.SITES):
    show(s, heavy, data.site == j)
cell = np.minimum(data.first[:, None] + data.span, len(data.dose) - 1)
for k, n in zip(data.kinds, G.KINDS.values()):
    show("mostly " + n, heavy & (k[cell] * data.inside > c / 2))
for a, b in ((0, 180), (180, 400)):
    show(f"weeks {a} to {b}", heavy, (week >= a) & (week < b))

print("3. Is the loss in the heavy pieces, or in the whole of the visits that hold them?")
big = heavy.any(1)
show("heavy pieces", heavy, big)
show("under 1,000 clicks, in visits with a heavy piece", d & ~heavy, big)
show("under 200 clicks, in visits with a heavy piece", d & (c < M.LIGHT), big)
show("quiet pieces inside visits with a heavy piece", G.inner(data), big)
show("visits without a heavy piece, all dolphin pieces", d, ~big)
near = np.zeros_like(heavy)
near[:, 1:] |= heavy[:, :-1]
near[:, :-1] |= heavy[:, 1:]
show("piece beside a heavy one, itself with 1 to 999 clicks", near & d & ~heavy)

print("4. Steps between neighbours in a visit: loss in the piece with more dolphin clicks")
for a, b in ((200, 1000), (100, 1000), (500, 1000), (1000, 2000), (1000, 4000), (200, 500)):
    x, y, s, t = c[:, :-1], c[:, 1:], seen[:, :-1], seen[:, 1:]
    up, dn = (x > 0) & (x < a) & (y >= b) & keep[:, None], (x >= b) & (y > 0) & (y < a) & keep[:, None]
    p = [(t & up).sum(1), (s & up).sum(1), up.sum(1), (s & dn).sum(1), (t & dn).sum(1), dn.sum(1)]
    one = int(((s != t) & (up | dn)).sum())
    print(f"  under {a}, {b} or more: " + ranged(p, lambda th, tl, n, dh, dl, m: 1 - (th / n + dh / m) / (tl / n + dl / m), week)
          + f"   steps {int(up.sum() + dn.sum())}, in which only one of the two holds a whale {one}")

print("5. The printed 85% rule. Whale pieces by dolphin clicks per whale click: real, and expected if usual whales met these dolphins")
have = np.zeros(len(size), int)
bands = [(0, .2), (.2, 1), (1, 5.67), (5.67, 30), (30, 1e9)]
exp = np.zeros((len(bands), len(size)))
for k in range(1, M.REACH + 1):
    for s in (k, -k):
        r = np.flatnonzero((have < M.WANT) & keep)
        r = r[data.free(data.first[r], size[r], s)]
        w = data.window(data.first[r] + M.DAY * s, r)
        with np.errstate(all="ignore"):
            q = np.where((w > 0) & d[r], c[r] / w, -1)
        for i, (a, b) in enumerate(bands):
            exp[i, r] += ((q > a) & (q <= b)).sum(1) / got[r]
        have[r] += 1
n = size[:, None]
side = ((span >= -7) & (span <= -2)) | ((span >= n + 1) & (span <= n + 6))
level = ((seen & side).sum(1) * d.sum(1) * keep).sum() / ((usual * side).sum(1) * d.sum(1) * keep).sum()
with np.errstate(all="ignore"):
    q = np.where((real > 0) & d & keep[:, None], c / real, -1)
for i, (a, b) in enumerate(bands):
    o = ((q > a) & (q <= b)).sum(1)
    print(f"  {a:g} to {b:g} dolphin clicks per whale click: missing " + ranged([o, exp[i] * keep], lambda x, y: 1 - x / y / level, week) + f"   seen {o.sum()}, expected {exp[i].sum() * level:.0f}")

print("6. Are pieces cut from the whale list more often when many dolphins click? Share not recorded there, inside the dolphin lists' recording")
for j, s in enumerate(G.SITES):
    k = [rows[s, n] for n in G.KINDS.values() if (s, n) in rows]
    on = np.all([x >= 0 for x in k], 0)
    dose = sum(np.maximum(x, 0) for x in k)
    gone = rows[s, "sperm"] < 0
    print(f"  {s}: no dolphins {gone[on & (dose == 0)].mean():.3f}   under 200 {gone[on & (dose > 0) & (dose < 200)].mean():.3f}   200 to 999 {gone[on & (dose >= 200) & (dose < 1000)].mean():.3f}"
          f"   1,000 or more {gone[on & (dose >= 1000)].mean():.3f}   | share of recorded time: any dolphin {(dose[on] > 0).mean():.3f}, 1,000 or more {(dose[on] >= 1000).mean():.4f}")

print("7. All visits, also over 3 h and with gaps in the record: a dolphin piece against the quiet piece next to it")
D, W, H = (x.reshape(3, -1) for x in (data.dose, data.whale > 0, data.heard))
f7 = lambda a, b, n, e, f, m: 1 - (a / n + e / m) / (b / n + f / m)
for name, lo in (("any number of dolphin clicks", 1), ("1,000 or more", 1000)):
    p = np.zeros((6, WEEKS + 1))
    for j in range(3):
        on, w, ok = D[j] >= lo, W[j], H[j][:-1] & H[j][1:]
        off = D[j] == 0
        up, dn = ok & off[:-1] & on[1:], ok & on[:-1] & off[1:]
        wk = np.arange(len(up)) // 2016
        for i, x in enumerate((up & w[1:], up & w[:-1], up, dn & w[:-1], dn & w[1:], dn)):
            p[i] += np.bincount(wk, weights=x, minlength=WEEKS + 1)[:WEEKS + 1]
    print(f"  {name}: " + ranged(p, f7, np.arange(WEEKS + 1)) + f"   changes {int(p[2].sum() + p[5].sum())}")

print("8. Whales heard on both sides, or on one: visits of a single piece")
one = keep & (size == 1)
a, b = seen[:, M.QUIET - 1], seen[np.arange(len(size)), M.QUIET + size]
for name, v in (("neither", ~a & ~b), ("one", a ^ b), ("both", a & b)):
    r = one & v
    print(f"  {name:8s} visits {r.sum()}, with whale {(seen & d)[r].sum()} = {(seen & d)[r].sum() / max(r.sum(), 1):.3f}")
u = np.zeros((3, 2))
have = np.zeros(len(size), int)
for k in range(1, M.REACH + 1):
    for s in (k, -k):
        r = np.flatnonzero((have < M.WANT) & one)
        r = r[data.free(data.first[r], size[r], s)]
        w = data.window(data.first[r] + M.DAY * s, r) > 0
        z = w[:, M.QUIET - 1].astype(int) + w[:, M.QUIET + 1]
        for i in range(3):
            u[i] += w[z == i, M.QUIET].sum(), (z == i).sum()
        have[r] += 1
print("  usual days, neither / one / both:", " ".join(f"{x / y:.3f}" for x, y in u))

print("9. Clicks counted in pieces that keep the whale: middle value during and beside the visit, and on usual days during")
print("  any dolphins", np.median(real[seen & d & keep[:, None]]), np.median(real[seen & side & keep[:, None]]),
      "  1,000 or more", np.median(real[seen & heavy & keep[:, None]]), " beside those visits", np.median(real[seen & side & (keep & big)[:, None]]))

print("10. Could misnamed whales hide a loss? If whale clicks were called dolphin, whales would be commoner beside short visits than on usual days")
for lo, hi in ((1, 1), (2, 3), (4, 12), (13, 36)):
    v = keep & (size >= lo) & (size <= hi)
    p = [(seen & side).sum(1) * v, (usual * side).sum(1) * v]
    print(f"  visits of {lo} to {hi} pieces: {v.sum()}, whales beside them against usual days " + ranged(p, lambda a, b: a / b, week))
    show("   loss in their dolphin pieces", d, v)

print("11. The same kinds of dolphin at Mississippi Canyon alone, few clicks (under 200)")
for k, nme in zip(data.kinds, G.KINDS.values()):
    k = (k[cell] > 0) & data.inside
    show(nme + ", under 200 clicks", k & (c < 200), data.site == 0)

print("12. Chance: 300 sets of real visits moved to days without dolphins, nothing planted. How often is 1,000 or more as low as in the score?")
for rule in ("each visit alone", "whole weeks together"):
    out = []
    for _ in range(300):
        first, ok = M.choose(data, rng, None) if rule == "each visit alone" else G.together(data, rng)
        u, g = data.usual(first)
        k = ok & (g >= M.LEAST)
        t = {a: b.sum() for a, b in M.measure(data, data.window(first) > 0, u, first, k).items()}
        out.append([M.loss(t, "all"), M.loss(t, "heavy"), M.loss(t, "heavy") - M.loss(t, "light")])
    out = np.array(out)
    print(f"  {rule}: all pieces: mean {out[:, 0].mean():+.3f}, scatter {out[:, 0].std():.3f}, largest {out[:, 0].max():+.3f};  1,000 or more: mean {out[:, 1].mean():+.3f}, scatter {out[:, 1].std():.3f}, largest {out[:, 1].max():+.3f}, sets at .178 or above {(out[:, 1] >= .178).sum()}")

print("13. Share of recorded time with 1,000 or more dolphin clicks, by hour (universal time), the hour with most")
for j, s in enumerate(G.SITES):
    dd, hh = data.dose.reshape(3, -1)[j], data.heard.reshape(3, -1)[j]
    h = np.arange(len(dd)) % 288 // 12
    v = [(dd[hh & (h == i)] >= 1000).mean() for i in range(24)]
    a = [(dd[hh & (h == i)] > 0).mean() for i in range(24)]
    print(f"  {s}: {max(v):.3f} at {int(np.argmax(v))} h; any dolphin {max(a):.3f} at {int(np.argmax(a))} h")
