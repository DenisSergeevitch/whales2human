"""Alternate A uprights, same clock and same received marks."""

import csv
import hashlib
import importlib.util
import sys
from pathlib import Path
from statistics import median
import numpy as np

root = Path(sys.argv[1])
code = root / "regroup.py"
if (
    hashlib.sha256(code.read_bytes()).hexdigest()
    != "1900bd3bd457ba1c9a5522509f9c8f971c9cb1163f115478780929bc6644dd49"
):
    raise ValueError(code)
spec = importlib.util.spec_from_file_location("reader", code)
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
mod = g.original(root)
g.cases(root)
before = (18.2, 170.0)
after = (24.2, 178.0)
cut = "20191105"
literal = "--literal" in sys.argv


def basis(orientation):
    up = g.frame(*orientation)[2]
    x = np.cross(up, [1, 0, 0])
    x /= np.linalg.norm(x)
    return np.array([x, np.cross(up, x), up])


def rotate(tracks, source, target):
    # tables.compass stores azel + 90 degrees. Undo it before projecting.
    R = basis(source) @ basis(target).T
    out = {}
    for k, group in tracks.items():
        if not group:
            continue
        b, h = np.radians(list(group.values())).T
        if not literal:
            b = b - np.pi / 2
        u = np.column_stack((np.cos(h) * np.cos(b), np.cos(h) * np.sin(b), np.sin(h)))
        x, y, z = (u @ R).T
        out[k] = dict(
            zip(
                group,
                zip(
                    np.degrees(np.arctan2(y, x)) + (0 if literal else 90),
                    np.degrees(np.arcsin(z.clip(-1, 1))),
                ),
            )
        )
    return out


def classify(a, b):
    pairs = g.pairs(mod, a, b)
    if not pairs:
        return ("", "")
    q = min(pairs)
    u, v = map(mod.split_bins, pairs[q])
    ds = [
        median(i - j for i, j in h) - median(i - j for i, j in k)
        for h, k in zip(u, v)
        if min(len(h), len(k)) >= 2
    ]
    return (str(q), median(ds) / 1000 if len(ds) >= 3 else "")


def main(out):
    a, b = [mod.load(root, k)[2] for k in (mod.A, mod.B)]
    switched = {
        key: rotate(v, before, after) if key[:8] < cut else rotate(v, after, before)
        for key, v in a.items()
    }
    rows = []
    with (root / "windows.csv").open() as f:
        for r in csv.DictReader(f):
            early = r["day"] < cut
            mb = mod.active(b[r["B"]], g.offset(r, "B"))
            av = [mod.active(v.get(r["A"], {}), g.offset(r, "A")) for v in (a, switched)]
            aa = av if early else av[::-1]
            pub, alt = [classify(ma, mb) for ma in av]
            assert pub[0] == r["group"] and (
                str(pub[1]) == r["d_ms"] or abs(pub[1] - float(r["d_ms"])) < 1e-9
            ), (r["A"], pub, r["group"], r["d_ms"])
            left, right = (pub, alt) if early else (alt, pub)
            raw = [("", ""), ("", "")]
            if r["cand"] == "True":
                rb = g.group(mod, g.marks(root, r, "B"))
                raw = [
                    classify(g.group(mod, g.marks(root, r, "A", o)), rb) for o in [before, after]
                ]
            rows.append(
                dict(
                    utc=r["start_utc"],
                    A=r["A"],
                    m=r["minute"],
                    B=r["B"],
                    day=r["day"],
                    oldA=int(mod.separated(aa[0][1])),
                    newA=int(mod.separated(aa[1][1])),
                    old=left[0],
                    new=right[0],
                    old_ms=left[1],
                    new_ms=right[1],
                    published=pub[0],
                    candidate=int(r["cand"] == "True"),
                    raw_old=raw[0][0],
                    raw_new=raw[1][0],
                    raw_old_ms=raw[0][1],
                    raw_new_ms=raw[1][1],
                )
            )
    with out.open("w", newline="") as f:
        writer = csv.DictWriter(f, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(
        "group windows candidates_old candidates_new published full_old full_new status_changes changed_quartet_if_both raw_panel raw_old raw_new raw_flips raw_different_group_indices_if_both"
    )

    def stats(q):
        def count(key):
            return sum(bool(r[key]) for r in q)

        def diffs(prefix):
            v = [(r[prefix + "old"], r[prefix + "new"]) for r in q]
            return [
                sum(bool(x) != bool(y) for x, y in v),
                sum(bool(x) and bool(y) and x != y for x, y in v),
            ]

        return [
            len(q),
            count("oldA"),
            count("newA"),
            count("published"),
            count("old"),
            count("new"),
            *diffs(""),
            count("candidate"),
            count("raw_old"),
            count("raw_new"),
            *diffs("raw_"),
        ]

    print("all", *stats(rows))
    print("before", *stats([r for r in rows if r["day"] < cut]))
    print("from", *stats([r for r in rows if r["day"] >= cut]))
    loo = []
    for day in sorted({r["day"] for r in rows}):
        print(day, *stats([r for r in rows if r["day"] == day]))
        s = stats([r for r in rows if r["day"] != day])
        loo.append((s[6] / s[0], s[11] / s[8]))
    for name, x in zip(["full", "raw"], zip(*loo)):
        print(name, "leave-one-date-out flip rate", round(min(x), 5), round(max(x), 5))
    bound = 2 * 280 / 1.5 + 10
    print("exception UTC, full old and new (ms), excess above bound (ms), raw old and new (ms)")
    for r in rows:
        if r["utc"] in ["2019-11-05T18:46:27Z", "2019-11-05T18:47:27Z"]:
            print(
                r["utc"],
                r["old_ms"],
                r["new_ms"],
                *[
                    round(abs(d) - bound, 3) if d != "" else "NA"
                    for d in [r["old_ms"], r["new_ms"]]
                ],
                r["raw_old_ms"],
                r["raw_new_ms"] if r["raw_new_ms"] != "" else "NA",
            )


if __name__ == "__main__":
    main(Path(sys.argv[2]))
