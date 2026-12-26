"""Independently recount T-3135 sensor episodes and placement."""
import importlib.util
from itertools import combinations
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("t3135", Path(__file__).with_name("score.py"))
score = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = score
spec.loader.exec_module(score)

import numpy as np


def pairwise_energy(t, a):
    """Uniform variance from all distinct pair distances, without vector means."""
    result = np.full(len(t), np.nan)
    for right in range(1, len(t)):
        left = right
        while left > 0 and t[left - 1] > t[right] - 1:
            left -= 1
        if right > left:
            part = a[left:right + 1]
            differences = part[:, None, :] - part[None, :, :]
            result[right] = math.sqrt(float(np.sum(differences ** 2)) / 2) / len(part)
    return result


def keep_first(issues):
    selected = []
    for q in issues:
        d = q.cue.start + 1
        keep = all(d - past >= 11.5 for past in selected)
        if keep:
            selected.append(d)
        yield q, keep


def sustained(t, e, threshold, d):
    """For each candidate start check every native time in the confirmation interval."""
    for i in np.flatnonzero((t >= d) & (t <= d + 10) & (e >= threshold)):
        if np.all(e[(t >= t[i]) & (t < t[i] + 1)] >= threshold):
            return float(t[i])
    return None


def conditional(logits, y, blocks):
    parts = np.zeros((len(y), 3))
    for ids in blocks:
        # Strip the all-zero common factor. For count k the remaining terms
        # are exponentials of sums of k odds, also used for placement.
        w = [float(logits[i]) for i in ids]
        target = sum(float(logits[i]) for i in ids if y[i])
        k = int(y[ids].sum())
        if math.comb(len(ids), k) <= 100000:
            log_coefficient = np.logaddexp.reduce([math.fsum(c) for c in combinations(w, k)])
        else:
            layer = [0.] + [-math.inf] * k
            for value in w:
                for j in range(k, 0, -1):
                    layer[j] = np.logaddexp(layer[j], layer[j - 1] + value)
            log_coefficient = layer[k]
        base = math.fsum(math.log1p(math.exp(-abs(v))) + max(0., v) for v in w)
        parts[ids] = np.array([base - log_coefficient, log_coefficient - target, base - target]) \
            / (math.log(2) * len(ids))
    return parts


def run(opts):
    field, tags, reference, counts, parent, _ = score.collect(opts.retag, opts.s06)
    _, _, recount, recount_counts, recount_parent, _ = score.collect(
        opts.retag, opts.s06, measure=pairwise_energy, scheduler=keep_first)
    if parent != recount_parent or counts != recount_counts:
        raise AssertionError("eligibility or gate counts differ")
    group_map = score.groups(field, tags)
    checked = {}
    for name in ("main", "earlier_clock", "later_clock", "lead"):
        a, b = reference[name], recount[name]
        if [c.line for c in a] != [c.line for c in b]:
            raise AssertionError(f"retained case identifiers differ: {name}")
        ya, ea, sa = score.get_y(a)
        yb, eb, sb = score.get_y(b, finder=sustained)
        np.testing.assert_array_equal(ya, yb)
        np.testing.assert_array_equal(ea, eb)
        if sa != sb:
            raise AssertionError(f"first sensor onset differs: {name}")
        expected = score.compare(a, ya, group_map)
        independent = score.compare(b, yb, group_map, scoring=conditional)
        if a:
            np.testing.assert_allclose(expected["scores"], independent["scores"], atol=1e-9, rtol=0)
            for key in expected["by_group"]:
                np.testing.assert_allclose(expected["by_group"][key],
                                           independent["by_group"][key], atol=1e-9, rtol=0)
        checked[name] = dict(n=len(a), positives=int(ya.sum()), early=int(ea.sum()),
                             gain=independent.get("gain", []))
    print(json.dumps(dict(parent=parent, verified=checked), indent=2))


if __name__ == "__main__":
    run(score.args())
