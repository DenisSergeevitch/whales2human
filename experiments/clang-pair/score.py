"""One forecast per recording. Run with the directory of T-2986 Parquet files."""

import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"
GRID = np.arange(-1800, 1800, 10)


def verify(folder):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = (folder if name.endswith(".parquet") else HERE) / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Digest mismatch: {name}")


def read(kind, year):
    with gzip.open(DATA / kind / f"{year}.csv.gz", "rt") as f:
        return list(csv.DictReader(f))


def distance(a, b):
    return abs((a - b + 1800) % 3600 - 1800)


def marks(folder, year, names):
    # Apply the published gates to decimal-valued export fields.
    rows = duckdb.execute(
        """
        SELECT recording, second::DOUBLE, round(bearing::DOUBLE * 10)::INT, echo
        FROM read_parquet(?) WHERE recording IN (SELECT unnest(?))
          AND round(loud::DOUBLE, 1)>11.8 AND round(alike::DOUBLE, 2)>0.4
          AND abs(sqrt(round(x::DOUBLE, 3)**2 + round(y::DOUBLE, 3)**2
                       + round(up::DOUBLE, 3)**2)-1)<0.12
        ORDER BY recording, second, bearing, echo
    """,
        [str(folder / f"{year}.parquet"), list(names)],
    ).fetchall()
    out = defaultdict(list)
    for name, t, a, echo in rows:
        out[name].append((t, a, echo))
    return out


def thin(times):
    kept = []
    for t in times:
        if not kept or t - kept[-1] >= 0.2:
            kept.append(t)
    return np.array(kept)


def qualify(times, angles, caller, end):
    mask = (times >= end - 30) & (times < end) & (distance(angles, caller) > 150)
    t, a = times[mask], angles[mask]
    count = (distance(a[:, None], GRID) < 60).sum(axis=0)
    centres = []
    while count.max() >= 30:
        c = int(GRID[count.argmax()])
        count[distance(GRID, c) < 130] = 0
        kept = thin(t[distance(a, c) < 60])
        gaps = np.diff(kept)
        if (
            len(kept) >= 30
            and sum((gaps > 0.25) & (gaps < 1.6)) >= 20
            and kept[-2] >= end - 3
            and distance(c, caller) >= 300
        ):
            centres.append((c, len(kept)))
    return centres


def signs(pair, counts):
    def sign(n, passed):
        difference = 10 * n - passed
        return "+" if difference >= 10 else "-" if difference <= -10 else "."

    return "".join(sign(n, past) for (_, past), n in zip(pair, counts))


def forecast(rows, t, caller, losses):
    times, angles, echoes = np.asarray(rows, dtype=float).reshape(-1, 3).T
    cutoff = t - 10.1
    centres = qualify(times, angles, caller, cutoff)
    # Discard the tail, then insert a mark on every degree precisely at cutoff.
    pre = times < cutoff
    assert centres == qualify(times[pre], angles[pre], caller, cutoff)
    assert centres == qualify(
        np.r_[times[pre], np.full(360, cutoff)], np.r_[angles[pre], GRID], caller, cutoff
    )
    if len(centres) < 2:
        losses[f"{len(centres)} direction"] += 1
        return
    other = next((p for p in centres if distance(centres[0][0], p[0]) >= 300), None)
    if other is None:
        losses["too close"] += 1
        return
    pair = sorted([centres[0], other], key=lambda v: v[1])
    if pair[0][1] == pair[1][1]:
        losses["tied"] += 1
        return

    def window(start, omit=False):
        gate = (times >= start) & (times < start + 3)
        if omit:
            gate &= echoes == 0
        return [thin(times[gate & (distance(angles, c) < 60)]) for c, _ in pair]

    def count(start, omit=False):
        return list(map(len, window(start, omit)))

    start = t + 0.6
    counts = [count(start + s) for s in (-10, -5, 0)]
    early, sham, hit = [signs(pair, x) for x in counts]
    challenges = {}
    for key, offset in [("earlier", -0.05), ("later", 0.05), ("no_echo", 0)]:
        challenges[key] = [
            signs(pair, count(start + offset + s, key == "no_echo")) for s in (-5, 0)
        ]
    b, c = window(start)
    reduced = [sum(x >= start + 0.5) for x in (b, c)]
    challenges["both_loss"] = [sham, signs(pair, reduced)]
    challenges["C_loss"] = [sham, signs(pair, [len(b), reduced[1]])]
    return {
        "company": len(centres),
        "pair": pair,
        "recent": count(t - 3.1),
        "counts": counts,
        "early": early,
        "sham": sham,
        "hit": hit,
        "challenges": challenges,
    }


