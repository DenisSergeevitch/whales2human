"""Second count for T-5595, written from plan.md. It shares no code with score.py and does without scikit-learn.

  python3 -I check.py DATA [TURNED]
"""
import csv, math, pickletools, sys
from glob import glob
from pathlib import Path
import numpy as np
from scipy import stats

folder = sys.argv[1]
labels = {n: [arg for op, arg, _ in pickletools.genops(open(f"{folder}/{n}.p", "rb")) if op.code == "K"] for n in ("rhythms", "ornaments")}
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import coda_pairs                                        # the list of codas that stand in two rows
LEFT_OUT = {*coda_pairs.second("dialogues"), 110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219, 3514, 52, 129}


def read(path): return list(csv.DictReader(open(path, encoding="utf-8")))
def name(r): return "|".join(r[c] for c in r if c != "TsTo")


first = read(f"{folder}/sperm-whale-dialogues.csv")
bouts = {}
for r in read(f"{folder}/retag.csv"): bouts.setdefault(r["Tag"], []).append((float(r["TsTo"]), r["Whale"], r["Bout"]))
fixed = {}                                               # what stays with a coda wherever it is moved: line, labels, conversation
for k, r in enumerate(first):
    when = float(r["TsTo"]) - 7446.3355 * r["REC"].startswith("sw133a")
    close = sorted((who != r["Whale"], abs(at - when), b) for at, who, b in bouts[r["REC"][:6]] if abs(at - when) < .06)
    fixed[name(r)] = [k + 2, labels["rhythms"][k], labels["ornaments"][k], close[0][2] if close else None, float(r["TsTo"])]
for r in first:
    if fixed[name(r)][3] is None:
        others = [(abs(float(q["TsTo"]) - float(r["TsTo"])), fixed[name(q)][0], fixed[name(q)][3]) for q in first if q["REC"] == r["REC"]]
        others = [o for o in others if o[2] is not None]
        fixed[name(r)].append(min(others)[2] if others else "-")
for v in fixed.values(): v[3] = v[3] if v[3] is not None else v[5]


def cases(rows):
    """Codas with a next row in the same file: line, file, day, caller, changed, rhythm, 36 numbers, length, share of two gaps, time."""
    rows = sorted(rows, key=lambda r: (r["REC"], float(r["TsTo"]), fixed[name(r)][0]))
    out = []
    for r, q in zip(rows, rows[1:]):
        if r["REC"] != q["REC"]: continue
        line, rhythm, extra, talk, at = fixed[name(r)][:5]
        n, long = int(r["nClicks"]), float(r["Duration"]); gaps = [float(r[f"ICI{j}"]) for j in range(1, n)]; total = sum(gaps)
        x = [math.nan] * 36; x[0], x[1], x[7] = long, n, extra
        if gaps: x[2] = total / len(gaps)
        if long > 0: x[3] = n / long
        x[8:] = [0.] * 28
        if total > 0:
            part = [g / total for g in gaps]; m = sum(part) / len(part)
            x[4], x[5] = sum(part[:2]), math.sqrt(sum((p - m) ** 2 for p in part) / len(part)) / m
            if part[-1] > 0: x[6] = part[0] / part[-1]
            for j, p in enumerate(part): x[8 + j] = p
        out.append((line, r["REC"], r["REC"][2:5], (r["REC"], talk, r["Whale"]), r["Whale"] != q["Whale"], rhythm, x, long, x[4], at, talk == fixed[name(q)][3]))
    return out


def fit(X, y):
    """Logistic loss with balanced classes and half the squared weights, the constant too, as liblinear has it. Newton steps."""
    X = np.c_[X, np.ones(len(X))]; sign = np.where(y, 1., -1.); c = np.where(y, len(y) / 2 / y.sum(), len(y) / 2 / (~y).sum()); w = np.zeros(X.shape[1])
    loss = lambda w: w @ w / 2 + (c * np.logaddexp(0, -sign * (X @ w))).sum()
    for _ in range(100):
        p = 1 / (1 + np.exp(sign * (X @ w))); g = w - X.T @ (c * sign * p); H = np.eye(len(w)) + (X * (c * p * (1 - p))[:, None]).T @ X
        step = np.linalg.solve(H, g); k = 1.
        while loss(w - k * step) > loss(w) and k > 1e-6: k /= 2
        w = w - k * step
        if abs(g).max() < 1e-8: break
    return w


def scores(table, unit):
    """Five folds: the largest group goes to the fold with the fewest codas, and so on. Of equal groups the last name goes first, as in scikit-learn 1.9.1."""
    groups = [r[unit] for r in table]; names, where = np.unique(groups, return_inverse=True); size = np.bincount(where); load = [0] * 5; home = {}
    for g in np.argsort(size, kind="stable")[::-1]: k = load.index(min(load)); home[g] = k; load[k] += size[g]
    fold = np.array([home[g] for g in where]); X = np.array([r[6] for r in table]); y = np.array([r[4] for r in table]); s = np.zeros(len(y))
    for k in range(5):
        train = fold != k; M = X.copy(); mid = np.nanmedian(M[train], 0); M = np.where(np.isnan(M), mid, M)
        m, d = M[train].mean(0), M[train].std(0); M = (M - m) / np.where(d < 1e-12, 1, d); w = fit(M[train], y[train])
        s[~train] = np.c_[M[~train], np.ones((~train).sum())] @ w
    return s, fold, y


