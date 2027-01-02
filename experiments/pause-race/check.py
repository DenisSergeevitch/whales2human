"""Recount the primary panel independently from workbook cells and FLAC headers."""

import hashlib
import sys
from collections import Counter
from decimal import Decimal as D
from itertools import pairwise
from pathlib import Path
from statistics import mean

import xlrd


def rate_loss(a, b, order, returned):
    # Score via the squared norm minus twice probability assigned to the truth.
    survive = (-4 * (a + b)).exp()
    weights = [(1 - survive) * v / (a + b) for v in (a, b)] + [survive]
    if order == 3:
        order_loss = sum(p * p for p in weights) + D(".5") - sum(weights[:2])
    else:
        order_loss = sum(p * p for p in weights) + 1 - 2 * weights[order]
    return order_loss, ((-4 * b).exp() - int(not returned)) ** 2


def recount(folder, stem, hashes):
    sheet, sound = [folder / (stem + ext) for ext in (".xls", ".flac")]
    for f in (sheet, sound):
        assert hashlib.sha256(f.read_bytes()).hexdigest() == hashes["S04/" + f.name]
    with sound.open("rb") as f:
        header = f.read(26)
    assert header[:4] == b"fLaC" and header[4] & 127 == 0
    packed = int.from_bytes(header[18:26], "big")
    assert packed >> 44 == 60000
    limit = D(packed % (2**36)) / 60000
    s = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
    clicks, roles, gaps = {}, {}, {}
    for i in range(1, s.nrows):
        seq = [D(str(cell.value)) for cell in s.row(i)[4:] if cell.ctype == xlrd.XL_CELL_NUMBER]
        if seq and s.cell_value(i, 0) != "":
            assert len(seq) == s.cell_value(i, 0)
            clicks[i + 1] = seq
            roles[i + 1] = int(s.cell_value(i, 1))
            gaps[i + 1] = [v - u for u, v in pairwise(seq)]
    for k, seq in clicks.items():
        end = seq[-1]
        cut = end + 1
        if not 10 <= cut <= limit - 4:
            continue
        past = [i for i in clicks if clicks[i][0] < cut]
        if any(clicks[i][-1] >= end for i in past if i != k):
            continue
        recent = [[i for i in past if roles[i] == j and clicks[i][0] >= cut - 10] for j in range(2)]
        if not min(map(len, recent)):
            continue
        a, b = [max(group, key=lambda i: clicks[i][-1]) for group in recent]
        if min(len(gaps[a]), len(gaps[b])) < 2:
            continue
        if any(abs(u - v) <= D(".001") for u in clicks[a] for v in clicks[b]):
            continue
        if len(gaps[a]) == len(gaps[b]) and all(
            abs(u - v) <= D(".003") for u, v in zip(gaps[a], gaps[b])
        ):
            continue
        qa, qb = [max(D(".5"), min(D(2), gaps[i][-1] / gaps[i][-2])) for i in (a, b)]
        na, nb = [D(len(g) + 1) / 14 for g in recent]
        nexts = [
            min(
                (
                    (marks[0], i)
                    for i, marks in clicks.items()
                    if roles[i] == j and cut <= marks[0] < cut + 4
                ),
                default=(limit + 1, "-"),
            )
            for j in (0, 1)
        ]
        x, y = nexts
        winner = 2 if x == y else 3 if x[0] == y[0] else int(y < x)
        print(stem, k, a, b, x[1], y[1], "ABNT"[winner])
        rate_b = nb / qb
        yield (winner, stem, k, na, rate_b, qa, y[1] != "-")


def posthoc(days):
    changes = []
    for day, rows in days.items():
        race = []
        changed, credit = 0, [0, 0, 0]
        for w, stem, k, a, b, q, returned in rows:
            rates = [(a, b), (a, b * q), (a / q, b)]
            old, new, rival = [rate_loss(x, y, w, returned) for x, y in rates]
            race.append(rival[0])
            assert rival[1] == old[1]
            picks = [0 if x > y else 1 if y > x else 0.5 for x, y in rates]
            assert picks[1] == picks[2]
            changed += picks[0] != picks[1]
            if w < 2:
                for i, pick in enumerate(picks):
                    credit[i] += 1 - abs(w - pick)
            for hidden in (0, 1):
                u, v = [rate_loss(x, y, hidden, returned or hidden == 1) for x, y in rates[:2]]
                changes.append(
                    (
                        [(u[j] - v[j] - old[j] + new[j]) / (2 * len(rows)) for j in (0, 1)],
                        stem,
                        k,
                        "AB"[hidden],
                    )
                )
        print("A-only", day, f"{mean(race):.9f}", "changes", changed, "hits", *credit)
    for j in (0, 1):
        diff, stem, k, hidden = min(changes, key=lambda x: x[0][j])
        print("worst change", j, stem, k, hidden, f"{diff[j]:.9f}")


def main(directory):
    hashes = {}
    for filename in ("inputs.sha256", "may-audio.sha256"):
        for line in (Path(__file__).resolve().parents[1] / filename).read_text().splitlines():
            if " S04/" in line:
                digest, name = line.split()
                hashes[name] = digest
    days = {}
    for clips in (
        "140a_15 140a_16 140a_2 140a_3 140b_11 140b_12 140b_13 140b_14 140b_25",
        "143a_1 143a_2 143a_3 143a_4 143a_5 143a_6 143a_7 143a_9",
    ):
        rows = [
            r
            for s in clips.split()
            for r in recount(directory / "S04", "sw" + s.replace("_", "_Coda_"), hashes)
        ]
        days[clips[:3]] = rows
        losses = [
            [v for f in (1, q) for v in rate_loss(a, b * f, w, hit)]
            for w, _, _, a, b, q, hit in rows
        ]
        print(
            "day",
            clips[:3],
            Counter("ABNT"[r[0]] for r in rows),
            *(f"{mean(v):.9f}" for v in zip(*losses)),
        )
    posthoc(days)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
