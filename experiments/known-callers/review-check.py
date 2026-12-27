"""Independent review of T-2627, written from plan.md and the texts of T-737, T-465 and T-2357.
Shares no code with score.py, readers.py, posthoc.py or check.py. Standard library only.

python3 -I experiments/known-callers/review-check.py INPUTS counts | attack
"""
import bisect, collections, io, math, random, re, statistics as st, struct, sys, zipfile, zlib
import xml.etree.ElementTree as ET

ROOT, MODE = sys.argv[1], sys.argv[2]
Z = lambda p: zipfile.ZipFile(ROOT + "/" + p)
CODA = 1.008


# ------------------------------------------------------------------ inputs

class Mat:
    """Just enough of MATLAB 5: numbers, cells and structs."""
    FMT = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d", 12: "q", 13: "Q"}

    def __init__(self, blob):
        self.vars, pos = {}, 128
        while pos < len(blob):
            kind, body, pos = self.tag(blob, pos)
            if kind == 15:
                kind, body, _ = self.tag(zlib.decompress(body), 0)
            if kind == 14:
                name, val = self.matrix(body)
                self.vars[name] = val

    @staticmethod
    def tag(b, p):
        a, n = struct.unpack_from("<II", b, p)
        if a >> 16:
            return a & 0xFFFF, b[p + 4:p + 4 + (a >> 16)], p + 8
        q = p + 8 + n
        return a, b[p + 8:q], q if a == 15 else q + (-n) % 8

    def numbers(self, kind, body):
        f = self.FMT[kind]
        return [x[0] for x in struct.iter_unpack("<" + f, body)]

    def matrix(self, b):
        if not b:
            return "", []
        el, p = [], 0
        while p < len(b):
            k, body, p = self.tag(b, p)
            el.append((k, body))
        cls, name = el[0][1][0], el[2][1].decode()
        if cls == 1:
            return name, [self.matrix(x)[1] for _, x in el[3:]]
        if cls == 2:
            w = self.numbers(*el[3])[0]
            keys = [el[4][1][i:i + w].split(b"\0")[0].decode() for i in range(0, len(el[4][1]), w)]
            vals = [self.matrix(x)[1] for _, x in el[5:]]
            return name, [dict(zip(keys, vals[i:i + len(keys)])) for i in range(0, len(vals), len(keys))]
        if cls == 4 or len(el) < 4 or el[3][0] not in self.FMT:
            return name, []
        return name, self.numbers(*el[3])


def merge(v, gap=0.0):
    out = []
    for a, b in sorted(v):
        if out and (a <= out[-1][1] or a - out[-1][1] < gap):
            out[-1] = (out[-1][0], max(b, out[-1][1]))
        else:
            out.append((a, b))
    return out


