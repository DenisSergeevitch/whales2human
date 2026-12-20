"""Exact sample-grid audit of the auxiliary four-pulse matches, and wider search for packet 78."""

import csv
import sys
from collections import Counter, defaultdict
from math import cos, radians
from pathlib import Path

import bearing
import blind
import numpy as np
import paired
import predict
import prepare
import prior
import tetra
from signals import HERE, verify

FS = tetra.RATE
WINDOW = bearing.WINDOW


def exact(ticks, other, shift, radius):
    """Return companion endpoints. Delays within the band, slope ≤15 ms/s, residuals ≤2 ms."""
    out = set()
    x = [4 * t - sum(ticks) for t in ticks]
    den = sum(v * v for v in x)
    for h in other:
        if abs(h.end.locator - ticks[-1] - shift) > radius:
            continue
        lag = [m.locator - t - shift for m, t in zip(h.marks, ticks)]
        if max(map(abs, lag)) > radius:
            continue
        y = [4 * v - sum(lag) for v in lag]
        num = sum(u * v for u, v in zip(x, y))
        if 1000 * abs(num) <= 15 * den and all(abs(v * den - u * num) <= 4 * 200 * den for u, v in zip(x, y)):
            out.add(h.end.locator)
    return out


def auxiliary(path, stop=None):
    rec = tetra.read(path, path.name[:10], path.stem, 0.40, stop)
    return predict.histories(rec, predict.BUOY, Counter(), prior.TOL)


def difference(h, other, shift, radius):
    old = paired.lookup(h, shift / FS, other, [t.end.time for t in other], radius / FS)
    old = {k.end.locator for k, _, _ in old}
    new = exact(tuple(m.locator for m in h.marks), other, shift, radius)
    return old ^ new


def recount(root, out, view):
    tables = defaultdict(list)
    with (out / f"prior-{view}.csv").open() as f:
        for r in csv.DictReader(f):
            if r["n"] == "4" and r["reason"] == "tested":
                tables[r["file"]].append(r)
    limits = {k: int(s) * 100 for k, s in map(str.split, (HERE / "limits.txt").read_text().splitlines())}
    companions = {p.name[:-6]: p for p, _, _ in tetra.slices(root, "test", view == "B")}
    counts = Counter()
    for p, day, enc in tetra.slices(root, "test", view == "C"):
        key = p.name[:-6]
        if key not in companions:
            continue
        secondary = companions[key]
        rec = tetra.read(p, day, enc, 0.40)
        active = {c.b.end.locator: c for c in prior.opportunities(rec)}
        buffers = {}
        for r in tables.pop(p.name, []):
            t = int(r["block_end"])
            if t not in buffers:
                buffers[t] = auxiliary(secondary, t / FS)
            h = active[int(r["b"].split()[-1])].b
            ticks = [m.locator for m in h.marks]
            assert ticks == list(map(int, r["b"].split()))
            shift = int(r["shift"])
            counts["shifted" if shift else "real"] += 1
            if diff := difference(h, buffers[t], shift, int(r["gate_ms"]) * 100):
                print("check endpoints", p.name, ticks[-1], shift, sorted(diff))
                counts["changed"] += 1
        if view == "B" and active:
            other = auxiliary(secondary)
            for c in next(predict.evaluate(rec))[1]:
                if c.status == "scored":
                    counts["earlier B"] += 1
                    for h in (c.a, c.b):
                        if diff := difference(h, other, 0, limits[key]):
                            print("check earlier endpoints", p.name, h.end.locator, sorted(diff))
                            counts["earlier changed"] += 1
    assert not tables
    print(view, "auxiliary", dict(counts), "changed", counts["changed"] + counts["earlier changed"])


def paths(files, receiver, ticks, radius, end):
    assert ticks[-1] + radius + 28 + blind.PAD < end and ticks[0] - radius - 28 >= blind.PAD
    data = [blind.source(files[r])[:, :end] for r in ("B", receiver)]
    model = blind.Find(*data, set(ticks), radius)
    result = model.paths(ticks, 0)
    model.clear()
    if result.reason == "crowded":
        raise ValueError("Search incomplete")
    return {r.times: r.strong for r in result.routes}


