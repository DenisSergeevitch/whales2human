"""Partial coverage of the T-3747 forecast and a ship stability challenge."""

import csv
import hashlib
import importlib.util
import sys
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT / "flank-yaw"
SHEET = ROOT / "flank-pace/decisions.csv"


def verify(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")


def inputs():
    verify(
        PARENT / "audit.py",
        "2be6561b4bee2316ef80b0c56fca115d5f579f120a5ffd95ecf0a9ef0dd94956",
    )
    verify(
        PARENT / "inputs.sha256",
        "a4afe09a8b4694c33eee2132b6512c61edca43c635b4550a63efd4d9bf4ebf71",
    )
    spec = importlib.util.spec_from_file_location("yaw", PARENT / "audit.py")
    yaw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(yaw)
    verify(SHEET, yaw.SHEET)
    recs = set()
    for line in (PARENT / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        verify(yaw.DATA / name, digest)
        if name.startswith("minutes/"):
            recs.add(Path(name).name.removesuffix(".csv.gz"))
    with SHEET.open() as f:
        return yaw, recs, list(csv.DictReader(f))


def coverage(yaw, cases):
    masks = {
        "none": set(),
        "outside": set(),
        "steady": set(),
        "both": set(),
        "any": set(),
    }
    counts = Counter()
    used = defaultdict(set)
    for c in cases:
        used[c.file].update((c.a, c.b))
    for rec, batch in sorted(yaw.groups(cases, lambda c: c.file[0]).items()):
        tracks = defaultdict(set)
        good = defaultdict(dict)
        for t in yaw.rows(f"whales/{rec}.csv.gz"):
            tracks[t["recording"]].add(t["whale"])
        for t in yaw.rows(f"minutes/{rec}.csv.gz"):
            if t["bearing"] and int(t["clicks"]) >= 12:
                good[t["recording"], int(t["minute"])][t["whale"]] = t
        for c in batch:
            stamp = c.file[1]
            others = tracks[stamp] - {c.a, c.b}
            l, r = (good[stamp, c.m + i] for i in (2, 3))
            common = others & l.keys() & r.keys()
            steady = {i for i in common if abs(yaw.change(l[i], r[i])) <= 4}
            for name, ids in (
                ("any", others),
                ("both", common),
                ("steady", steady),
                ("outside", steady - used[c.file]),
            ):
                if ids:
                    counts[name] += 1
                    masks[name].add(c.file)
            if "--cases" in sys.argv:
                print(
                    "case",
                    *c.file,
                    c.m,
                    c.b,
                    c.a,
                    c.d / 10,
                    sorted(others),
                    [(i, yaw.change(l[i], r[i]) / 10) for i in sorted(common)],
                )
    for name, files in masks.items():
        print(
            name,
            "rows/files/rows in files",
            counts[name],
            len(files),
            sum(c.file in files for c in cases),
        )
    return masks


def contributions(yaw, cases, radius):
    blocks = yaw.groups(cases, lambda c: c.block)
    for batch in blocks.values():
        days = yaw.groups(batch, lambda c: c.file[1][:8])
        for day in days.values():
            n = len(blocks) * len(days) * len(day)
            for file, rows in yaw.groups(day, lambda c: c.file).items():

                def score(rate, rows=rows, n=n):
                    return sum(c.gain(c.d > rate) for c in rows) / n

                gains = [score(rate) for rate in yaw.offsets(rows, radius)]
                yield file, (min(gains), score(0), max(gains))


def upper(values, covered, choice):
    return sum(v[choice if k in covered else 2] for k, v in values.items())


def sensitivity(yaw, cases, masks):
    base = dict(contributions(yaw, cases, 5))
    possible = sum(v[2] for v in base.values())
    differences = [hi - zero for _, zero, hi in base.values() if hi > zero]
    inert = len(base) - len(differences)
    k = len(masks["steady"])
    below = sum(
        comb(inert, k - i)
        for i in range(k + 1)
        for subset in combinations(differences, i)
        if possible - sum(subset) < 0.010
    )
    print("subsets below", below, "of", comb(len(base), k))
    for name in ("steady", "outside"):
        files = masks[name]
        previous = {}
        for radius in range(6):
            limits = dict(contributions(yaw, cases, radius))
            gains = {f: limits[f][2] if f in files else v[2] for f, v in base.items()}
            changes = [f for f, v in gains.items() if v > previous.get(f, v)]
            print(name, radius / 10, f"{sum(gains.values()):+.6f}", changes)
            previous = gains


def forecast(yaw, cases):
    masks = coverage(yaw, cases)
    sensitivity(yaw, cases, masks)
    yaw.show("panel", cases, 5)
    for radius in (4, 5, 20):
        data = dict(contributions(yaw, cases, radius))
        omissions = [
            dict(contributions(yaw, [c for c in cases if c.block != b], radius))
            for b in sorted({c.block for c in cases})
        ]
        for name, files in masks.items():
            hi = upper(data, files, 1)
            worst = upper(data, files, 0)
            deleted = [upper(v, files, 1) for v in omissions]
            left = hi
            extra = []
            for delta, file in sorted(
                ((v[2] - v[1], k) for k, v in data.items() if k not in files),
                reverse=True,
            ):
                if left < 0.010:
                    break
                extra.append(file)
                left -= delta
            print(
                radius / 10,
                name,
                f"zero {hi:+.6f} adverse {worst:+.6f} delete {min(deleted):+.6f} {max(deleted):+.6f}",
                "extra",
                len(extra),
                extra if name == "steady" else "",
            )
        if radius == 5 and "--cases" in sys.argv:
            for file, v in sorted(data.items()):
                print("file", *file, *(f"{x:+.7f}" for x in v))
    for label, subset in [
        (
            "prior opposed or flat",
            [c for c in cases if c.p != c.q and c.prior * (c.q - c.p) <= 0],
        ),
        ("omit VAC", [c for c in cases if not c.file[0].startswith("VAC")]),
        ("omit HAT381", [c for c in cases if c.file[0] != "HAT2018-381"]),
    ]:
        yaw.show(label, subset, 5)
        print(
            "steady zero",
            upper(dict(contributions(yaw, subset, 5)), masks["steady"], 1),
        )


def ships(yaw, recs, issues):
    def group(name):
        return yaw.groups(
            (r for r in yaw.rows(name) if r["recorder"] in recs),
            lambda r: (r["recorder"], r["recording"]),
        )

    nav, audio = group("ships-passed.csv.gz"), group("ships-heard.csv.gz")
    forecasts = {(r["rec"], r["file"]) for r in issues if r["rec"] in recs}
    sites = {r["recorder"]: r for r in yaw.rows("recorders.csv")}
    clocks = {
        r["recorder"]: float(r["clock"]) for r in yaw.rows("ships.csv") if r["clock"]
    }
    moves = list(yaw.rows("moved.csv"))
    files = nav.keys() & audio.keys()
    print(
        "ship files, forecasts, with AIS, audio, both",
        len(files),
        len(forecasts),
        len(forecasts & nav.keys()),
        len(forecasts & audio.keys()),
        len(forecasts & files),
    )
    assert all(
        t[:8] < "20190711" for rec, t in files | forecasts if rec == "VAC2018-510"
    )
    pairs = defaultdict(list)
    for offset in (0, -15, 15):
        flow = Counter()
        for rec, t in sorted(files):
            site = sites[rec]
            for move in sorted(moves, key=lambda m: m["from"]):
                if move["recorder"] == rec and move["from"] <= t:
                    site = site | move
            sound = sorted(audio[rec, t], key=lambda s: float(s["second"]))
            data = yaw.residuals(nav[rec, t], sound, site, clocks[rec] + offset)
            for j in range(int(float(sound[-1]["second"]) // 60)):
                l, r = data[j], data[j + 1]
                flag = yaw.screen(j, l, r)
                flow[flag] += 1
                if flag != "pass":
                    continue
                start = l[0][2] + l[0][3]

                def heard(row, start=start):
                    return yaw.wrap(row[2] + row[3] - start)

                raw = median(map(heard, r)) - median(map(heard, l))
                residual = median(p[3] for p in r) - median(p[3] for p in l)
                pairs[rec, t, j].append((raw, residual))
        print(offset, flow)
    days = defaultdict(Counter)
    for key, vals in sorted(pairs.items()):
        if len(vals) != 3:
            continue
        raw, res = zip(*vals)
        steady = all(abs(x) <= 0.4 for x in raw)
        large = min(res) > 0.4 or max(res) < -0.4
        days[key[1][:8]][steady, large] += 1
        if steady and large or "--cases" in sys.argv:
            print("pair", *key, steady, large, *(f"{a:+.4f}/{b:+.4f}" for a, b in vals))
    total = sum(days.values(), Counter())
    print("steady, large", total, "dates", len(days))
    for day, counts in sorted(days.items()):
        if "--cases" in sys.argv:
            print(day, counts)
    print(
        "witness dates",
        sum(bool(c[True, True]) for c in days.values()),
        "leave one date",
        sorted({total[True, True] - c[True, True] for c in days.values()}),
    )


if __name__ == "__main__":
    yaw, recs, issues = inputs()
    forecast(yaw, yaw.replay(recs, issues))
    ships(yaw, recs, issues)
