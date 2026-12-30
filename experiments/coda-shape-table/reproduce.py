"""The main number of every study in pulls.py, with the row rules of that study and our own code. python3 reproduce.py FOLDER_OF_TABLES PUBLISHED.json OUT.csv
Also gives the four guards of the studies that share a template, and the verdict their rule gives. Needs NumPy."""
import collections, csv, json, math, sys
import numpy as np
import engine as E, tables as T
from pulls import SPEC

F = sys.argv[1] if __name__ == "__main__" else None
MED_TWICE = set(range(135, 149)) | {278, 279, 1029, 1030} | set(range(1032, 1039)) | {2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}
Row = collections.namedtuple("Row", "date place loc year type n gaps dur x")


def positive(r, most, stop): return T.gaps(r, most) if stop else tuple(v for k in range(1, most + 1) if (v := T.number(r.get(f"ICI{k}"))) is not None and v > 0)


def slash(d): return d.strip().replace("-", "/")


def rows(table, kind, folder):
    """The rows as the studies take them, not as the plan of the table does"""
    R = T.raw(table, folder); out = []
    if table == "S02":
        for _, r in R:
            d = r["date"].strip()
            if kind == "four seas": g = T.gaps(r, 25); ok = bool(d and g)
            else: g = positive(r, 30, False); ok = r["clan_name"].strip() in T.CLANS and len(d) >= 8 and len(g) >= 2 and T.number(r["nclicks"]) == len(g) + 1
            if ok: out.append(Row(d, r["clan_name"].strip(), r["loc"].strip(), d[:4], r["coda_type"], len(g) + 1, g, sum(g), {}))
    elif table == "S01":
        second = {max(int(r["line"]), int(r["other_line"])) for r in csv.DictReader(open(T.ROOT / "tools/coda-pairs.csv")) if r["table"] == "DominicaCodas"}
        for line, r in R:
            g = T.gaps(r, 9); d = r["Date"].strip() if kind == "date as written" else slash(r["Date"]); n = T.number(r["nClicks"]); dur = sum(g)
            if kind == "": ok = line not in second and T.day(d) and len(g) >= 2 and n == len(g) + 1
            elif kind == "four seas": ok = bool(d and g)
            else: ok = bool(d) and len(g) >= 4 and n == 5 and (T.number(r["Duration"]) or 0) > 0; g = g[:4]; dur = T.number(r["Duration"])
            if ok: out.append(Row(d, r["Unit"].strip(), "", d[-4:], r["CodaType"].strip(), len(g) + 1, g, dur, {}))
    elif table == "S782M":
        for _, r in R:
            if r["codacontam"].strip().lower() != "clean" or int(r["codanum"]) in MED_TWICE: continue
            g = positive(r, 9, kind == "four seas")
            if g and (kind == "four seas" or len(g) >= 2): out.append(Row(r["date"].strip(), r["loc"].strip(), r["loc"].strip(), r["year"], r["codatype"], len(g) + 1, g, sum(g), {}))
    elif table == "S03":
        for _, r in R:
            g = positive(r, 25, kind != "older"); num = lambda k: T.number(r[k]); a, b = num("mean_pk1"), num("mean_pk2")
            x = {"first peak": a, "second peak": b, "second minus first peak": None if a is None or b is None else b - a, "spread of first peak": num("meandist_pk1"), "spread of second peak": num("meandist_pk2"),
                 "drift of first peak": num("meandiff_pk1"), "share of other vowel": num("mismatchpct"), "vowel": {"a": 1, "i": 0}.get(r["autovbycoda"].strip())}
            out.append(Row(r["date"].strip(), "", "", "", r["autovbycoda"].strip(), len(g) + 1 if g else 0, g, num("codadur"), x))
    elif table == "S19A":
        c = collections.defaultdict(collections.Counter)
        for _, r in R: c[T.day(r["Date"])][r["Tag"]] += 1
        best = {d: min(t, key=lambda k: (-t[k], k)) for d, t in c.items()}
        for _, r in R:
            d = T.day(r["Date"]); n = int(T.number(r["nClicks"]) or 0); g = T.gaps(r, 40); g = g if len(g) == n - 1 else (); dur = T.number(r["Duration"])
            if r["Tag"] != best[d] or n < 2: continue
            ipi = []
            for k in range(1, 41):
                v = T.number(r[f"IPI{k}"])
                if kind == "" and (v is None or v <= 0): break
                if kind == "" and v >= 65535: ipi = []; break                 # the filler of a missing pulse: the coda has none
                if kind == "" or (v is not None and 2 <= v <= 9): ipi.append(v)
            x = {"label of the wearer": T.number(r["Focal"])}
            if ipi: x |= {"mean IPI": sum(ipi) / len(ipi), "median IPI": float(np.median(ipi))}
            if len(ipi) >= 3: m, s = np.mean(ipi), np.std(ipi); x |= {"SD of IPI": s, "SD / mean of IPI": s / m, "range of IPI": max(ipi) - min(ipi), "last minus first IPI": ipi[-1] - ipi[0], "ln last / first IPI": math.log(ipi[-1] / ipi[0])}
            if kind == "older" and n >= 3 and dur and dur > 0: x["mean gap"] = dur / (n - 1)
            out.append(Row(d, r["Tag"], "", d[:4], r["guy_coda_type"], n, g, dur if dur and dur > 0 else None, x | {"pair": r["pair_category"].strip(), "wearer": T.number(r["Focal"])}))
    return out


