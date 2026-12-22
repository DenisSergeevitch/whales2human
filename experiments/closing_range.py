"""Estimate whether an acoustic pair closing horizontally precedes an ascent."""
from collections import Counter
import hashlib
from pathlib import Path
import re
import sys
from typing import NamedTuple

import numpy as np
from pypdf import PdfReader


def data(path):
    digest = "764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    raw = PdfReader(path).pages[378]["/Resources"]["/XObject"]["/Fm0"].get_data()
    series = []
    for block in re.findall(rb"(?:(?:[\d.]+ ){4}re\nf\n)+", raw):
        points = {}
        for op in block.splitlines()[::2]:
            x, y, w, h = map(float, op.split()[:4])
            assert x not in points
            points[x] = y+h/2
        series.append(points)
    assert list(map(len, series)) == [13739, 13749, 13743, 6958, 7527, 7041]
    # The complete red depth series defines the common three-second slots.
    xy = np.array([[s.get(x, np.nan) for x in sorted(series[1])] for s in series])
    z = (1829.88-xy[:3])*800/(1829.88-1029.55)
    r = (xy[3:]-276.293)*3000/(914.719-276.293)
    for k, (a, b) in enumerate(((0, 1), (1, 2), (0, 2))):
        r[k, ~np.isfinite(z[a]+z[b])] = np.nan
    bad = 2*np.max(r, axis=0) > r.sum(axis=0)+20
    print("available AB BC AC", np.isfinite(r).sum(axis=1), "triangles out", bad.sum())
    r[:, bad] = np.nan
    return z, r


class Case(NamedTuple):
    b: int
    a: int
    minute: int
    dive: int
    cue: bool
    slant: bool
    control: bool
    a_up: bool
    b_change: float
    own: float
    shared: float
    actual: float


def closing(h):
    return bool(h[0] > h[1] > h[2] and h[0]-h[2] >= 60)


def cases(z, r, later, counts, lag=0, flat=False, stride=1):
    for b in range(3):
        dives = np.cumsum(~(z[b] > 50))
        for m in range(0, z.shape[1]//20+1, stride):
            local = 37732+2450+m*60
            if (later and local < 945*60) or (not later and local > 925*60):
                continue
            t = m*20
            if t < 80 or t+40 >= z.shape[1]:
                counts["edge"] += 1
                continue
            past = z[b, t-80:t+1:20]
            y = z[b, t+40]
            if not np.isfinite(past).all() or not np.isfinite(y):
                counts["depth gaps"] += 1
                continue
            if past[-1] < 300 or min(past[-3:-1]) < 200:
                counts["shallow"] += 1
                continue
            change = past[-1]-past[-2]
            if (flat and change < 0) or (not flat and change <= -30):
                counts["rising"] += 1
                continue
            candidates = []
            stage = 0
            idx = t-20*lag + np.array([-40, -20, 0])
            for a in range(3):
                if a == b:
                    continue
                d = z[a, idx]
                if not (d >= 200).all() or not np.isfinite(z[a, t-40:t+1:20]).all():
                    continue
                stage = max(stage, 1)
                # Sorted pairs 01, 02, 12 have sums 1, 2, 3 respectively.
                slant = r[(0, 2, 1)[a+b-1], idx]
                if not np.isfinite(slant).all():
                    continue
                stage = max(stage, 2)
                vertical = d-z[b, idx]
                square = slant**2-vertical**2
                if not (square >= 100**2).all():
                    continue
                stage = max(stage, 3)
                h = np.sqrt(square)
                if max(abs(np.diff(h))) > 300:
                    continue
                frozen = slant[0]**2-vertical**2
                fake = bool(min(frozen) >= 0 and closing(np.sqrt(frozen)))
                candidates.append((h[0], a, closing(h), closing(slant), fake))
            if not candidates:
                counts[("partner", "range", "projection", "jump")[stage]] += 1
                continue
            if len(candidates) == 2 and candidates[0][0] == candidates[1][0]:
                counts["tie"] += 1
                continue
            _, a, cue, slant, control = min(candidates)
            own = past[-1]+.5*(past[-1]-past[-3])
            shared = own+.1*(z[a, t]-z[a, t-40])
            counts["scored"] += 1
            yield Case(b, a, m, int(dives[t]), cue, slant, control,
                       bool(z[a, t-20]-z[a, t] >= 30), y-past[-1], own, shared, y)


def summarize(name, cases, details=False):
    if not cases:
        print(name, "empty")
        return
    b, a, m, dive, cue, slant, control, early, change, own, shared, y = map(np.array, zip(*cases))
    def error(pred):
        return abs(np.maximum(pred, 0)-y)
    base, new = error(shared), error(shared-20*cue)
    delta = base-new
    units = {(c.b, c.dive) for c in cases if c.cue}
    hits = change <= -30
    print(name, "n, cues, recipients, cued dives, rises with, without", len(y),
          sum(cue), len(set(b[cue])), len(units), sum(cue & hits), sum(~cue & hits),
          "errors", np.round([e.mean() for e in (error(own), base, new, error(shared-20),
                                                  error(shared-20*slant), error(shared-20*control))], 4),
          "saved", round(delta.mean(), 5), "wins losses", sum(delta > 0), sum(delta < 0))
    if not details:
        return
    rng = np.random.default_rng(344)
    rotated = np.tile(cue, (999, 1))
    for k in sorted(set(b)):
        slots = np.flatnonzero(b == k)
        if len(slots) > 1:
            shifts = rng.integers(1, len(slots), size=(999, 1))
            rotated[:, slots] = cue[slots[(np.arange(len(slots))-shifts) % len(slots)]]
    scores = error(shared-20*rotated).mean(axis=1)
    print("shifts", round(scores.mean(), 5), (1+sum(scores <= new.mean()+1e-10))/1000)
    for label, keys in (("recipient", b), ("companion", a), ("dive", b*100000+dive)):
        effects = [delta[keys != k].mean() for k in set(keys) if any(keys != k)]
        if effects:
            print("omit", label, len(effects), round(min(effects), 5), round(max(effects), 5))
    for k in range(3):
        summarize("B="+"ABC"[k], [c for c in cases if c.b == k])
    for state in (True, False):
        summarize("A already rising="+str(state), [c for c in cases if c.a_up == state])
    for c in cases:
        print("decision", c.b, c.a, c.minute, int(c.cue), int(c.slant), int(c.control),
              c.b_change, c.own, c.shared, c.actual)


def main(path):
    z, r = data(path)
    for label, later in (("early", False), ("later", True)):
        for scenario, options in (("main", {}), ("lag", {"lag": 1}),
                                  ("flat", {"flat": True}), ("stride", {"stride": 3})):
            counts = Counter()
            part = list(cases(z, r, later, counts, **options))
            print(label, scenario, dict(counts))
            summarize(label+" "+scenario, part, not options)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
