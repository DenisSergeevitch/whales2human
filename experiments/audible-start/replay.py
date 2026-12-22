"""Independent reconstruction of the annotated May #737 contrast."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np
import xlrd
from scipy.optimize import minimize
from scipy.special import logsumexp

EXTRA = {"sw140b_Coda_" + n for n in ("19", "21", "26")}
DISPUTED = {"sw140b_Coda_27", "sw143a_Coda_8"}


@dataclass(frozen=True)
class Call:
    file: str
    line: int
    role: int | None
    clicks: tuple

    @property
    def a(self):
        return self.clicks[0]

    @property
    def b(self):
        return self.clicks[-1]


def read(root):
    hashes = {}
    for manifest in ("inputs", "sensor-shape", "may-audio"):
        for row in (
            (Path(__file__).resolve().parents[1] / (manifest + ".sha256")).read_text().splitlines()
        ):
            if "_Coda_" in row:
                digest, name = row.split()
                name = Path(name).name
                assert hashes.setdefault(name, digest) == digest
    assert len(hashes) == 60
    sheets = {}
    for name in sorted(hashes):
        path = root / name
        assert sha256(path.read_bytes()).hexdigest() == hashes[name], name
        if name.endswith(".xls"):
            table = xlrd.open_workbook(str(path)).sheet_by_index(0)
            valid = all(v in (0, 1) for v in table.col_values(1, 1))
            rows = []
            for i in range(1, table.nrows):
                r = table.row_values(i)
                t = tuple(sorted(Fraction(v) for v in r[4:] if v != ""))
                assert len(t) == r[0] and len(t) >= 2
                rows.append(Call(path.stem, i + 1, int(r[1]) if valid else None, t))
            sheets[path.stem] = rows
    return sheets


def conflicts(sheets, both=False):
    # Different simultaneous tags, at least one credit to its wearer.
    flags = set()
    for f, rows in sheets.items():
        if not f.startswith("sw140a"):
            continue
        for g, other in sheets.items():
            if not g.startswith("sw140b"):
                continue
            for x in rows:
                for y in other:
                    if 1 not in (x.role, y.role) or len(x.clicks) != len(y.clicks):
                        continue
                    if both and (x.role != 1 or y.role != 1):
                        continue
                    offsets = [a - b for a, b in zip(x.clicks, y.clicks)]
                    if all(abs(a - b) <= Fraction(1, 500) for a, b in zip(offsets, offsets[1:])):
                        flags.update((x, y))
    return flags


def intervals(rows, flags, counts):
    # Cluster boundary for each row, using gaps from the latest end.
    ordered = sorted(rows, key=lambda x: x.a)
    limits = {}
    group = []
    end = -100
    for x in ordered:
        if x.a > end + 30:
            limits.update(dict.fromkeys(group, end))
            group = []
        end = max(end, x.b)
        group.append(x)
    limits.update(dict.fromkeys(group, end))
    bad = [x for x in rows if x in flags]
    wear = [x for x in ordered if x.role == 1]
    for j, x in enumerate(wear):
        origin = x.b
        nxt = wear[j + 1].a if j + 1 < len(wear) else np.inf
        cutoff = min([np.inf] + [r.a for r in bad if r.a > origin])
        horizon = min(origin + 60, limits[x])
        stop = min(horizon, cutoff, nxt)
        if any(r.a <= origin and r.b >= origin - 60 for r in bad):
            counts["conflict"] += 1
        elif nxt <= origin:
            counts["overlap"] += 1
        elif stop <= origin:
            counts["no followup"] += 1
        else:
            event = nxt < cutoff and nxt <= horizon
            counts["event" if event else "censored"] += 1
            yield origin, stop - origin, event, rows


def covariates(rows, t):
    on = [t - r.a for r in rows if r.role == 0]
    off = [t - r.b for r in rows if r.role == 0]
    own = [t - r.b for r in rows if r.role == 1]
    return [
        any(0 <= z < 1 for z in on),
        any(0 <= z < 2 for z in off),
        np.log1p(sum(2 <= z < 60 for z in off)),
        np.log1p(sum(1 <= z < 60 for z in on)),
        np.log1p(sum(0 <= z < 60 for z in own)),
    ]


def risk_sets(sheets, flags):
    counts = Counter()
    groups = []
    for tag in ("sw140a", "sw140b", "sw143a"):
        spans = [
            s
            for f, rows in sheets.items()
            if f.startswith(tag) and f not in EXTRA and rows[0].role is not None
            for s in intervals(rows, flags, counts)
        ]
        for i, (_, age, event, _) in enumerate(spans):
            if event:
                # Put the event first, then all other eligible origins at the same age.
                peers = [spans[i]] + [v for j, v in enumerate(spans) if i != j and v[1] >= age]
                groups.append((tag, np.array([covariates(r, o + age) for o, _, _, r in peers])))
    print(dict(counts))
    return groups


def fit(groups, start=0):
    # Cox partial likelihood. Event is row zero in each matrix.
    x = np.vstack([v[:, start:] - v[0, start:] for _, v in groups])
    first = np.cumsum([0] + [len(v) for _, v in groups])[:-1]
    idx = np.repeat(np.arange(len(groups)), [len(v) for _, v in groups])

    def objective(b):
        z = x @ b
        top = np.maximum.reduceat(z, first)
        w = np.exp(z - top[idx])
        denom = np.add.reduceat(w, first)
        return (np.sum(top + np.log(denom)) + 0.5 * b @ b, x.T @ (w / denom[idx]) + b)

    res = minimize(objective, np.zeros(5 - start), jac=True, method="BFGS")
    assert np.max(abs(res.jac)) < 1e-4
    return res.x


def replay(sheets):
    for label, drop in [
        ("launch", EXTRA),
        ("screen30", set()),
        ("both30", set()),
        ("omit27", {"sw140b_Coda_27"}),
        ("omit8", {"sw143a_Coda_8"}),
        ("strict", DISPUTED),
    ]:
        src = {k: v for k, v in sheets.items() if k not in drop}
        bad = conflicts(src, both=label == "both30")
        print(label, "flagged", sorted((x.file, x.line) for x in bad if x.file not in EXTRA))
        groups = risk_sets(src, bad)
        hr = np.exp(fit(groups)[0])
        gains = []
        for may in ("sw140", "sw143"):
            train = [v for v in groups if not v[0].startswith(may)]
            test = [v for tag, v in groups if tag.startswith(may)]
            b, c = fit(train), fit(train, 1)
            change = [
                logsumexp((x[:, 1:] - x[0, 1:]) @ c) - logsumexp((x - x[0]) @ b) for x in test
            ]
            gains.extend(change)
            print(may, len(test), "gain %.7f" % np.mean(change))
        print(
            "O %d E %.5f HR %.6f gain %.7f"
            % (
                sum(x[0, 0] for _, x in groups),
                sum(x[:, 0].mean() for _, x in groups),
                hr,
                np.mean(gains),
            )
        )
