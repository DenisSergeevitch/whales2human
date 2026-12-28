"""Second program for the plan "after a tagged sperm whale calls, do the other whales leave the surface less often?"
Written from the words of plan.md, not from leave.py.   python3 -I second.py PHOTOGRAPHS CODAS DIVES DEPLOYMENTS [counts]
With "counts" it stops before any call is compared with a departure. Only the camera clocks and rules come from sizing.py."""
import csv, datetime, html, re, sys, zipfile
from collections import defaultdict
import numpy as np

hms = lambda h, m, s, more=0: 3600 * h + 60 * m + s + more
YEAR = {"106": 2014, "114": 2014, "119": 2014, "133": 2016, "134": 2016}                       # all other days are of 2015
ZERO = {"106a": hms(10, 50, 17), "106b": hms(14, 25, 14), "114a": hms(12, 0, 31), "114b": hms(13, 11, 59), "119a": hms(10, 9, 6), "119b": hms(10, 40, 15),
        "061b": hms(11, 19, 46), "078a": hms(8, 47, 19), "078b": hms(8, 47, 19, 1224.22), "078c": hms(8, 47, 19, 2466.84), "085a": hms(8, 52, 24),
        "090a": hms(8, 54, 7), "090b": hms(9, 18, 17), "091a": hms(9, 33, 56), "091b": hms(10, 7, 26), "097a": hms(11, 56, 33), "100a": hms(8, 8, 32),
        "100b": hms(8, 54, 24), "133a": hms(9, 46, 51), "133b": hms(9, 46, 51, 109.3), "134a": hms(12, 0, 44)}
EXTRA = {"061a": (hms(9, 56, 40), "5719"), "061c": (hms(11, 19, 46, 3833.84), "5712"), "090c": (hms(10, 13, 57), "6058")}   # clock, but no coda table
GAP = {"2015-03-02": 149, "2015-03-19": 155, "2015-03-26": 155}                                 # days with two cameras: s or s + GAP
EXACT = {"F", "FF", "FFF", "EF", "RDF", "LDF", "DORSAL F", "DORSAL FLUKE", "F - DORSAL SIDE", "F- LOB", "F - LOB", "F - NOPIC"}
PARTS = ("NNF", "ESCF", "ESF", "NN1F", "NN2F", "SLOWF")
N, BLOCK, DRAWS = 90000, 7200, 100000                                                          # seconds kept per day, two hours, draws
S = np.arange(N)
day = lambda t: (datetime.date(YEAR.get(t[:3], 2015), 1, 1) + datetime.timedelta(int(t[:3]) - 1)).isoformat()
name = lambda v: str(int(float(v))) if v not in ("", None) else "0"

def rows(path):
    z = zipfile.ZipFile(path); head = None
    words = [html.unescape("".join(re.findall(r"<t(?: [^>]*)?>([^<]*)</t>", x))) for x in z.read("xl/sharedStrings.xml").decode().split("<si>")[1:]]
    for line in z.read("xl/worksheets/sheet1.xml").decode().split("<row ")[1:]:
        cell = {}
        for col, kind, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*[^/])?>(?:<f[^>]*/>|<f[^>]*>[^<]*</f>)?<v>([^<]*)</v>', line):
            cell[col] = words[int(v)] if 't="s"' in kind else v
        if head:
            yield {k: cell.get(c, "").strip() for k, c in head.items()}
        head = head or {v: c for c, v in cell.items()}

