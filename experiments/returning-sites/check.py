"""Site retrieval across Gulf deployments with different recorder boxes."""
from collections import defaultdict
from csv import reader, DictReader
from hashlib import sha256
from io import StringIO
from itertools import combinations, permutations, product
from math import fsum, radians, sin
from pathlib import Path
import re

import numpy as np

BASE = Path(__file__).resolve().parents[1] / "two-numbers"
PINS = {
    "whales": "fd37f857693629cb1814ad51a36f691168fa1bfd699b97d1a07de9ba09a46c35",
    "courses": "7839489bf0169797ac8fea8558e96a19333728c5b7e2f5ba8607a04c14d1a756",
    "hours": "e61f7c2fd2f3cb3f7cf929c81222bea4f030c9c6f37b375ad863bdbb666af356",
}
TOL = 1e-12


def table(key):
    raw = (BASE / (key + ".csv")).read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == PINS[key]
    return StringIO(raw.decode())


def norm(x):
    y = np.asarray(x) - np.mean(x)
    return y / max(np.linalg.norm(y), 1e-12)


def read():
    boxes, sites, tracks = {}, {}, {}
    for r in DictReader(table("hours")):
        name = r["deployment"]
        box = re.search(r"_(RH\d+)_", r["file"])[1]
        assert boxes.setdefault(name, box) == box
        assert sites.setdefault(name, r["place"]) == r["place"]
    rejected = 0
    for r in DictReader(table("whales")):
        name, file = r["deployment"], r["recording"]
        assert sites[name] == r["place"] and file.startswith(f"g_{name}_")
        if r["place"].startswith("S9") and file.split("_")[-2] >= "20200402":
            rejected += 1
            continue
        key = (file, int(r["whale"]))
        assert key not in tracks
        tracks[key] = r
    stream = reader(table("courses"))
    x = np.array(next(stream)[2:], float)
    assert np.all(np.diff(x) > 0)
    selected = []
    for file, track, *curve in stream:
        k = file, int(track)
        if k not in tracks:
            assert rejected and file.split("_")[-2] >= "20200402"
            continue
        r = tracks.pop(k)
        if float(r["noise_db"]) <= -36 and float(r["full"]) <= .05:
            y = np.array(curve, float)
            assert np.isfinite(y).all() and len(y) == len(x)
            padded = np.pad(y, 1)
            selected.append((r, (padded[:-2] + padded[1:-1] + padded[2:]) / 3))
    print("S9 date exclusions", rejected, "selected tracks", len(selected))
    assert not tracks and len(selected) == 249
    return x, selected, boxes, sites


def profiles(x, selected, metres=False, late=False):
    files = defaultdict(list)
    for r, curve in selected:
        if late and float(r["delay_ms"]) < 6.5:
            continue
        t = (np.arange(7, 51) / 20 * 2 * sin(radians(float(r["angle"]))) / 1.5
             if metres else np.arange(6, 45) / 20)
        files[r["deployment"], r["recording"]].append(norm(np.interp(t, x, curve)))
    units = defaultdict(list)
    for (deployment, _), tracks in files.items():
        units[deployment].append(norm(np.mean(tracks, axis=0)))
    print("tracks, recordings, deployments", sum(map(len, files.values())), len(files), len(units))
    if not late:
        assert (len(files), len(units)) == (97, 14)
    return {d: norm(np.mean(rows, axis=0)) for d, rows in units.items()}


def check_parent(curves, labels, expected):
    points = [(labels[a] == labels[b], curves[a] @ curves[b])
              for a, b in combinations(curves, 2)]
    values = [[float(v) for same, v in points if same == k] for k in [True, False]]
    result = [round(fsum(v) / len(v), 2) for v in values]
    print("parent", list(map(len, values)), result)
    assert result == expected


def first(scores, truth, names, show):
    hits = 0
    for i, j in enumerate(truth):
        rival = max((k for k in range(scores.shape[1]) if k != j), key=lambda k: scores[i, k])
        gap = scores[i, j] - scores[i, rival]
        hits += int(gap > TOL)
        if show:
            print(" ", names[0][i], "true", names[1][j], f"{scores[i, j]:.4f}",
                  "rival", names[1][rival], f"{scores[i, rival]:.4f}", f"gap {gap:+.4f}")
    return hits