def wins(a, b): return np.mean([[1. if p > q else .5 if p == q else 0. for q in b] for p in a])


def over_days(parts):
    """parts: day, value, weight."""
    mean = lambda ps: sum(v * w for _, v, w in ps) / sum(w for *_, w in ps)
    parts = [p for p in parts if p[2] > 0]; days = sorted({p[0] for p in parts}); n = len(days); m = mean(parts)
    out = [mean([p for p in parts if p[0] != d]) for d in days]; e = stats.t.ppf(.975, n - 1) * math.sqrt((n - 1) / n * sum((o - sum(out) / n) ** 2 for o in out))
    return f"{m:.4f} ({m - e:.4f} to {m + e:.4f}), without one day {min(out):.4f} to {max(out):.4f}", m


def both(table, unit=1):
    s, fold, y = scores(table, unit); callers = {}
    for i, r in enumerate(table): callers.setdefault(r[3], []).append(i)
    printed = np.mean([wins(s[(fold == k) & y], s[(fold == k) & ~y]) for k in range(5)])
    parts = []
    for v in callers.values():
        a, b = [s[i] for i in v if y[i]], [s[i] for i in v if not y[i]]
        if a and b: parts.append((table[v[0]][2], wins(a, b), len(a) * len(b) / len(v)))
    text, inside = over_days(parts)
    two = [r for r in table if r[5] == 2]; cut = np.percentile([r[7] for r in two], 75); long = [r for r in two if r[7] >= cut]; half = np.median([r[8] for r in long])
    H, L = [r for r in long if r[8] >= half], [r for r in long if r[8] < half]; share = lambda v: sum(r[4] for r in v) / len(v); parts = []
    for c in {r[3] for r in long}:
        h, l = [r for r in H if r[3] == c], [r for r in L if r[3] == c]
        if h and l: parts.append((h[0][2], share(h) - share(l), len(h) * len(l) / (len(h) + len(l))))
    text2, inside2 = over_days(parts)
    return [f"{len(table)} codas, changed {y.mean():.4f} · forecast {printed:.4f}, inside one caller and recording {text}",
            f"long codas {len(H)} at {share(H):.4f}, {len(L)} at {share(L):.4f}, inside {text2}, {len(parts)} callers"], (printed, inside, share(H) - share(L), inside2)


real = cases(first); lines, mine = both(real); print("planned:", *lines, sep="\n  ")
strict = [r for r in real if r[0] not in LEFT_OUT and not (r[1].startswith("sw106a") and r[9] > 30625)]
print("strict:", *both(strict, 2)[0], sep="\n  ")


def less_own_mean(table):
    """Check C: what is left of the 36 numbers when the mean of the caller in this recording is taken off."""
    X = np.array([r[6] for r in table]); out = np.zeros_like(X); mine = {}
    for i, r in enumerate(table): mine.setdefault(r[3], []).append(i)
    for v in mine.values():
        for c in range(X.shape[1]):
            known = [i for i in v if not math.isnan(X[i, c])]
            for i in known: out[i, c] = X[i, c] - sum(X[j, c] for j in known) / len(known)
    return [(*r[:6], list(x), *r[7:]) for r, x in zip(table, out)]


def new_fits(table, unit):
    """Check B: the mean inside when a day is gone before the model learns."""
    days = sorted({r[2] for r in table}); n = len(days); full = both(table, unit)[1][1]
    drop = [both([r for r in table if r[2] != d], unit)[1][1] for d in days]
    e = stats.t.ppf(.975, n - 1) * math.sqrt((n - 1) / n * sum((o - sum(drop) / n) ** 2 for o in drop))
    return f"new fits {full - e:.4f} to {full + e:.4f}, without one day {min(drop):.4f} to {max(drop):.4f}"


print("after the review:")
for title, table, unit in (("as planned", real, 1), ("A, without borders", [r for r in real if r[10]], 1), ("strict", strict, 2), ("A, strict without borders", [r for r in strict if r[10]], 2)):
    for line, rows in (("published", table), ("departures", less_own_mean(table))):
        print(f"  {title}, {line}: {both(rows, unit)[0][0]} · B, {new_fits(rows, unit)}", flush=True)
if len(sys.argv) > 2:
    moved = np.array([both(cases(read(f)))[1] for f in sorted(glob(sys.argv[2] + "/turned*/sperm-whale-dialogues.csv"))])
    for n, r, c in zip(("forecast", "forecast inside", "long codas", "long codas inside"), mine, moved.T):
        print(f"turned, {n}: {len(c)} tables, mean {c.mean():.4f}, {c.min():.4f} to {c.max():.4f}, as much as the real {r:.4f} in {(c >= r).sum()}")