def load(photo, codas, dives, deployments):
    D = {day(t): dict(calls=[], all=[], span=[], dive=[], deep=[], extra=[], own=defaultdict(list), wearer=set(), photo=[]) for t in ZERO}
    who = {t: w for t, (_, w) in EXTRA.items()}
    for r in csv.DictReader(open(codas, encoding="utf-8-sig")):
        t = r["Tag"][2:]
        if t in ZERO:
            d = D[day(t)]; s = ZERO[t] + float(r["TsTo"]); d["all"].append(s)
            if r["Focal"] and float(r["Focal"]) == 1:
                d["calls"].append(s); who[t] = name(r["IDN"]); d["wearer"].add(who[t])
    for r in csv.DictReader(open(deployments)):
        t = r["tag"].split("_")[1]
        if t in ZERO:
            D[day(t)]["span"].append((ZERO[t] + float(r["on_whale_s"]), ZERO[t] + float(r["off_whale_s"])))
    for r in csv.DictReader(open(dives)):
        t = r["tag"].split("_")[1]; a, b, m = float(r["start_s"]), float(r["end_s"]), float(r["max_depth_m"])
        if t in ZERO:
            d = D[day(t)]; one = (ZERO[t] + a, ZERO[t] + b); d["dive"].append(one); d["own"][who.get(t)].append(one[0]); d["deep"] += [one] if m > 200 else []
        elif t in EXTRA:
            d = D[day(t)]; one, w = EXTRA[t][0] + a, EXTRA[t][1]; d["own"][w].append(one); d["extra"] += [(w, [round(one)])] if m > 200 else []
    for q in rows(photo):
        t = round(float(q["DateTime"]) * 86400); k = (datetime.date(1899, 12, 30) + datetime.timedelta(t // 86400)).isoformat(); p = q["Part"].upper()
        if k in D and (p in EXACT or any(x in p for x in PARTS)) and q["Class"].upper() in ("A", "AA", "AC", "CA") and name(q["IDN"]) != "0":
            D[k]["photo"].append((name(q["IDN"]), t % 86400, q["Cluster"]))
    return D

def departures(d, gap, loose=False):
    """Photographed dives of whales without a coda-table tag and deep dives of the three added tags, merged:
    (the one or two possible seconds of the first whale, all possible seconds of all its whales)."""
    G = []
    for w, s, c in sorted(d["photo"]):                                 # photographs of one whale at most 20 s apart are one dive
        if G and G[-1]["w"] == w and s - G[-1]["end"] <= 20:
            G[-1]["end"] = s
        else:
            G.append(dict(w=w, s=s, end=s, c=c, cam=None, twin=False))
    if gap:
        for g in G:                                                    # 1. a tagged whale starts its dive 0 to 10 s before its photograph
            late, early = (any(0 <= g["s"] + x - s <= 10 for s in d["own"].get(g["w"], [])) for x in (0, gap))
            g["cam"] = ("late" if late else "early") if late != early else None
        for g in G:                                                    # 2. both cameras took the same dive
            for h in G:
                if g["w"] == h["w"] and abs(h["s"] - g["s"] - gap) <= 6:
                    g["cam"], h["cam"], g["twin"] = "early", "late", True
        known = [(h["c"], h["s"], h["cam"]) for h in G if h["cam"]]
        for g in G:                                                    # 3. near a photograph of known camera in the same cluster
            near = {cam for c, s, cam in known if c == g["c"] and abs(s - g["s"]) <= 60}
            g["cam"] = g["cam"] or (near.pop() if len(near) == 1 else None)
    when = lambda g: [g["s"]] if not gap or g["cam"] == "late" else [g["s"] + gap] if g["cam"] == "early" else [g["s"], g["s"] + gap]
    out = []
    for w, t in sorted([(g["w"], when(g)) for g in G if not g["twin"] and g["w"] not in d["wearer"]] + d["extra"], key=lambda x: x[1][0]):
        if out and (t[0] - out[-1][0][0] <= 120 or loose and any(abs(x - y) <= 120 for x in t for y in out[-1][0])):
            out[-1][1].extend(t)                                       # within two minutes of the first whale: the same departure
        else:
            out.append((t, list(t)))
    return out

def eligible(D, loose=False):
    """Departures with five minutes of tag record before them and none of their whales within two minutes of a dive of a coda-table tag."""
    E, cut = [], [0, 0]
    for k in sorted(D):
        record, near, _ = world(D[k])
        for t, every in departures(D[k], GAP.get(k), loose):
            good = record[t].all(); keep = good and not near[every].any(); cut[int(good)] += not keep; E += [(k, t)] if keep else []
    return E, cut

def world(d, dives="dive"):
    """For each second of the day: may it count, and its kind (block of two hours, tagged whales down, one left in the last ten minutes)."""
    holding = lambda pairs: sum((((S >= a) & (S <= b)).astype(int) for a, b in pairs), np.zeros(N, int))       # how many of these spans hold each second
    record = holding([(a + 300, b) for a, b in d["span"]]) > 0; near = holding([(a - 120, a + 120) for a, _ in d["dive"]]) > 0
    kind = S // BLOCK * 100 + holding(d[dives]) * 2 + (holding([(a, a + 599.999) for a, _ in d[dives]]) > 0)
    return record, near, kind

def heard(calls, lo, hi):
    """Is there a call c with s + lo <= c < s + hi, for each second s?"""
    c = np.sort(calls); return np.searchsorted(c, S + hi) > np.searchsorted(c, S + lo)

def score(D, E, minutes=5, calls="calls", dives="dive", near_too=False, apart=False, seed=1):
    rng = np.random.default_rng(seed); real, mean, null = 0, 0, np.zeros(DRAWS)
    for k, t in E:
        record, near, kind = world(D[k], dives); ok = record & (near_too | ~near); x = heard(D[k][calls], -60 * minutes, 0).astype(float)
        fits = [ok & (kind == kind[s]) for s in t]; real += x[t].mean()
        pools = [x[f] / len(t) for f in fits]
        if len(t) == 2 and not apart:                                  # the two possible seconds move together, both to alike seconds
            g = t[1] - t[0]; r = S[:-g][fits[0][:-g] & fits[1][g:]]; pools = [(x[r] + x[r + g]) / 2]
        for v in pools:
            mean += v.mean(); null += rng.choice(v, DRAWS)
    return real, mean, (1 + (null <= real + 1e-9).sum()) / (DRAWS + 1)

def order(D, E):
    """Departures with a call only before, only after; one-sided sign test (a departure with two possible seconds counts half for each)."""
    d = []
    for k, t in E:
        b, a = heard(D[k]["calls"], -300, 0)[t], heard(D[k]["calls"], 0, 300)[t]; d.append(((b & ~a).mean(), (a & ~b).mean()))
    d = np.array(d); u = np.rint(2 * (d[:, 1] - d[:, 0])).astype(int); dist = np.ones(1)
    for m in abs(u):                                                   # all signs equally likely, in halves of a departure
        step = np.zeros(2 * m + 1); step[0] += .5; step[-1] += .5; dist = np.convolve(dist, step)
    return d[:, 0].sum(), d[:, 1].sum(), dist[abs(u).sum() + u.sum():].sum()

if __name__ == "__main__":
    D = load(*sys.argv[1:5]); E, cut = eligible(D)
    print(f"departures {len(E)} on {len({k for k, _ in E})} days, {sum(len(t) == 2 for _, t in E)} with two possible times, {sum(k == '2015-03-31' for k, _ in E)} on 2015-03-31")
    print(f"left out: {cut[0]} without 5 minutes of tag record before, {cut[1]} within 2 minutes of a dive of a tagged whale")
    "counts" in sys.argv and sys.exit()
    show = lambda text, r: print(f"{text:58s}{r[0]:5.1f} with a call before, {r[1]:5.2f} expected, p = {r[2]:.4f}")
    main = score(D, E); before, after, p = order(D, E)
    show("PLANNED: call of a tagged wearer, 5 minutes", main)
    print(f"ORDER: call only before {before:g}, only after {after:g}, one-sided p = {p:.4f}")
    print("VERDICT:", "FEWER" if main[2] <= .05 else "NOT SHOWN", "+", "more calls after than before" if p <= .05 else "shared state not excluded", "\n")
    for m in (1, 2, 10):
        show(f"check: {m} minutes", score(D, E, m))
    show("check: calls of any whale", score(D, E, calls="all"))
    show("check: without 2015-03-31", score(D, [e for e in E if e[0] != "2015-03-31"]))
    show("my choice changed: merged at any possible time (%d, %d)" % (len(L := eligible(D, True)[0]), sum(len(t) == 2 for _, t in L)), score(D, L))
    show("my choice changed: random seconds also near tagged dives", score(D, E, near_too=True))
    show("my choice changed: two possible times drawn apart", score(D, E, apart=True))
    show("my choice changed: only dives below 200 m count as down", score(D, E, dives="deep"))
