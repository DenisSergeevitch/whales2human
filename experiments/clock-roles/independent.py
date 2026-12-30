"""Second path from original inputs. No imports from the study.

Decimal second ticks, bisect matching, raw R vectors, SMT with an inactive
stretch flag, and augmented QR iteratively reweighted least squares.
"""

import hashlib
import json
import sys
from bisect import bisect_left, bisect_right
from collections import namedtuple
from fractions import Fraction as F
from pathlib import Path
import numpy as np
import rdata
from scipy.linalg import lstsq
from scipy.special import expit
import z3

HERE = Path(__file__).resolve().parent
UNIT = 10**13
ORIGIN = F(307654, 10)
Tag = namedtuple("Tag", "time fluke depth surface")
Case = namedtuple("Case", "tag k clock y cov")


def check(b, msg):
    if not b:
        raise ValueError(msg)


def cars(a):
    while a.info.type.name == "LIST":
        tag = a.tag
        while tag.info.type.name == "REF":
            tag = tag.referenced_object
        yield tag.value.value.decode(), a.value[0]
        a = a.value[1]


def read_raw(root):
    fields = []
    for line in (HERE.parent / "pressure-time.sha256").read_text().splitlines():
        sig, f = line.split()
        path = root / f
        with path.open("rb") as stream:
            check(hashlib.file_digest(stream, "sha256").hexdigest() == sig, "input digest")
    tags = ("sw19_241a", "sw19_241b")
    marks = {b'"' + x.encode() + b'"': [] for x in tags}
    with (root / "S429C/clall.txt").open("rt", encoding="ascii") as stream:
        next(stream)
        for line in stream:
            if "sw19_241" in line:
                _, time, tag, depth = line.split()
                entry = marks.get(tag.encode())
                if entry is not None:
                    tick = F(time) * UNIT
                    check(tick.denominator == 1, "clock tick")
                    entry.append((tick.numerator, depth))
    times = []
    depths = []
    for side, items in enumerate(marks.values()):
        items.sort()
        check(
            len(items) == [168025, 91942][side] and len({t for t, _ in items}) == len(items),
            "duplicates",
        )
        times.append([t + side * 4230 * UNIT for t, _ in items])
        depths.append([z for _, z in items])
    tab = dict(cars(rdata.parser.parse_file(root / "S160W/Supplementary_data.Rdata").object))[
        "mtab"
    ]
    columns = dict(cars(tab.attributes))["names"].value
    cols = {key.value.decode(): v for key, v in zip(columns, tab.value, strict=True)}

    def factor(k):
        vals = cols[k]
        levels = [t.value.decode() for t in dict(cars(vals.attributes))["levels"].value]
        return [levels[x - 1] for x in vals.value]

    ids = factor("ind")
    states = factor("state")
    for tag in tags:
        rows = sorted(
            [
                (float(t) - 1567036800, int(m), float(z), s == "Surface")
                for t, m, z, s, item in zip(
                    cols["datetime"].value,
                    cols["fluken"].value,
                    cols["depth_first"].value,
                    states,
                    ids,
                    strict=True,
                )
                if item == tag
            ]
        )
        check(all(b[0] - a[0] == 60 for a, b in zip(rows, rows[1:])), "minute spacing")
        fields.append(Tag(*zip(*rows)))
    return times, depths, fields


