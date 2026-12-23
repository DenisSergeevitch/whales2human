"""Revisit full-recording selection using every development file."""

import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "pacific"))
from test import gather, online, reduce, sc, validate

read = sc.win["read"]


def prefix(folder, repo, record):
    name, f, _ = record
    x = read["download"](name, f)
    with np.load(folder / (name + ".npz"), allow_pickle=False) as z:
        all_clicks = z["x"]
    for t in [60, int(float(f["seconds"]) // 40) * 20]:
        truncated = read["reconstruct"](x[: int(16000 * (t + 0.25))], repo)
        a = truncated[truncated[:, 0] < t]
        b = all_clicks[all_clicks[:, 0] < t]
        assert a.shape == b.shape and np.allclose(a, b, rtol=0, atol=1e-9)
        print("raw prefix", name, t, len(a), flush=True)


def pool(folder):
    events = sc.win["event_ids"](folder)
    records = list(read["roster"](folder, True))
    assert len(records) == 624
    with ProcessPoolExecutor(3) as ex:
        for part in ex.map(online.job, [(folder, events, r) for r in records]):
            yield from part


def report(which, rows):
    chosen = [r for r in rows if r["c"] is not None]
    safe = [r for r in chosen if not r["risky"]]
    usable = reduce(safe)
    print(
        which,
        "all triples / after past screen / missing / scored",
        len(chosen),
        len(safe),
        len(safe) - len(usable),
        len(usable),
        flush=True,
    )
    print(which, sorted(Counter(r["event"] for r in usable).items()), flush=True)
    return usable


def equal_rows(train, test):
    y, _, x, a, c = sc.arrays(train)
    Y, e, X, u, v = sc.arrays(test)
    wt = sc.weights(e) / len(e)
    w = np.ones(len(y))
    slope, intercept = sc.fit(x, y, w)
    s = X @ slope + intercept
    beta = sc.offset(a - c, y - x @ slope - intercept, w)
    j = s + beta * (u - v)
    b, h = sc.fit(x[:, :8], y, w)
    own = X[:, :8] @ b + h
    mae = wt @ abs(np.stack([Y, Y - own, Y - s, Y - j], axis=1))
    print("row weights beta, MAE hold, own, scene, update", beta, mae, "gain", mae[2] - mae[3])


def main(repo, folder):
    ade = folder / "ade"
    selected = list(read["roster"](ade))
    names = {r[0] for r in selected}
    other = [r for r in read["roster"](ade, True) if r[0] not in names]
    assert len(names) == 355 and len(other) == 269
    for r in [selected[0], other[0]]:
        prefix(ade, repo, r)
    rows = list(pool(ade))
    old = report("original", [r for r in rows if r["file"] in names])
    assert len(old) == 1959
    report("additional", [r for r in rows if r["file"] not in names])
    train = report("full", rows)
    scores = gather.gather(repo, folder / "S08K", True)
    test = [r for r in scores if "/" not in r["file"]]
    mix = [r for r in scores if "/" in r["file"] and r["strictok"]]
    assert len(test) == 137 and len(mix) == 74
    validate("all-dev", test, train)
    validate("strict", mix, train)
    validate("disjoint", list(gather.disjoint(test)), train)
    n = Counter(r["event"] for r in train)
    validate("ten", test, [r for r in train if n[r["event"]] >= 10])
    equal_rows(train, test)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
