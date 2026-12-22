"""T-1519 post hoc level-only and training-cutoff comparisons."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax

source = Path(__file__).with_name("id_joint.py")
if sha256(source.read_bytes()).hexdigest() != (
        "a23b3309444964b7323e8345db4ec701d4b56c0444f370716cf9442d9c74326e"):
    raise ValueError("Use T-1519 at ee37fc2e7")
joint = runpy.run_path(str(source))
MODELS = {"L": slice(3, 9), "TL": slice(9), "TLS": slice(15)}


def fit(x, y, z):
    """Same penalized softmax as T-1472. Retain the query probabilities."""
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    design = np.c_[np.ones(len(x)), (x-mu)/sd]
    query = np.c_[np.ones(len(z)), (z-mu)/sd]
    target = np.eye(3)[y]

    def loss(theta):
        w = theta.reshape(-1, 3)
        lp = log_softmax(design @ w, axis=1)
        grad = design.T @ (np.exp(lp)-target)
        grad[1:] += w[1:]
        return -(target*lp).sum()+.5*(w[1:]**2).sum(), grad.ravel()

    opt = minimize(loss, np.zeros(design.shape[1]*3), method="L-BFGS-B", jac=True,
                   options={"ftol": 1e-12, "maxiter": 1000})
    if not opt.success:
        raise RuntimeError(opt.message)
    return np.exp(log_softmax(query @ opt.x.reshape(-1, 3), axis=1))


def choice(p):
    # Compare both partition probabilities directly. Other is in their denominator.
    return p[:, 1:].max(1), p[:, 1:].argmax(1)+1


def cutoff(p, y):
    """Highest threshold attaining the best exact F1 across distinct S04 scores."""
    score, pattern = choice(p)
    order = np.argsort(-score, kind="stable")
    last = np.r_[np.diff(score[order]) != 0, True]
    hits = np.cumsum(pattern[order] == y[order])
    f1 = 2*hits/(np.arange(1, len(y)+1)+np.count_nonzero(y))
    return score[order[np.argmax(np.where(last, f1, -1))]]


def single_rows(info, audio, h):
    """Same control as T-1519 transport, without refitting on any mono clips."""
    linked = {u for i, j, _ in joint["exact_links"](audio) for u in (i, j)}
    for i, (day, name, n, ticks, _) in info.items():
        if i in linked or len(ticks) != n:
            continue
        refs = defaultdict(list)
        for date, label, _, _, peak in info.values():
            if date != day:
                refs[label].append(peak)
        gallery = {k: np.median(v) for k, v in refs.items()}
        for k in range(n-3):
            t = ticks[k:k+4]
            if t[-1]-t[0] <= 26460 and min(np.diff(t)) > 264.6:
                yield dict(pair=(i, i), day=day, strict=True, y=0, names=(name, name),
                           x=joint["native"](audio[i], t, h), gallery=gallery,
                           curves=[joint["curve"](audio[i], q) for q in t])


def chronological(info, test, pred, tag):
    """Keep the original group decisions. Only the identity gallery is earlier."""
    outcomes = defaultdict(Counter)
    first, paired = set(), set()
    for r, group in zip(test, pred):
        if not group:
            continue
        gallery = defaultdict(list)
        for day, label, _, _, peak in info.values():
            if day < r["day"]:
                gallery[label].append(peak)
        refs = {label: np.median(values) for label, values in gallery.items()}
        status = "empty" if not refs else "known" if set(r["names"]) <= refs.keys() else "missing"
        if not r["y"]:
            status = "Other"
        counts = outcomes[status]
        counts["proposals"] += 1
        chosen = joint["assign"](r["curves"], group, refs)
        if chosen is None:
            continue
        counts["named"] += 1
        correct = group == r["y"] and chosen == r["names"]
        counts["correct"] += int(correct)
        if r["pair"] not in paired:
            paired.add(r["pair"])
            if correct:
                first.add(r["pair"])
        print("chronological detail", tag, r["day"], r["pair"], status, chosen, correct)
    print("chronological", tag, dict(outcomes), "first exact/issued", len(first), len(paired))


def main(root, bootstrap):
    h = joint["pinned"](bootstrap,
                        "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9")
    raw = sys.stdin.buffer.read()
    assert sha256(raw).hexdigest() == "2b33bc70fe09ec8eae86a959bc237f808f9e0706e5fef1c768d69ad0b2989e8c"
    info = {int(i): v for i, v in json.loads(raw).items()}
    audio = joint["recordings"](root)
    test = list(joint["trials"](info, h, audio))
    controls = list(single_rows(info, audio, h))
    assert Counter(r["y"] for r in test) == {0: 65, 1: 62, 2: 15}
    assert (len(controls), len({r["pair"] for r in controls})) == (220, 73)
    samples = test+controls
    assert all(r["x"] is not None for r in samples)
    z = np.stack([r["x"] for r in samples])
    for name, remote in [("S04", False), ("Remote", True)]:
        train = h["load"](root, remote)[0]
        assert len(train) == (2564 if remote else 2062)
        original = h["predict"](train, samples)
        x = np.stack([r["x"] for r in train])
        y = np.array([r["y"] for r in train])
        for kind, cols in MODELS.items():
            a = x[:, cols]
            probs = fit(a, y, np.vstack([a, z[:, cols]]))
            optimal = cutoff(probs[:len(x)], y)
            score, pattern = choice(probs[len(x):])
            for setting, threshold in [("fixed", .80), ("fit", optimal)]:
                pred = np.where(score >= threshold, pattern, 0)
                if setting == "fixed" and kind != "L":
                    assert np.array_equal(pred, original[:, list(h["FEATURES"]).index(kind)])
                data = [joint["outcome"](r, int(v)) for r, v in zip(samples, pred)]
                pairs, singles = data[:len(test)], data[len(test):]
                tag = f"{name} {kind} {setting} {threshold:.8f}"
                chronological(info, test, pred, tag)
                joint["report"](tag, pairs)
                joint["report"](tag+" single", singles)
                for d in sorted({r["day"] for r in pairs}):
                    joint["report"](tag+" omit "+d, [r for r in pairs if r["day"] != d])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
