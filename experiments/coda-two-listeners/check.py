"""Independent recount of the a/i listener study, written from plan.md and the source files alone.

Run:  python check.py FOLDER      (FOLDER holds the CSV files, clips/, letters.py and letters.json; needs numpy, soundfile)
"""
import csv, math, sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import numpy as np

STEP = 234.375
CENTRES = 2500 * np.exp(np.arange(14) / 12)
LOW, HIGH = (CENTRES >= 3000) & (CENTRES < 5000), CENTRES >= 5000
BROAD = LOW / LOW.sum() - HIGH / HIGH.sum()
_Q = np.linalg.qr(np.c_[np.ones(14), np.log(CENTRES), BROAD])[0]
DETAIL = np.eye(14) - _Q @ _Q.T            # removes mean, slope and broad balance

def table(path):
    with open(path, newline="") as f: return list(csv.DictReader(f))

def load(base):
    """Codas with spectra and S19A metadata: dicts with id, tag, type, n, t, whale, label, depth, P (clicks, bins), balance, L."""
    spec, first = defaultdict(list), {}
    for r in table(base / "clickspec.csv"): spec[r["codanum"]].append([float(v) for v in list(r.values())[2:]])
    for line, r in enumerate(table(base / "retag.csv"), 2): first.setdefault(r["codaNUM2018"], (line, r))
    context = {int(r["row"]): r for r in table(base / "retag_context.csv")}
    f = np.arange(257) * STEP
    b = CENTRES / (12 * 5 * math.pi / 16)
    W = (1 + ((f - CENTRES[:, None]) / b[:, None]) ** 2) ** -4.; W /= W.sum(1, keepdims=True)
    out = []
    for m in table(base / "codamd.csv"):
        k = m["codanum"]
        if k not in first or k not in spec: continue
        line, r = first[k]; P = np.array(spec[k]); c = context[line]
        low, high = P[:, (f >= 3000) & (f < 5000)].mean(1), P[:, (f >= 5000) & (f < 8000)].mean(1)
        n = int(r["nClicks"]); usable = c["motion"] == "ok" and c["dual_credit"] == "0" and c["depth_m"]
        out.append(dict(id=k, tag=r["Tag"], type=m["codatype"], n=len(P), t=float(r["TsTo"]), whale=m["whale"], label=m["handv"],
                        depth=float(c["depth_m"]) if usable else math.nan, balance=float(np.median(10 * np.log10(low / high))),
                        L=10 * np.log10(P @ W.T), clicks=np.cumsum([0] + [float(r[f"ICI{i}"]) for i in range(1, n)])))
    return out

def comparable(codas):
    """All pairs of labelled codas with the same tag, coda type and number of clicks (at least four)."""
    groups = defaultdict(list)
    for c in codas:
        if c["label"] in ("a", "i") and c["n"] >= 4: groups[c["tag"], c["type"], c["n"]].append(c)
    return [p for g in groups.values() for p in combinations(g, 2)]

def match(pairs, limit=1., near=None):
    """Disjoint a/i pairs of equal balance, closest in time first."""
    ok = [p for p in pairs if p[0]["label"] != p[1]["label"] and abs(p[0]["balance"] - p[1]["balance"]) <= limit
          and (near is None or abs(p[0]["depth"] - p[1]["depth"]) <= near)]
    used, out = set(), []
    for p in sorted(ok, key=lambda p: abs(p[0]["t"] - p[1]["t"])):
        if not used & {p[0]["id"], p[1]["id"]}:
            used |= {p[0]["id"], p[1]["id"]}; out.append(p if p[0]["label"] == "a" else p[::-1])
    return out

def correct(a, i, sigma, detail):
    """Share correct of one listener on one pair: direction from half the clicks, difference from the other half, both ways."""
    res = []
    for k in (0, 1):
        d = a[k::2].mean(0) - i[k::2].mean(0)
        w = DETAIL @ d if detail else BROAD * np.sign(BROAD @ d)
        x, y = a[1 - k::2] @ w, i[1 - k::2] @ w
        var = (((x - x.mean()) ** 2).sum() + ((y - y.mean()) ** 2).sum()) / (len(x) + len(y) - 2)
        res.append((x.mean() - y.mean()) / math.sqrt(var + sigma ** 2 * (w @ w)))
    return np.mean([.5 * (1 + math.erf(d / 2)) for d in res])       # Phi(d / sqrt 2)

def left_out(v):
    v = np.array(v); return [(v.sum() - x) / (len(v) - 1) for x in v]

