"""#1472. Recover ABAB or ABBA from four marked times and channel one."""
from collections import Counter, defaultdict
from hashlib import file_digest, sha256
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax
from scipy.spatial import cKDTree
import soundfile as sf
import xlrd

PAIRS = list(combinations(range(4), 2))
FEATURES = {"T": slice(3), "TL": slice(9), "TLS": slice(15),
            "TLE": np.r_[0:9, 15:21]}


def paths(root, remote):
    found = defaultdict(dict)
    for pin in (["paired-opening"] if remote else ["inputs", "may-audio"]):
        manifest = Path(__file__).with_name(pin+".sha256")
        for line in manifest.read_text().splitlines():
            digest, rel = line.split()
            if not rel.startswith("Remote/" if remote else "S04/"):
                continue
            path = root / rel
            with path.open("rb") as f:
                if file_digest(f, "sha256").hexdigest() != digest:
                    raise ValueError(path)
            found[path.stem][path.suffix.lower()] = path
    assert len(found) == (33 if remote else 27)
    return found


def groups(names):
    blocks = {name: {name} for name in names}

    def join(a, b):
        union = blocks[a] | blocks[b]
        for name in union:
            blocks[name] = union

    for a, b in combinations(names, 2):
        i, j = int(a[7:10]), int(b[7:10])
        same = a[:6] == "CETI23" and any({i, j} <= s for s in
                                         ({109, 116}, {184, 192}, {205, 221, 225}))
        if same or (a[:6] == b[:6] and abs(i-j) <= 5):
            join(a, b)
    return blocks, join


def pulse(x, t, ms):
    cut = x[t-2*ms:t+2*ms+1]
    amp = abs(cut-cut.mean())
    center = t+amp.argmax()-2*ms
    z = x[center-ms:center+ms+1]
    z = z-z.mean()
    norm = np.linalg.norm(z)
    if amp.max() == 0 or norm == 0:
        return None
    return np.log(amp.max()), z/norm


