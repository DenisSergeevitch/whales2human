"""Shared loader and date bootstrap for five small S19A tests by @fatalbazuka. Stdlib only.

Streams are one tag and one REC. S19A's truncated REC `sw061b00` is split at its two
breaks of more than 600 s into the S01 sections 002, 003 and 004 (see T-417's correction).
sw106a codas ending at or after 30,655 s (suspected tag release, T-298) are dropped.
"""
import csv, hashlib, math, random, sys
from collections import Counter, defaultdict

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = ["sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090b"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a", "sw103a"]
SEED, DRAWS = 20261222, 4000


def load(path):
    """{tag: [stream, ...]}; a stream is a start-ordered list of codas."""
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("S19A checksum mismatch")
    by = defaultdict(lambda: defaultdict(list))
    for i, x in enumerate(csv.DictReader(raw.decode().splitlines()), start=2):
        if x["Tag"] not in DEV + LATER: continue
        g = [float(x["ICI%d" % k]) for k in range(1, 41)][:max(0, int(x["nClicks"]) - 1)]
        s, rec, T = float(x["TsTo"]), x["REC"], x["guy_coda_type"].strip()
        e = s + sum(g)
        if e <= s or (x["Tag"] == "sw106a" and e >= 30655): continue
        if rec == "sw061b00": rec += "2" if s < 15000 else "3" if s < 24000 else "4"
        if "NOISE" in T.upper(): T = ""
        by[x["Tag"]][rec].append(dict(row=i, role=x["Whale"], type=T, g=g, s=s, e=e, tag=x["Tag"], rec=rec))
    return {t: [sorted(v, key=lambda c: (c["s"], c["row"])) for _, v in sorted(by[t].items())] for t in by}


def twin(a, b):
    """Same click count and every gap within 2 ms: probably one coda credited twice."""
    return len(a["g"]) == len(b["g"]) and all(abs(p - q) < .002 for p, q in zip(a["g"], b["g"]))


def share(streams, b, T, guard=60.0):
    """Share of type T among the tag's typed codas starting more than `guard` s from b, or None if under 10."""
    ref = [c["type"] for st in streams for c in st if c["type"] and abs(c["s"] - b["s"]) > guard]
    return ref.count(T) / len(ref) if len(ref) >= 10 else None


def interval(by, stat):
    """95% percentile interval of stat(pooled events), resampling whole dates."""
    rng, ds, out = random.Random(SEED), sorted(d for d in by if by[d]), []
    for _ in range(DRAWS):
        v = stat([e for d in (rng.choice(ds) for _ in ds) for e in by[d]])
        if v is not None: out.append(v)
    out.sort()
    return (out[int(.025 * len(out))], out[int(.975 * len(out)) - 1], len(out)) if len(out) > 100 else (math.nan, math.nan, len(out))


def ols(rows):
    """Coefficients of y on x; rows are (x list, y). None if singular."""
    k = len(rows[0][0]) if rows else 0
    if len(rows) <= k: return None
    A = [[sum(x[i] * x[j] for x, _ in rows) for j in range(k)] + [sum(x[i] * y for x, y in rows)] for i in range(k)]
    for i in range(k):
        p = max(range(i, k), key=lambda r: abs(A[r][i]))
        if abs(A[p][i]) < 1e-9: return None
        A[i], A[p] = A[p], A[i]
        for r in range(k):
            if r != i:
                f = A[r][i] / A[i][i]
                A[r] = [u - f * v for u, v in zip(A[r], A[i])]
    return [A[i][k] / A[i][i] for i in range(k)]


def coef(evs, k=1):
    """Coefficient k of y on [1, cue, *covariates]; k=1 is the cue."""
    b = ols([([1.0, e["c"]] + e["z"], e["y"]) for e in evs])
    return None if b is None else b[k]


def forecast(by):
    """Leave one date out. Baseline [1, *known]; cue model adds the raw cue. Date-mean squared errors."""
    out = {}
    for d in sorted(by):
        tr = [e for o in by if o != d for e in by[o]]
        if not by[d] or not tr: continue
        f0 = ols([([1.0] + e["zr"], e["yr"]) for e in tr])
        f1 = ols([([1.0, e["cr"]] + e["zr"], e["yr"]) for e in tr])
        if f0 is None or f1 is None: continue
        err = lambda f, X: sum((e["yr"] - sum(p * q for p, q in zip(f, X(e)))) ** 2 for e in by[d]) / len(by[d])
        out[d] = (len(by[d]), err(f0, lambda e: [1.0] + e["zr"]), err(f1, lambda e: [1.0, e["cr"]] + e["zr"]))
    n = len(out)
    return (sum(v[1] for v in out.values()) / n, sum(v[2] for v in out.values()) / n, out) if n else None


def verdict(est, ci, mirror, gain, enough):
    if not enough or est is None: return "inconclusive (too few cases)"
    if est <= 0: return "retire"
    return "candidate" if ci[0] > 0 and mirror is not None and est > mirror and gain > 0 else "inconclusive"


def exchanges(st, gap):
    """Split a stream wherever no coda is in progress or has ended within `gap` s."""
    out = []
    for c in st:
        if out and c["s"] - max(p["e"] for p in out[-1]) <= gap: out[-1].append(c)
        else: out.append([c])
    return out


def simulate(seed, plant=""):
    """Seven artificial dates. Shared tempo and shared type habits, no listening unless planted:
    slow, short (crowd effects), dose (adopt a repeated type), close (opener stays longest), match (longer)."""
    rng, data = random.Random(seed), {}
    for t in DEV:
        data[t], row, clock, habit = [], 2, 0.0, rng.choice(["1+1+3", "Y", "Z"])
        for r in range(11):
            st, w = [], rng.gauss(0, .1)
            n = rng.choice([2, 2, 2, 3, 3, 4]); first = clock + 5
            roles = {str(k): first + (0 if k == 1 else rng.uniform(.8, 40 if k > 2 else 5)) for k in range(1, n + 1)}
            stop = {q: v + rng.uniform(15, 90) for q, v in roles.items()}
            own = {q: rng.choice([habit, habit, "1+1+3", "Y", "Z"]) for q in roles}; opened = []
            if plant == "close": stop["1"] = max(stop["1"], (max(stop.values()) + 5) if rng.random() < .5 else 0)
            while roles:
                q = min(roles, key=roles.get); s = roles.pop(q)
                if s > stop[q]: continue
                w = .97 * w + rng.gauss(0, .03)
                oth = [c for c in st if c["role"] != q and c["e"] >= s - 20]; crowd = len({c["role"] for c in oth}) >= 2
                heard = [c for c in oth if s - 15 <= c["e"] <= s - .5]
                if any(c["role"] == q for c in st):
                    u = rng.random()
                    if heard and u < .15: own[q] = heard[-1]["type"]
                    elif u < .25: own[q] = rng.choice([habit, "1+1+3", "Y", "Z"])
                    if plant == "dose" and heard:
                        run = [c["type"] for c in st if c["role"] == heard[-1]["role"]][-2:]
                        if len(run) == 2 and run[0] == run[1] and rng.random() < .25: own[q] = run[0]
                d = {"1+1+3": 1.0, "Y": .5, "Z": 1.5}[own[q]] * math.exp(w + rng.gauss(0, .05) - (.06 if plant == "short" and crowd else 0))
                st.append(dict(row=row, role=q, type=own[q], g=[d / 4 * (1 + rng.gauss(0, .02)) for _ in range(4)], s=s, tag=t, rec=str(r)))
                st[-1]["e"] = s + sum(st[-1]["g"]); row += 1
                if q not in opened:
                    opened.append(q)
                    if len(opened) == 2 and plant == "match" and st[0]["type"] == own[q]:
                        for k in stop: stop[k] += 40
                roles[q] = st[-1]["e"] + math.exp(1.1 + 1.0 * w + rng.gauss(0, .3) + (.2 if plant == "slow" and crowd else 0))
                clock = max(clock, st[-1]["e"])
            data[t].append(sorted(st, key=lambda c: c["s"])); clock += 100
    return data


def self_check(events, plant, stat, panels=40):
    """Mean and spread of the primary score over synthetic panels, without and with the planted effect."""
    for p in ("", plant):
        v = [stat([e for x in events(simulate(1000 + k, p), DEV).values() for e in x]) for k in range(panels)]
        m = sum(v) / panels
        print("synthetic %-9s mean %+.3f  sd over panels %.3f" % (p or "no effect", m, (sum((x - m) ** 2 for x in v) / (panels - 1)) ** .5))
