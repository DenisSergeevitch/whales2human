"""Reopen waveform prefixes for the extremes. Use rational times from Bi directly to B5."""

import json
import sys
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
from statistics import median


def direct(a, b5, u, w, h):
    # Ticks. An earlier companion Aj at u[j] and Bi at w[i]. No phase or B4 in this bound.
    y = h * 100000
    matrix = {}
    for i, j in product(range(3), repeat=2):
        gap = u[j] - w[i] - 600
        emission = Q(1430 * (a[3] - a[j] - 600) - y, 1455)
        lower = min(Q(c * gap - 10 * abs(gap), c + 15) for c in (1440, 1510))
        latest = Q(1450 * (b5[3] - b5[i] + 600) + y, 1425)
        matrix[i, j] = lower + (1425 * emission - y) / 1455 - latest
    all_three = max(matrix.values())
    omit = min(
        max(matrix[i, j] for i, j in product(s, t)) for s, t in product(combinations(range(3), 2), repeat=2)
    )
    return all_three, omit


def reopen(root, view, row, original, bands):
    import blind
    import prior

    name = row["file"]
    stem = name[:-6]
    a, b = (tuple(map(int, row[t].split())) for t in ("a", "b"))
    target = int(original["next"])
    stop = (4 * b[3] + 3 * median([b[j + 1] - b[j] for j in range(3)])) // 200000 * 50000
    companion = "B" if view == "C" else "A" if name.startswith("2023-12-01") else "C"
    left = blind.source(root / name)[:, :stop]
    right = blind.source(root / f"{stem}_{companion}.f32")[:, :stop]
    groups = []
    packet = {
        "view": view,
        "B4": b[3],
        "a": [t - b[3] for t in a],
        "b": [t - b[3] for t in b[:3] + (target,)],
        "routes": [],
    }
    print(view, row["band"], name, b[3], "B5", target, "companion", companion, "cut", stop)
    for marks in (a[:3], b[:3]):
        width = (
            100000
            if row["band"] == "fixed"
            else max(prior.gate(prior.ranges(bands[stem], t)[1]) for t in marks)
        )
        assert marks[0] >= 428 + width and marks[-1] + 428 + width < stop
        model = blind.Find(left, right, set(marks), width)
        answer = model.paths(marks, 0)
        assert answer.strong
        print("radius", width, "broad", len(answer.routes), "strong", sum(r.strong for r in answer.routes))
        if len(answer.routes) <= 12:
            for r in answer.routes:
                print("ticks", r.times, "strong", r.strong)
        groups.append([r.times for r in answer.routes])
        packet["routes"].append(sorted([[*(t - b[3] for t in r.times), int(r.strong)] for r in answer.routes]))
        model.clear()
    for h in (0, 50):
        outcomes = [direct(a, b[:3] + (target,), u, w, h) for u, w in product(*groups)]
        for index, tag in enumerate(("all", "two")):
            least = min(x[index] for x in outcomes) / 100
            # The original phase floor is clipped at zero before the return is subtracted.
            step = Q(1450 * (target - b[3]), 1425 * 100)
            assert abs(max(least, -step) - row[f"{tag}_{h}"]) < 1e-7
            print(h, tag, "direct minimum ms", round(float(least), 6), "exact", least)

    return packet


def run(folder, view, output):
    import prior
    import returntime
    from tally import key, records

    packets = []
    name = "buoy" if view == "B" else "second"
    original = {key(r): r for r in records(output / f"test-{name}-40-cases.csv")}
    joined = returntime.analysis(output, view)
    bands = {}
    for line in (prior.HERE / "prior-spacing.txt").read_text().splitlines():
        stem, *pairs = line.split()
        bands[stem] = [tuple(map(int, p.split("="))) for p in pairs]
    for band in ("track", "fixed"):
        real = [
            r
            for (choice, shift, _), r in joined.items()
            if choice == band and not shift and r["all_50"] is not None
        ]
        if not real:
            continue
        winners = [r for r in real if r["all_50"] > returntime.TOL_MS]
        for row in winners or [max(real, key=lambda r: r["all_50"])]:
            packet = reopen(folder, view, row, original[key(row)], bands)
            if winners:
                packets.append(packet)
    return packets


def arithmetic(packets):
    for sample in packets:
        a, b = sample["a"], sample["b"]
        pairs = list(product(*sample["routes"]))
        # Peaks are >=120 ticks apart before refinement of at most 28 ticks each.
        close = [min(abs(x - y) for x, y in product(u[:3], w[:3])) for u, w in pairs]
        assert all(d <= 56 or d >= 64 for d in close)
        strong = [d for d, (u, w) in zip(close, pairs) if u[3] and w[3]]
        print(
            sample["view"],
            sample["B4"],
            "broad pairs",
            len(pairs),
            "different peaks",
            sum(d > 56 for d in close),
            "strong pairs",
            len(strong),
            "different peaks",
            sum(d > 56 for d in strong),
        )
        for h in (0, 50):
            values = [direct(a, b, u, w, h) for u, w in pairs]
            print(h, "minimum ms, three / two", *[round(float(min(z) / 100), 6) for z in zip(*values)])


if __name__ == "__main__":
    path = Path(__file__).with_name("earlier-ticks.json")
    if len(sys.argv) == 1:
        arithmetic(json.loads(path.read_text()))
    else:
        selected = sys.argv[3:] or "BC"
        generated = []
        for letter in selected:
            generated.extend(run(Path(sys.argv[1]) / "S09", letter, Path(sys.argv[2])))
        arithmetic(generated)
        assert generated == [p for p in json.loads(path.read_text()) if p["view"] in selected]
