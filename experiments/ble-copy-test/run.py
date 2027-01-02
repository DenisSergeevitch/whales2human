import csv, hashlib, sys, importlib.util
from pathlib import Path
from statistics import median
import numpy as np

root = Path(sys.argv[1])


def module(name, pin):
    code = root / (name + ".py")
    if hashlib.sha256(code.read_bytes()).hexdigest() != pin:
        raise ValueError(name)
    spec = importlib.util.spec_from_file_location(name, code)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


p = module("pulse", "b9542354eac6452e96f5920667781409f5106146fa10b049b24ff6ab6e0a8a26")


def peak(rows, j):
    if not rows:
        return []
    v = np.sort([row[j] for row in rows])
    n = np.searchsorted(v, v + 30000) - np.arange(len(v))
    lo = v[n.argmax()]
    return [r for r in rows if lo <= r[j] < lo + 30000]


def match(x, y):
    events = []
    for i, ((a, b), _) in enumerate(x):
        for j, ((c, d), _) in enumerate(y):
            u, v = c - a, d - b
            if (
                u * v > 0
                and min(abs(u), abs(v)) >= 20000
                and max(abs(u), abs(v)) <= 1250000
            ):
                events.append((i, j, u, v))
    l, r = set(), set()
    hits = []
    for i, j, _, _ in peak(peak(events, 2), 3):
        if i not in l and j not in r:
            hits.append((i, j))
            l.add(i)
            r.add(j)
    return hits


def compare(X, Y):
    # r[k] is the normalized inner product at lag k, with zero padding.
    x, y = [np.array(z) for z in (X, Y)]
    a, b = [
        np.fft.rfft(z / np.linalg.norm(z, axis=1, keepdims=True), 640) for z in (x, y)
    ]
    yconj = b.conj()
    med = []
    for i in range(len(a)):
        mat = np.fft.irfft(a * np.roll(yconj, i, axis=0))
        med.append(float(np.median(np.abs(mat[:, np.arange(-32, 33)]).max(axis=1))))
    # Independent direct computation of the observed alignment.
    check = median(
        np.max(abs(np.correlate(u, v, "full")[287:352]))
        / (np.linalg.norm(u) * np.linalg.norm(v))
        for u, v in zip(x, y)
    )
    assert abs(check - med[0]) < 1e-9
    gain = med[0] - median(med[1:])
    rank = sum(m >= med[0] - 1e-12 for m in med) / len(med)
    return (
        round(med[0], 7),
        round(gain, 7),
        round(rank, 7),
        int(gain >= 0.05 and rank <= 0.05),
    )


def measure(r, signals):
    x, y = [sorted(link, key=lambda z: z[0][0]) for link in p.eligible(r, signals)]
    t = r["start_utc"]
    hits = match(x, y)
    bins = len({x[i][0][0] // 10000000 for i, j in hits})
    output = dict(
        utc=t,
        short=int(t in p.short),
        n=len(hits),
        bins=bins,
        available=int(len(hits) >= 8 and bins >= 3),
        proxy=0,
        proxy20=0,
        proxy_pass=0,
    )
    for h in [x, y]:
        if len(h) >= 8:
            output["proxy"] += 1
            output["proxy20"] += int(len(h) >= 20)
            output["proxy_pass"] += compare(
                *[[v[k][:, 2] for _, v in h[:80]] for k in [0, 1]]
            )[-1]
    if output["available"]:
        for k, key in enumerate("AB"):
            values = compare(
                [x[i][1][k][:, 2] for i, j in hits], [y[j][1][k][:, 2] for i, j in hits]
            )
            output.update(
                zip([key + z for z in ("_median", "_gain", "_rank", "_pass")], values)
            )
        output["flag"] = output["A_pass"] * output["B_pass"]
    return output


def process(rs):
    signals = [p.read_signal(rs[0], k) for k in "AB"]
    return [measure(r, signals) for r in rs]


def report(out):
    print("short date n timing timing20 A B both proxy proxy20 proxy_pass")
    for b in (1, 0):
        rows = [r for r in out if r["short"] == b]
        for d in [""] + sorted({r["utc"][:10] for r in rows}):
            z = [r for r in rows if r["utc"].startswith(d)]
            print(
                b,
                d or "all",
                len(z),
                sum(r["available"] for r in z),
                sum(r["available"] and r["n"] >= 20 for r in z),
                *[
                    sum(r.get(k, 0) for r in z)
                    for k in (
                        "A_pass",
                        "B_pass",
                        "flag",
                        "proxy",
                        "proxy20",
                        "proxy_pass",
                    )
                ],
            )
    for r in out:
        if r.get("flag"):
            print("flag", r["utc"], r["n"], r["A_gain"], r["B_gain"])


if __name__ == "__main__":
    v = np.random.default_rng(3308).normal(size=(32, 320))
    c = compare(v, -v / 2)
    assert c[0] == 1 and c[-1] == 1
    print("inverted copies", *c)
    # Post-plan sensitivity check, not used to change the threshold or rank.
    print("ideal delayed pairs: n recovered bins worst rank joint_flag")
    for n in (8, 9, 10, 19, 20, 32):
        x = [
            ((t, t + 5000), row)
            for t, row in zip(np.linspace(1000000, 58000000, n, dtype=int), v)
        ]
        y = [((a + 200000, b + 200000), -row / 2) for (a, b), row in x]
        pairs = match(x, y)
        assert pairs == [(i, i) for i in range(n)]
        nb = len({x[i][0][0] // 10000000 for i, j in pairs})
        assert nb >= 3
        # Two simulated views have identical controls.
        c = compare([x[i][1] for i, j in pairs], [y[j][1] for i, j in pairs])
        assert c[0] == 1 and c[-1] == int(n >= 20)
        print(n, len(pairs), nb, c[2], c[-1])
    p.execute(process, report, "echo.csv")
