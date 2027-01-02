"""T-1943: two reply deadlines, one decision. See plan.md."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import accumulate, pairwise
from math import ceil, inf
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
TAGS = [
    "106b",
    "114b",
    "119a",
    "061b",
    "078a",
    "085a",
    "090a",
    "091b",
    "097a",
    "100b",
    "103a",
    "115b",
    "133a",
]
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def inputs(root):
    pins = {
        f: h
        for h, f in (
            line.split()
            for line in (EXP / "inputs.sha256").read_text().splitlines()
            if "  S" in line
        )
    }
    wear = {r["tag"][-4:]: r for r in read(EXP / "behaviour-labels/deployments.csv")}
    files = {tag: "S06/" + wear[tag]["tag"] + "prh10.mat" for tag in TAGS}
    for path in [TABLE, *files.values()]:
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != pins[path]:
            raise ValueError(path)
    rows = dict(enumerate(read(root / TABLE), 2))
    disputed = set()
    for pair in read(EXP.parent / "tools/coda-pairs.csv"):
        if pair["table"] == "S19A":
            i, j = int(pair["line"]), int(pair["other_line"])
            if rows[i]["Focal"] == rows[j]["Focal"] == "1.0":
                disputed.update((i, j))
    for tag in TAGS:
        calls = [call(i, r) for i, r in rows.items() if r["Tag"] == "sw" + tag]
        data = loadmat(root / files[tag], variable_names=["M", "p", "fs"], squeeze_me=True)
        assert data["fs"] == 10
        on = max(5, int(wear[tag]["on_whale_s"]))
        off = min(int(wear[tag]["off_whale_s"]), len(data["M"]) / 10, len(data["p"]) / 10)
        yield tag, sorted(calls, key=lambda a: (a.start, a.line)), disputed, data, on, off


def call(line, r):
    start, n = float(r["TsTo"]), int(r["nClicks"])
    gaps = []
    for k in range(1, n):
        gap = float(r.get(f"ICI{k}") or 0)
        if gap <= 0:
            break
        gaps.append(gap)
    return SimpleNamespace(
        line=line,
        start=start,
        end=start + sum(gaps),
        bout=r["Bout"],
        rec=r["REC"],
        own=r["Focal"] == "1.0",
        role=r["Whale"],
        valid=n >= 2
        and len(gaps) == n - 1
        and min(gaps) >= 0.015
        and r["Whale"]
        and r["Focal"] in ("0.0", "1.0"),
        clicks=list(accumulate(gaps, initial=start)),
    )


def clocks(a, calls):
    prior = [c for c in calls if a.start - 60 <= c.start < a.start]
    if (
        any(not c.valid or c.bout != a.bout for c in prior + [a])
        or any(c.end >= a.start for c in prior)
        or len({c.start for c in prior}) < len(prior)
        or sum(c.start == a.start for c in calls) != 1
    ):
        return "prefix"
    own = [c.end for c in prior if c.own]
    others = [c for c in prior if not c.own]
    if len(own) < 2 or not others:
        return "history"
    role = others[-1].role
    gaps = [
        y.start - x.end
        for x, y in pairwise(prior)
        if x.own and not y.own and y.role == role and y.start > x.end
    ]
    if len(gaps) < 2:
        return "exchanges"
    r, h = sum(gaps[-2:]) / 2, (a.end - own[-2]) / 4
    if not (own[-2] < own[-1] < a.end and 0 < r <= 10 and 0 < h <= 10):
        return "range"
    b = sum(c.role == role for c in others)
    return role, r, h, [len(own), b, len(others) - b, r, h, a.end - a.start]


def audit(a, calls, role, cutoff, t, disputed):
    prefix = [c for c in calls if a.start - 60 <= c.start <= t]
    clicks = sorted((x, c.line) for c in prefix for x in c.clicks if x <= t)
    shared = any(y - x <= 0.001 and i != j for (x, i), (y, j) in pairwise(clicks))
    window = [c for c in prefix if a.start <= c.start <= cutoff and c != a]
    return {
        "shared": shared,
        "disputed": any(c.line in disputed for c in prefix),
        "edge": not any(c.rec == a.rec and c.start > cutoff for c in calls),
        "repeat": any(c.own for c in window),
        "third": any(not c.own and (c.role != role or c.bout != a.bout) for c in window),
        "unfinished": any(
            not c.own and c.role == role and c.bout == a.bout and c.end > cutoff for c in window
        ),
    }


def angle(m):
    x, y = m[:10].mean(0), m[-10:].mean(0)
    if not np.linalg.norm(x) or not np.linalg.norm(y):
        return np.nan
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(x, y)), x @ y))


def opportunities(tag, calls, disputed, data, on, off, shift, counts):
    m, p = data["M"], data["p"]
    for a in calls:
        if not a.own:
            continue
        clock = clocks(a, calls)
        if isinstance(clock, str):
            counts[clock] += 1
            continue
        role, r, h, features = clock
        t = a.end + max(r, h)
        starts = [
            c.start
            for c in calls
            if not c.own and c.role == role and c.bout == a.bout and c.start >= a.start
        ]
        seen = [x for x in starts if x <= t]
        first = min(seen, default=inf)
        deadlines = [a.end + r, a.end + h, a.end + 3]
        flags = [first > d for d in deadlines]
        for d, flag in zip(deadlines[:2], flags):
            assert flag == (min(starts, default=inf) > d)
            assert (min(first, t) > d) == (flag and d < t)

        i = ceil(10 * (t + shift))
        if (
            a.start - 60 + shift < on
            or t + shift > off
            or not np.isfinite(m[i - 300 : i]).all()
            or not np.isfinite(p[i - 300 : i]).all()
        ):
            counts["wear/history"] += 1
            continue
        if np.min(p[ceil(10 * (a.start + shift)) : i]) < 5:
            counts["shallow"] += 1
            continue
        turns = [angle(m[j - 100 : j]) for j in (i, i - 200, i - 100)]
        if not np.isfinite(turns).all():
            counts["angle"] += 1
            continue
        if (
            t + shift + 10 > off
            or not np.isfinite(p[i : i + 100]).all()
            or not np.isfinite(y := angle(m[i : i + 100]))
            or not np.isfinite(m[i : i + 100]).all()
        ):
            counts["follow-up " + str(flags[:2])] += 1
            continue
        x = [
            [turns[k], p[j - 100 : j].mean(), p[j - 1] - p[j - 100], *features]
            for k, j in enumerate((i, i - 200))
        ]
        yield SimpleNamespace(
            tag=tag,
            line=a.line,
            bout=a.bout,
            x=x,
            y=[y, turns[2]],
            lead_margin=a.start - t + 10,
            r=r,
            h=h,
            flags=flags,
            delay=first - a.end,
            **audit(a, calls, role, deadlines[0], t, disputed),
        )


def forecast(rows, lead):
    x = np.array([a.x[lead] for a in rows])
    y = np.array([a.y[lead] for a in rows])
    tags = np.array([a.tag for a in rows])
    pred = np.empty(len(y))
    for tag in sorted(set(tags)):
        train = tags != tag
        mu, sd = x[train].mean(0), x[train].std(0)
        z = (x - mu) / np.where(sd == 0, 1, sd)
        u = z[train]
        avg = y[train].mean()
        beta = np.linalg.solve(u.T @ u + 10 * np.eye(u.shape[1]), u.T @ (y[train] - avg))
        pred[~train] = avg + z[~train] @ beta
    groups = defaultdict(list)
    for i, a in enumerate(rows):
        groups[a.tag, a.bout].append(i)
    decoy = np.empty(len(rows))
    for ids in groups.values():
        for j, i in enumerate(ids):
            decoy[i] = rows[ids[j - 1]].flags[0]
    flags = np.array([a.flags for a in rows])
    loss = (
        y[:, None]
        - pred[:, None]
        - 5 * np.column_stack([np.zeros(len(y)), flags[:, :2], decoy, flags[:, 2]])
    ) ** 2
    return loss, pred


def report(rows, shift):
    print("shift", shift, "n", len(rows), "dates", len({a.tag for a in rows}))
    print(
        "tag-bouts",
        len({(a.tag, a.bout) for a in rows}),
        "minimum lead gap (s)",
        round(min(a.lead_margin for a in rows), 4),
    )
    print("date n R-only H-only both-miss | X R H decoy (deg²)")
    for lead in (0, 1):
        loss, pred = forecast(rows, lead)
        clean = [not (a.shared or a.disputed or a.tag == "061b") for a in rows]
        fixed = [max(a.r, a.h) >= 3 for a in rows]
        subsets = {"all": [True] * len(rows)}
        if not lead and not shift:
            subsets.update(clean=clean, fixed=fixed)
        if lead and not shift:  # post hoc: keep only genuinely pre-call lead outcomes
            subsets["before_start"] = [a.lead_margin >= 0 for a in rows]
        for label, keep in subsets.items():
            days = []
            for tag in TAGS:
                ids = [i for i, a in enumerate(rows) if a.tag == tag and keep[i]]
                if not ids:
                    continue
                days.append(loss[ids].mean(0))
                if not lead and not shift and label == "all":
                    cases = Counter(tuple(rows[i].flags[:2]) for i in ids)
                    print(
                        tag,
                        len(ids),
                        cases[1, 0],
                        cases[0, 1],
                        cases[1, 1],
                        np.round(days[-1][:4], 4),
                    )
            if label == "clean":
                print(
                    "clean disagreements",
                    [a.line for a, k in zip(rows, keep) if k and a.flags[0] != a.flags[1]],
                )
            diff = np.array([v[2] - v[1] for v in days])
            omit = (diff.sum() - diff) / (len(days) - 1)
            print(
                "lead" if lead else "future",
                label,
                sum(keep),
                len(days),
                np.round(np.mean(days, 0)[: 5 if label == "fixed" else 4], 5),
                "omit",
                round(min(omit), 4),
                round(max(omit), 4),
            )
        if not lead and not shift:
            for i, a in enumerate(rows):
                if a.flags[0] != a.flags[1]:
                    print("case", a.tag, a.line, *np.round([a.r, a.h, a.delay, pred[i], a.y[0]], 4))
    if not shift:
        print("R miss at REC edge (CSV lines)", [a.line for a in rows if a.flags[0] and a.edge])
        print("lead overlaps (CSV lines)", [a.line for a in rows if a.lead_margin < 0])
    for miss in [True, False]:
        group = [a for a in rows if a.flags[0] == miss]
        print(
            "any warning",
            sum(a.shared or a.edge or a.repeat or a.third or a.disputed for a in group),
        )
        print(
            "R miss",
            miss,
            len(group),
            {
                k: sum(getattr(a, k) for a in group)
                for k in ("shared", "disputed", "edge", "repeat", "third", "unfinished")
            },
        )


if __name__ == "__main__":
    runs = {s: ([], Counter()) for s in (0, -0.5, 0.5)}
    for view in inputs(Path(sys.argv[1])):
        for shift, (rows, counts) in runs.items():
            rows.extend(opportunities(*view, shift, counts))
    for shift, (rows, counts) in runs.items():
        print(counts)
        keys = {(a.tag, a.line) for a in rows}
        base = {(a.tag, a.line) for a in runs[0][0]}
        print("removed / added", len(base - keys), len(keys - base))
        report(rows, shift)
