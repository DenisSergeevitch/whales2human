"""From the repository root: python -I experiments/remote-reply-gap/replay.py DATA [--all] [--csv FILE]."""

import argparse
import csv
import hashlib
import json
import sys
from functools import cache, reduce
from pathlib import Path

import numpy as np

# IDs 1–13 are the joint matches. IDs 14–25 are the other C3 groups.
# File and first sample order within each family. Verify all picks below.
ONSETS = (
    3753202,
    2673208,
    2824883,
    14144363,
    26670553,
    881677,
    1242489,
    1681349,
    14266620,
    33388703,
    7298486,
    8571820,
    3157012,
)
KEYS = "dd2a012dc0543afdabcff7c75d9c52a64c779facb742f2a3fe7868868ebffb7c"
JOINT = (1 << 13) - 1
# Contributing recordings only. All other recordings are still read and checked.
BLOCKS = ("027", "037", "109", "157 164", "184", "203 203b 205 213 222 223 224 225", "232 239")
EXAMPLES = (0, 80, 84, 4956, 4957, JOINT, 16383, 434175, 2015231, 33554431)


def families():
    primary = range(JOINT + 1)
    stress = [JOINT | (extra << 13) for extra in range(1 << 12)]
    assert set(primary).intersection(stress) == {JOINT}
    return primary, stress


def selected(mask):
    return [i + 1 for i in range(25) if mask & (1 << i)]


def verify_searches(data, candidates, joint):
    """Repeat the two T-579 searches on files with C3 candidates only."""
    import quiet_detect as a
    import quiet_spectral as b

    assert a.FS == b.FS == 96000
    selected = {c["line"] for c in joint}
    for name in sorted({n for n, *_ in candidates}):
        y = a.audio(data / "Remote" / (name + ".WAV"))
        tracks = [
            np.array([p.t for p in a.pulses(y)]) / a.FS,
            np.array([t for t, *_ in b.events(y)]) / b.FS,
        ]
        for n, c, _, _ in candidates:
            if n != name:
                continue
            times = np.array(c["times"], dtype=float)
            # The 5 ms windows do not overlap, so no peak can match twice.
            assert min(np.diff(times)) > 0.010
            for shift in (0, -0.025, 0.025):
                t = times + shift
                hit = np.ones(len(t), dtype=bool)
                for peaks in tracks:
                    hit &= peaks.searchsorted(t + 0.005, "right") > peaks.searchsorted(t - 0.005)
                passed = hit[0] and hit.sum() >= 4 and 5 * hit.sum() >= 4 * len(t)
                assert passed == (shift == 0 and c["line"] in selected), (n, t[0], shift)
    print("Both searches agree on", len(selected), "groups and none at either 25 ms offset", flush=True)


def observations(data, exhaustive):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import own_cycle as oc
    import remote_shortage_posthoc as ph

    recs = ph.rs.load(data)
    names = sorted(n for n, v in recs.items() if ph.rs.listeners(v))
    assert [n[7:] for n in names] == " ".join(BLOCKS).split()
    candidates = list(ph.listener_like(data, recs, names))
    assert len(candidates) == 25
    ordered = sorted(
        (c for _, c, _, _ in candidates),
        key=lambda c: (round(c["times"][0] * 96000) not in ONSETS, c["name"], c["times"][0]),
    )
    keys = [[c["name"], [round(t * 96000) for t in c["times"]]] for c in ordered]
    assert hashlib.sha256(json.dumps(keys).encode()).hexdigest() == KEYS
    if exhaustive:
        verify_searches(data, candidates, ordered[:13])
        for i, (name, samples) in enumerate(keys, 1):
            print(f"ID {i:2}  {name}  {samples[0] / 96000:.6f} s")
    bits = {n: sum(1 << j for j, c in enumerate(ordered) if c["name"] == n) for n in names}
    marks = {c["line"]: f"row-{c['row']}" for n in names for c in recs[n]}
    marks.update({c["line"]: f"add-{j}" for j, c in enumerate(ordered, 1)})

    @cache
    def local(n, mask):
        extra = [c for j, c in enumerate(ordered) if mask & (1 << j)]
        rows, dates, unknown, _ = ph.timelines(oc, {n: recs[n]}, ph.never, {n: extra})
        iv, _, ctx, _ = ph.rs.silences(oc, rows, dates, unknown)
        risk = oc.risk_sets(iv)
        design = oc.design(iv, risk, *ph.rs.clocks(oc, ctx))
        # A different pause origin may lead to the same return.
        ids = [(iv[i]["tag"], marks[iv[i]["target"]], (iv[i]["E"] + e) / oc.U) for i, _, e in risk]
        return list(zip(ids, design, strict=True))

    grouped = {ph.rs.encounter(n): i for i, g in enumerate(BLOCKS) for n in names if n[7:] in g.split()}
    return oc, grouped, lambda mask: [row for n in names for row in local(n, mask & bits[n])]


