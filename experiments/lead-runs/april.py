"""Selected 1 April example, both receivers. Output only marked timing diagnostics."""

import json
import sys
from collections import Counter
from itertools import accumulate
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clocks import shifted
from runs import MS, S, prepare, read, screen, starts, windows
from views import anchors, associations, link_index, unique


def offsets(a, b):
    return [
        (x - y - 2000 * S) / MS
        for x, y in zip(
            accumulate([a.t] + list(a.gaps)), accumulate([b.t] + list(b.gaps))
        )
    ]


def signed(calls):
    return [
        round((b.t - a.t) / MS * (1 if a.who == calls[0].who else -1), 4)
        for a, b in zip(calls[::2], calls[1::2])
    ]


def pulse_audit(v):
    ok = []
    for i, c in enumerate(v):
        for j in range(len(c.pulse)):
            w = c._replace(pulse=c.pulse[:j] + c.pulse[j + 1 :])
            ok.append(screen(v[:i] + (w,) + v[i + 1 :], True))
    return screen(v), screen(v, True), dict(Counter(ok))


def time_check(full, v):
    first = v[0].row
    answer = []
    for dt in [-100, -50, -10, 0, 10, 50, 60, 61, 65, 100]:
        # Shift the source that initially led later by dt.
        z = shifted(full, v[0].who, dt * MS)
        p = {tuple(sorted([z[i].row, z[i + 1].row])): z[i].who for i in starts(z)}
        lead = [p.get(tuple(sorted((a.row, b.row)))) for a, b in zip(v[::2], v[1::2])]
        outcome = "".join(
            "A" if k == v[0].who else "B" if k == v[1].who else "?" for k in lead
        )
        answer.append((dt, outcome))
    print("shift A forward, ms", first, answer)

    # Mutual nearest-neighbour and both directions of greedy pairing.
    def nearest(c):
        return min((d for d in full if c.who != d.who), key=lambda a: abs(c.t - a.t))

    print(
        "mutual nearest",
        sum(nearest(a) == b and nearest(b) == a for a, b in zip(v[::2], v[1::2])),
    )
    back = tuple(c._replace(t=-c.t) for c in reversed(full))
    sets = {frozenset((back[i].row, back[i + 1].row)) for i in starts(back)}
    print(
        "backwards",
        sum(frozenset((a.row, b.row)) in sets for a, b in zip(v[::2], v[1::2])),
    )
    # Minimal independent perturbation to flip an order is half the lag.
    j = full.index(v[0])
    print(
        "prior four",
        [
            (a.row, round((a.t - v[0].t) / S, 4), "A" if a.who == v[0].who else "B")
            for a in full[max(j - 4, 0) : j]
        ],
    )
    for k in (v[0].who, v[1].who):
        x = [a for a in full[:j] if a.who == k]
        y = [a for a in v if a.who == k]
        print(
            "role",
            k,
            "interval ending at opener then subsequent",
            [round((b.t - a.t) / S, 5) for a, b in zip(x[-1:] + y, y)],
        )
    print(
        "first mark difference vs coda durations",
        [round((b.t - a.end) / MS, 2) for a, b in zip(v[::2], v[1::2])],
    )


def series(raw):
    out = []
    for name, start in [("sw091b002_13142", 2754), ("sw091a003_15145", 2684)]:
        seq, _ = prepare({name: raw[name]})
        (e,) = [x for x in windows(seq, 100) if x.calls[0].row == start]
        v = e.calls
        assert len(v) == 16 and all(len(z.gaps) == 4 for z in v)
        print(
            "S19A",
            e.loc,
            "end",
            v[-1].row,
            "next",
            e.stop,
            "first clicks span",
            (v[-1].t - v[0].t) / S,
            "to end",
            (v[-1].end - v[0].t) / S,
            "lead",
            e.order,
            "lag B-A ms",
            signed(v),
        )
        print(
            "IPI screen, strong, deletions",
            [(n, pulse_audit(v[:n])) for n in (8, 12, 16)],
        )
        time_check(raw[name], v)
        out.append(v)
    return out