def census(folder):
    with (DATA / "days.csv").open() as f:
        days = {(r["recorder"], r["day"]): r["kind"] for r in csv.DictReader(f)}
    cases = []
    for year in ("2022", "2023", "2024"):
        rec = {r["recording"]: r for r in read("recordings", year)}
        slow = read("slow", year)
        first = {}
        for r in sorted(slow, key=lambda x: float(x["begin"])):
            first.setdefault(r["recording"], r)
        data = marks(folder, year, first)
        lost = Counter()
        for name, r in sorted(first.items()):
            t = float(r["begin"])
            caller = round(10 * float(r["bearing"]))
            kind = days.get((year, name[:8]), "")
            if float(rec[name]["fit"] or 0) < 70:
                lost["fit"] += 1
            elif kind == "other":
                lost["other"] += 1
            elif t < 40.1 or t + 3.6 > float(rec[name]["seconds"]):
                lost["edge"] += 1
            elif item := forecast(data[name], t, caller, lost):
                day = date.fromisoformat(name[:8])
                week = day - timedelta(days=day.weekday())
                cases.append(
                    dict(
                        year=year,
                        name=name,
                        day=day,
                        week=week,
                        kind=kind,
                        t=t,
                        caller=caller,
                        **item,
                    )
                )
        print(
            year,
            len(slow),
            "rows",
            len(first),
            "first",
            dict(lost),
            len(first) - sum(lost.values()),
            "scored",
        )
    return cases


def counts(cases):
    return [sum(r[key] == "+-" for r in cases) for key in ("early", "sham", "hit")]


def report(cases):
    groups = defaultdict(list)
    for r in cases:
        b, c = r["pair"]
        groups[r["year"], b[1] // 10, c[1] // 10, min(3, r["company"])].append(r["hit"])
    expected = sum(
        sum(x[0] == "+" for x in g) * sum(x[1] == "-" for x in g) / len(g) for g in groups.values()
    )
    print(
        "Pairs, dates, weeks:",
        len(cases),
        len({r["day"] for r in cases}),
        len({r["week"] for r in cases}),
    )
    print(
        "Independent expected",
        round(expected, 5),
        "in",
        len(groups),
        "strata, pairs with another partner",
        sum(len(g) for g in groups.values() if len(g) > 1),
    )
    for label, rows in (
        [("all", cases)]
        + [(y, [r for r in cases if r["year"] == y]) for y in ("2022", "2023", "2024")]
        + [
            ("sperm", [r for r in cases if r["kind"] == "sperm"]),
            ("recent", [r for r in cases if min(r["recent"]) >= 2]),
        ]
    ):
        print(label, len(rows), "hits at -10 -5 0", *counts(rows))
    for key in ("early", "sham", "hit"):
        print(key, dict(sorted(Counter(r[key] for r in cases).items())))
    if not cases:
        return
    for key in cases[0]["challenges"]:
        pairs = [(r["hit"] == "+-", r["challenges"][key][1] == "+-") for r in cases]
        print(
            key,
            "sham real",
            *[sum(r["challenges"][key][i] == "+-" for r in cases) for i in range(2)],
            "created lost",
            pairs.count((False, True)),
            pairs.count((True, False)),
        )
    weekly = defaultdict(list)
    for r in cases:
        weekly[r["week"]].append(r)
    table = np.array([[len(g), *counts(g)] for _, g in sorted(weekly.items())])
    if len(table) > 1:

        def score(t):
            return (t[..., 3] - t[..., 2]) / t[..., 0]

        idx = np.random.default_rng(2748).integers(len(table), size=(10000, len(table)))
        loo = score(table.sum(0) - table)
        print(
            "Difference, interval, leave-one-week range",
            np.round(
                [
                    score(table.sum(0)),
                    *np.percentile(score(table[idx].sum(1)), [2.5, 97.5]),
                    min(loo),
                    max(loo),
                ],
                6,
            ),
        )
    print("Week n -10 -5 0")
    for w, row in zip(sorted(weekly), table):
        print(w, *row)
    print("Season recording onset A company B:past C:past recent -10 -5 0 signs(-10,-5,0)")
    for r in cases:
        print(
            r["year"],
            r["name"],
            r["t"],
            r["caller"] / 10,
            r["company"],
            *(f"{a // 10}:{n}" for a, n in r["pair"]),
            *(f"{b}/{c}" for b, c in [r["recent"], *r["counts"]]),
            r["early"],
            r["sham"],
            r["hit"],
        )


if __name__ == "__main__":
    source = Path(sys.argv[1])
    verify(source)
    report(census(source))
