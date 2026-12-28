"""Check the chronology through #1806 and independently drop ambiguous assignments."""

import csv
import runpy
from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal as D
from itertools import groupby
from math import log1p
from statistics import median

import numpy as np

from forecast import calendar, fixed
from roster import MAY, ORDER, ROOT, TEST, TOL, T


def visible_lines(k, api):
    w = k.pair[0]
    deadline = w.t + D("1")
    history = [r for r in k.home.codas if r.t <= deadline]
    W = [a for a in history if a.focal]
    C = [a for a in history if not a.focal]
    if W[-1] is not w:
        return
    third = [deadline, w.clicks[2]]
    if k.cue:
        c = next(r for r in C if r.t >= w.t + api.MS10 and not api.is_copy(r, w, deadline))
        third.append(c.clicks[2])
    issue = max(third) + D(".2")
    if issue >= deadline + 15 or (k.next and k.next.t <= issue):
        return
    if C[-1].clicks[2] > issue:
        return

    def recent(seq):
        lag = log1p(float(seq[-1].t - seq[-2].t)) if len(seq) > 1 else 0.0
        visible = [r for r in seq[-1].clicks if r <= issue]
        a, b, c = visible[:3]
        return (
            log1p(float(issue - seq[-1].t)),
            lag,
            int(len(seq) < 2),
            len([p for p in seq if p.t >= issue - 15]),
            len(visible),
            log1p(float(issue - visible[-1])),
            log1p(float(c - a)),
            1 - 2 * float((b - a) / (c - a)),
        )

    A, B = recent(W), recent(C)
    earlier = recent(C[:-1])[-1] if len(C) > 1 and C[-2].clicks[2] <= issue else 0.0
    flags = [
        k.cue,
        A[0],
        B[0],
        *A[1:3],
        *B[1:3],
        A[3],
        B[3],
        *A[4:],
        *B[4:],
        abs(A[7] - B[7]),
        B[7] * k.cue,
        earlier,
        abs(A[7] - earlier),
        earlier * k.cue,
    ]
    next_w = next((v.t - issue for v in k.home.codas if v.focal and v.t > issue), D(16))
    covered = k.home.t[-1] - issue
    return flags, next_w, covered, k.y if k.y is not None else -1, k.rec


def independent(path, root, base):
    lib = runpy.run_path(str(root / "mark-odds/replay.py"))
    api, rows = lib["read"](path, root / "after-overlap/score.py")
    d = defaultdict(list)
    for v in rows:
        if v.tag in ORDER:
            d[v.tag].append(v)
    for v in api.read_s04(base):
        v.disputed = False
        d[MAY[0] if v.date == "140" else MAY[1]].append(v)
    items = []
    for tag in ORDER + MAY:
        for _, seq in groupby(sorted(d[tag], key=lambda v: v.rec), lambda v: v.rec):
            rec = api.Recording(list(seq))
            for k in api.anchors(rec, defaultdict(int)):
                z = visible_lines(k, api)
                if z is not None:
                    items.append((tag, *z))
    return items


