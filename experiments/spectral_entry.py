"""T-58. Does a spectral cue help forecast a change of recorded role?"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

S = 1_000_000_000
TAGS = {"106a": ("14", 30655), "114b": ("14", 23390), "119b": ("14", 31620),
        "061b": ("15", 26830), "078a": ("15", 35600), "085a": ("15", 34260),
        "090a": ("15", None), "103a": ("16", None)}
TIMES = "dswp-2014-2016-retagged-maor-2025.csv"
HASH = {
    TIMES: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    "codasp.csv": "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
    "S06/sw16_103aprh10.mat": "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
}


def checked(root, name):
    manifest = Path(__file__).with_name("inputs.sha256")
    digests = {f: sha for sha, f in (r.split() for r in manifest.read_text().splitlines())}
    digests.update(HASH)
    f = root/name
    with f.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digests[name]:
            raise ValueError(f"Check release of {name}")
    return f


def table(root, name, key="codanum"):
    rows = {}
    with checked(root, name).open(newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            if row[key] in rows:
                raise ValueError(f"Duplicate key {name} row {i}")
            rows[row[key]] = (i, row)
    return rows


@dataclass
class Call:
    row: int
    tag: str
    rec: str
    code: str
    focal: bool
    valid: bool
    start: int
    gaps: list


def ns(t):
    return round(float(t)*S)


def inputs(root):
    data = defaultdict(list)
    wearers = defaultdict(list)
    for code, (j, r) in table(root, TIMES, "codaNUM2018").items():
        tag = r["Tag"][2:]
        if tag[:3] not in {t[:3] for t in TAGS}:
            continue
        length = int(float(r["nClicks"]))
        gaps = [ns(r[f"ICI{k}"]) for k in range(1, min(length, 41))]
        focal = r["Focal"] == "1.0"
        valid = (r["Focal"] in ("1.0", "0.0") and (int(r["Whale"]) == 1) == focal
                 and length <= 41 and min(gaps) > 0)
        call = Call(j, tag, r["REC"], code, focal, valid, ns(r["TsTo"]), gaps)
        if focal and length <= 41:
            wearers[tag[:3]].append(call)
        if tag in TAGS:
            data[tag, call.rec].append(call)

    def disputed(c):
        return c.focal and len(c.gaps) >= 3 and any(
            x.tag != c.tag and len(c.gaps) == len(x.gaps)
            and max(abs(i-j) for i, j in zip(c.gaps, x.gaps)) <= 2_000_000
            for x in wearers[c.tag[:3]])

    return data, disputed


def sensors(root, tag):
    year, release = TAGS[tag]
    file = checked(root, f"S06/sw{year}_{tag}prh10.mat")
    d = loadmat(file, variable_names=["p", "pitch", "fs"], squeeze_me=True)
    if d["fs"] != 10:
        raise ValueError(tag)
    x = np.column_stack((d["p"], d["pitch"]))
    return x[:10*(release-30)] if release else x


@dataclass
class Trial:
    tag: str
    rec: str
    anchor: int
    target: int
    lead: int
    manual: str
    auto: str
    kind: str
    previous: str
    other: bool
    features: list


def select(root, automated=False):
    data, disputed = inputs(root)
    manual, auto = table(root, "codamd.csv"), table(root, "codasp.csv")
    events = []
    for tag in TAGS:
        x = sensors(root, tag)
        n = Counter()
        for (day, rec), calls in sorted(data.items()):
            if tag != day:
                continue
            calls.sort(key=lambda c: (c.start, c.row))
            marks = [(v, c.row) for c in calls
                     for v in accumulate(c.gaps, initial=c.start)]
            n.update(records=1, calls=len(calls), clicks=len(marks))

            def conflict(c, cutoff):
                return any(j != c.row and v <= cutoff and abs(v-c.start) <= 2_000_000
                           for v, j in marks)

            for i, a in enumerate(calls):
                if not a.focal:
                    continue
                n["wearer"] += 1
                m = manual.get(a.code, (None, {}))[1]
                u = auto.get(a.code, (None, {}))[1]
                alg = u.get("autovbycoda") if u.get("focal") == "True" else None
                label = alg if automated else m.get("handv")
                end = a.start+sum(a.gaps)
                now = end+400_000_000
                k = now//(S//10)
                if not a.valid or disputed(a) or conflict(a, now):
                    n["anchor"] += 1
                elif (m.get("focal") != "True" or label not in ("a", "i")
                      or abs(ns(m["Duration"])-sum(a.gaps)) > 1_000_000):
                    n["no label"] += 1
                elif i+1 == len(calls) or calls[i+1].start > now+6*S:
                    n["no next"] += 1
                elif calls[i+1].start <= now:
                    n["underway"] += 1
                elif k < 20 or k >= len(x) or not np.isfinite(x[k-20:k+1]).all():
                    n["coverage"] += 1
                else:
                    b = calls[i+1]
                    if not b.valid or disputed(b) or conflict(b, b.start+2_000_000):
                        n["ambiguous target"] += 1
                        continue
                    feats = [*x[k], *(x[k]-x[k-20])]
                    prior = [p for p in calls[:i] if p.start >= a.start-10*S]
                    for focal in (True, False):
                        ages = [(a.start-p.start)/S for p in prior if p.focal == focal]
                        feats.extend((len(ages), min(ages, default=10)))
                    gaps = np.array(a.gaps)/S
                    feats.extend((len(gaps)+1, gaps.sum(), gaps[0], gaps[-1], gaps.std()))
                    previous = ("wearer" if calls[i-1].focal else "other") if i else "none"
                    events.append(Trial(tag, rec, a.row, b.row, b.start-end,
                                        m["handv"], alg, m["codatype"], previous,
                                        not b.focal, feats))
                    n["scored"] += 1
        print(tag, dict(n))
    return events


def probabilities(x, y, train, test):
    z = x[train]
    beta = np.zeros(x.shape[1])
    penalty = np.eye(len(beta))*5
    penalty[0, 0] = 0
    for _ in range(50):
        p = expit(z@beta)
        grad = z.T@(p-y[train])+penalty@beta
        hessian = (z.T*(p*(1-p)))@z+penalty
        step = np.linalg.solve(hessian, grad)
        beta -= step
        if np.max(abs(step)) < 1e-10:
            return expit(x[test]@beta), beta[-1]
    raise RuntimeError("Logistic fit did not converge")


def evaluate(name, rows, details=False, label="manual", primary=False):
    tags = np.array([r.tag for r in rows])
    cue = np.array([getattr(r, label) == "i" for r in rows], float)
    y = np.array([r.other for r in rows], float)
    raw = np.array([r.features for r in rows])
    print(name, len(rows), "forecasts", len(set(r.rec for r in rows)), "recordings")
    folds = []
    base = np.empty(len(rows))

    def baseline(train):
        mu, sd = raw[train].mean(0), raw[train].std(0)
        cols = []
        for field in ("kind", "previous"):
            val = np.array([getattr(r, field) for r in rows])
            cols.extend(val == k for k in np.unique(val[train]))
        x = np.column_stack([np.ones(len(rows)), (raw-mu)/np.where(sd > 0, sd, 1), *cols])
        return x

    for day in TAGS:
        test = tags == day
        train = (~test) & (tags != "103a")
        if not any(test):
            print(day, "no cases")
            continue
        x = baseline(train)
        base[test], _ = probabilities(x, y, train, test)
        folds.append((day, train, test, x))

    def scores(labels, verbose=False):
        updated = np.empty(len(rows))
        losses = []
        for day, train, test, x in folds:
            updated[test], beta = probabilities(np.column_stack((x, labels)), y, train, test)
            b = np.mean((y[test]-base[test])**2)
            v = np.mean((y[test]-updated[test])**2)
            losses.append((b, v))
            if verbose:
                print(day, "other/total a,i", [(int(sum(y[test & (labels == k)])),
                      int(sum(test & (labels == k)))) for k in (0, 1)],
                      f"beta {beta:+.5f} Brier {b:.7f} {v:.7f}")
        if verbose and details:
            for r, old, new in zip(rows, base, updated):
                print("trial", r.tag, r.rec, r.anchor, r.target, r.manual or "-", r.auto, r.kind,
                      r.lead/S, int(r.other), f"{old:.9f} {new:.9f}",
                      f"{(old-r.other)**2-(new-r.other)**2:+.9f}")
        return np.array(losses)

    transfer = folds[-1][0] == "103a"
    if not transfer:
        print("transfer unavailable")
    loss = scores(cue, True)
    n = len(folds)-int(transfer)
    avg = np.vstack((loss[:n].mean(0), loss[n:]))
    savings = avg[:, 0]-avg[:, 1]
    print("development / transfer" if transfer else "development", avg, "savings", savings)
    if not primary:
        return
    dev = tags != "103a"
    _, beta = probabilities(np.column_stack((baseline(dev), cue)), y, dev, ~dev)
    print("full development beta", round(float(beta), 6))
    for k in (0, 1):
        chosen = dev & (cue == k)
        print("development", ("a", "i")[k], int(sum(y[chosen])), "of", sum(chosen),
              "baseline mean", round(float(base[chosen].mean()), 6))
    g = loss[:n, 0]-loss[:n, 1]
    print("omit one test day", (g.sum()-g)/(len(g)-1))
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r.tag, r.kind].append(i)
    mixed = [v for v in groups.values() if len(set(cue[v])) > 1]
    print("mixed type/day groups", len(mixed), "rows", sum(map(len, mixed)))
    rng = np.random.default_rng(57)
    extreme = np.zeros(len(avg), int)
    for _ in range(999):
        rot = cue.copy()
        for v in mixed:
            rot[v] = np.roll(cue[v], rng.integers(len(v)))
        null = scores(rot)
        delta = null[:, 0]-null[:, 1]
        extreme += np.r_[delta[:n].mean(), delta[n:]] >= savings-1e-12
    print("rotation tails", (1+extreme)/1000)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    trials = select(args.root)
    evaluate("primary", trials, args.details, primary=True)
    both = [r for r in trials if r.auto in ("a", "i")]
    print("agreement", sum(r.auto == r.manual for r in both), "of", len(both))
    evaluate("manual paired", both)
    evaluate("automatic paired", both, label="auto")
    evaluate("one second", [r for r in trials if r.lead >= S])
    largest = Counter(r.tag for r in trials if r.tag != "103a").most_common(1)[0][0]
    evaluate("refit without "+largest, [r for r in trials if r.tag != largest])
    print("secondary automated selection")
    evaluate("automatic only", select(args.root, True), args.details, label="auto", primary=True)
