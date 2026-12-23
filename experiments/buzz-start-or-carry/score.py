"""Match minutes with similar positive buzz time; forecast the other tag."""
import argparse
import hashlib
import json
import math
import os
import warnings
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import permutations, product
from pathlib import Path

for setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[setting] = "1"

import numpy as np
import rdata

SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
GROUPS = {"199": "abc", "182": "ab", "186": "ab"}
MIN = 600  # archive clock in tenths of a second
LIMIT = np.array([5, 100, 30, 5, 15, 1, 100, 30, 5, 15, 1, 15])


@dataclass
class Tag:
    time: np.ndarray
    row: np.ndarray
    values: np.ndarray
    valid: np.ndarray
    run: np.ndarray

    def history(self, i):
        prior = self.values[i-3:i]
        depth = self.values[i, 0]
        return [depth, depth - prior[-1, 0], prior[:, 1].mean(),
                prior[:, 2].mean(), (prior[:, 3] > 0).sum()]


@dataclass
class Case:
    group: str
    a: str
    b: str
    ar: int
    br: int
    pr: int
    tick: int
    onset: int
    pre: int
    post: int
    context: list
    features: list


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("S148M checksum mismatch")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        source = rdata.read_rda(path)["mtab"]
    tags = {}
    for group, letters in GROUPS.items():
        for letter in letters:
            key = group + letter
            label = ("sw05_" if group == "199" else "sw17_") + key
            table = source[source.Tag_ID == label].sort_values("Start_UTC")
            raw = table.Start_UTC.to_numpy(float) * 10
            time = np.rint(raw).astype(np.int64)
            if not len(time) or not np.allclose(raw, time, atol=.001, rtol=0) or not (np.diff(time) == MIN).all():
                raise ValueError(f"Unexpected time grid for {label}")
            values = table[["depth_first", "fl_rate", "BUZZ_prop", "nBUZZ"]].to_numpy(float)
            depth, stroke, seconds, count = values.T
            whole_count = np.isfinite(count)
            whole_count[whole_count] = count[whole_count] == np.floor(count[whole_count])
            valid = (table.Session.eq("Baseline").fillna(False).to_numpy(bool)
                     & np.isfinite(values).all(axis=1) & (depth >= 20)
                     & (stroke >= 0) & (seconds >= 0) & (seconds <= 60)
                     & (count >= 0) & whole_count)
            run = np.maximum.accumulate(np.where(valid, 0, np.arange(len(time))+1))
            tags[key] = Tag(time, table.index.to_numpy(int), values, valid, run)
    return tags


def collect(tags, shift):
    buckets = defaultdict(list)
    gates = Counter()
    for group, letters in GROUPS.items():
        for a, b in permutations([group + letter for letter in letters], 2):
            A, B = tags[a], tags[b]
            clock = A.time + shift * 10
            latest = np.searchsorted(clock, B.time - MIN - 300, side="right") - 1
            for j, i in enumerate(latest):
                gates[group, "issue boundaries"] += 1
                if i < 0 or B.time[j] - clock[i] >= 2*MIN + 300:
                    gates[group, "no focal A minute"] += 1
                    continue
                if not A.valid[i] or A.values[i, 2] == 0:
                    gates[group, "uncovered, shallow, or nonpositive A buzz time"] += 1
                    continue
                x = int(A.values[i, 3] > 0)
                if i < 3 or A.run[i] != A.run[i-3] or not A.valid[i-3]:
                    gates[group, f"A history unavailable ({x})"] += 1
                    continue
                p = np.searchsorted(B.time, clock[i] - MIN, side="right") - 1
                if p < 3 or j <= p or B.run[j-1] != B.run[p-3] or not B.valid[p-3]:
                    gates[group, f"B history or pre-control unavailable ({x})"] += 1
                    continue
                if not B.valid[j]:
                    gates[group, f"B target unavailable ({x})"] += 1
                    continue
                gates[group, f"eligible ({x})"] += 1
                lag = (B.time[j] - clock[i] - MIN)/10
                ah, bh = A.history(i), B.history(p)
                duration = A.values[i, 2]
                case = Case(group, a, b, int(A.row[i]), int(B.row[j]), int(B.row[p]),
                            int(B.time[j]), x, int(B.values[p, 3] > 0), int(B.values[j, 3] > 0),
                            [duration, *ah, *bh, lag],
                            [*B.history(j), *ah, duration, lag])
                buckets[a, b, int(A.run[i]), int(B.run[j])].append(case)
    return buckets, gates


