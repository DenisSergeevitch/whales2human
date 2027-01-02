"""Cross-instrument retrieval on six Pacific place pairs using the Gulf time grid."""
from collections import defaultdict
from csv import DictReader, reader
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import permutations, combinations
from math import comb, fsum
from pathlib import Path
from statistics import correlation

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    "courses": "3ca8f330fd14577431f01c04b8eb8ffac53ceedfd3705a1f13d71168049fd1ae",
    "counted": "5515eee00525ab0049bf221b9fb1875301a935646740bc7f2fb9149df3d3c096",
    "recordings": "f28e694d669e5492bff2e68092fd2eeb3033d4898fdaa1e8eb4dd3992dde6b49",
    "recorders": "ede792382d10344d6a9c5361190133c582adfab4aad735b122ea240b277757a6",
    "gulf": "8ef988639c4a19ec8a8beac5c661ccec9cc7c1b834ad6a0a78994bcfe596cf4a",
}
PAIRS = (
    ("kauai_a_01", "kauai_a_05"),
    ("hawaii_k_07", "hawaii_k_32"),
    ("phr_a_01", "phr_a_05"),
    ("phr_b_08", "phr_b_10"),
    ("phr_b_11", "phr_b_16"),
    ("saipan_a_03", "saipan_a_06"),
)
TOL = 1e-12


def table(k):
    path = ("two-numbers/recordings.csv" if k == "gulf"
            else f"rocky-islands/{k}.csv")
    raw = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == PINS[k]
    return StringIO(raw.decode())


def norm(v):
    centered = v - np.mean(v)
    return centered / max(np.linalg.norm(centered), TOL)


def prepare():
    gulf = list(DictReader(table("gulf")))
    islands = list(DictReader(table("recordings")))
    both = gulf + islands
    assert len(gulf) == 217 and len(islands) == 943
    assert len({r["sha256"] for r in both if len(r["sha256"]) == 64}) == len(both)
    assert not any("Saipan_A_06_150529_004945" in r["file"] for r in islands)
    records = {r["recording"]: r for r in islands}
    assert len(records) == len(islands)
    meta = {r["deployment"]: r for r in DictReader(table("recorders"))}
    assert len({meta[d]["hydrophone"] for pair in PAIRS for d in pair}) == 12
    assert len({meta[d]["place"] for d, _ in PAIRS}) == 6
    assert all(meta[x]["place"] == meta[y]["place"] for x, y in PAIRS)
    tracks = {}
    dates = defaultdict(set)
    dep = {}
    for r in DictReader(table("counted")):
        if r["no"]:
            continue
        file, d = r["recording"], r["deployment"]
        assert file.startswith("p_" + d + "_") and not records[file]["error"]
        assert dep.setdefault(file, d) == d
        for k in ["hydrophone", "place"]:
            assert r[k] == records[file][k] == meta[d][k]
        dates[d].add(file.split("_")[-2])
        key = file, int(r["whale"])
        assert key not in tracks
        tracks[key] = float(r["delay_ms"])
    query, candidate = zip(*PAIRS)
    assert not (set.union(*(dates[d] for d in query)) & set.union(*(dates[d] for d in candidate)))
    assert len(tracks) == 237 and len(dep) == 129
    print("217 + 943 unique digests, 237 selected tracks, 129 recordings")
    for d in query + candidate:
        print(d, meta[d]["hydrophone"], min(dates[d]), max(dates[d]),
              "recordings", sum(k == d for k in dep.values()),
              "tracks", sum(dep[f] == d for f, _ in tracks))
    stream = reader(table("courses"))
    x = np.array(next(stream)[2:], dtype=float)
    assert np.all(np.diff(x) > 0)
    grid = np.arange(6, 45) / 20
    seen = set()
    vectors = defaultdict(list)
    for file, index, *values in stream:
        key = file, int(index)
        if key not in tracks:
            continue
        assert key not in seen
        seen.add(key)
        y = np.array(values, dtype=float)
        assert len(y) == len(x) and np.isfinite(y).all()
        smooth = np.convolve(y, np.ones(3)/3, mode="same")
        vectors[file].append((norm(np.interp(grid, x, smooth)), tracks[key]))
    assert seen == tracks.keys()
    return vectors, dep, records


def recordings(vectors, late=False):
    out = {}
    for file, tracks in vectors.items():
        rows = [v for v, delay in tracks if not late or delay >= 6.5]
        if rows:
            out[file] = norm(np.mean(rows, axis=0))
    return out


