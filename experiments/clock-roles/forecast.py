"""Minute replay. Candidate detection and role constraints stop before each issue."""

from pathlib import Path
from dataclasses import dataclass
from collections import Counter
import sys
import json
import numpy as np
from scipy.special import expit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from observations import ORIGIN, OFFSET, require, candidates, chain, raw_marks, minute_data
from dense import records, online
from bands import Limits


@dataclass(frozen=True)
class Sample:
    wearer: int
    time: float
    index: int
    companion: int
    y: int
    features: tuple


def covariates(tag, j):
    """j is the last completed minute."""
    counts = tuple(int(w) for w in tag.strokes[j - 2 : j + 1])
    median = sorted(counts)[1]
    features = tuple(v / 10 for v in (*counts, median)) + (
        float(tag.depth[j] / 1000),
        float((tag.depth[j] - tag.depth[j - 1]) / 100),
    )
    return features, median


def sample_at(series, marks, wearer, k, origin=ORIGIN):
    own, other = series[wearer], series[1 - wearer]
    if k < 3:
        return None
    t = own.times[k]
    j = int(other.times.searchsorted(t - 65, side="right")) - 1
    if j < 2 or not 5 <= t - (other.times[j] + 60) < 65:
        return None
    a, median = covariates(own, k - 1)
    b, _ = covariates(other, j)
    edges = np.array([t - 125, t - 65, t - 5]) - origin
    activity = tuple(
        int(v) / 100
        for m in (marks[wearer], marks[1 - wearer])
        for v in np.diff(m.searchsorted(edges))
    )
    require(np.isfinite(t), "minute seconds")
    return Sample(wearer, float(t), k, j, int(own.strokes[k] < median), (1.0, *a, *b, *activity))


@np.errstate(divide="raise", invalid="raise", over="raise")
def fit_past(x, y):
    """Predict one sample then make its label available to the next minute."""
    n, p = x.shape
    beta = np.zeros(p)
    result = np.zeros(n)
    for k in range(n):
        past = x[:k]
        for _ in range(60):
            prob = expit(np.einsum("ij,j->i", past, beta, optimize=False))
            gradient = np.einsum("ij,i->j", past, prob - y[:k], optimize=False) + beta
            require(np.isfinite(gradient).all(), "gradient")
            if np.max(abs(gradient)) < 5e-10:
                break
            hess = np.einsum(
                "ij,ik->jk", past, (prob * (1 - prob))[:, None] * past, optimize=False
            ) + np.eye(p)
            require(np.isfinite(hess).all(), "curvature")
            beta -= np.linalg.solve(hess, gradient)
        else:
            raise ArithmeticError("incomplete fit")
        result[k] = expit(np.sum(x[k] * beta))
        require(0 < result[k] < 1, "forecast")
    return result


def scheduled(series, marks, origin=ORIGIN):
    records_by_tag = []
    predictions = {key: [] for key in ("own", "pair", "activity")}
    for tag, grid in enumerate(series):
        rows = [
            s for k in range(3, len(grid.times)) if (s := sample_at(series, marks, tag, k, origin))
        ]
        require(all(s.time + 60 <= t.time for s, t in zip(rows, rows[1:])), "future outcome")
        x = np.array([s.features for s in rows])
        y = np.array([s.y for s in rows])
        require(x.shape[1] == 17, "features")
        for k, n in zip(predictions, (7, 13, 17), strict=True):
            predictions[k].extend(fit_past(x[:, :n], y).tolist())
        records_by_tag.extend(rows)
    return records_by_tag, {k: np.array(v) for k, v in predictions.items()}


def signals(raw, marks, rows, seeds, delayed=0, certifier=None, origin=ORIGIN):
    """Prefix search at every decision. Clocks and names never see stroke labels."""
    x, y = marks
    # A seed becomes observable when both fifth marks are inside the cutoff.
    ready = sorted((max(x[i + 4], y[j + 4]), i, j) for i, j in seeds)
    cursor = 0
    complete = []
    signals = []
    checks = 0
    for n, row in sorted(enumerate(rows), key=lambda v: v[1].time):
        issue = row.time - origin
        cut = issue - 5
        if cursor < len(ready) and ready[cursor][0] <= cut:
            while cursor < len(ready) and ready[cursor][0] <= cut:
                cursor += 1
            complete = chain(x, y, [(i, j) for _, i, j in ready[:cursor]])
        idx = [
            k
            for k, r in enumerate(complete)
            if 10 + delayed <= issue - max(x[r[11][0]], y[r[11][1]]) < 70 + delayed
        ]
        if not idx:
            continue
        # No reliance on a detector computed on the future for any eligible start.
        a = x[: x.searchsorted(cut, side="right")]
        b = y[: y.searchsorted(cut, side="right")]
        require(complete == chain(a, b, candidates(a, b)), "future click affected candidate")
        checks += 1
        events, parents = records(raw, complete[: max(idx) + 1], "twelve")
        if certifier is None:
            allowed = online(events, parents, Limits())
        else:
            allowed = certifier(events, parents)
        classifications = []
        for mode in range(len(allowed[1])):
            answers = [allowed[k + 1][mode] for k in idx]
            if any(not x for x in answers):
                category = "infeasible"
            elif len(set.union(*answers)) != 1:
                category = "ambiguous"
            else:
                sender = 0 if next(iter(answers[0])) == 1 else 1
                category = "emitter" if sender == row.wearer else "recipient"
            classifications.append(category)
        signals.append((n, tuple(complete[k][0] for k in idx), tuple(classifications)))
    return signals, checks