def find(times):
    x, y = times
    g = [[b - a for a, b in zip(t, t[1:])] for t in times]
    all_pairs = set()
    n = 0
    for i in range(len(x) - 4):
        a = g[0][i : i + 4]
        if min(a) <= UNIT // 5:
            continue
        lo = bisect_left(y, x[i] - 3 * UNIT)
        hi = min(len(y) - 4, bisect_left(y, x[i] + 3 * UNIT))
        for j in range(lo, hi):
            if all(abs(val - g[1][j + k]) < UNIT // 500 for k, val in enumerate(a)):
                n += 1
                all_pairs.update((i + k, j + k) for k in range(5))
    pools = []
    for i, j in sorted(all_pairs, key=lambda u: (x[u[0]], y[u[1]] - x[u[0]])):
        for seq in pools[::-1]:
            a, b = seq[-1]
            if x[i] - x[a] <= 60 * UNIT and abs((y[j] - y[b]) - (x[i] - x[a])) < UNIT // 50:
                seq.append((i, j))
                break
        else:
            pools.append([(i, j)])
    good = [r for r in pools if len(r) >= 12]
    check((n, len(good), sum(map(len, good))) == (1525, 50, 2050), "stretch inventory")
    return good


def rat(x):
    v = F(x)
    return z3.Q(v.numerator, v.denominator)


def independent_direction(times, depths, runs, whole=False):
    """Incremental solver. No equations at future nodes until that prefix was checked."""
    s = z3.Solver()
    s.set(timeout=90000)
    x, y = times
    prior = None
    active = []
    answers = []
    who = []
    # Positive means the emitter is the wearer of a. Work in metres.
    anchor = z3.Real("reference")
    s.add(-1500 <= anchor, anchor <= 1500)
    for n, r in enumerate(runs):
        keep = z3.Bool(f"keep{n}")
        a = z3.Bool(f"emits_a_{n}")
        who.append(a)
        for k, (i, j) in enumerate(r if whole else r[:12]):
            u = F(y[j], UNIT)
            clock = z3.Real(f"offset{n}_{k}")
            d = z3.Real(f"distance{n}_{k}")
            gap = abs(F(depths[0][i]) - F(depths[1][j]))
            delay = rat(F(1500 * (y[j] - x[i]), UNIT)) + clock
            upper = rat(F(3, 40) * abs(u - 43200))
            s.add(clock - anchor <= upper, anchor - clock <= upper)
            s.add(
                z3.Implies(keep, z3.And(d >= rat(gap), z3.Abs(z3.If(a, delay, -delay) - d) <= 30))
            )
            if prior is not None:
                b, range_before, prev_a, prev_b = prior
                span = F(y[j] - y[prev_b], UNIT)
                travel = rat(3 * (F(x[i] - x[prev_a], UNIT) + F(20001, 20000) * span))
                m = rat(F(3, 40) * span)
                s.add(
                    clock - b <= m,
                    b - clock <= m,
                    d - range_before <= travel,
                    range_before - d <= travel,
                )
            prior = clock, d, i, j
        outcome = []
        for loss in (0, 1):
            budget = z3.PbLe([(z3.Not(t), 1) for t in active], loss) if active else z3.BoolVal(True)
            possible = []
            for sign in (1, -1):
                answer = s.check(budget, keep, a if sign == 1 else z3.Not(a))
                check(answer != z3.unknown, "SMT unresolved " + s.reason_unknown())
                if answer == z3.sat:
                    possible.append(sign)
            check(possible, "inconsistent receiver model")
            outcome.append(sum(possible))
        answers.append(tuple(outcome))
        active.append(keep)
    return answers


def independent_rows(times, series):
    result = []
    for n, data in enumerate(series):
        other = series[1 - n]
        for k in range(3, len(data.time)):
            t = data.time[k]
            have = bisect_right(other.time, t - 65)
            if have < 3 or other.time[have - 1] + 60 <= t - 65:
                continue
            cov = [1.0]
            for tag, end in ((data, k), (other, have)):
                a, b, c = tag.fluke[end - 3 : end]
                mid = sorted((a, b, c))[1]
                cov.extend(z / 10 for z in (a, b, c, mid))
                cov.append(tag.depth[end - 1] / 1000)
                cov.append((tag.depth[end - 1] - tag.depth[end - 2]) / 100)
            for m in (n, 1 - n):
                limits = [bisect_left(times[m], (F(t) - ORIGIN - d) * UNIT) for d in (125, 65, 5)]
                cov.extend([(b - a) / 100 for a, b in zip(limits, limits[1:])])
            truth = int(data.fluke[k] < sorted(data.fluke[k - 3 : k])[1])
            result.append(Case(n, k, t, truth, tuple(cov)))
    return result


def assign(times, runs, rows, answers, delay=0):
    by_index = {(r.tag, r.k): i for i, r in enumerate(rows)}
    first = [min(r.k for r in rows if r.tag == j) for j in (0, 1)]
    grids = [[r.clock for r in rows if r.tag == j] for j in (0, 1)]
    out = []
    for n, seq in enumerate(runs):
        i, j = seq[11]
        release = max(F(times[0][i], UNIT), F(times[1][j], UNIT)) + ORIGIN + 10 + delay
        for k in (0, 1):
            pos = bisect_left(grids[k], release)
            if pos >= len(grids[k]) or F(grids[k][pos]) - release >= 60:
                continue
            target = by_index[k, pos + first[k]]
            roles = tuple(
                "ambiguous" if s == 0 else "emitter" if (s == 1) == (k == 0) else "recipient"
                for s in answers[n]
            )
            out.append((target, (seq[0],), roles))
    check(len({i for i, _, _ in out}) == len(out), "unexpected collision")
    return sorted(out, key=lambda e: rows[e[0]].clock)


def refit(samples):
    """QR solution for each augmented least squares step, no normal equations."""
    out = []
    for tag in (0, 1):
        panel = [row for row in samples if row.tag == tag]
        y = np.array([r.y for r in panel])
        x = np.array([r.cov for r in panel])
        n = x.shape[1]
        beta = np.zeros(n)
        for i, row in enumerate(x):
            if i:
                for _ in range(40):
                    eta = np.sum(x[:i] * beta, axis=1)
                    p = expit(eta)
                    w = np.sqrt(p * (1 - p))
                    design = np.vstack((x[:i] * w[:, None], np.eye(n)))
                    target = np.r_[eta * w + (y[:i] - p) / w, np.zeros(n)]
                    candidate = lstsq(design, target, lapack_driver="gelsy")[0]
                    done = max(abs(candidate - beta)) < 1e-11
                    beta = candidate
                    if done:
                        break
                else:
                    raise ArithmeticError("IRLS")
                gradient = (
                    np.sum(x[:i] * (expit(np.sum(x[:i] * beta, axis=1)) - y[:i])[:, None], axis=0)
                    + beta
                )
                check(max(abs(gradient)) < 1e-7, "QR residual")
            out.append(float(expit(sum(a * b for a, b in zip(row, beta)))))
    return out


def recount(root):
    times, depths, series = read_raw(root)
    runs = find(times)
    print("Independent list matching complete", file=sys.stderr, flush=True)
    directions = independent_direction(times, depths, runs)
    print("Independent SMT complete", file=sys.stderr, flush=True)
    panel = independent_rows(times, series)
    assigned = {delay: assign(times, runs, panel, directions, delay) for delay in (0, 60)}
    p = refit(panel)
    receipt = {}
    for delay, items in assigned.items():
        for j in range(2):
            for role in ("emitter", "recipient"):
                ids = [i for i, _, roles in items if roles[j] == role]
                base = sum((panel[i].y - p[i]) ** 2 for i in ids)
                alt = sum((panel[i].y - (1 - (1 - p[i]) / (1 + p[i]))) ** 2 for i in ids)
                receipt[f"{delay}_{j}_{role}"] = [
                    len(ids),
                    sum(panel[i].y for i in ids),
                    round((base - alt) / len(ids), 9),
                    round(base / len(panel), 9),
                ]
    return panel, assigned, p, receipt


if __name__ == "__main__":
    print(json.dumps(recount(Path(sys.argv[1]))[-1], sort_keys=True, indent=2))