def parent(profiles, records):
    groups = defaultdict(list)
    for a, b in combinations(profiles, 2):
        key = tuple(records[a][k] == records[b][k] for k in ["place", "hydrophone"])
        groups[key].append(float(profiles[a] @ profiles[b]))
    actual = [(len(groups[k]), round(fsum(groups[k])/len(groups[k]), 2))
              for k in [(True, True), (True, False), (False, True), (False, False)]]
    print("both, place only, instrument only, neither", actual)
    assert actual == [(471, .45), (1108, .39), (279, .44), (6398, .31)]


def matrix(profiles, dep, pairs=PAIRS):
    samples = defaultdict(list)
    for file, v in profiles.items():
        samples[dep[file]].append(v)
    means = {k: norm(np.mean(v, axis=0)) for k, v in samples.items()}
    kept = [(q, c) for q, c in pairs if q in means and c in means]
    if len(kept) < 2:
        raise ValueError("Too few pairs")
    x = np.stack([means[q] for q, _ in kept])
    y = np.stack([means[c] for _, c in kept])
    z = x @ y.T
    direct = np.array([[correlation(u.tolist(), v.tolist()) for v in y] for u in x])
    assert np.max(abs(z - direct)) < TOL
    return z, kept


def hits(z):
    return sum(int(row[i] > max(np.delete(row, i)) + TOL) for i, row in enumerate(z))


def four_choices(z):
    wins = []
    for i, row in enumerate(z):
        others = np.delete(row, i)
        n = sum(int(row[i] > max(a) + TOL) for a in combinations(others, 3))
        assert n == comb(sum(row[i] > v + TOL for v in others), 3)
        wins.append(n)
    return wins


def rank(z):
    n = len(z)

    @lru_cache(None)
    def best(remaining):
        if not remaining:
            return 0
        i = n-len(remaining)
        return max(z[i, j] + best(remaining-{j}) for j in remaining)

    truth = fsum(z.diagonal())
    scores = [(fsum(z[i, j] for i, j in enumerate(p)), sum(i == j for i, j in enumerate(p)))
              for p in permutations(range(n))]
    top = max(s for s, _ in scores)
    assert abs(best(frozenset(range(n)))-top) <= TOL
    match = [k for s, k in scores if s >= top-TOL]
    rank_n = sum(s >= truth-TOL for s, _ in scores)
    return rank_n, len(scores), round(truth, 5), round(top, 5), (min(match), max(match))


def score(z, kept):
    print("hits", hits(z), "of", len(z), "reverse", hits(z.T),
          "rank, total, truth, optimum, optimum correct", rank(z))
    for i, row in enumerate(z):
        print(kept[i], " ".join(f"{s:+.4f}" for s in row), "first", kept[row.argmax()][1])


def main():
    tie = np.eye(5)
    tie[0, 1] = 1
    assert hits(tie) == 4 and four_choices(tie) == [1, 4, 4, 4, 4]
    assert rank(np.ones((3, 3)))[:2] == (6, 6)
    vectors, dep, records = prepare()
    profiles = recordings(vectors)
    parent(profiles, records)
    z, kept = matrix(profiles, dep)
    if len(kept) != 6:
        print("unresolved")
        return
    print("six choices")
    score(z, kept)
    print("passes", hits(z) >= 5 and rank(z)[0] <= 36)
    print("four choices, per site", four_choices(z), "total", sum(four_choices(z)), "of 60")
    for i, pair in enumerate(kept):
        rest = np.delete(np.delete(z, i, axis=0), i, axis=1)
        print("without", pair, "hits", hits(rest), "rank", rank(rest)[:2])
    print("omit dropout sites")
    score(*matrix(profiles, dep, PAIRS[1:2]+PAIRS[3:]))
    print("first returns at 6.5 ms or later")
    score(*matrix(recordings(vectors, True), dep))
    selected = {d for pair in kept for d in pair}
    sizes = {d: sum(dep[f] == d for f in profiles) for d in selected}
    dropped = []
    for f in profiles:
        if sizes.get(dep[f], 0) > 1:
            rest = profiles.copy()
            del rest[f]
            dropped.append(hits(matrix(rest, dep)[0]))
    print("selected files", sum(sizes.values()), "singletons", sorted(d for d in sizes if sizes[d] == 1))
    print("deletions", len(dropped), "hit range", min(dropped), max(dropped))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