def value(r, name):
    if name in r.x: return r.x[name]
    if name == "clicks": return float(r.n)
    if name == "duration": return r.dur
    if name.startswith("type "): return {"1+1+3": 1, "5R1": 0}.get(r.type)
    if name in ("SD of IPI", "SD / mean of IPI", "range of IPI", "last minus first IPI", "mean IPI", "median IPI", "ln last / first IPI"): return None
    G = np.array(r.gaps)[:, None]
    if name.startswith("part of "): return r.gaps[0 if "first" in name else -1] / sum(r.gaps)
    if name.startswith("gap ") and " / " not in name and len(r.gaps) < int(name[4:]): return None
    return float(E.measure(name, G)[0]) if r.gaps else None


def chosen(r, f, table, kind, a, b):
    if f in ("1+1+3", "5R1"): return r.type == f and len(r.gaps) == 4
    if f != "any": return r.n >= int(f[:-1]) if f.endswith("+") else r.n == int(f) and len(r.gaps) == int(f) - 1
    if table != "S03": return True
    pair = {a, b}
    if kind == "": return len(r.gaps) >= (1 if pair == {"vowel", "first gap"} else 2) or b == "spread of second peak"
    return r.n >= 3 if "clicks" in pair else True


def dates(R, spec, least=6, by=lambda r: r.date):
    """score of each date"""
    table, kind, f, score, a, b, sign = spec; D = collections.defaultdict(list)
    for r in R:
        if not chosen(r, f, table, kind, a, b): continue
        x = value(r, a); y = value(r, b) if b else 0
        if x is None or y is None or (score == "ratio" and y <= 0) or (table == "S03" and kind == "older" and b == "duration" and y <= 0): continue
        D[by(r)].append((x, y))
    out = {}
    for d, v in D.items():
        x, y = np.array(v, float).T
        if score == "rho":
            if len(x) >= least and not math.isnan(s := float(E.rho(x, y))): out[d] = s * sign
        elif score == "level":
            if len(x) >= least: out[d] = float(x.mean()) * sign
        else:
            p, q = y[x == 1], y[x == 0]; need = {"S01": 6, "S03": 3, "S19A": 4}[table]
            if least > 6: need = {"S01": 10, "S03": 5, "S19A": 6}[table]
            if min(len(p), len(q)) >= need: out[d] = float(p.mean() - q.mean()) if score == "gap" else math.log(np.median(p) / np.median(q))
    return out


if __name__ == "__main__":
    pub = json.load(open(sys.argv[2])); cache = {}; n = ok = 0; out = csv.writer(open(sys.argv[3], "w", newline=""), lineterminator="\n"); out.writerow("pr table rows filter score measure_a measure_b published_dates published ours_dates ours difference".split())
    for pr in sorted(SPEC):
        for spec in SPEC[pr]:
            table, kind = spec[:2]; key = table, kind
            if key not in cache: cache[key] = rows(*key, F)
            d = dates(cache[key], spec); m = float(np.mean(list(d.values()))) if d else float("nan"); p = pub.get(f"{pr} {table}") or [None, None]; diff = None if p[1] is None else m - p[1]
            n += 1; ok += diff is not None and abs(diff) <= 0.005
            out.writerow([pr, table, kind or "batch", *spec[2:6], p[0], p[1], len(d), round(m, 4), None if diff is None else round(diff, 4)])
            if diff is None or abs(diff) > 0.005: print("DIFFERS", pr, spec, "published", p, "ours", len(d), round(m, 4))
    print(ok, "of", n, "within .005")