def block(names, curves, sites, boxes, show=True):
    left, right = names
    assert not ({boxes[q] for q in left} & {boxes[c] for c in right})
    assert len({sites[c] for c in right}) == len(right)
    queries = [q for q in left if len(right) > 1 and any(sites[q] == sites[c] for c in right)]
    truth = tuple(next(i for i, c in enumerate(right) if sites[q] == sites[c]) for q in queries)
    assert len(set(truth)) == len(truth)
    matrix = np.array([[curves[q] @ curves[c] for c in right] for q in queries])
    if show:
        print("queries", queries, "candidates", right)
    if not queries:
        return None
    hit = first(matrix, truth, (queries, right), show)
    reverse = None
    if len(queries) > 1:
        if show:
            print(" reverse")
        reverse = first(matrix[:, truth].T, tuple(range(len(queries))),
                        ([right[j] for j in truth], queries), show)
    choices = assignments(matrix, None)
    best = max(choices.values())
    top = [k for k in choices if choices[k] >= best-TOL]
    correct = [sum(i == j for i, j in zip(truth, k)) for k in top]
    if show:
        print("first", hit, "/", len(queries), "reverse", reverse, "best assignments", len(top),
              "best correct range", (min(correct), max(correct)), "winners", top)
    return matrix, truth, hit


def assignments(matrix, allowed):
    n, m = matrix.shape
    cols = tuple(range(m)) if allowed is None else allowed
    return {a: fsum(float(matrix[i, j]) for i, j in enumerate(a))
            for a in permutations(cols, n)}


def ranks(blocks, fixed=False):
    truth, scores, alternative = [], [], []
    for matrix, target, _ in blocks:
        n, m = matrix.shape
        choices = assignments(matrix, target if fixed else None)
        truth.append(choices[target])
        scores.append(tuple(choices.values()))
        # Second enumeration through Cartesian product, rejecting collisions.
        alt = []
        for route in product(range(m), repeat=n):
            if len(set(route)) == n and (not fixed or set(route) == set(target)):
                alt.append(sum(matrix[i, j] for i, j in zip(range(n), route)))
        assert len(alt) == len(choices)
        alternative.append(alt)
    observed = fsum(truth)
    all_scores = [fsum(pair) for pair in product(*scores)]
    count = sum(s >= observed-TOL for s in all_scores)
    assert count == sum(sum(pair) >= observed-TOL for pair in product(*alternative))
    return count, len(all_scores), observed, max(all_scores)


def test(curves, sites, boxes, primary=False):
    names = [[sorted(d for d in curves if d.startswith("dep0"+i)) for i in pair]
             for pair in ("12", "43")]
    blocks = [b for pair in names if (b := block(pair, curves, sites, boxes))]
    if not blocks:
        print("no support")
        return
    hits = [b[2] for b in blocks]
    n = sum(len(b[1]) for b in blocks)
    a, b, obs, best = ranks(blocks)
    print("hits", hits, "of", n, "sum and best", round(obs, 5), round(best, 5),
          "rank", a, "/", b, "fixed set", ranks(blocks, True)[:2])
    if not primary:
        return
    if n != 6 or b != 576:
        print("unresolved")
        return
    print("passes", sum(hits) >= 5 and min(hits) >= 2 and a*20 <= b)
    for k, (matrix, target, _) in enumerate(blocks):
        for i in range(len(target)):
            rest = blocks.copy()
            rest[k] = (np.delete(matrix, i, axis=0), target[:i]+target[i+1:], None)
            print("drop", names[k][0][i], "rank", ranks(rest)[:2])


def main():
    matrix = np.array([[1., 1., 0.], [1., 0., 0.]])
    assert first(matrix, (1, 0), None, False) == 1
    assert ranks([(matrix, (1, 0), None)])[:2] == (1, 6)
    assert ranks([(matrix, (1, 0), None)], True)[:2] == (1, 2)
    x, selected, boxes, sites = read()
    time = profiles(x, selected)
    check_parent(time, sites, [.65, .25])
    check_parent(time, boxes, [.27, .28])
    metres = profiles(x, selected, metres=True)
    check_parent(metres, sites, [.54, .24])
    check_parent(metres, boxes, [.25, .26])
    print("primary time")
    test(time, sites, boxes, True)
    print("metres")
    test(metres, sites, boxes)
    print("without dep03_s1, dep02_s7 and S7 query")
    test({d: v for d, v in time.items() if d not in {"dep03_s1", "dep02_s7", "dep01_s7"}},
         sites, boxes)
    print("first return at least 6.5 ms")
    test(profiles(x, selected, late=True), sites, boxes)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to verify replay and enumeration")
    main()