def independent(a, b):
    off = [offsets(x, y) for x, y in zip(a, b)]
    # Opening two centres only. No information from later order or role enters predictions.
    expect = ["A" if c.who == b[0].who else "B" for c in b]
    for kk, idx in [
        ("onset", [0]),
        ("all", range(5)),
        ("rest", range(1, 5)),
        ("even", [1, 3]),
        ("odd-after-1", [2, 4]),
    ]:
        med = [median(row[k] for k in idx) for row in off]
        threshold = mean2(med[0], med[1])
        pred = ["A" if ((m < threshold) == (med[0] < threshold)) else "B" for m in med]
        stats = [
            (min(l), max(l))
            for l in ([m for m, x in zip(med, expect) if x == j] for j in "AB")
        ]
        print(
            kk,
            "centre split",
            round(threshold, 6),
            "ranges",
            [(round(a, 6), round(b, 6)) for a, b in stats],
            "errors after two",
            [k + 1 for k in range(2, 16) if pred[k] != expect[k]],
            "minimum boundary margin",
            round(min(abs(m - threshold) for m in med[2:]), 6),
        )
    for k, (x, y, z) in enumerate(zip(a, b, off)):
        mx = max(abs(p - q) for p, q in zip(x.gaps, y.gaps)) / MS
        print(
            "link",
            k + 1,
            "max gap error",
            round(mx, 6),
            "onset",
            round(z[0], 4),
            "subsequent median",
            round(median(z[1:]), 6),
            "range",
            round(max(z[1:]) - min(z[1:]), 6),
        )
    return off


def mean2(x, y):
    return (x + y) / 2


def match(raw, b):
    left = {q: z for q, z in raw.items() if q.startswith("sw091b")}
    right = {q: z for q, z in raw.items() if q.startswith("sw091a")}
    for tol in [2, 3]:
        f, r = link_index(left, right, tol * MS)
        for n in [8, 10, 12, 14, 16]:
            v = b[:n]
            solutions = list(associations(v, f, right))
            print(
                "tol",
                tol,
                "length",
                n,
                "sets",
                len({(q, j) for q, j, _, _ in solutions}),
                "assignments",
                len(solutions),
            )
            for q, j, ix, u in solutions:
                d = [y.t - x.t for x, y in zip(v, u)]
                if max(d) - min(d) > 20 * MS:
                    continue
                other = anchors(v, f, r)
                off = other[0][1] if other else None
                print(
                    "  peer",
                    q,
                    u[0].row,
                    "order",
                    ix == tuple(sorted(ix)),
                    "out-of-set",
                    len(other),
                    "anchored",
                    sum(
                        unique(x, y, "sw091b002_13142", q, f, r, False, off)
                        for x, y in zip(v, u)
                    )
                    if other
                    else "-",
                    "raw",
                    sum(
                        unique(x, y, "sw091b002_13142", q, f, r, True)
                        for x, y in zip(v, u)
                    ),
                )
    for base, other in [(left, right), (right, left)]:
        for rec, cs in base.items():
            if any(a.row in (2684, 2754) for a in cs):
                f, r = link_index(base, other)
                w = next(
                    e
                    for e in windows(prepare({rec: cs})[0], 100)
                    if e.calls[0].row in (2684, 2754)
                )
                print(
                    rec,
                    "unconditioned fingerprint multiplicity",
                    [len(f[x]) for x in w.calls],
                )


def version(root, b, a):
    v = read(root, "S01")
    for rec, seq in [("sw091b002_13142", b), ("sw091a003_15145", a)]:
        raw = v[rec]
        part = prepare({rec: raw})[0]
        w = [e for e in windows(part, 100) if abs(e.calls[0].t - seq[0].t) <= MS]
        print(
            "S01",
            rec,
            len(raw),
            "matches",
            [(e.loc, e.order, signed(e.calls)) for e in w],
        )


def main(root, output=None):
    raw = read(root, "S19A")
    b, a = series(raw)
    off = independent(a, b)
    match(raw, b)
    version(root, b, a)
    if output:
        # Small derived timing differences, no click vectors.
        data = {
            "b": signed(b),
            "a": signed(a),
            "noninitial": [round(median(z[1:]) - 198, 5) for z in off],
            "first": [round(z[0] - 198, 5) for z in off],
            "at_s": [round((x.t - b[0].t) / S, 4) for x in b[::2]],
            "worst_ici": [
                round(max(abs(u - v) for u, v in zip(x.gaps, y.gaps)) / MS, 5)
                for x, y in zip(a, b)
            ],
        }
        Path(output).write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
