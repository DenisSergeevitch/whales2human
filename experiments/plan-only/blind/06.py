import csv, json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

root = Path(sys.argv[1]).expanduser()
dom = Path("experiments/galapagos-ocean/extensions/dominica")
marks = list(csv.DictReader(open(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv")))
context = {int(r["row"]): r for r in csv.DictReader(open(dom / "retag_context.csv"))}
dates = {r["tag"]: r["date"] for r in csv.DictReader(open(dom / "deployments.csv"))}

groups = defaultdict(list)
for i, m in enumerate(marks):
    row = i + 2
    assert context[row]["tag"] == m["Tag"]
    n = int(m["nClicks"])
    r = dict(row=row, tag=m["Tag"], rec=m["REC"], start=float(m["TsTo"]), dur=float(m["Duration"]), n=n,
             role=int(m["Whale"]), focal=m["Focal"], gaps=[float(m[f"ICI{k}"]) for k in range(1, min(n - 1, 40) + 1)],
             motion=context[row]["motion"], dual=context[row]["dual_credit"])
    r["end"] = r["start"] + r["dur"]
    groups[r["tag"], r["rec"]].append(r)

breaks, windows, dropped = Counter(), [], Counter()


def reason(r, ties):
    if ties[r["start"]] > 1: return "tied start"
    if r["focal"] == "" or float(r["focal"]) not in (0, 1): return "missing focal"
    if r["motion"] != "ok": return "motion"
    if r["dual"] not in ("", "0") and float(r["dual"]) == 1: return "dual credit"
    if not 2 <= r["n"] <= 41 or min(r["gaps"]) <= 0: return "count or intervals"
    if abs(sum(r["gaps"]) - r["dur"]) > 1e-4: return "duration mismatch"


for key in sorted(groups):
    rows = sorted(groups[key], key=lambda r: (r["start"], r["row"]))
    ties = Counter(r["start"] for r in rows)
    segments, current = [], []
    for r in rows:
        why = reason(r, ties)
        if why:
            breaks[why] += 1
            segments.append(current); current = []
            continue
        if current and r["start"] - current[-1]["start"] > 10:
            breaks["over 10 s"] += 1
            segments.append(current); current = []
        current.append(r)
    segments.append(current)
    for s in segments:
        for i in range(3, len(s)):
            four = s[i - 3:i + 1]
            clear = [b["start"] - a["end"] for a, b in zip(four, four[1:])]
            if min(clear) < 0:
                dropped["overlap within four"] += 1
                continue
            p, q, a, x = four
            b = next((r for r in reversed(s[:i - 1]) if r["role"] != a["role"]), None)
            state = "absent" if b is None else "unfinished" if b["end"] > a["start"] else "available"
            windows.append(dict(p=p, q=q, a=a, x=x, b=b, state=state, clear=min(clear), date=dates[a["tag"]],
                                tag=a["tag"], rec=a["rec"], rep=float(q["role"] == a["role"])))


def columns(w, wait, landmark=False):
    p, q, a, b = w["p"], w["q"], w["a"], w["b"]
    base = [float(a["focal"]), a["n"], math.log(a["dur"]), len({p["role"], q["role"], a["role"]}), w["rep"],
            float(p["role"] == q["role"] == a["role"])]
    pause, prior, final = math.log1p(wait), math.log1p(a["start"] - q["end"]), math.log(a["gaps"][-1])
    if w["state"] == "available":
        since = a["end"] + wait - b["end"]
        clock = [1.0, float(b["focal"]), math.log1p(since), math.exp(-since)]
    else:
        clock = [0.0] * 4
    return base, pause, prior, final, clock, math.exp(-wait)


def design(ws, kind):
    plain, terms = [], []
    for w in ws:
        wait = 0.25 if kind == "advance" else w["x"]["start"] - w["a"]["end"]
        base, pause, prior, final, clock, decay = columns(w, wait)
        timing = [prior, final] if kind == "advance" else [pause, prior, final]
        extra = {"reference": [], "a_only": [decay], "primary": [decay] + clock, "advance": clock}[kind]
        plain.append(base + timing + extra); terms.append(timing)
    return np.array(plain, float), np.array(terms, float)


def outcome(ws, kind):
    return np.array([w["x"]["role"] == w["b"]["role"] if kind == "advance" else w["x"]["role"] != w["a"]["role"]
                     for w in ws], float)


def forecast(X, y, date):
    pred = np.empty(len(y))
    for d in np.unique(date):
        test = date == d
        train = ~test
        names, inv, size = np.unique(date[train], return_inverse=True, return_counts=True)
        w = 1 / (len(names) * size[inv])
        mean = w @ X[train]
        sd = np.sqrt(w @ (X[train] - mean) ** 2)
        sd[sd <= 1e-10] = 1
        Z, my = (X[train] - mean) / sd, w @ y[train]
        beta = np.linalg.solve(Z.T @ (Z * w[:, None]) + 0.05 * np.eye(X.shape[1]), Z.T @ (w * (y[train] - my)))
        pred[test] = np.clip(my + (X[test] - mean) / sd @ beta, 0, 1)
    return pred


def by_date(err, date):
    return {d: float(err[date == d].mean()) for d in np.unique(date)}


def score(X, y, date):
    pred = forecast(X, y, date)
    return float(np.mean(list(by_date((pred - y) ** 2, date).values()))), pred


def contrast(ws, kind):
    X, T = design(ws, kind)
    y, date = outcome(ws, kind), np.array([w["date"] for w in ws])
    rep = np.array([w["rep"] for w in ws])
    base, p0 = score(X, y, date)
    full, p1 = score(np.hstack([X, T * rep[:, None]]), y, date)
    return dict(base=base, full=full, gain=base - full, p0=p0, p1=p1, X=X, T=T, y=y, date=date, rep=rep)


def evaluate(ws, kind, guards=True):
    c = contrast(ws, kind)
    e0, e1 = by_date((c["p0"] - c["y"]) ** 2, c["date"]), by_date((c["p1"] - c["y"]) ** 2, c["date"])
    out = dict(rows=len(ws), positives=int(c["y"].sum()), repeats=int(c["rep"].sum()), dates=len(e0),
               baseline=c["base"], added=c["full"], gain=c["gain"], wins=sum(e0[d] > e1[d] for d in e0),
               daily={d: [int((c["date"] == d).sum()), int(c["y"][c["date"] == d].sum()), e0[d], e1[d]] for d in e0})
    if not guards:
        return out
    out["delete_date"] = {d: contrast([w for w in ws if w["date"] != d], kind)["gain"] for d in e0}
    first = {d: min(w["tag"] for w in ws if w["date"] == d) for d in e0}
    out["first_tag_gain"] = contrast([w for w in ws if w["tag"] == first[w["date"]]], kind)["gain"]
    out["clearance_gain"] = contrast([w for w in ws if w["clear"] >= 0.1], kind)["gain"]
    members = defaultdict(list)
    for i, w in enumerate(ws): members[w["tag"], w["rec"]].append(i)
    order = [sorted(members[k], key=lambda i: ws[i]["x"]["start"]) for k in sorted(members)]
    out["movable"] = sum(len(g) for g in order if len(set(c["rep"][g])) > 1)
    rng, hits = random.Random(1246), 0
    for _ in range(199):
        turned = c["rep"].copy()
        for g in order:
            k = rng.randrange(len(g))
            turned[g] = c["rep"][g[k:] + g[:k]]
        s, _ = score(np.hstack([c["X"], c["T"] * turned[:, None]]), c["y"], c["date"])
        hits += c["base"] - s >= c["gain"]
    out["rotation_fraction"] = (1 + hits) / 200
    return out


def judge(r):
    if r["dates"] < 6 or min(r["positives"], r["rows"] - r["positives"], r["repeats"], r["rows"] - r["repeats"]) < 30:
        return "inconclusive"
    if r["gain"] <= 0: return "fails"
    ok = (r["gain"] >= 0.002 and r["wins"] > r["dates"] / 2 and min(r["delete_date"].values()) > 0
          and min(r["first_tag_gain"], r["clearance_gain"]) > 0 and r["rotation_fraction"] <= 0.05 and r["movable"] >= 30)
    return "supported or holds" if ok else "inconclusive"


if __name__ == "__main__":
    available = [w for w in windows if w["state"] == "available"]
    waiting = [w for w in available if w["x"]["start"] > w["a"]["end"] + 0.25]
    counts = dict(marks=len(marks), breaks=dict(breaks), dropped=dict(dropped), windows=len(windows),
                  switches=int(outcome(windows, "primary").sum()), b_state=dict(Counter(w["state"] for w in windows)),
                  b_available_before_landmark=len(available) - len(waiting),
                  advance_third_role=sum(w["x"]["role"] not in (w["a"]["role"], w["b"]["role"]) for w in waiting))
    print(json.dumps(counts, indent=1))
    if len(windows) != 970 or counts["switches"] != 401:
        print("PUBLISHED COUNTS NOT RECOVERED: stopping"); sys.exit(1)
    X, T = design(windows, "reference")
    y, date = outcome(windows, "reference"), np.array([w["date"] for w in windows])
    results = dict(counts=counts, baseline_only=score(X[:, :6], y, date)[0], pause_added=score(X[:, :7], y, date)[0])
    results["reference"] = evaluate(windows, "reference")
    results["primary"] = evaluate(windows, "primary")
    results["a_only"] = evaluate(windows, "a_only", False)
    results["b_available_only"] = evaluate(available, "primary", False)
    results["advance"] = evaluate(waiting, "advance")
    for k in ("reference", "primary", "advance"): results[k]["judgement"] = judge(results[k])
    print(json.dumps(results, indent=1))
