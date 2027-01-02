"""Audit the reference distribution of #3106. Run from repository root, see plan.md."""
import argparse
import csv
import hashlib
import itertools
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import beta

ROOT = Path.cwd()
EX = ROOT / "experiments"
SEED = 31061752


def verify(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unrecognized version of {path.name}")
    return raw


def read(path, digest):
    return list(csv.DictReader(verify(path, digest).decode("utf-8-sig").splitlines()))


def prepare(dialogues, retagged):
    """Apply the parent #1560 loader, #2605 Bout join and #3106 catalogue join."""
    calls = read(dialogues, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    labels = read(retagged, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    verify(EX / "agreement_scale.py", "1da8953135b642e11ded87a1276262473910296b42184cfae319491730a9fea7")
    verify(EX / "joint_switch.py", "b86353d866330eb9fe8fe838ef3ef367f0cd1921bcca32ffa57f44e938977cf9")
    sys.path.insert(0, str(EX))
    from agreement_scale import load
    rows = load(dialogues)
    marks, spans, lookup = defaultdict(list), defaultdict(dict), defaultdict(list)
    for m in labels:
        tag, t = m["Tag"].lower(), float(m["TsTo"])
        count, bout = int(float(m["nClicks"])), int(float(m["Bout"]))
        marks[tag].append((t, count, bout))
        low, high = spans[tag].get(bout, (t, t))
        spans[tag][bout] = min(low, t), max(high, t)
        if 3 <= count <= 29:
            lookup[count].append(m)
    library = {n: np.array([[float(m[f"ICI{i}"] or 0) for i in range(1, n)]
                            for m in group]) for n, group in lookup.items()}
    bouts, files = {}, defaultdict(set)
    fallback = 0
    for line, c in enumerate(calls, 2):
        tag = c["REC"][:6]
        t = float(c["TsTo"]) - (7446.3 if tag == "sw133a" else 0)
        candidates = [(k != int(c["nClicks"]), abs(t-u), b) for u, k, b in marks[tag]
                      if abs(t-u) < (.1 if tag == "sw133a" else .002)]
        if candidates:
            b = min(candidates)[2]
        else:
            fallback += 1
            b = min((max(lo-t, t-hi, 0), b) for b, (lo, hi) in spans[tag].items())[1]
        bouts[line] = b
        files[c["REC"]].add(b)
    matches = 0
    for item in rows:
        role = int(float(item["who"]))
        if len(files[item["rec"]]) > 1 and role != 1:
            item["who"] = str(1000 * (bouts[item["line"]] + 1) + role)
        n = len(item["gaps"]) + 1
        label = {}
        if n in library:
            delta = np.abs(library[n] - item["gaps"]).max(axis=1)
            best = delta.argmin()
            if delta[best] < .002:
                label = lookup[n][best]
                matches += 1
        for field in ("guy_coda_type", "decision_tree_coda_type"):
            item[field] = label.get(field) or item["kind"] + "?"
    valid = sum(int(c["nClicks"]) >= 3 and all(float(c[f"ICI{i}"]) > 0
                for i in range(1, int(c["nClicks"]))) for c in calls)
    print(f"S01={len(calls)} valid={valid} retained={len(rows)} S19A={len(labels)}"
          f" Bout-span fallback before filtering={fallback} matched after filtering={matches}")
    return rows


def restricted(rows):
    pairs = read(ROOT / "tools/coda-pairs.csv",
                 "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    skip = {int(x[k]) for x in pairs if x["table"] == "dialogues" for k in ("line", "other_line")}
    tags = read(EX / "behaviour-labels/deployments.csv",
                "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    windows = {"sw" + r["tag"].split("_")[-1]:
               (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in tags}
    out, losses = [], Counter()
    for r in rows:
        tag = r["tag"]
        start = r["t"] - (7446.3355 if tag == "sw133a" else 0)
        on, off = windows[tag]
        if r["line"] in skip:
            losses["paired"] += 1
        elif min(r["gaps"]) < .015:
            losses["tiny gap"] += 1
        elif not on <= start <= start + sum(r["gaps"]) <= off:
            losses["attachment"] += 1
        elif tag in ("sw091a", "sw078c", "sw133b"):
            losses["tag"] += 1
        else:
            out.append(r)
    print("Restricted exclusions in sequence", dict(losses))
    return out


def allowed(labels, mode):
    """Admissible right shifts, keeping multiplicity even for periodic sequences."""
    n = len(labels)
    if mode == "nonzero":
        return np.arange(1, n)
    if mode == "all":
        return np.arange(n)
    if mode != "conditional":
        raise ValueError(mode)
    # After rolling right by s the discarded switch is x[-s-1] -> x[-s].
    edge = labels != np.roll(labels, 1)
    return np.flatnonzero(edge[(-np.arange(n)) % n] == edge[0])


def synthetic():
    rings = comparisons = 0
    for n in range(4, 9):
        for x in itertools.product(range(2), repeat=n):
            v = np.array(x)
            choices = set(allowed(v, "conditional"))
            assert 0 in choices
            rings += 1
            for s in range(n):
                shifted = np.roll(v, s)
                same = np.count_nonzero(np.diff(v)) == np.count_nonzero(np.diff(shifted))
                assert (s in choices) == same
                if same:
                    again = allowed(shifted, "conditional")
                    assert set((s + again) % n) == choices
                    comparisons += 1
    print(f"binary rings={rings} reindexings={comparisons}")
    ring = np.array([0, 0, 1, 1])
    patterns = [np.roll(ring, s) for s in range(4)]
    win = [int(list(np.abs(np.diff(x))) == [0, 1, 0]) for x in patterns]
    for mode in ("nonzero", "all", "conditional"):
        choices = [list((k + allowed(x, mode)) % 4) for k, x in enumerate(patterns)]
        rejections = total = 0
        for phases in itertools.product(range(4), repeat=4):
            observed = sum(win[k] for k in phases)
            nulls = itertools.product(*(choices[k] for k in phases))
            tail = [sum(win[u] for u in case) >= observed for case in nulls]
            rejections += 20 * sum(tail) < len(tail)
            total += 1
        print(f"toy {mode} upper-tail rejections={rejections}/{total}")


def omitted(z, group, sizes):
    return (z.sum() - np.bincount(group, weights=z)) / (len(z) - sizes)


def panel(rows, field, main):
    from joint_switch import Steps
    steps = Steps(rows)
    code = np.unique([r[field] for r in rows], return_inverse=True)[1]
    raw = steps.score(code, each=True)
    paired = steps.pairs.shape[1]
    changes = code[steps.a] != code[steps.b]
    joint = np.count_nonzero(changes[steps.pairs].all(axis=0))
    dates, group, sizes = np.unique(steps.date, return_inverse=True, return_counts=True)
    print(f"{field} rows={len(rows)} voices={len(steps.voices)} steps={len(steps.a)}"
          f" paired={paired} joint={joint} score={raw.mean():+.9f}")
    if main:
        assert (len(steps.voices), len(steps.a), paired, joint) == (289, 2896, 1897, 139)
        assert round(raw.mean(), 3) == .050
        observed = np.bincount(group, weights=raw) / sizes
        print(f"equal-date mean (at least 20 pairs)={observed[sizes>=20].mean():+.8f}")
        print("date pairs score full-refit-without-date")
        for d, k, r in zip(dates, sizes, observed):
            keep = np.array([x["date"] != d for x in rows])
            sub = Steps([x for x, f in zip(rows, keep) if f])
            print(f"{d} {k} {r:+.7f} {sub.score(code[keep], each=True).mean():+.7f}")
        count_drift = mobile = 0
        log_prob = 0.
        for k in steps.turn:
            x = code[steps.voices[k]]
            choices = allowed(x, "conditional")
            patterns = {tuple(np.diff(np.roll(x, s)) != 0) for s in choices}
            mobile += len(patterns) > 1
            count_drift += 1 - len(choices) / len(x)
            log_prob += np.log10(1 - 1 / len(x))
        print(f"free voices={len(steps.turn)} conditionally mobile={mobile}"
              f" expected count changes={count_drift:.6f} full mass(no zeros)=10^{log_prob:.6f}")
    return steps, code, raw, dates, group, sizes


def simulate(info, mode, draws, move_first=False, historic=False, sensitivity=False):
    steps, code, raw, dates, group, sizes = info
    rng = np.random.default_rng(1 if historic else SEED)
    observed = raw.mean()
    observed_minus = omitted(raw, group, sizes)
    free = list(range(len(steps.voices))) if move_first else steps.turn
    # Vectorize draws over positions, concatenate the selected independent rotations.
    indices = np.concatenate([steps.voices[k] for k in free])
    choices = [allowed(code[steps.voices[k]], mode) for k in free]
    masks = np.concatenate([np.repeat(i, len(steps.voices[k])) for i, k in enumerate(free)])
    lengths = np.array([len(steps.voices[k]) for k in free])
    offsets = np.cumsum(lengths) - lengths
    limits = np.array([len(c) for c in choices])
    to_shift = np.concatenate(choices)
    origin = np.cumsum(limits) - limits
    within = np.arange(len(indices)) - offsets[masks]
    scores = np.empty(draws)
    minus = np.zeros(len(dates), dtype=int)
    candidate = code.copy()
    for i in range(draws):
        if historic:
            candidate = steps.rotated(code, rng)
        else:
            roll = to_shift[origin + rng.integers(limits)]
            mapping = offsets[masks] + (within - roll[masks]) % lengths[masks]
            candidate[indices] = code[indices[mapping]]
            if i == 0:
                for k, s in zip(free, roll):
                    v = steps.voices[k]
                    assert np.array_equal(candidate[v], np.roll(code[v], s))
        z = steps.score(candidate, each=True)
        scores[i] = z.mean()
        if sensitivity:
            minus += omitted(z, group, sizes) >= observed_minus - 1e-12
    exceed = np.count_nonzero(scores >= observed - 1e-12)
    lo = beta.ppf(.025, exceed, draws-exceed+1) if exceed else 0.
    hi = beta.ppf(.975, exceed+1, draws-exceed) if exceed < draws else 1.
    print(f"{mode} first={'free' if move_first else 'fixed'} mean={scores.mean():+.7f}"
          f" exceed={exceed}/{draws} p={(1+exceed)/(1+draws):.6f} CP95=[{lo:.6f},{hi:.6f}]")
    if historic:
        assert round((1+exceed)/(1+draws), 4) == .0400
    if sensitivity:
        print("drop-date without-refit-score exceed p")
        for d, x, k in zip(dates, observed_minus, minus):
            print(f"{d} {x:+.7f} {k} {(1+k)/(draws+1):.6f}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dialogues", type=Path)
    p.add_argument("retagged", type=Path)
    args = p.parse_args()
    synthetic()
    rows = prepare(args.dialogues, args.retagged)
    info = panel(rows, "guy_coda_type", True)
    simulate(info, "nonzero", 2000, historic=True)
    simulate(info, "nonzero", 19999)
    simulate(info, "all", 19999, sensitivity=True)
    simulate(info, "conditional", 19999)
    simulate(info, "conditional", 19999, move_first=True)
    simulate(panel(rows, "decision_tree_coda_type", False), "all", 4999)
    simulate(panel(restricted(rows), "guy_coda_type", False), "all", 4999)


if __name__ == "__main__":
    main()