def listeners(pairs, name):
    print(f"\n{name}: {len(pairs)} pairs", dict(Counter(p[0]["whale"] for p in pairs)))
    for sigma in (1, 2, 4):
        by = defaultdict(list)
        for a, i in pairs: by[a["whale"]].append([correct(a["L"], i["L"], sigma, d) for d in (False, True)])
        m = np.array([np.mean(v, 0) for v in by.values()]); diff = m[:, 1] - m[:, 0]; lo = left_out(diff)
        print(f"  {sigma} dB: broad {m[:, 0].mean():.1%} detail {m[:, 1].mean():.1%} difference {100 * diff.mean():.1f} "
              f"(without one whale {100 * min(lo):.1f} to {100 * max(lo):.1f})")

def excess(pairs, name, test):
    by = defaultdict(lambda: ([], []))
    for p, q in pairs:
        if abs(p["t"] - q["t"]) <= 600 and test(abs(p["depth"] - q["depth"])):
            by[p["whale"]][p["label"] == q["label"]].append(abs(p["balance"] - q["balance"]))
    print(f"\n{name}"); e = []
    for w, (ai, same) in by.items():
        if min(len(ai), len(same)) < 5: continue
        e.append(np.median(ai) - np.median(same))
        print(f"  {w}: a-i {np.median(ai):.2f} dB ({len(ai)}), same {np.median(same):.2f} dB ({len(same)}), excess {e[-1]:.2f}")
    if len(e) > 1: print(f"  mean excess {np.mean(e):.2f} dB, without one whale {min(left_out(e)):.2f} to {max(left_out(e)):.2f}")

def overloaded(x, sr, t):
    s = x[round((t - .005) * sr):round((t + .00375) * sr) + 1].astype(int); s = s * np.sign(s[np.abs(s).argmax()])
    run = best = 0
    for high in s >= .95 * s.max(): run = run + 1 if high else 0; best = max(best, run)
    return s.max() >= 28000 and best >= 4

def letters(base, codas):
    sys.path.insert(0, str(base)); import letters as L; import soundfile as sf
    info, rows, coda_rows = {c["id"]: c for c in codas}, [], []
    spec = {(r["codanum"], int(r["clicknum"])): np.log([float(v) for v in list(r.values())[2:]]) for r in table(base / "clickspec.csv")}
    for r in table(base / "clips.csv"):
        c = info[r["coda"]]; x, sr = sf.read(base / "clips" / (r["clip"] + ".wav"), dtype="int16", always_2d=True)
        t = .5 + c["clicks"]; sound, back = L.measure(x[:, 0] / 32768, sr, t); z = L.shape(sound, back)
        names = [L.NAMES[k] for k in L.nearest(z)]; count = Counter(names); odd = int(r["clip"]) % 2
        coda_rows.append((odd, c["label"], max("AOUEI", key=lambda n: (count[n], -"AOUEI".index(n)))))
        for k, (q, n) in enumerate(zip(t, names)):
            rows.append((odd, c["label"], n, overloaded(x[:, 0], sr, q), z[k], spec.get((c["id"], k + 1))))
    show = lambda q: " ".join(f"{n}{Counter(q)[n]}" for n in "AOUEI") + f" of {len(q)}"
    for y in "ai": print(f"\n{y}: clicks {show([r[2] for r in rows if r[1] == y])}; codas {show([n for _, l, n in coda_rows if l == y])}", end="")
    share = lambda odd, y, s: np.mean([n in s for o, l, n in coda_rows if o == odd and l == y])
    rule = [n for n in "AOUEI" if share(1, "i", n) > share(1, "a", n)]
    hit, false = share(0, "i", rule), share(0, "a", rule)
    print(f"\nletters that mean i on odd clips: {rule}; even clips: i {hit:.1%}, a {1 - false:.1%}, balanced {(hit + 1 - false) / 2:.1%}")
    for o in (True, False): print("i codas,", "overloaded" if o else "clean", show([r[2] for r in rows if r[1] == "i" and r[3] == o]))
    print("a codas, overloaded", sum(r[3] for r in rows if r[1] == "a"), "of", sum(r[1] == "a" for r in rows))
    both = [r for r in rows if r[5] is not None]; odd = np.array([r[0] for r in both]) == 1
    f = np.arange(257) * STEP; p = L.standard(np.array([np.interp(L.PITCH[:23], f, r[5]) for r in both])); z = np.array([r[4] for r in both])
    kept = np.array([L.NAMES[k] for k in L.nearest(L.standard(p + (z - p)[odd].mean(0)))]) == [r[2] for r in both]
    print(f"letters kept from published spectra, even clips: {kept[~odd].sum()} of {(~odd).sum()} = {kept[~odd].mean():.1%}")
    return rows, coda_rows

if __name__ == "__main__":
    base = Path(sys.argv[1]).resolve(); codas = load(base); pairs = comparable(codas)
    listeners(match(pairs), "Part 1, equal balance")
    listeners(match(pairs, near=5), "Part 2.1, equal balance within 5 m")
    excess(pairs, "Part 2.2, within 5 m", lambda d: d <= 5)
    excess(pairs, "Part 2.2, beyond 20 m", lambda d: d > 20)
    letters(base, codas)