def loss(y, p, idx, pool):
    if not idx:
        return {"n": 0, "sum": 0.0, "gain": None}
    target = y[idx]
    old = p[idx]
    new = 2 * old / (1 + old)
    base = (target - old) ** 2
    moved = (target - new) ** 2
    delta = base - moved
    return {
        "n": len(idx),
        "events": int(target.sum()),
        "baseline": float(base.mean()),
        "boosted": float(moved.mean()),
        "sum": float(delta.sum()),
        "gain": float(delta.mean()),
        "all_gain": float(delta.sum() / pool),
        "oracle_all": float(base.sum() / pool),
        "positive_oracle_all": float(base[target == 1].sum() / pool),
        "win_tie_loss": [int(sum(np.sign(delta) == v)) for v in (1, 0, -1)],
    }


def score(rows, probs, signals, blocks, mode):
    y = np.array([s.y for s in rows])
    by_id = {i: comps for i, comps, _ in signals}
    n = len(rows)
    counts = Counter(c[mode] for _, _, c in signals)
    report = {
        "n": n,
        "no_trigger": n - len(signals),
        "counts": dict(counts),
        "multiple": sum(len(v) > 1 for v in by_id.values()),
    }
    groups = {k: [i for i, _, c in signals if c[mode] == k] for k in ("recipient", "emitter")}
    common = set.intersection(*({by_id[i] for i in ids} for ids in groups.values()))
    report["paired"] = len(common)
    report["predictions"] = {}
    for name, p in probs.items():
        overall = float(np.mean((p - y) ** 2))
        output = {"baseline_all": overall}
        for k, ids in groups.items():
            d = loss(y, p, ids, n)
            d["boosted_all"] = overall - d.get("all_gain", 0.0)
            d["by_tag"] = {
                w: loss(y, p, [i for i in ids if rows[i].wearer == j], n)
                for j, w in enumerate("ab")
            }
            d["paired"] = loss(y, p, [i for i in ids if by_id[i] in common], n)
            if k == "recipient":
                lookup = {i: blocks[by_id[i][0]] for i in ids}
                drop = [
                    loss(y, p, [i for i in ids if lookup[i] != b], n)
                    for b in sorted(set(lookup.values()))
                ]
                d["blocks"] = len(drop)
                d["leave_block_gain"] = [b["gain"] for b in drop]
            output[k] = d
        report["predictions"][name] = output
    return report


def run(root, with_arrays=False):
    raw = raw_marks(root)
    seq = minute_data(root)
    marks = raw[0][0], raw[1][0] + OFFSET
    seeds = candidates(*marks)
    rows, probs = scheduled(seq, marks)
    # Group labels for post hoc error reporting only.
    blocks = {}
    runs = chain(*marks, seeds)
    previous = -np.inf
    group = 0
    for r in runs:
        t = marks[0][r[0][0]]
        group += int(t - previous > 600)
        blocks[r[0]] = group
        previous = t
    answer = {"per_wearer": [sum(s.wearer == w for s in rows) for w in (0, 1)]}
    arrays = {}
    for tag, delay in (("nominal", 0), ("delayed", 60)):
        triggers, checked = signals(raw, marks, rows, seeds, delay)
        arrays[tag] = triggers
        answer[tag] = {
            "prefix_checked": checked,
            "one_bad": score(rows, probs, triggers, blocks, 1),
            "no_bad": score(rows, probs, triggers, blocks, 0),
        }
    if with_arrays:
        return rows, probs, arrays, answer
    return answer


def rounded(x):
    if isinstance(x, float):
        return round(x, 10)
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, list):
        return [rounded(v) for v in x]
    return x


if __name__ == "__main__":
    print(json.dumps(rounded(run(Path(sys.argv[1]))), sort_keys=True, indent=2))
