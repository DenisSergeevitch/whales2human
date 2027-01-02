"""Does the form of a coda tell who calls next, or only who is calling and where? See plan.md.

  python3 -I score.py DATA              counts only: no score is opened
  python3 -I score.py DATA --score      the planned score
  python3 -I score.py DATA --strict     the same with every coda once, without faulty rows, and folds by day
  python3 -I score.py DATA --turned DIR the same on the tables that tools/no_answer.py --world turned wrote to DIR

DATA holds the public files named in plan.md: sperm-whale-dialogues.csv, rhythms.p, ornaments.p and retag.csv.
The two label files are pickles. Their list of small numbers is read from the opcode stream, nothing is unpickled.
"""
import csv, hashlib, json, pickletools, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import t as student
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold

SHA = {"sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       "rhythms.p": "cd204bef55e7c296ac7f035babfc71b0e34ee8f81ad286c3e430186bc9f2238b",
       "ornaments.p": "8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d",
       "retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"}
DAY = {"sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29", "sw061": "2015-03-02", "sw078": "2015-03-19",
       "sw085": "2015-03-26", "sw090": "2015-03-31", "sw091": "2015-04-01", "sw097": "2015-04-07", "sw100": "2015-04-10",
       "sw115": "2016-04-24", "sw133": "2016-05-12", "sw134": "2016-05-13"}
LATE = 7446.3355                     # s that the clock of sw133a runs ahead in the dialogues
AUC_PRINTED = {"R only": .527, "R + duration/density": .589, "timing without R": .607, "full timing + R": .612}
FULL_AUC = .557                      # what the printed .607 would leave inside one caller and recording if the form alone made it (power.py)
FULL_GAP = .571 - .384               # .187


def key(r): return tuple(v for k, v in r.items() if k != "TsTo")


def load(data):
    data = Path(data)
    for f, sha in SHA.items():
        if hashlib.sha256((data / f).read_bytes()).hexdigest() != sha:
            sys.exit(f"{f} is not the pinned version")
    numbers = lambda f: [a for o, a, _ in pickletools.genops((data / f).read_bytes()) if o.name == "BININT1"]
    R, O = numbers("rhythms.p"), numbers("ornaments.p")
    rows = [dict(line=i + 2, rec=r["REC"], tag=r["REC"][:6], whale=r["Whale"], t=float(r["TsTo"]), d=float(r["Duration"]), n=int(r["nClicks"]),
                 g=[float(r[f"ICI{k}"]) for k in range(1, 29)], R=R[i], O=O[i], key=key(r))
            for i, r in enumerate(csv.DictReader(open(data / "sperm-whale-dialogues.csv")))]
    assert len(rows) == len(R) == len(O) == 3840
    marks = defaultdict(list)                          # conversations: the column Bout of S19A, since caller numbers restart in four files
    for r in csv.DictReader(open(data / "retag.csv", encoding="utf-8")):
        marks[r["Tag"]].append((float(r["TsTo"]), r["Bout"], r["Whale"]))
    for r in rows:
        at = r["t"] - (LATE if r["tag"] == "sw133a" else 0)
        near = [m for m in marks[r["tag"]] if abs(m[0] - at) < .06]
        r["bout"] = min(near, key=lambda m: (m[2] != r["whale"], abs(m[0] - at)))[1] if near else None
    for r in rows:
        if r["bout"] is None:                          # a coda that S19A lacks takes the conversation of the nearest coda in its file
            same = [q for q in rows if q["rec"] == r["rec"] and q["bout"] is not None]
            r["bout"] = min(same, key=lambda q: (abs(q["t"] - r["t"]), q["line"]))["bout"] if same else "only"
    rows.sort(key=lambda r: (r["rec"], r["t"], r["line"]))
    for a, b in zip(rows, rows[1:]):
        a["next"] = b if a["rec"] == b["rec"] else None
    rows[-1]["next"] = None
    for r in rows:
        r["day"], r["own"] = DAY[r["tag"][:5]], (r["rec"], r["bout"], r["whale"])      # own = the same caller in the same recording
    return rows


def share(r):
    """The gaps of a coda as shares of their sum."""
    g = np.array(r["g"][:max(r["n"] - 1, 0)])
    return g / g.sum() if len(g) and g.sum() > 0 else g * np.nan


