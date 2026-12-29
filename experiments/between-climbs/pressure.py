"""Follow-up using two v2 pressure records, after seeing labels."""

import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


def pressure(folder, tag):
    name = tag + "prh10.mat"
    pin = next(
        line.split()[0]
        for line in (audit.ROOT / "three-more-pairs/inputs.sha256")
        .read_text()
        .splitlines()
        if line.endswith("/" + name)
    )
    audit.verify(folder / name, pin)
    mat = loadmat(folder / name, variable_names=["p", "fs"])
    if mat["fs"].item() != 10:
        raise ValueError("sample rate")
    return mat["p"].ravel().astype(float)


def measure(p, tag, span, offset):
    labels = [r for r in audit.rows(audit.LABELS / "bouts.csv") if r["tag"] == tag]
    wear = next(
        r for r in audit.rows(audit.LABELS / "deployments.csv") if r["tag"] == tag
    )
    start, end = map(int, (wear["on_whale_s"], wear["off_whale_s"]))
    mid = int(sum(span) / 2 - offset)
    sec = np.median(p[: 10 * end].reshape(-1, 10), axis=1)
    cross = next(s for s in range(int(span[1] - offset) + 1, end) if sec[s] < 100)
    if mid < start or not np.isfinite(p[10 * mid : 10 * (cross + 1)]).all():
        raise ValueError("pressure coverage")
    result = []
    for w in [10, 20]:
        falls = sec[mid : cross - w + 1] - sec[mid + w : cross + 1]
        bad = np.flatnonzero(falls < w / 2)
        first = mid + (int(bad[-1]) + 1 if len(bad) else 0)
        if cross - first < 60:
            raise ValueError("short climb")
        result.append(first + offset)
    for deep, group in audit.groupby(
        labels, lambda r: r["phase"] in {"descent", "bottom", "ascent"}
    ):
        rows = list(group)
        if deep and int(rows[0]["start_s"]) <= mid < int(rows[-1]["end_s"]):
            for r in rows:
                if r["phase_b"] == "surface":
                    x, y = int(r["start_s"]), int(r["end_s"])
                    q = p[10 * x : 10 * y]
                    print(
                        tag,
                        "surface?",
                        x,
                        y,
                        round(float(q.min()), 2),
                        round(float(q.max()), 2),
                    )
    return np.array(result)


def prior(p, t):
    def level(s):
        q = p[int(np.ceil(10 * s)) : int(np.ceil(10 * (s + 10)))]
        if len(q) != 100 or not np.isfinite(q).all():
            raise ValueError("missing prior")
        return np.median(q)

    return round(float(level(t - 70) - level(t - 10)), 2)


def run(folder):
    day = "sw15_061"
    pins = audit.ROOT / "hunt-design/pins.tsv"
    audit.verify(
        pins, "3125101ee9421ffe1ec8e4601b8c7b3a8087fa73c7d469c9ca8d4e05bb0bc6c3"
    )
    for filename, digest in [
        (
            "bouts.csv",
            "faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7",
        ),
        (
            "deployments.csv",
            "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
        ),
    ]:
        audit.verify(audit.LABELS / filename, digest)
    pin = next(x for x in audit.rows(pins, "\t") if x["datekey"] == day)
    offset = 3833.84
    _, _, runs, _ = audit.lists(folder, day, {"b": 0, "c": offset}, pin)
    a, b = pressure(folder, day + "c"), pressure(folder, day + "b")
    for name, dt, de in audit.DAYS[day][2]:
        ((u, v),) = [
            (u, v)
            for u in runs["c"]
            for v in runs["b"]
            if abs(v[0] - u[0] - dt) <= 0.0051 and abs(v[1] - u[1] - de) <= 0.0051
        ]
        print(name)
        # Exact T-1799 motion flag, separate from the 10-second prior measure.
        k = int(np.floor(u[1] * 10))
        change = np.median(b[k - 800 : k - 599]) - np.median(b[k - 200 : k + 1])
        print("T-1799 B rise", round(float(change), 2), bool(change > 30))
        x = measure(a, day + "c", u, offset)
        y = measure(b, day + "b", v, 0)
        for advance in (0, 600):
            c = u[1] - advance
            for shift in (-30, -3, 0, 3, 30):
                print(
                    "advance",
                    advance,
                    "shift",
                    shift,
                    "prior A B",
                    prior(a, c - offset),
                    prior(b, c - shift),
                    "X-C Y-C Y-X (10,20)",
                    *[
                        tuple(round(float(m), 2) for m in r)
                        for r in (x - c, y + shift - c, y + shift - x)
                    ],
                )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
