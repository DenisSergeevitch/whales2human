"""Second calculation. Decimal margins on the saved CSV, no forecast imports."""

import argparse
import csv
from collections import defaultdict
from decimal import Decimal as D
from decimal import localcontext
from pathlib import Path


def grouped(raw):
    files = defaultdict(list)
    for r in raw:
        files[r["rec"], r["file"]].append(r)
    return [
        (
            D(1) / len(files) / len(group),
            D(r["H"]),
            D(r["P"]),
            D(r["current"]) if r["current"] else None,
            D(r["y"]) if r["y"] else None,
        )
        for group in files.values()
        for r in group
    ]


def credit(h, p, z):
    return (h - z) ** 2 - (p - z) ** 2


def certificate(rows, q):
    # Direct endpoint losses; central finite differences recover the exact
    # linear term of the quadratic margin without using model coefficients.
    sign = const = norm2 = energy = D(0)
    for w, h, p, x, y in rows:
        if x is None:
            lost = w * (min(0, credit(h, p, y)) - q * (h - y) ** 2)
            sign += lost
            const += lost
        else:

            def f(z, h=h, p=p):
                return (1 - q) * (h - z) ** 2 - (p - z) ** 2

            sign += w * min(f(y), f(2 * x - y))
            const += w * f(x)
            norm2 += w * ((f(x + 1) - f(x - 1)) / 2) ** 2
            energy += w * (y - x) ** 2
    return sign, const - q * energy - (norm2 * energy).sqrt()


def witness(rows, radius):
    mass = sum(w for w, h, p, x, y in rows if y is None)
    length = (
        sum(w * (p - h) ** 2 for w, h, p, x, y in rows if y is None) / mass
    ).sqrt()
    scores = []
    for scale in (-radius / length, radius / length):
        scores.append(
            sum(
                w * credit(h, p, y if y is not None else x + scale * (p - h))
                for w, h, p, x, y in rows
            )
        )
    return tuple(scores)


def close(value, saved):
    if abs(value - D(saved)) > D("0.00000051"):
        raise ValueError((value, saved))


def bracket(rows, k, pct):
    # Positive below the printed solution and negative above it.
    for direction in (-1, 1):
        q = (D(pct) + direction * D("0.00000051")) / 100
        if direction * certificate(rows, q)[k] >= 0:
            raise ValueError((k, pct))


def main(path):
    with path.open(newline="") as stream:
        raw = list(csv.DictReader(stream))
    measured = [r for r in raw if r["y"]]
    paired = grouped(r for r in measured if r["current"])
    anchors = grouped(r for r in raw if r["current"])
    if (len(raw), len(measured), len(paired), len(anchors)) != (3583, 2085, 1898, 2423):
        raise ValueError("input sizes")
    now = sum(w * credit(h, p, x) for w, h, p, x, y in paired)
    after = sum(w * credit(h, p, y) for w, h, p, x, y in paired)
    b = sum(w * (h - y) ** 2 for w, h, p, x, y in paired)
    close(now, "6744.314365")
    close(after, "6728.959280")
    close(100 * (after - now) / b, "-0.051801")
    bracket(paired, 0, "15.037376")
    print(
        "paired",
        len(paired),
        "step pp",
        round(100 * (after - now) / b, 9),
        "sign bracket OK",
    )
    a0, a1 = witness(anchors, D(0))[0], witness(anchors, D(1))[0]
    radius = a0 / (a0 - a1)
    close(radius, "283.751452")
    close(witness(anchors, radius)[0], 0)
    print("anchored", len(anchors), "zero witness RMS", round(radius, 9))
    lines = Path(__file__).with_name("refuse.txt").read_text().splitlines()[2:]
    blocks = ["none", *sorted({r["block"] for r in measured})]
    for block, line in zip(blocks, lines, strict=True):
        key, n, actual, sign, free = line.split()
        rows = grouped(r for r in measured if r["block"] != block)
        if block != key or len(rows) != int(n):
            raise ValueError(block)
        baseline = sum(w * (h - y) ** 2 for w, h, p, x, y in rows)
        close(
            100
            * sum(
                w * (credit(h, p, y) if x is not None else min(0, credit(h, p, y)))
                for w, h, p, x, y in rows
            )
            / baseline,
            actual,
        )
        bracket(rows, 0, sign)
        bracket(rows, 1, free)
    print("refusal: checked levels and both brackets, panels", len(blocks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("issued", type=Path)
    with localcontext() as context:
        context.prec = 45
        main(parser.parse_args().issued)