def table(rows, which):
    """One line of numbers for each coda. nan where a number cannot be formed."""
    X = []
    for r in rows:
        p = share(r); ok = len(p) and not np.isnan(p).any()
        mean = float(np.mean(r["g"][:r["n"] - 1])) if r["n"] > 1 else np.nan
        density = r["n"] / r["d"] if r["d"] > 0 else np.nan
        hot = [float(r["R"] == k) for k in range(18)]
        if which == "R only": x = hot
        elif which == "R + duration/density": x = hot + [r["d"], r["n"], mean, density, r["O"]]
        else:
            cv = float(np.std(p) / np.mean(p)) if ok else np.nan
            ratio = p[0] / p[-1] if ok and p[-1] > 0 else np.nan
            front = p[:2].sum() if ok else np.nan
            x = [r["d"], r["n"], mean, density, front, cv, ratio, r["O"]] + (list(p) + [0.0] * (28 - len(p)) if ok else [0.0] * 28)
            if which == "full timing + R": x = x + hot
        X.append(x)
    return np.array(X, float)


def forecast(X, y, groups):
    """Scores for held-out codas: five folds by group, logistic regression as the preprint describes it."""
    out, fold = np.full(len(y), np.nan), np.zeros(len(y), int)
    for k, (a, b) in enumerate(GroupKFold(5).split(X, y, groups)):
        mid = np.nanmedian(X[a], axis=0)
        A, B = np.where(np.isnan(X[a]), mid, X[a]), np.where(np.isnan(X[b]), mid, X[b])
        m, s = A.mean(0), A.std(0); s[s < 1e-12] = 1
        model = LogisticRegression(class_weight="balanced", solver="liblinear", max_iter=1000, random_state=0).fit((A - m) / s, y[a])
        out[b], fold[b] = model.decision_function((B - m) / s), k
    return out, fold


def auc(y, s):
    """The chance that a coda followed by another whale has the higher score. Equal scores count half."""
    a, b = np.sort(s[y == 0]), s[y == 1]
    if not len(a) or not len(b): return np.nan
    return float((np.searchsorted(a, b, "left") + np.searchsorted(a, b, "right")).sum() / 2 / len(a) / len(b))


def mean_auc(y, s, fold):
    return float(np.nanmean([auc(y[fold == k], s[fold == k]) for k in range(5)]))


def pooled(parts, zero):
    """parts: (day, value, weight) for each caller in a recording. The weighted mean, and a 95% range from leaving out one day at a time."""
    days = sorted({d for d, v, w in parts if w > 0})
    top, low = ({d: sum(x(v, w) for e, v, w in parts if e == d and w > 0) for d in days} for x in (lambda v, w: v * w, lambda v, w: w))
    T, L = sum(top.values()), sum(low.values()); mean, G = T / L, len(days)
    drop = np.array([(T - top[d]) / (L - low[d]) for d in days])
    half = student.ppf(.975, G - 1) * np.sqrt((G - 1) / G * ((drop - drop.mean()) ** 2).sum())
    return dict(mean=mean, low=mean - half, high=mean + half, days=G, callers=sum(w > 0 for _, _, w in parts), weight=L, drop=[float(drop.min()), float(drop.max())],
                by_day={d: [top[d] / low[d], low[d]] for d in days})


def own_parts(rows):
    sets = defaultdict(list)
    for i, r in enumerate(rows): sets[r["own"]].append(i)
    return {k: np.array(v) for k, v in sets.items()}


def within_auc(rows, y, s):
    """The same AUC, but a coda is compared only with codas of the same caller in the same recording."""
    parts = []
    for own, i in own_parts(rows).items():
        b = int(y[i].sum()); a = len(i) - b
        parts.append((rows[i[0]]["day"], auc(y[i], s[i]) if a and b else 0., a * b / (a + b)))
    return pooled(parts, .5)


def within_gap(rows, y, high):
    """The same difference in the share of changes of caller between front-heavy and other long codas, inside one caller and recording."""
    parts = []
    for own, i in own_parts(rows).items():
        h = high[i]; b = int(h.sum()); a = len(i) - b
        parts.append((rows[i[0]]["day"], y[i][h].mean() - y[i][~h].mean() if a and b else 0., a * b / (a + b)))
    return pooled(parts, 0.)


def verdict(r, zero, full):
    """The rule of plan.md. zero: nothing is left inside one caller and recording. full: all of it is."""
    if r["low"] > zero and r["drop"][0] > zero: return "SMALL REST" if r["high"] < full else "FORM"
    return "CALLER AND RECORDING" if r["low"] <= zero and r["high"] < full else "UNDECIDED"


