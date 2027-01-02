"""Independent pressure recount from the nine published CSV line pairs."""
import csv
from fractions import Fraction as F
import hashlib
from pathlib import Path
import sys

from scipy.io import loadmat

PAIRS = [(2609, 2700), (2616, 2707), (2629, 2720), (2659, 2729), (2664, 2734),
         (2665, 2735), (2673, 2743), (2687, 2757), (2697, 2767)]


def read(folder):
    pins = (Path(__file__).resolve().parents[1] / "inputs.sha256").read_text().splitlines()
    files = [folder / f for f in ("codas.csv", "sw15_091aprh10.mat", "sw15_091bprh10.mat")]
    for path in files:
        token = "retag.csv" if path == files[0] else "S06/" + path.name
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if not any(row.split() == [digest, token] for row in pins):
            raise ValueError(f"unverified {token}")
    with files[0].open(encoding="utf-8-sig", newline="") as f:
        marks = dict(enumerate(csv.DictReader(f), 2))
    return marks, [loadmat(path, variable_names=["p"])["p"].ravel() for path in files[1:]]


def classify(a, b):
    # Compare total and difference instead of absolute individual changes.
    if a + b <= 0 or a == b:
        return "-"
    return "A" if a > b else "B"


def recount(rows, arrays, shift):
    points = []
    for mark, data in zip(rows, arrays):
        tick = int(10 * F(mark["TsTo"])) + shift
        points.append([sum(F(float(data[tick + j - k])) for k in range(10)) / 10
                       for j in (-100, -50, 0, 20, 70)])
    if F(rows[1]["Focal"]) == 1:
        points.reverse()
    delta = points[0][3] - points[1][3]
    direction = (delta > 0) - (delta < 0)
    old, new = [], []
    for (u, v, w, x, y), sign in zip(points, (-direction, direction)):
        old.append(sign * (w - 2*v + u) / 5)
        new.append(sign * (y - x - w + v) / 5)
    a, b = new
    # B needs two positive inequalities, either can lose twice the hidden term.
    bound = min(abs(delta) * (b + a), abs(delta) * (b - a)) / 2
    return classify(*new), classify(*old), bound


def main(folder):
    marks, arrays = read(folder)
    calls, swaps, memory, early = [], [], [], []
    for i, j in PAIRS:
        rows = marks[i], marks[j]
        assert [r["Tag"] for r in rows] == ["sw091a", "sw091b"]
        assert sorted(F(r["Focal"]) for r in rows) == [0, 1]
        hit, lag, bound = recount(rows, arrays, 0)
        control = recount(rows, arrays, -80)[0]
        print(i, j, hit, lag, control, f"{float(bound):.6f}")
        if hit == "B":
            calls.append(i)
        if hit == "A":
            swaps.append(i)
        if hit == lag:
            memory.append(i)
        if control == "B":
            early.append(i)
    assert calls == [2616, 2659, 2687] and swaps == [2664]
    assert memory == [2659, 2664, 2665, 2673, 2687, 2697]
    assert early == [2659, 2673, 2687]
    print("B, A, history, early", *map(len, (calls, swaps, memory, early)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