def earlier(c, inputs, bands, rad):
    """For packet 78 stop before the processing buffer. Never look for companion B4."""
    end = int(2 * (c.issue - 0.05)) * (FS // 2)
    b = tuple(m.locator for m in c.b.marks[:3])
    assert b[-1] + rad + 28 + blind.PAD < end and b[0] - rad - 28 >= blind.PAD
    streams = [blind.source(inputs[k])[:, :end] for k in "BA"]
    model = blind.Find(*streams, set(b), rad)
    matches = model.paths(b, 0)
    print("B1 to B3", end / FS, rad // 100, "ms", len(matches.routes), sum(r.strong for r in matches.routes))
    if not matches.strong:
        print("Abstain", matches.reason)
        model.clear()
        return
    for h in (0, 50):

        def previous(t, other, excess=h):
            d_min = prior.ranges(bands, t)[0]
            low = bearing.lower_range(d_min, (int(other) - t) / FS, 5)
            return prior.transport(low, (c.b.end.locator - t) / FS, excess)

        bounds = [sorted(previous(t, u) for t, u in zip(b, path.times)) for path in matches.routes]
        radii = [min(row[i] for row in bounds) for i in (2, 1)]
        radii.append(min(previous(t, max(model.near(t, 0)[0])) for t in b))
        assert radii[0] >= radii[1] >= radii[2]
        a = c.a.end.time - c.b.end.time
        q = (bearing.C0 - bearing.V) / (bearing.C0 + bearing.V)
        penalty = 2 * bearing.C1 * (bearing.U + bearing.V) * (a + 2 * bearing.EPS) / (bearing.C1 + bearing.V)
        print("Range at B4, m", h, [round(max(0, r), 4) for r in radii])
        for loss in (0, 30):
            w = 1 - cos(radians(max(0, prior.angle(c) - loss)))
            minimum = [(q * w * max(0, r) - h - penalty) / (bearing.C1 + bearing.U) for r in radii]
            print("B3", h, loss, "ms", [round((v - 2 * bearing.EPS) * 1000, 5) for v in minimum])
    model.clear()


def example(root):
    inputs = {k: root / f"{WINDOW}_{k}.f32" for k in "BACD"}
    for k, p in inputs.items():
        name = "buoys-test" if k in "BC" else "witness"
        rows = (HERE / f"{name}.sha256").read_text().splitlines()
        verify(p, {Path(f).name: sha for sha, f in map(str.split, rows)}[p.name])
    prepare.check(root / "triangle.npz", None)
    with np.load(root / "triangle.npz", allow_pickle=False) as src:
        track = {k: np.linalg.norm(src["B"] - src[k], axis=1) for k in "ACD"}
        latched = {k: [(j, int(v // 10)) for j, v in enumerate(d)] for k, d in track.items()}
        interp = bearing.spacing(src, 80.53015)
    old = {
        p.replace("B", ""): 100 * int(v)
        for w, p, v in map(str.split, (HERE / "witness-limits.txt").read_text().splitlines())
        if w == WINDOW and "B" in p
    }

    def width(k, history):
        return max(prior.gate(prior.ranges(latched[k], t)[1]) for t in history)

    issue = (8053015 + 0.75 * 62123 + 5000) / FS
    end = int(2 * issue) * (FS // 2)
    rec = tetra.read(inputs["B"], WINDOW[:10], WINDOW, 0.40, issue)
    rec.marks = [m for m in rec.marks if m.time <= issue - 0.05 + prior.TOL]
    (c,) = [q for q in prior.opportunities(rec) if q.b.end.locator == 8053015]
    assert abs(c.issue - issue) < prior.TOL
    b = tuple(m.locator for m in c.b.marks)
    a = tuple(m.locator for m in c.a.marks)
    earlier(c, inputs, latched["A"], width("A", b[:3]))
    rad = width("A", b)
    initial = paths(inputs, "A", b, old["A"], end)
    wider = paths(inputs, "A", b, rad, end)
    extra = auxiliary(inputs["A"], issue)
    aux = exact(b, extra, 0, rad) | exact(b, extra, 0, old["A"])
    assert not difference(c.b, extra, 0, rad)
    assert b[-1] + rad + 3800 < int(issue * FS)
    offset = (max({t[-1] for t in initial.keys() | wider.keys()} | aux) - b[-1]) / FS
    print(
        "B4",
        old["A"] // 100,
        rad // 100,
        "ms",
        len(initial),
        len(wider),
        "strong",
        sum(wider.values()),
        "new",
        len(wider.keys() - initial.keys()),
        "auxiliary",
        len(aux),
        "latest",
        offset,
    )
    print("Block ends", end / FS, "cutoff", issue - 0.05, "issue", issue)
    for d, theta in ((interp, bearing.case78.THETA4), (prior.ranges(latched["A"], b[-1])[0], prior.angle(c))):
        for h in (0, 50):
            x, y = bearing.factors(True, 5, h, d, offset, (a[-1] - b[-1]) / FS)
            lower = (x * (1 - cos(radians(theta))) - y) / (bearing.C1 + bearing.U) - 2 * bearing.EPS
            print(round(d, 4), round(theta, 5), "degrees", h, "m, minimum ms", round(1000 * lower, 5))

    # B5 is added only here. Search both bands on full clips regardless of which lag they support.
    for k in "ACD":
        sets = []
        for label, ticks in (("A", a), ("B5", b + (8107890,))):
            rad = width(k, ticks)
            base = paths(inputs, k, ticks, old[k], 180 * FS)
            enlarged = paths(inputs, k, ticks, rad, 180 * FS)
            sets.append({seq[-1] for seq in base.keys() | enlarged.keys()})
            print(
                k,
                label,
                old[k] // 100,
                rad // 100,
                "ms",
                len(base),
                len(enlarged),
                sum(enlarged.values()),
                "strong, new",
                len(enlarged.keys() - base.keys()),
            )
        if all(sets):
            print(k, "broad span ms", (min(sets[1]) - max(sets[0])) / 100, (max(sets[1]) - min(sets[0])) / 100)


if __name__ == "__main__":
    folder = Path(sys.argv[1]) / "S09"
    if len(sys.argv) == 2:
        example(folder)
    else:
        for letter in sys.argv[3:] or "BC":
            recount(folder, Path(sys.argv[2]), letter)