def long_codas(rows):
    """Codas of rhythm class 2 with a successor, the slowest quarter, halved at the median share of the first two gaps."""
    two = [i for i, r in enumerate(rows) if r["R"] == 2]
    cut = np.quantile([rows[i]["d"] for i in two], .75)
    keep = np.array([i for i in two if rows[i]["d"] >= cut])
    front = np.array([share(rows[i])[:2].sum() for i in keep])
    return keep, front >= np.median(front), cut


def clean(rows):
    """Every coda once (tools/coda-pairs.csv), without rows with a click twice or a wrong gap, and without sw106a after its tag came off.
    The rows left out stay in the record, so nobody else's next caller changes."""
    import coda_pairs
    out = set(coda_pairs.second("dialogues")) | {110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219, 3514, 52, 129}
    return [r for r in rows if r["line"] not in out and not (r["tag"] == "sw106a" and r["t"] > 30625)]


def turned(data, folder, count_only):
    """The printed forecast and the long codas on tables in which the calls of the other whales were turned round inside their exchange."""
    old, out = load(data), []
    for f in sorted(Path(folder).glob("turned*/sperm-whale-dialogues.csv")):
        new = defaultdict(list)                        # no_answer.py sorts its rows anew, so a coda is found again by all its entries but the time
        for r in csv.DictReader(open(f)): new[key(r)].append(float(r["TsTo"]))
        rows = [dict(r, t=new[r["key"]].pop()) for r in old]
        assert not any(new.values())
        rows.sort(key=lambda r: (r["rec"], r["t"], r["line"]))
        for a, b in zip(rows, rows[1:] + [None]): a["next"] = b if b and a["rec"] == b["rec"] else None
        was = {r["line"]: r["t"] for r in old}
        moved, rows = sum(was[r["line"]] != r["t"] for r in rows), [r for r in rows if r["next"]]
        if count_only: print(f.parent.name, "codas with a successor", len(rows), "· moved", moved); continue
        y = np.array([r["whale"] != r["next"]["whale"] for r in rows], int)
        s, fold = forecast(table(rows, "timing without R"), y, np.array([r["rec"] for r in rows]))
        keep, high, _ = long_codas(rows); sub = [rows[i] for i in keep]
        out.append([mean_auc(y, s, fold), within_auc(rows, y, s)["mean"], y[keep][high].mean() - y[keep][~high].mean(), within_gap(sub, y[keep], high)["mean"]])
    if out: print("turned tables", len(out)); print(json.dumps(np.round(out, 4).tolist()))


def main(data, go, strict=False):
    rows = [r for r in load(data) if r["next"]]
    if strict: rows = clean(rows)
    keep, high, cut = long_codas(rows)
    print("codas with a successor in their recording", len(rows), "· recordings", len({r["rec"] for r in rows}), "· days", len({r["day"] for r in rows}),
          "· callers in a recording", len(own_parts(rows)))
    print("long codas", len(keep), f"from {cut:.4f} s", "· front-heavy", int(high.sum()), "· others", int((~high).sum()))
    if not go: return
    y = np.array([r["whale"] != r["next"]["whale"] for r in rows], int)
    rec, out = np.array([r["day" if strict else "rec"] for r in rows]), {}
    print("share followed by another caller", round(y.mean(), 4))
    for name, printed in AUC_PRINTED.items():
        s, fold = forecast(table(rows, name), y, rec)
        r = within_auc(rows, y, s); out[name] = dict(mean_auc=mean_auc(y, s, fold), printed=printed, within=r, verdict=verdict(r, .5, FULL_AUC))
        print(f"{name}: AUC {out[name]['mean_auc']:.4f}, printed {printed} · same caller and recording {r['mean']:.4f} ({r['low']:.4f} to {r['high']:.4f}) · {out[name]['verdict']}")
    sub = [rows[i] for i in keep]; r = within_gap(sub, y[keep], high)
    out["front"] = dict(high=float(y[keep][high].mean()), low=float(y[keep][~high].mean()), within=r, verdict=verdict(r, 0, FULL_GAP))
    print(f"front-heavy {out['front']['high']:.4f}, others {out['front']['low']:.4f} · same caller and recording {r['mean']:+.4f} ({r['low']:+.4f} to {r['high']:+.4f}) · {out['front']['verdict']}")
    Path("strict.json" if strict else "score.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
    if "--turned" in sys.argv: turned(sys.argv[1], sys.argv[sys.argv.index("--turned") + 1], "--count" in sys.argv)
    else: main(sys.argv[1], "--score" in sys.argv or "--strict" in sys.argv, "--strict" in sys.argv)