def features(x, t, ms):
    cur, early = [[pulse(x, a-shift, ms) for a in t] for shift in (0, 30*ms)]
    if None in cur+early:
        return None

    def shape(w):
        return [abs(np.correlate(w[i][1], w[j][1], "full")
                    [2*ms-ms//4:2*ms+ms//4+1]).max() for i, j in PAIRS]

    level = [abs(cur[i][0]-cur[j][0]) for i, j in PAIRS]
    return np.r_[np.log(np.diff(t)/(1000*ms)), level, shape(cur), shape(early)]


def label(rows):
    a, b, c, d = rows
    if a == b:
        return 0
    return {(a, b): 1, (b, a): 2}.get((c, d), 0)


def load(root, remote):
    files = paths(root, remote)
    blocks, join = groups(files) if remote else ({}, None)
    audio, cuts, trials, counts = {}, {}, [], Counter()
    for name, pair in sorted(files.items()):
        x, fs = sf.read(pair[".wav" if remote else ".flac"], always_2d=True)
        assert fs == (96000 if remote else 60000)
        ms = fs//1000
        x = np.ascontiguousarray(x[:, 0])
        key = sha256(x).digest()
        if key in audio and remote:
            join(name, audio[key])
        audio[key] = name
        sheet = xlrd.open_workbook(str(pair[".xls"])).sheet_by_index(0)
        rows = {}
        for i in range(0 if remote else 1, sheet.nrows):
            values = sheet.row_values(i)[0 if remote else 4:]
            row = tuple(round(v*fs) for v in values if isinstance(v, (int, float)))
            if row:
                counts["row copies"] += int(row in rows)
                rows.setdefault(row, i+1)
        marks = sorted((t, i, j) for row, i in rows.items() for j, t in enumerate(row))
        owners = defaultdict(set)
        for t, i, _ in marks:
            owners[t].add(i)
        shared = {t for t, ids in owners.items() if len(ids) > 1}
        counts.update(rows=len(rows), marks=len(marks), shared=len(shared))
        for k in range(len(marks)-3):
            times, ids, _ = zip(*marks[k:k+4])
            t = np.array(times)
            if t[-1]-t[0] > 600*ms or min(np.diff(t)) <= 6*ms:
                continue
            counts["candidate"] += 1
            y = label(ids)
            edge = t[0] < 33*ms or t[-1]+3*ms >= len(x)
            feats = None if edge else features(x, t, ms)
            if feats is None:
                counts["edge" if edge else "zero"] += 1
                counts["lost positive"] += int(y != 0)
                continue
            sig = sha256(x[t[:, None]+np.arange(-3*ms, 3*ms+1)]).digest()
            if sig in cuts:
                counts["duplicate cuts"] += 1
                if remote:
                    join(name, cuts[sig])
                continue
            cuts[sig] = name
            trials.append(dict(name=name, k=k, rows=ids, y=y, x=feats,
                               shared=bool(shared.intersection(times)), gaps=np.diff(t)))
    print("Remote" if remote else "S04", counts, "audio", len(audio),
          "windows", len(trials), Counter(r["y"] for r in trials))
    return trials, blocks, set(audio), set(cuts), counts["lost positive"]


def predict(train, test):
    x = np.array([r["x"] for r in train])
    z = np.array([r["x"] for r in test])
    y = np.eye(3)[[r["y"] for r in train]]
    center, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    x, z = (x-center)/sd, (z-center)/sd
    preds = []
    for name, cols in FEATURES.items():
        fit = np.c_[np.ones(len(x)), x[:, cols]]
        query = np.c_[np.ones(len(z)), z[:, cols]]

        def objective(theta):
            w = theta.reshape(-1, 3)
            logp = log_softmax(fit @ w, axis=1)
            loss = -(y*logp).sum() + .5*(w[1:]**2).sum()
            grad = fit.T @ (np.exp(logp)-y)
            grad[1:] += w[1:]
            return loss, grad.ravel()

        result = minimize(objective, np.zeros(3*fit.shape[1]), jac=True,
                          method="L-BFGS-B", options={"maxiter": 1000, "ftol": 1e-12})
        if not result.success:
            raise RuntimeError(result.message)
        p = np.exp(log_softmax(query @ result.x.reshape(-1, 3), axis=1))
        preds.append(np.where(p.max(axis=1) >= .8, p.argmax(axis=1), 0))
    return np.array(preds).T


def report(tag, rows, pred, mask, lost=0, compact=False):
    y = np.array([r["y"] for r in rows])
    pos = sum(mask & (y > 0))
    f1 = []
    if not compact:
        print(tag, "n, positives", sum(mask), pos)
    for name, p in zip(FEATURES, pred.T):
        emit = mask & (p > 0)
        hit = emit & (p == y)
        n, h = int(sum(emit)), int(sum(hit))
        other = int(sum(emit & (y == 0)))
        f1.append(2*h/max(1, n+pos))
        if not compact:
            unique = [len({(rows[i]["name"], j) for i in np.flatnonzero(m)
                           for j in rows[i]["rows"]}) for m in (emit, hit)]
            print(name, "emitted correct wrong-partition other abstain", n, h,
                  n-h-other, other, sum(mask)-n, "rows", unique,
                  "P R F1 E2E", h/n if n else None, h/pos if pos else None,
                  f1[-1], h/(pos+lost) if pos+lost else None)
    return np.array(f1)


def main(root):
    train, _, audio, cuts, _ = load(root, False)
    test, blocks, other, signals, lost = load(root, True)
    if audio & other or cuts & signals:
        raise ValueError("Shared training and test audio")
    pred = predict(train, test)
    full = np.ones(len(test), bool)
    report("primary", test, pred, full, lost)
    y = np.array([r["y"] for r in test])
    for name, p in zip(FEATURES, pred.T):
        print(name, "actual by predicted, Other/ABAB/ABBA",
              np.bincount(3*y+p, minlength=9).reshape(3, 3))
    false = [r for r, p in zip(test, pred[:, 2]) if p and not r["y"]]
    print("false TLS by number of worksheet rows", Counter(len(set(r["rows"])) for r in false))
    print("first false TLS file and ending mark (one-based)", [(r["name"], r["k"]+4) for r in false[:3]])
    names = np.array([min(blocks[r["name"]]) for r in test])
    print("groups emitting TLS", len(set(names[pred[:, 2] > 0])))
    for group in sorted({min(v) for v in blocks.values()}):
        mask = names == group
        emit = mask & (pred[:, 2] > 0)
        score = report(group, test, pred, ~mask, compact=True)
        print(group, sum(mask), sum(mask & (y > 0)), sum(emit),
              sum(emit & (pred[:, 2] == y)), "omit F1", score)
    last = defaultdict(lambda: -4)
    disjoint = np.zeros(len(test), bool)
    for i, r in enumerate(test):
        if r["k"] >= last[r["name"]]+4:
            disjoint[i] = True
            last[r["name"]] = r["k"]
    report("disjoint", test, pred, disjoint)
    unmatched = full.copy()
    tree = cKDTree([r["gaps"] for r in test])
    for i, j in tree.query_pairs(192, p=np.inf):
        if test[i]["name"] != test[j]["name"]:
            unmatched[[i, j]] = False
    report("different histories", test, pred, unmatched)
    tr, te = [[r for r in rows if not r["shared"]] for rows in (train, test)]
    print("unshared training", len(tr))
    report("unshared", te, predict(tr, te), np.ones(len(te), bool))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