def apart():
    z, ses = Z("marmoset-model-11505713/data.zip"), []
    for n in z.namelist():
        m = re.fullmatch(r"vocal_turn_taking_data/two_monkey/([^/]+)/call_data_v2\.mat", n)
        if m:
            var = [v for k, v in Mat(z.read(n)).vars.items() if "call" in k][0]
            two = [merge([(c[i] / 41.3302, c[i + len(c) // 2] / 41.3302) for i in range(len(c) // 2)]) for c in var]
            ses.append((m[1].lower().split("_")[:2], two))
    used, out = set(), []
    for ids, two in sorted(ses, key=lambda s: (-min(map(len, s[1])), s[0])):
        if min(map(len, two)) >= 10 and not used & set(ids):
            used |= set(ids)
            out.append(two)
    return out


def cage():
    d = Mat(Z("marmoset-pairs-osf-pswqd/annotations.zip").read("annotations.mat")).vars["dataset"][:10]
    return [[merge(zip(p[f"animal{k}_ts"], p[f"animal{k}_tstp"])) for k in (1, 2)] for p in d]


def people(kind):
    z, who, out, lost = Z("AMI/ami_public_manual_1.6.2.zip"), {}, {}, collections.Counter()
    for m in ET.fromstring(z.read("corpusResources/meetings.xml")):
        for x in m:
            if x.get("nxt_agent"):
                who[m.get("observation"), x.get("nxt_agent")] = x.get("global_name")
    for n in sorted(z.namelist()):
        m = re.fullmatch(r"words/((ES|IS|TS)\d{4})(\w)\.(\w)\.words\.xml", n)
        if not m:
            continue
        v = []
        for e in ET.fromstring(z.read(n)):
            if kind == "laugh":
                ok = e.tag == "vocalsound" and e.get("type") == "laugh"
            else:
                ok = e.tag == "w" and e.get("punc") != "true" and any(c.isalnum() or c == "_" for c in e.text or "")
            if ok:
                a, b = e.get("starttime"), e.get("endtime")
                if a and b and (float(b) > float(a) or kind == "talk" and float(b) == float(a)):
                    v.append((float(a), float(b)))
                else:
                    lost["no times" if not (a and b) else "no length"] += 1
        off = 1e4 * (ord(m[3]) - 97)
        out.setdefault(m[1], collections.defaultdict(list))[who[m[1] + m[3], m[4]]] += \
            [(a + off, b + off) for a, b in merge(v, 0.5)]
    return [list(g.values()) for _, g in sorted(out.items())], lost


def table(rel):
    z, ns = Z("bushcricket-4986196/" + rel), "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    words = ["".join(t.text or "" for t in s.iter(ns + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    cells = {}
    for c in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(ns + "c"):
        v = c.find(ns + "v")
        if v is not None and v.text:
            col, row = re.fullmatch(r"([A-Z]+)(\d+)", c.get("r")).groups()
            n = 0
            for ch in col:
                n = 26 * n + ord(ch) - 64
            if c.get("t") == "s":
                cells[int(row), n] = words[int(v.text)]
            elif c.get("t") != "e":            # leave out #DIV/0! and the like
                cells[int(row), n] = float(v.text)
    return cells


def crickets():
    per, lag, full = map(table, ("Chorus_vs_Solo_Chirp_period.xlsx", "Mean_time_lag_in_a_chorus.xlsx",
                                 "DeltaT_vs_rmsAmplitude_.xlsx"))
    L = st.median(v for (r, c), v in full.items() if r > 4 and c in (9, 15, 21, 27) and isinstance(v, float) and v)
    want, now = {}, None
    for r in range(4, max(k[0] for k in lag) + 1):
        now = lag.get((r, 4), now)
        x = [lag.get((r, c)) for c in (5, 6, 7, 8)]
        if all(isinstance(v, float) for v in x):
            want.setdefault(now, []).append(x)
    heads = {}
    for (r, c), v in per.items():
        if r == 4 and isinstance(v, str) and re.search(r"\d{6}$", v):
            d = re.search(r"(\d\d)(\d\d)(\d\d)$", v)
            heads["_".join(d.groups())] = c
    out = []
    for name, d in want.items():
        best = None
        for c0 in ([heads[name], heads[name] - 1] if name in heads else []):
            p = [[per[r, c0 + j] for r in range(5, max(k[0] for k in per) + 1)
                  if isinstance(per.get((r, c0 + j)), float)] for j in range(4)]
            if min(map(len, p)) < len(d) - 1:
                continue
            t = [[d[0][j]] for j in range(4)]
            for j in range(4):
                for r in range(len(d) - 1):
                    t[j].append(t[j][-1] + p[j][r])
            worst = max(abs(t[j][r] - min(q[r] for q in t) - d[r][j]) for r in range(len(d)) for j in range(4))
            best = min(best or (9e9, None), (worst, t))
        if best and best[0] <= 0.005:
            out.append([[(s, s + L) for s in q] for q in best[1]])
    return out


# ------------------------------------------------------------------ one group -> two voices in whale time

def view(g, scale, other=None, lag=0.0):
    """Returns (own calls, others' calls), cut at the 200th own call."""
    f = max(range(len(g)), key=lambda i: (len(g[i]), -i))
    own = [(a * scale, b * scale) for a, b in g[f]]
    src, skip = (g, f) if other is None else (other, max(range(len(other)), key=lambda i: (len(other[i]), -i)))
    oth = sorted((a * scale, b * scale) for i, v in enumerate(src) if i != skip for a, b in v)
    if other is not None:
        d = own[0][0] - oth[0][0] + lag
        oth = [(a + d, b + d) for a, b in oth]
    own = own[:200]
    if len(own) == 200:
        oth = [c for c in oth if c[0] < own[-1][0]]
    return own, oth


def spells(own, oth):
    out = []
    for a, b, k in sorted([(a, b, 0) for a, b in own] + [(a, b, 1) for a, b in oth]):
        if out and a <= out[-1][1] + 30:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b, ([], [])])
        out[-1][2][k].append((a, b))
    return out


def slides(own, oth, step=0.05):
    """near, before, after: observed and mean over slides of 2 to 10 s either way (grid)."""
    O, E = [0] * 3, [0.0] * 3
    us = [s * (2 + (i + .5) * step) for i in range(int(8 / step)) for s in (1, -1)]
    for a, b, (w, o) in spells(own, oth):
        if len(w) < 2 or len(o) < 2 or b - a < 25:
            continue
        ws, os_ = [x[0] for x in w], sorted(x[0] for x in o)

        def tally(x):
            n = [0, 0, 0]
            for t in ws:
                i, j, k, l = (bisect.bisect_left(x, t + q) for q in (-1, -.15, .15, 1))
                n[0] += k - j
                n[1] += j - i
                n[2] += l - k
            return n
        O = [p + q for p, q in zip(O, tally(os_))]
        for u in us:
            E = [p + q / len(us) for p, q in zip(E, tally(sorted((x - a + u) % (b - a) + a for x in os_)))]
    return O, E


def silences(own, oth):
    out = []
    for a, b, (w, _) in spells(own, oth):
        for i, (s, e) in enumerate(w):
            nxt = w[i + 1][0] if i + 1 < len(w) else None
            hit = nxt is not None and nxt - e <= 60
            L = (nxt if hit else min(e + 60, b)) - e
            if L > 1e-9:
                out.append((e, L, hit))
    return out


def cox(own, oth, which):
    """Rows [(x of the start, Counter of x over silences at risk)] for one group."""
    ons, ends, mine = [a for a, _ in oth], sorted(b for _, b in oth), [b for _, b in own]
    eps = 1e-9
    n = lambda v, lo, hi: bisect.bisect_right(v, hi + eps) - bisect.bisect_right(v, lo + eps)

    def x(t):
        zend, many = n(ends, t - 2, t) > 0, math.log1p(n(ends, t - 60, t - 2))
        w = math.log1p(n(mine, t - 60, t))
        if which == "pause":
            return (zend, many, w)
        return (n(ons, t - 1, t) > 0, zend, many, math.log1p(n(ons, t - 60, t - 1)), w)
    S = silences(own, oth)
    return [(x(e + L), collections.Counter(x(e2 + L) for e2, L2, _ in S if L2 >= L - eps)) for e, L, hit in S if hit]


def solve(A, b):
    M, n = [r[:] + [v] for r, v in zip(A, b)], len(b)
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[p] = M[p], M[i]
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]
                M[r] = [u - f * v for u, v in zip(M[r], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit(groups, p):
    """Penalised (1/2 |b|^2) partial likelihood; group gradients and Hessians at the optimum."""
    b = [0.0] * p
    for _ in range(40):
        parts = []
        for D in groups:
            g, H = [0.0] * p, [[0.0] * p for _ in range(p)]
            for x, risk in D:
                w = {k: m * math.exp(sum(u * v for u, v in zip(b, k))) for k, m in risk.items()}
                S = sum(w.values())
                mu = [sum(v * k[i] for k, v in w.items()) / S for i in range(p)]
                for i in range(p):
                    g[i] += x[i] - mu[i]
                    for j in range(p):
                        H[i][j] += sum(v * k[i] * k[j] for k, v in w.items()) / S - mu[i] * mu[j]
            parts.append((g, H))
        d = step(parts, [1] * len(parts), b)
        b = [u + v for u, v in zip(b, d)]
        if max(map(abs, d)) < 1e-9:
            break
    return b, parts


def step(parts, mult, b):
    p = len(b)
    return solve([[sum(m * H[i][j] for m, (_, H) in zip(mult, parts)) + (i == j) for j in range(p)] for i in range(p)],
                 [sum(m * g[i] for m, (g, _) in zip(mult, parts)) - b[i] for i in range(p)])


def quant(xs, level):
    xs = sorted(xs)
    a = (1 - level) / 2
    return xs[int(a * len(xs))], xs[min(len(xs) - 1, int((1 - a) * len(xs)))]


def measure(views, B=1000, seed=1, pause=True):
    rng, G = random.Random(seed), len(views)
    draws = [collections.Counter(rng.randrange(G) for _ in range(G)) for _ in range(B)]
    draws = [[c[i] for i in range(G)] for c in draws]
    res, xs = {}, {}
    for k, p in (("join", 5), ("pause", 3)) if pause else (("join", 5),):
        D = [cox(*v, k) for v in views]
        b, parts = fit(D, p)
        xs[k] = [math.exp(b[0] + max(-3, min(3, step(parts, m, b)[0]))) for m in draws]
        res[k] = math.exp(b[0])
        if k == "join":
            res["starts"], res["cue"] = sum(map(len, D)), sum(x[0] for d in D for x, _ in d)
    T = [slides(*v) for v in views]
    for i, k in enumerate(("near", "before", "after")):
        r = lambda m: sum(q * t[0][i] for q, t in zip(m, T)) / max(1e-9, sum(q * t[1][i] for q, t in zip(m, T)))
        res[k], xs[k] = r([1] * G), [r(m) for m in draws]
        res[k + " n"] = sum(t[0][i] for t in T), sum(t[1][i] for t in T)
    side = {k: 1 if quant(xs[k], .98)[0] > 1 else -1 if quant(xs[k], .98)[1] < 1 else 0 for k in ("join", "before", "near")}
    if res["near n"][1] < 5 or res["starts"] < 100:
        res["name"] = "too few"
    elif side["join"] == side["before"] == 1:
        res["name"] = "together" if side["near"] == 1 else "quick answers"
    elif side["join"] == side["before"] == -1 and side["near"] < 1:
        res["name"] = "in turn"
    else:
        res["name"] = "no sign"
    res["range"] = {k: quant(v, .95) for k, v in xs.items()}
    return res


def show(name, r):
    f = lambda k: "%.2f (%.2f-%.2f)" % ((r[k],) + r["range"][k]) if k in r else "-"
    print(f"{name}: starts {r['starts']}, with a cue {r['cue']} | join {f('join')} | near {f('near')} = {r['near n'][0]} / "
          f"{r['near n'][1]:.1f} | before {f('before')} | after {f('after')} | pause {f('pause')} | {r['name']}", flush=True)


def tamper(own, oth, how, q, rng):
    """One call wrongly becomes two callers' calls. Nothing else links the animals."""
    A, B = [], []
    for src, me, you in ((own, A, B), (oth, B, A)):
        for a, b in src:
            if rng.random() >= q:
                me.append((a, b))
            elif how == "split":              # the call is cut in two at a random point
                c = rng.uniform(a, b)
                me.append((a, c))
                you.append((c, b))
            else:                              # the call is listed twice, the second time 0 to 0.3 s late
                me.append((a, b))
                d = rng.uniform(0, 0.3)
                you.append((a + d, b + d))
    return merge(A), sorted(B)


if __name__ == "__main__":
    talk, lost_t = people("talk")
    laugh, lost_l = people("laugh")
    SETS = {"marmosets apart": apart(), "marmosets in one cage": cage(), "people talking": talk,
            "people laughing": laugh, "bushcrickets": crickets()}
    SC = {k: CODA / st.median(b - a for g in v for c in g for a, b in c) for k, v in SETS.items()}
    if MODE == "counts":
        for k, v in SETS.items():
            print(f"{k}: {len(v)} groups, scale {SC[k]:.3f}, calls {sum(len(c) for g in v for c in g)}")
            show("  as planned", measure([view(g, SC[k]) for g in v]))
        print("laughs left out:", dict(lost_l), "| words left out:", dict(lost_t))
        for k in ("people talking", "people laughing"):
            m = [len({int(a // 1e4) for a, _ in view(g, 1.0)[0]}) for g in SETS[k]]
            h = [sum(b - a for a, b, _ in spells(*view(g, 1.0))) / 60 for g in SETS[k]]
            print(f"{k}: meetings of the group reached before the 200th call: median {st.median(m)}, groups {collections.Counter(m)}")
        print("time scale of laughing (planned scale = 1):")
        for f in (0.5, 0.7, 0.85, 1.0, 1.2, 1.4, 2.0):
            r = measure([view(g, SC["people laughing"] * f) for g in laugh], B=200, pause=False)
            print(f"  x{f}: join {r['join']:.2f}, near {r['near']:.2f}, before {r['before']:.2f}")
    else:
        for k in ("marmosets in one cage", "people laughing", "marmosets apart", "people talking"):
            v, js, ps = SETS[k], [], []
            for i in range(20 if k != "people talking" else 5):
                rng = random.Random(f"{k}{i}")
                o = rng.sample(range(len(v)), len(v))
                r = measure([view(v[a], SC[k], v[o[(j + 1) % len(o)]], rng.uniform(0, 10)) for j, a in enumerate(o)], B=1)
                js.append(r["join"])
                ps.append(r["pause"])
            print(f"strangers, {k}: join median {st.median(js):.2f} ({min(js):.2f} to {max(js):.2f}), "
                  f"pause median {st.median(ps):.2f} ({min(ps):.2f} to {max(ps):.2f}), at or below 0.78 in "
                  f"{sum(p <= .78 for p in ps)} of {len(ps)}", flush=True)
        for k in ("marmosets apart", "bushcrickets"):
            v = SETS[k]
            for how in ("split", "listed twice"):
                for q in (0.03, 0.06, 0.10):
                    names, rs = collections.Counter(), []
                    for i in range(10):
                        rng = random.Random(f"{k}{how}{q}{i}")
                        o = rng.sample(range(len(v)), len(v))
                        r = measure([tamper(*view(v[a], SC[k], v[o[(j + 1) % len(o)]], rng.uniform(0, 10)), how, q, rng)
                                     for j, a in enumerate(o)], B=300, pause=True)
                        names[r["name"]] += 1
                        rs.append(r)
                    print(f"strangers with {q:.0%} of calls {how}, {k}: {dict(names)} | " + ", ".join(
                        f"{x} {st.median(r[x] for r in rs):.2f}" for x in ("join", "near", "before", "after", "pause")), flush=True)