def check(folder, data, c, w):
    """A second path to every feature, coverage cutoff and W onset."""
    ref = ROOT / "experiments"
    rows = independent(folder, ref, data)
    assert len(rows) == len(c.x)
    knots = {0, 2 * T, 15 * T}
    for i, (d, x, first, end, _, rec) in enumerate(rows):
        assert rec == c.clip[i] and d == c.date[i]
        if not np.allclose(c.x[i], x, rtol=0, atol=1e-12):
            raise ArithmeticError("feature mismatch")
        assert bisect_left(c.points, 2 * int(first * T)) == c.first[i]
        assert bisect_right(c.points, 2 * int(end * T)) - 1 == c.last[i]
        knots.update(int(u * T) for u in (first, end) if 0 <= u <= 15)
    assert c.points == sorted(v for x in knots for v in (2 * x, 2 * x + 1) if v <= 30 * T)
    second = runpy.run_path(str(ref / "mark-odds" / "second.py"))
    events = list(second["events"](folder, ref / "race-ranks" / "check.py"))
    seq = [a for d in TEST for a in w[d]]
    observed = [a for a in seq if a.nextrow]
    assert [
        (a.day, a.opener, a.nextrow.i, a.joined, int(a.nextrow.voice != 1)) for a in observed
    ] == [r[:5] for r in events]
    assert all(a.last == a.joined for a in observed)
    return dict(
        rows=len(rows),
        openings=len(seq),
        observed=len(observed),
        joined=sum(a.joined for a in observed),
        three_by_one=sum(a.joined for a in observed if a.ready == a.cut),
        joined_after_delay=sum(a.joined for a in observed if a.slack > T // 5),
        after_delay=sum(a.slack > T // 5 for a in observed),
    )


def ambiguity(folder, base, data):
    """Full-record sensitivity only. These labels are never a live predictor."""
    api = runpy.run_path(str(ROOT / "experiments/after-overlap/score.py"))
    calls, _ = api["read_s19a"](folder)
    api["mark_disputed"](calls)
    bad = {(r.rec, r.line) for r in calls if r.disputed and r.tag in ORDER}
    labels = {r.line: r for r in calls}
    with (ROOT / "tools/coda-pairs.csv").open() as f:
        for p in csv.DictReader(f):
            if p["table"] != "S19A":
                continue
            pair = [labels.get(int(p[field])) for field in ("line", "other_line")]
            if all(r is not None and r.focal == 1 for r in pair):
                bad.update((r.rec, r.line) for r in pair if r.tag in ORDER)
    for r in api["read_s04"](base):
        if r.disputed:
            bad.add((r.rec, r.line))

    def key(d, r):
        return (r.rec, r.i % 100000 + 1 if d in MAY else r.i)

    shared = set()
    echoes = set()
    for day in ORDER + MAY:
        for rec, it in groupby(sorted(data[day], key=lambda r: r.rec), key=lambda r: r.rec):
            # Linear scan of pairs of close click timestamps on this clock.
            clicks = sorted((t, r.i, r) for r in it for t in r.clicks)
            for i, (t, _, a) in enumerate(clicks):
                if day == "sw061b" and 899 <= a.i - 2 <= 902:
                    echoes.add(key(day, a))
                j = i - 1
                while j >= 0 and t - clicks[j][0] <= TOL:
                    b = clicks[j][2]
                    if (a.voice == 1) != (b.voice == 1):
                        shared.update([key(day, a), key(day, b)])
                    j -= 1
    out = {}
    for name, flags in (("credit", bad), ("credit_shared_echo", bad | shared | echoes)):
        altered = {d: [r for r in data[d] if key(d, r) not in flags] for d in ORDER + MAY}
        cal, _, _ = calendar(altered)
        delta = {d: len(data[d]) - len(altered[d]) for d in ORDER + MAY}
        out[name] = dict(removed=delta, two=fixed(cal, 2), three=fixed(cal, 3))
    return out


def inspect(path, rows):
    import soundfile as sf

    FS = 60000
    info = sf.info(path)
    assert info.samplerate == FS and info.channels == 1
    x, sr = sf.read(path, dtype="float32")
    assert len(x) == info.frames and sr == FS and np.isfinite(x).all()
    block = FS // 20
    zeros = int(
        (np.max(np.abs(x[: len(x) // block * block].reshape(-1, block)), axis=1) == 0).sum()
    )
    # Samples at the digital rails. This definition is specific to the PCM depth.
    bits = int(info.subtype.split("_")[-1])
    rails = int(((x <= -1) | (x >= 1 - 2.0 ** (1 - bits))).sum())
    diff = np.abs(np.diff(x, prepend=np.float32(0)))
    shift = FS // 40
    half = FS // 500

    def peak(k):
        return float(np.max(diff[k - half : k + half + 1]))

    inside = 0
    ok = []
    for row in rows:
        for rank, t in enumerate(row.clicks, 1):
            k = (t * FS + T // 2) // T
            inside += int(0 <= k < len(x))
            if k < shift + half or k + shift + half >= len(x):
                continue
            signal = peak(k)
            baseline = max(peak(k - shift), peak(k + shift))
            ok.append((rank <= 3, signal > baseline, signal / max(1.0e-10, baseline)))
    return dict(
        clip=path.stem,
        frames=len(x),
        seconds=round(len(x) / FS, 6),
        bits=bits,
        rail_samples=rails,
        zero_blocks=zeros,
        rows=len(rows),
        marked=sum(len(c.clicks) for c in rows),
        in_file=inside,
        usable=len(ok),
        above_both=sum(b for _, b, _ in ok),
        early=sum(a for a, _, _ in ok),
        early_above=sum(a and b for a, b, _ in ok),
        median_ratio=round(median(c for _, _, c in ok), 6),
    )


def sound(data, folder):
    groups = defaultdict(list)
    for d in MAY:
        for row in data[d]:
            groups[row.rec].append(row)
    audio = [inspect(folder / "S04" / (r + ".flac"), v) for r, v in groups.items()]
    fields = (
        "rows",
        "in_file",
        "usable",
        "above_both",
        "early",
        "early_above",
        "rail_samples",
        "zero_blocks",
    )
    total = {k: sum(a[k] for a in audio) for k in fields}
    seven = next(row for row in audio if row["clip"] == "sw143a_Coda_7")
    return {"total": total, "clip7": {k: seven[k] for k in fields}}
