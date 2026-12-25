"""T-429 / #453. Forecast movement within a window and between its ends."""
import argparse
import csv
import itertools
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

TAGS = "106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b".split()
RELEASE = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw106a=30655, sw119a=33470)
TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PINS = Path(__file__).parent / "translator" / "sensors.sha256"
NS = 10**9
TICK = NS // 10
NAMES = ["L", "D", "excess", "fine", "coarse", "no_head"]
LAGS = np.arange(12, 121, 6)


def verify(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Checksum mismatch for {path.name}")


@dataclass
class Call:
    line: int
    tag: str
    t: int
    voice: str
    n: int
    gaps: tuple
    name: str


def calls(path):
    verify(path, TABLE)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            def ns(x):
                return int(Decimal(x or '0') * NS)
            n = int(r["nClicks"])
            gaps = tuple(ns(r[f"ICI{j}"]) for j in range(1, min(n, 41)))
            yield Call(line, r["Tag"], ns(r["TsTo"]), r["Focal"], n, gaps, r["Name"])


def exclude(a, day, same):
    if any(b.line != a.line and b.t == a.t for b in same):
        return "tie"
    if any(b.voice == "0.0" and 0 < a.t-b.t <= 4*NS for b in same):
        return "recent"
    if not 2 <= a.n <= 41 or min(a.gaps) <= 0:
        return "intervals"
    for b in day:
        if a.n != b.n:
            continue
        if b.tag == a.tag and (b.voice != "1.0" or abs(a.t-b.t) > TICK):
            continue
        if all(abs(x-y) <= 2_000_000 for x, y in zip(a.gaps, b.gaps)):
            return "cross" if a.tag != b.tag else "own"
    return None


def measure(angles):
    """Rows of 21 ZYX postures at 10 Hz. Return degrees per second."""
    def steps(x, strides):
        q = Rotation.from_euler("ZYX", x.reshape(-1, 3)).as_quat().reshape(-1, 21, 4)
        for step in strides:
            segs = q[:, ::step]
            dots = np.sum(segs[:, 1:]*segs[:, :-1], axis=2)
            yield np.degrees(np.arccos(np.clip(abs(dots), 0, 1))).sum(1)  # 2 arccos / 2 s
    length, net, fine, coarse = steps(angles, (5, 20, 1, 10))
    bare, = steps(angles * np.array([0., 1., 1.]), (5,))
    if np.any(length < net - 1e-5) or np.any(fine < length - 1e-5):
        raise ValueError("Broken path inequality")
    return np.stack([length, net, length-net, fine, coarse, bare], axis=-1)


def sensors(root, tag):
    name, pin = next((n, h) for h, n in map(str.split, PINS.read_text().splitlines())
                     if n[5:9] == tag[2:])
    path = root / "S06" / name
    verify(path, pin)
    keys = ["p", "head", "pitch", "roll"]
    mat = loadmat(path, squeeze_me=True, variable_names=keys+["fs"])
    if mat["fs"] != 10:
        raise ValueError("Unexpected rate")
    x = np.column_stack([mat[key] for key in keys]).astype(float)
    return x[:(RELEASE[tag]-30)*10] if tag in RELEASE else x


def forecast(x, u, onsets):
    """No outcome enters the distance. The nearest anchor ends at u−8 seconds."""
    ticks = np.r_[u, u - 10*LAGS]
    ticks = ticks[(ticks >= 40) & (ticks+40 < len(x))]
    w = x[ticks[:, None] + np.arange(-40, 41)]
    ok = np.isfinite(w).all((1, 2))
    ticks, w = ticks[ok], w[ok]
    if len(ticks) < 6 or ticks[0] != u:
        return None
    earlier = measure(w[:, :21, 1:])
    recent = measure(w[:, 20:41, 1:])
    features = [w[:, 40, 0]/10, (w[:, 40, 0]-w[:, 0, 0])/2]
    for m in (earlier, recent):
        features.extend(np.log1p(m[:, :2]).T)
    for starts in onsets:
        features.append(np.searchsorted(starts, ticks*TICK) >
                        np.searchsorted(starts, (ticks-40)*TICK))
    z = np.column_stack(features)
    dist = np.round(abs(z[1:]-z[0]).sum(1), 8)
    closest = np.argsort(dist, kind="stable")[:5]+1
    target = measure(w[np.r_[0, closest], 60:81, 1:])
    return (u-ticks[closest])//10, np.stack([target[0], np.median(target[1:], axis=0), recent[0]])


def collect(root, output, reverse_pitch=False):
    data = list(calls(root/"S19A/retag.csv"))
    counts, rows, names, series = Counter(), [], {}, defaultdict(list)
    for short in TAGS:
        tag = 'sw'+short
        day = [a for a in data if a.tag[:5] == tag[:5]]
        same = [a for a in day if a.tag == tag]
        names[tag], = {a.name for a in same if a.voice == "1.0"}
        starts = [np.array(sorted(a.t for a in same if a.voice == v), dtype=np.int64)
                  for v in ("1.0", "0.0")]
        x = sensors(root, tag)
        if reverse_pitch:
            x[:, 2] *= -1
        sub = Counter()
        for a in same:
            if a.voice != "0.0":
                continue
            why = exclude(a, day, same)
            if why:
                sub[why] += 1
                continue
            k = a.t // TICK
            pair = [forecast(x, u, starts) for u in (k, k-60)]
            if None in pair:
                sub["coverage"] += 1
                continue
            sub["score"] += 1
            spans = [','.join(map(str, lags)) for lags, _ in pair]
            v = np.stack([m for _, m in pair])
            rows.append([a.line, tag, k, *spans, *(f"{t:.6f}" for t in v[:, :2, :2].transpose(0, 2, 1).flat)])
            series[tag].append((a.line, v))
        print(tag, names[tag], sub.total(), dict(sub))
        counts.update(sub)
    print("All Focal 0, selected tags", counts.total(), dict(counts))
    if output:
        with output.open("w") as f:
            for r in sorted(rows):
                print(*r, sep="\t", file=f)
    return series, names


def gains(y, base):
    return (np.log1p(y)-np.log1p(base))**2 - (np.log1p(y)-np.log1p(.9*base))**2


def tail(x):
    signs = np.array(list(itertools.product([-1, 1], repeat=len(x))))
    return np.mean(signs @ x >= x.sum()-1e-12)


def show(series, names):
    daily, people = [], defaultdict(list)
    errors = []
    for tag, pairs in series.items():
        v = np.stack([m for _, m in pairs])   # case, origin, forecast type, measure
        y, base, last = v.transpose(2, 0, 1, 3)
        g = gains(y, base)
        diff = y-base
        errors.append([np.mean((np.log1p(y[:, 0, 0])-np.log1p(f[:, 0, 0]))**2)
                       for f in (base, .9*base, last, .9*last)])
        p = np.array([g[:, :, 0].mean(0), g[:, :, 1].mean(0)]).flatten()
        print(tag, len(v), "gain L after/before, D after/before", *np.round(p, 7),
              "raw L D excess", *np.round(diff[:, 0, :3].mean(0), 4))
        people[names[tag]].append(p[0]-p[1])
        daily.append(np.stack([g.mean(0), diff.mean(0), gains(y, last).mean(0)]))
        for i in [g[:, 0, 0].argmin(), g[:, 0, 0].argmax()]:
            print("case", pairs[i][0], "L actual, base, cut", *np.round(
                [y[i, 0, 0], base[i, 0, 0], .9*base[i, 0, 0]], 5))
    if not daily:
        print("inconclusive")
        return
    print("equal-date path losses, median, cut, last, cut last",
          *np.round(np.mean(errors, axis=0), 9))
    a = np.stack(daily)
    g = a[:, 0, :, 0]
    delta = g[:, 0]-g[:, 1]
    for label, mask in [("all", np.ones(len(a), bool)),
                        ("first seven", [t[2:] in TAGS[:7] for t in series]),
                        ("later", [t[2:] in TAGS[7:] for t in series])]:
        if not np.any(mask):
            continue
        avg = a[mask].mean(0)
        for j, name in enumerate(NAMES):
            print(label, name, "gain, raw change, persistence gain (after before)",
                  *np.round(avg[:, :, j].flatten(), 7))
    print("paired gain, tail, grouped by wearer tail", round(delta.mean(), 8), tail(delta),
          tail(np.array([sum(v) for v in people.values()])))
    if len(daily) < 6 or sum(map(len, series.values())) < 100:
        print("inconclusive")
        return
    omissions = np.column_stack([g[:, 0], delta])
    leave = (omissions.sum(0)-omissions)/(len(g)-1)
    for tag, v in zip(series, leave):
        print("omit", tag, *np.round(v, 7))
    for name, group in people.items():
        if len(group) > 1 and len(group) < len(g):
            other = [names[t] != name for t in series]
            print("omit wearer", name, *np.round(omissions[other].mean(0), 7))
    print("candidate" if (leave > 0).all() and (omissions.mean(0) > 0).all()
          and tail(delta) <= .05 else "retire")


def diagnostics(root, series):
    """Additional checks. Input series already uses the #429 sign."""
    data = list(calls(root/"S19A/retag.csv"))
    daily, seven, center = [], [], []
    total = 0
    for short in TAGS:
        tag = "sw" + short
        x = sensors(root, tag)
        x[:, 2] *= -1
        name = next(n for h, n in map(str.split, PINS.read_text().splitlines())
                    if n[5:9] == short)
        fields = loadmat(root/"S06"/name, variable_names=["Aw", "Mw"])
        a, m = (fields[k][:len(x):10] for k in ("Aw", "Mw"))
        z = x[::10, 1:]
        ok = np.isfinite(np.column_stack([z, a, m])).all(1)
        ok &= (np.linalg.norm(a, axis=1) > 0) & (np.linalg.norm(m, axis=1) > 0)
        check = []
        for sign in (-1, 1):  # x already has negative pitch
            transform = Rotation.from_euler("ZYX", z[ok]*[1, sign, 1])
            aw, mw = (transform.apply(v[ok]/np.linalg.norm(v[ok], axis=1)[:, None])
                      for v in (a, m))
            check.extend([np.median(np.linalg.norm(aw-[0, 0, 1], axis=1)),
                          np.median(abs(mw[:, 1]))])
        print(tag, "field rows", ok.sum(), "Aw Mw original then reversed", *np.round(check, 8))
        if tag not in series:
            continue
        same = {a.line: a for a in data if a.tag == tag}
        starts = [np.array(sorted(a.t for a in same.values() if a.voice == v), dtype=np.int64)
                  for v in ("1.0", "0.0")]
        original_frame = x*[1, 1, -1, 1]
        scored, full, side = [], [], []
        for line, original in series[tag]:
            k = same[line].t // TICK
            shifts = [forecast(x, k+t, starts) for t in (60, 120, 180)]
            if None in shifts:
                continue
            parts = [original[1], original[0]] + [s[1] for s in shifts]
            g = [gains(p[0, 0], p[1, 0]) for p in parts]
            scored.append(g)
            # After the independent comment on #453, repeat both signs
            # with three origins on each side. Use only common support.
            origins = (k-180, k-120, k-60, k, k+60, k+120, k+180)
            first, revised = [], []
            for sensors_in_frame, store in ((original_frame, first), (x, revised)):
                for origin in origins:
                    result = forecast(sensors_in_frame, origin, starts)
                    if result is None:
                        store.append(np.nan)
                        continue
                    actual, base = result[1][:2, 0]
                    store.append(gains(actual, base))
            side.append(first[2:5])
            if np.isfinite([first, revised]).all():
                full.append([first, revised])
        print(tag, "common", len(scored), "of", len(series[tag]))
        if scored:
            daily.append(np.mean(scored, axis=0))
            center.append(np.mean(side, axis=0))
        if full:
            seven.append(np.mean(full, axis=0))
            total += len(full)
    result = np.mean(daily, axis=0)
    print("L gain at -6 0 6 12 18 seconds", *np.round(result, 9))
    print("minus early", *np.round(result[1:]-result[0], 9))
    c = np.array(center)
    margin = c[:, 1] - (c[:, 0]+c[:, 2])/2
    print("original -6 0 6", *np.round(c.mean(0), 9), "center over sides", sum(margin > 0))
    print("original center minus sides without 119a", round(np.mean(
        [v for tag, v in zip(series, margin) if tag != "sw119a"]), 9))
    for name, profile in zip(("original", "corrected"), np.mean(seven, axis=0)):
        print("common seven", name, total, "from -18 to 18", *np.round(profile, 9))


def test():
    x = np.zeros((2, 21, 3))
    x[0, :, 0] = np.deg2rad(np.interp(np.arange(21), [0, 10, 20], [0, 20, 0]))
    x[1, :, 0] = np.deg2rad(np.linspace(179, 181, 21))
    np.testing.assert_allclose(measure(x)[:, :3], [[20, 0, 20], [1, 1, 0]], atol=1e-5)
    assert tail(np.ones(5)) == 1/32 and tail(np.zeros(5)) == 1
    empty = [np.array([], dtype=int)]*2
    x = np.zeros((501, 4))
    assert forecast(x, 400, empty)[0].tolist() == [12, 18, 24, 30, 36]
    assert forecast(x, 399, empty) is None
    x[420:, 1] = .2
    assert forecast(x, 400, empty)[0].tolist() == [12, 18, 24, 30, 36]
    print("Boundary, ranking, return and wrap checks passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--reverse-pitch", action="store_true",
                        help="Additional run in the angle convention of #429")
    parser.add_argument("--diagnostics", action="store_true",
                        help="Check sensor conventions and shifted forecasts with #429 pitch")
    args = parser.parse_args()
    if args.diagnostics and not args.reverse_pitch:
        parser.error("--diagnostics requires --reverse-pitch")
    test()
    series, names = collect(args.root, args.cases, args.reverse_pitch)
    show(series, names)
    if args.diagnostics:
        diagnostics(args.root, series)
