import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test import estimates, gather, online, reduce, sc, validate


def cross(name, test, standard, online):
    y, e, x, a, c = sc.arrays(test)
    w = sc.weights(e) / len(y)
    d = a - c
    p, b = estimates(standard, test)
    q, h = estimates(online, test)
    print(
        name,
        "betas",
        b[0],
        h[0],
        "side changes",
        np.sum((y - p[:, 2]) * (y - q[:, 2]) < 0),
        "of",
        len(y),
    )
    for key, v in zip(
        ["zero", "own", "own-online", "S", "S-online"],
        [p[:, 0], p[:, 1], q[:, 1], p[:, 2], q[:, 2]],
    ):
        r = y - v
        limit = 2 * ((r * w) @ d) / (w @ (d * d))
        print(name, key, "MSE limit", limit)
        for beta in (b[0], h[0]):
            gain = abs(r) - abs(r - beta * d)
            delta = w @ (r * r - (r - beta * d) ** 2)
            assert np.isclose(delta, beta * (limit - beta) * (w @ (d * d)))
            print(
                "gain",
                w @ gain,
                "mse gain",
                delta,
                "unchanged sign",
                sum(r * (r - beta * d) > 0),
            )
    a1 = abs(y - p[:, 2]) - abs(y - p[:, 3])
    a2 = abs(y - q[:, 2]) - abs(y - q[:, 3])
    flip = (y - p[:, 2]) * (y - q[:, 2]) < 0
    print(
        name,
        "weighted gain difference total, on switched rows",
        w @ (a2 - a1),
        w @ ((a2 - a1) * flip),
    )


if __name__ == "__main__":
    repo, data = map(Path, sys.argv[1:3])
    rows = gather.gather(repo, data / "S08K", True)
    test = [r for r in rows if "/" not in r["file"]]
    mixed = [r for r in rows if r.get("strictok")]
    train = reduce(sc.win["build"](data / "ade", True))
    alt = reduce(online.build(data / "ade"))
    for name, t in [
        ("regular", test),
        ("mixed", mixed),
        ("disjoint", list(gather.disjoint(test))),
    ]:
        cross(name, t, train, alt)
    validate("online-strict", mixed, alt)
    validate("online-disjoint", list(gather.disjoint(test)), alt)
    counts = Counter(r["event"] for r in alt)
    validate("online-BLE", test, [r for r in alt if r["event"].startswith("BLE")])
    validate("online-ten", test, [r for r in alt if counts[r["event"]] >= 10])
