"""Recount from S299R in decimal seconds, with complex unit headings."""

import cmath
import csv
import hashlib
import math
import sys
from decimal import Decimal
from pathlib import Path
from statistics import mean
from types import SimpleNamespace

source = Path(sys.argv[1])
digest = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
    raise ValueError("Check input version")


def number(x):
    return float(x) if x not in ("", "NA") else math.nan


def unit(angle):
    return cmath.rect(1, math.radians(angle))


def load(day, shift):
    clocks, first, last = {
        "182": ((60953, 62236), 62236, 108052),
        "186": ((61431, 83338), 83333, 128792),
    }[day]
    streams = [{}, {}]
    with source.open() as f:
        for r in csv.DictReader(f):
            if r["ind"] not in ("sw17_" + day + "a", "sw17_" + day + "b"):
                continue
            j = int(r["ind"].endswith("b"))
            t = clocks[j] + j * shift + Decimal(r["sfromtot"]).quantize(Decimal(".001"))
            d = Decimal(r["duration"]).quantize(Decimal(".001"))
            if not d or t < first or t >= last:
                continue
            h = number(r["heading_whale"])
            streams[j].setdefault(
                (t, d),
                SimpleNamespace(
                    k=int(r[""]),
                    t=t,
                    end=t + d,
                    buzz=r["label"] == "BUZZ",
                    count=number(r["ClickN"]),
                    z=number(r["depth_first"]),
                    h=unit(h),
                    ok=math.isfinite(h) and abs(number(r["pitch_first"])) < math.pi / 3,
                    x=math.radians(number(r["Lon_whale"])),
                    y=math.radians(number(r["Lat_whale"])),
                ),
            )
    return [[s[key] for key in sorted(s)] for s in streams]


def delta(b, a):
    return complex(a.y - b.y, (a.x - b.x) * math.cos((a.y + b.y) * 0.5)) * 6371000


def direction(b, a):
    u = (delta(b, a) / b.h).imag
    return 1 if u > 2000 else -1 if u < -2000 else 0


def loss(observed, forecast):
    return math.degrees(abs(cmath.phase(observed / forecast)))


def known(rows, when):
    return next((r for r in reversed(rows) if when - 180 <= r.t <= when), None)


def arrival(b, a):
    start = known(b, a.t)
    if start is None:
        return 0, None
    d = math.hypot(abs(delta(start, a)), a.z - start.z)
    if not math.isfinite(d):
        return 0, None
    travel = Decimal(d / 1500)
    active = any(m.t <= a.end + travel and m.end >= a.t + travel for m in b)
    near = known(b, a.end + travel)
    return (direction(near, a) if near and near.ok else 0), active


def panel(b, other):
    for index in range(2, len(b)):
        q, p, i = b[index - 2 : index + 1]
        if not (
            p.buzz
            and p.count >= 3
            and i.t - p.end <= 60
            and p.t - q.t <= 180
            and q.ok
            and p.ok
            and i.ok
            and i.z >= 50
        ):
            continue
        a = next((r for r in reversed(other) if p.t - r.end >= 60), None)
        if not (
            a and a.buzz and a.count >= 3 and a.z >= 50 and p.t - a.end <= 300 and math.isfinite(a.h.real)
        ):
            continue
        d = abs(delta(i, a))
        if not (math.hypot(d, i.z - a.z) + 2020 + 10 * float(i.t - a.t) < 1450 * float(p.t - a.end - 2)):
            continue
        if any(m.buzz and not (m.t > a.end + 60 or m.end < a.t - 2) for m in b[:index]):
            continue
        site = direction(i, a)
        if not site:
            continue
        rc = next((r for r in reversed(other) if r.t < a.t and not r.buzz), None)
        j = b[index + 1] if index + 1 < len(b) else None
        row = SimpleNamespace(
            i=i.k,
            a=a.k,
            site=site,
            ordinary=direction(i, rc) if rc else 0,
            km=d / 1000,
            graded=bool(j and j.ok and j.t - i.t <= 120),
        )
        if row.graded:
            half = math.degrees(cmath.phase(i.h / p.h)) / 2
            own = unit(max(-15, min(15, half)))
            context = own * unit(5 * (a.h / i.h).imag)
            y = j.h / i.h
            row.err = [loss(y, pred) for pred in (context, context * unit(10 * site), own, 1)]
            row.gain = row.err[0] - row.err[1]
            row.early, row.overlap = arrival(b[:index], a)
            row.early_gain = row.err[0] - loss(y, context * unit(10 * row.early))
            if row.ordinary:
                row.rc_error = loss(y, own * unit(5 * (rc.h / i.h).imag + 10 * row.ordinary))
        yield row


for day in ("182", "186"):
    for shift in (0, -2, -1, 1, 2):
        x, y = load(day, shift)
        issued = [*panel(x, y), *panel(y, x)]
        rows = [r for r in issued if r.graded]
        print(
            day,
            shift,
            "issued / same RC",
            len(issued),
            sum(r.site == r.ordinary for r in issued),
            "graded / same RC",
            len(rows),
            sum(r.site == r.ordinary for r in rows),
            "errors",
            [round(mean(v), 5) for v in zip(*(r.err for r in rows))],
        )
        early = [r for r in rows if r.early]
        print(
            "arrival, switches, overlap, missing range, gains (issue, arrival)",
            len(early),
            [r.i for r in early if r.early != r.site],
            sum(r.overlap is True for r in rows),
            sum(r.overlap is None for r in rows),
            *[round(mean(v), 5) for v in ([r.gain for r in early], [r.early_gain for r in early]) if v],
        )
        if shift == 0:
            print("km", min(r.km for r in rows), max(r.km for r in rows))
            print(
                "omit one A",
                {
                    k: round(mean(r.gain for r in rows if r.a != k), 5)
                    for k in sorted({r.a for r in rows})
                },
            )
            print("RC heading and site MAE", mean(r.rc_error for r in rows if r.ordinary))
            print("I/A keys", [(r.i, r.a) for r in rows])