def match(buckets):
    result = []
    support = Counter()
    for cases in buckets.values():
        starts = [c for c in cases if c.onset]
        carries = [c for c in cases if not c.onset]
        edges = []
        for one, zero in product(starts, carries):
            span = abs(one.tick - zero.tick)
            if not 5*MIN <= span <= 20*MIN:
                continue
            support[one.group, "same-run edges 5-20 minutes apart"] += 1
            distance = abs(np.subtract(one.context, zero.context))
            if distance[0] <= LIMIT[0]:
                support[one.group, "also within 5 seconds of buzz time"] += 1
            if (distance <= LIMIT).all():
                support[one.group, "also within all contextual calipers"] += 1
                cost = sum((distance/LIMIT)**2)
                edges.append((cost, span, one.br, zero.br, one, zero))
        used = set()
        for _, _, _, _, one, zero in sorted(edges, key=lambda edge: edge[:4]):
            if one.br not in used and zero.br not in used:
                result.append((one, zero))
                used.update((one.br, zero.br))
    return result, support


def logistic(x, y, target):
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    train = np.column_stack((np.ones(len(x)), (x-center)/scale))
    predict = np.column_stack((np.ones(len(target)), (target-center)/scale))
    coeff = np.zeros(train.shape[1])
    penalty = np.eye(len(coeff))
    penalty[0, 0] = 0
    for _ in range(50):
        logits = train @ coeff
        probs = np.exp(-np.logaddexp(0, -logits))
        grad = train.T @ (probs-y) + penalty @ coeff
        hess = (train.T * (probs*(1-probs))) @ train + penalty
        step = np.linalg.solve(hess, grad)
        coeff -= step
        if max(abs(step)) < 1e-9:
            return predict @ coeff
    raise RuntimeError("Logistic fit did not converge")


def summarize(pairs):
    groups = {g: [(a, b) for a, b in pairs if a.group == g] for g in GROUPS}
    scores = {}
    center = []
    predictions = []
    for g, selected in groups.items():
        score = {"matches": len(selected)}
        for name in ("pre", "post"):
            score[name] = [sum(getattr(a, name) for a, _ in selected),
                           sum(getattr(b, name) for _, b in selected)]
        if len(selected) >= 10:
            gap = (score["post"][0] - score["post"][1]
                   - score["pre"][0] + score["pre"][1]) / len(selected)
            center.append(gap)
            train = [c for h, p in groups.items() if h != g for pair in p for c in pair]
            test = [c for pair in selected for c in pair]
            if len({c.post for c in train}) == 2:
                x, u = [np.asarray([c.features for c in subset]) for subset in (train, test)]
                y = np.asarray([c.post for c in train])
                outcome = np.asarray([c.post for c in test])
                own = logistic(x[:, :5], y, u[:, :5])
                both = logistic(x, y, u)
                extra = both + math.log(1.5) * (np.array([c.onset for c in test])-.5)
                logits = np.column_stack((own, both, extra))
                loss = np.logaddexp(0, logits) - logits*outcome[:, None]
                score["log_losses"] = loss.mean(axis=0).tolist()
                predictions.extend(dict(group=g, a=c.a, b=c.b, ar=c.ar, br=c.br,
                                        observed=c.post, logits=judgment.tolist())
                                   for c, judgment in zip(test, logits))
        scores[g] = score
    if center:
        n = len(center)
        avg = sum(center)/n
        scores["timing"] = dict(
            mean=avg,
            sign_flip_tail=sum(sum(s*d for s, d in zip(signs, center))/n >= avg-1e-12
                               for signs in product((-1, 1), repeat=n)) / 2**n,
            deletions=[(sum(center)-d)/(n-1) for d in center] if n > 1 else [])
    return scores, predictions


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    tags = read(args.input)
    args.output.mkdir(parents=True, exist_ok=True)
    output = {}
    for shift in (0, -30, -15, 15, 30):
        buckets, gates = collect(tags, shift)
        pairs, support = match(buckets)
        scores, predictions = summarize(pairs)
        output[shift] = dict(
            gates={f"{g}: {message}": n for (g, message), n in sorted(gates.items())},
            support={f"{g}: {message}": n for (g, message), n in sorted(support.items())},
            scores=scores, predictions=predictions,
            pairs=[[[c.a, c.b, c.ar, c.br, c.pr, c.pre, c.post] for c in pair] for pair in pairs])
        print(shift, json.dumps(scores, sort_keys=True))
    (args.output / "cases.json").write_text(json.dumps(output, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
