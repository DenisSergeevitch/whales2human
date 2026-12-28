"""Sensitivity of already issued forecasts. Degrees, except integer tenths for stress."""

import csv
import gzip
import hashlib
import math
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"
SHEET = "be046faf619503736b839de20c114e9aab3fe2cd0d48ebe763e981f2455c0ec5"


def verify(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong version of {path.name}")


def rows(name):
    path = DATA / name
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as f:
        yield from csv.DictReader(f)


def groups(items, key):
    out = defaultdict(list)
    for x in items:
        out[key(x)].append(x)
    return out


def wrap(x):
    return (x + 180) % 360 - 180


def residuals(nav, sound, site, clock):
    """Project onto the T-3158 horizontal axes, then remove vessel motion."""
    tilt, az = (math.radians(float(site[k])) for k in ("lean", "toward"))
    u = math.sin(tilt) * math.cos(az)
    v = math.sin(tilt) * math.sin(az)
    w = math.cos(tilt)
    delay = (
        0.4 * max(30, float(nav[0]["length"])) / max(2, 0.514 * float(nav[0]["knots"]))
    )
    pos = {float(p["second"]): (float(p["east"]), float(p["north"])) for p in nav}
    times = sorted(pos)
    minutes = defaultdict(list)
    for row in sound:
        t = float(row["second"])
        q = t - clock - delay
        i = bisect_right(times, q)
        if float(row["agree"]) <= 0.65 or not 0 < i < len(times):
            continue
        a, b = times[i - 1 : i + 1]
        if b - a > 180:
            continue
        e, n = (l + (r - l) * (q - a) / (b - a) for l, r in zip(pos[a], pos[b]))
        predicted = math.degrees(math.atan2(e, n))
        x, y, z = (float(row[k]) for k in ("x", "y", "up"))
        heard = math.degrees(math.atan2(w * y - v * z, x - u * (u * x + v * y + w * z)))
        err = wrap(heard - float(site["north"]) - predicted)
        minutes[int(t // 60)].append((t, math.hypot(e, n), predicted, err))
    return minutes


def screen(j, left, right):
    if min(len(left), len(right)) < 8:
        return "coverage"
    both = left + right
    for m, samples in enumerate((left, right), j):
        if samples[0][0] > 60 * m + 10 or samples[-1][0] < 60 * m + 50:
            return "coverage"
    if any(b[0] - a[0] > 15 for a, b in pairwise(both)):
        return "coverage"
    if min(p[1] for p in both) < 3000:
        return "near"
    angles = [wrap(p[2] - both[0][2]) for p in both]
    if max(angles) - min(angles) > 5:
        return "sweep"
    if max(abs(p[3]) for p in both) > 15:
        return "off"
    return "pass"


def ships(recs, issues, cases):
    sites = {r["recorder"]: r for r in rows("recorders.csv")}
    clocks = {r["recorder"]: float(r["clock"]) for r in rows("ships.csv") if r["clock"]}
    moves = list(rows("moved.csv"))

    def panel(name):
        return groups(
            (r for r in rows(name) if r["recorder"] in recs),
            lambda r: (r["recorder"], r["recording"]),
        )

    nav, audio = panel("ships-passed.csv.gz"), panel("ships-heard.csv.gz")
    forecasts = {(r["rec"], r["file"]) for r in issues if r["rec"] in recs}
    print(
        "ship files AIS / sound / both",
        len(nav),
        len(audio),
        len(nav.keys() & audio.keys()),
    )
    print(
        "forecast files / with AIS / with sound",
        len(forecasts),
        len(forecasts & nav.keys()),
        len(forecasts & audio.keys()),
    )
    match = defaultdict(list)
    for offset in (0, -15, 15):
        counts, largest, accepted = Counter(), {}, {}
        for file in sorted(nav.keys() & audio.keys()):
            rec, stamp = file
            site = sites[rec]
            for move in moves:
                if move["recorder"] == rec and move["from"] <= stamp:
                    site = site | move
            sound = sorted(audio[file], key=lambda r: float(r["second"]))
            data = residuals(nav[file], sound, site, clocks[rec] + offset)
            for j in range(int(float(sound[-1]["second"]) // 60)):
                l, r = data[j], data[j + 1]
                flag = screen(j, l, r)
                counts[flag] += 1
                if flag == "pass":
                    delta = median(p[3] for p in r) - median(p[3] for p in l)
                    accepted[file, j] = delta
                    largest[file] = max(largest.get(file, 0), abs(delta))
        if offset == 0 and "--cases" in sys.argv:
            for (file, j), delta in accepted.items():
                print("reference", *file, j, f"{delta:+.6f}")
        for c in cases:
            if all((c.file, j) in accepted for j in range(c.m - 1, c.m + 3)):
                match[c].append(c.d / 10 - accepted[c.file, c.m + 2])
        for rec in ["all"] + sorted(recs):
            sample = sorted(
                d for (k, _), d in largest.items() if k == rec or rec == "all"
            )
            days = {t[:8] for k, t in largest if k == rec or rec == "all"}
            p90 = sample[math.ceil(0.9 * len(sample)) - 1] if sample else math.nan
            print(
                "clock",
                offset,
                rec,
                "files",
                len(sample),
                "dates",
                len(days),
                f"p90 {p90:.4f}",
            )
            if rec == "all" and offset == 0:
                radius = (
                    math.ceil(10 * p90)
                    if len(sample) >= 10 and len(days) >= 5
                    else None
                )
        print("pairs", sum(counts.values()), dict(counts))
    print("direct all clocks", sum(len(v) == 3 for v in match.values()))
    for c, values in match.items():
        print(
            c,
            values,
            "resolved"
            if len(values) == 3 and min(values) * max(values) > 0
            else "abstain",
        )
    return radius


@dataclass(frozen=True)
class Case:
    file: tuple
    block: str
    m: int
    b: str
    a: str
    d: int
    prior: int
    p: float
    q: float
    rotated: float
    reverse: float

    def gain(self, sign):
        return (self.p - sign) ** 2 - (self.q - sign) ** 2


def change(left, right):
    return (
        round(10 * float(right["bearing"])) - round(10 * float(left["bearing"])) + 1800
    ) % 3600 - 1800


def forecast(b, a):
    def clip(x):
        return min(1, max(-1, x))

    def pace(history):
        l, r = (round(1000 * float(x["interval"])) for x in history)
        return clip(math.log(l / r) / math.log(1.10))

    angle = change(b[1], a[1]) / 10
    sign = 1 if angle > 0 else -1
    own = change(*b)
    p = (
        0.5
        + 0.2 * clip(own / 20)
        + 0.1 * clip(change(*a) / 20) * math.cos(math.radians(angle))
    )
    vote = 0.1 * sign * pace(a)
    return own, (p, p + vote, p + 0.1 * sign * pace(b), p - vote)


def replay(recs, issues):
    cases, flow, lost = [], Counter(), Counter()
    for rec, batch in groups(issues, lambda r: r["rec"]).items():
        if rec not in recs:
            flow["outside"] += len(batch)
            continue
        first = {
            (r["recording"], r["whale"]): int(r["first"])
            for r in rows(f"whales/{rec}.csv.gz")
        }
        data = {
            (r["recording"], r["whale"], int(r["minute"])): r
            for r in rows(f"minutes/{rec}.csv.gz")
        }
        for row in batch:
            t, m, b = row["file"], int(row["m"]), row["B"]
            if bool(row["plus"]) == bool(row["minus"]):
                flow["sides"] += 1
                continue
            a = row["plus"] or row["minus"]
            if max(first[t, b], first[t, a]) > 60 * (m + 1) - 150:
                flow["early"] += 1
                continue
            prior, probs = forecast(
                *[[data[t, k, j] for j in (m - 1, m)] for k in (b, a)]
            )
            p, q, rot, rev = (
                float(row[k]) for k in ("motion", "cue", "rotated", "reverse")
            )
            assert max(abs(l - r) for l, r in zip(probs, (p, q, rot, rev))) < 1e-10
            later = [data.get((t, b, j)) for j in (m + 2, m + 3)]
            if not all(r and r["bearing"] for r in later):
                flag = "missing"
            elif min(int(r["clicks"]) for r in later) < 12:
                flag = "sparse"
            elif (d := change(*later)) in (0, -1800):
                flag = "tie"
            else:
                assert int(row["y"]) == int(d > 0) and abs(d) < 1680
                flag = "score"
                cases.append(
                    Case((rec, t), row["block"], m, b, a, d, prior, p, q, rot, rev)
                )
            assert (flag == "score") == (row["y"] in ("0", "1"))
            flow[flag] += 1
            lost[(q > p) - (q < p), flag] += 1
    print("sheet", len(issues), dict(flow), sorted(lost.items()))
    return cases


def offsets(batch, radius):
    if not radius:
        return [0]
    cuts = sorted({-radius, radius} | {c.d for c in batch if abs(c.d) < radius})
    return [(a + b) / 2 for a, b in pairwise(cuts)]


def bounds(cases, radius, variable=False, witness=False):
    """All forecasts sharing a file share its rate and its date weight."""
    ranges = []
    for block in groups(cases, lambda c: c.block).values():
        days = []
        for day in groups(block, lambda c: c.file[1][:8]).values():
            low = high = 0
            for key, batch in groups(
                day, lambda c: (c.file, c.m if variable else None)
            ).items():
                choices = [
                    (sum(c.gain(c.d > r) for c in batch), r)
                    for r in offsets(batch, radius)
                ]
                low += min(choices)[0]
                value, r = max(choices)
                high += value
                if witness and any((c.d > 0) != (c.d > r) for c in batch):
                    print(
                        "witness",
                        key[0],
                        r / 10,
                        "deg/min",
                        [(c.m, c.b, c.d / 10) for c in batch],
                    )
            days.append((low / len(day), high / len(day)))
        ranges.append(tuple(map(mean, zip(*days))))
    lo, hi = map(mean, zip(*ranges))
    return lo, hi, [p[1] for p in ranges]


def score(cases, attr):
    def loss(c):
        return (getattr(c, attr) - (c.d > 0)) ** 2

    return mean(
        mean(
            mean(map(loss, day))
            for day in groups(block, lambda c: c.file[1][:8]).values()
        )
        for block in groups(cases, lambda c: c.block).values()
    )


def show(name, cases, r):
    if not cases:
        print(name, "empty")
        return
    lo, hi, blocks = bounds(cases, r)
    omit = (
        [(sum(blocks) - x) / (len(blocks) - 1) for x in blocks]
        if len(blocks) > 1
        else [math.nan]
    )
    print(
        name,
        len(cases),
        "files",
        len({c.file for c in cases}),
        "days",
        len({c.file[1][:8] for c in cases}),
        "blocks",
        len(blocks),
        "loss p q rotated reverse",
        *(f"{score(cases, k):.6f}" for k in ("p", "q", "rotated", "reverse")),
        f"gain {score(cases, 'p') - score(cases, 'q'):+.6f} attainable {lo:+.6f} {hi:+.6f}",
        f"delete high {min(omit):+.6f} {max(omit):+.6f}" if len(blocks) > 1 else "",
    )


def stress(cases, r):
    pairs = [
        g
        for g in groups(
            cases, lambda c: (c.file, c.m, tuple(sorted([c.a, c.b])))
        ).values()
        if len(g) == 2
    ]
    show("all", cases, r)
    show("both directions", [c for g in pairs for c in g], r)
    show(
        "not aligned",
        [c for c in cases if c.p != c.q and c.prior * (c.q - c.p) <= 0],
        r,
    )
    for key in ("VAC", "HAT2018-381"):
        show("without " + key, [c for c in cases if not c.file[0].startswith(key)], r)
    print("pairs", len(pairs))
    crossing = next((i for i in range(101) if bounds(cases, i)[1] >= 0.01), None)
    print("first radius in tenths", crossing)
    for radius in (0, crossing):
        if radius is not None:
            _, _, gains = bounds(cases, radius)
            deleted = (
                [(sum(gains) - x) / (len(gains) - 1) for x in gains]
                if len(gains) > 1
                else []
            )
            if deleted:
                print(
                    f"delete one block R {radius / 10} upper {min(deleted):+.6f} {max(deleted):+.6f}"
                )

    for radius in sorted(
        {0, 1, 10, r} | ({crossing, crossing - 1} if crossing else set())
    ):
        lo, hi, _ = bounds(cases, radius, witness=radius == crossing)
        patterns = [len(offsets(g, radius)) for g in pairs]
        print(
            f"R {radius / 10:.1f} gain {lo:+.6f} {hi:+.6f} reversible",
            sum(abs(c.d) < radius for c in cases),
            "pairs changing",
            sum(n > 1 for n in patterns),
            "both individually reversible",
            sum(max(abs(c.d) for c in pair) < radius for pair in pairs),
            "patterns",
            sum(patterns),
            "with slack",
            sum(abs(c.d) < radius + 20 for c in cases),
        )
    lo, hi, _ = bounds(cases, r, True)
    print(f"by minute {lo:+.6f} {hi:+.6f}")


def main():
    path = Path(sys.argv[1]).resolve()
    verify(path, SHEET)
    recs = set()
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        verify(DATA / name, digest)
        if name.startswith("minutes/"):
            recs.add(Path(name).name.removesuffix(".csv.gz"))
    issues = list(rows(path))
    cases = replay(recs, issues)
    radius = ships(recs, issues, cases)
    if radius is None:
        print("Insufficient reference coverage")
        return
    stress(cases, radius)
    if "--cases" in sys.argv:
        for day, batch in sorted(groups(cases, lambda c: c.file[1][:8]).items()):
            show(day, batch, radius)
            for c in batch:
                print(
                    *c.file,
                    c.block,
                    c.m,
                    c.b,
                    c.a,
                    c.d / 10,
                    c.p,
                    c.q,
                    "errors",
                    round((c.p - (c.d > 0)) ** 2, 6),
                    round((c.q - (c.d > 0)) ** 2, 6),
                )


if __name__ == "__main__":
    main()