def models(rows, labels):
    """Fit all folds simultaneously using absolute predictors and NumPy linear algebra."""
    unique, test = np.unique(labels, return_inverse=True)
    n = len(unique)
    assert n >= 2
    x = np.array([r for group in rows for r in group], dtype=float)
    lengths = np.array(list(map(len, rows)))
    begin = np.cumsum(lengths) - lengths
    owner = np.repeat(np.arange(len(rows)), lengths)
    train = test[:, None] != np.arange(n)
    varying = np.maximum.reduceat(x[:, 0], begin) > np.minimum.reduceat(x[:, 0], begin)
    assert train[varying].any(axis=0).all()
    train = np.column_stack((np.ones(len(rows)), train))

    def solve(a, include):
        p = a.shape[1]
        b = np.zeros((include.shape[1], p))
        cross = (a[:, :, None] * a[:, None, :]).reshape(len(a), p * p)
        actual = include.T @ a[begin]
        selected = include[owner]
        for _ in range(60):
            eta = a @ b.T
            peak = np.maximum.reduceat(eta, begin, axis=0)
            w = np.exp(eta - peak[owner])
            den = np.add.reduceat(w, begin, axis=0)
            # Conditional score and information. The identity is the unit ridge.
            weights = w / den[owner] * selected
            grad = actual - weights.T @ a - b
            if np.max(abs(grad)) < 1e-10:
                return b, eta[begin] - peak - np.log(den)
            means = np.stack(
                [np.add.reduceat(weights * col[:, None], begin, axis=0) for col in a.T], axis=2
            ).transpose(1, 0, 2)
            info = (weights.T @ cross).reshape(-1, p, p) - means.transpose(0, 2, 1) @ means
            b += np.linalg.solve(info + np.eye(p), grad[..., None])[..., 0]
        raise ArithmeticError("Newton gradient did not converge")

    coef, full = solve(x, train)
    _, base = solve(x[:, 1:], train[:, 1:])
    ii = np.arange(len(rows))
    gains = full[ii, test + 1] - base[ii, test]
    per = {s: float(gains[test == j].mean()) for j, s in enumerate(unique)}
    return gains, float(coef[0, 0]), per


def grid(data, exhaustive):
    oc, grouped, build = observations(data, exhaustive)
    primary, stress = families()
    # Fit the common endpoint once, then include it in both summaries.
    masks = [*primary, *stress[1:]] if exhaustive else EXAMPLES
    for mask in masks:
        keys, d = zip(*build(mask))
        assert len(set(keys)) == len(keys)
        if mask == 0:
            original = set(keys)
        events = [[x[p]] + x[:p] + x[p + 1 :] for _, x, p in d]
        ids = [n for n, _, _ in d]
        line = dict(mask=mask, returns=len(d), recent=oc.observed(d))
        for name, labels in [("original", ids), ("blocked", [grouped[n] for n in ids])]:
            scores, beta, folds = models(events, labels)
            gain = float(scores.mean())
            line[name] = gain
            line[name + "_equal"] = sum(folds.values()) / len(folds)
            if name == "blocked" and mask == 84:
                assert original < set(keys) and len(keys) == len(original) + 3
                for key, score in zip(keys, scores, strict=True):
                    if key not in original:
                        tag, mark, t = key
                        print(f"  newly scored  {tag} ms  {mark}  {t:.6f} s  {score:+.6f} nats")
            if mask in EXAMPLES:
                # The same scorer the parent used, with only the fold labels changed.
                ref = [(n, x, p) for n, (_, x, p) in zip(labels, d)]
                assert abs(oc.heldout(ref)[0] - gain) < 1e-8
                assert abs(oc.fit(ref, oc.FULL)[0] - beta) < 1e-8
        line["beta"] = beta
        if mask in (0, 8191):
            assert (len(d), round(line["original"], 6), round(line["blocked"], 6)) == (
                (192, 0.020329, 0.011307) if mask == 0 else (201, 0.010755, 0.000159)
            )
        yield line


def summarize(title, rows, fixed):
    print(title, len(rows), "choices")
    for col in ("original", "blocked", "original_equal", "blocked_equal"):
        low = min(rows, key=lambda r: r[col])
        bad = [r["mask"] & ~fixed for r in rows if r[col] <= 0]
        print(col, "losses", len(bad), "minimum", low[col], "at mask", low["mask"])
        if bad:
            size = min(map(int.bit_count, bad))
            print("smallest additions", [selected(m) for m in bad if m.bit_count() == size])
            print("common additions", selected(reduce(int.__and__, bad)))
    print("losses on both", sum(r["original"] <= 0 and r["blocked"] <= 0 for r in rows))
    print("nonnegative coefficients", sum(r["beta"] >= 0 for r in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument(
        "--all", action="store_true", help="verify both detectors and enumerate both planned families"
    )
    parser.add_argument("--csv", type=Path, help="write per-choice results to a fresh external file")
    args = parser.parse_args()
    print("mask       returns    original     blocked   equal blocks", flush=True)
    results = []
    for r in grid(args.data, args.all):
        if r["mask"] in EXAMPLES:
            print(
                f"{r['mask']:8}   {r['returns']:7}   {r['original']:+.8f}  {r['blocked']:+.8f}  {r['blocked_equal']:+.8f}",
                flush=True,
            )
        results.append(r)
    if args.all:
        primary, stress = families()
        by_mask = {r["mask"]: r for r in results}
        assert len(results) == len(by_mask) == 12287
        summarize("Primary, joint subsets", [by_mask[m] for m in primary], 0)
        summarize("Stress, all 13 plus extras", [by_mask[m] for m in stress], JOINT)
    if args.csv:
        with args.csv.open("x", newline="") as stream:
            writer = csv.DictWriter(stream, list(results[0]))
            writer.writeheader()
            writer.writerows(results)


if __name__ == "__main__":
    if not __debug__ or not sys.flags.isolated:
        raise SystemExit("Use Python -I without -O")
    main()
