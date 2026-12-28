"""Necessary instantaneous force-angle check on the acc panel, without pressure."""

from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panels import OFFSETS, ROOT, records, s06

RADIUS = np.degrees(np.arcsin(0.21 / 9.81))
LABELS = ("post", "set")


def angle_measurements(root, record):
    pinned = (ROOT / "experiments" / "heard-call.sha256").read_text().splitlines()
    files = [root / row.split()[1] for row in pinned[1:]
             if Path(row.split()[1]).name[5:9] == record.label]
    if len(files) != 1:
        raise ValueError(f"Require one S06 file for {record.label}")
    m = s06.loadmat(files[0], squeeze_me=True, repair=s06.ALL + ("posture",),
                    blame="acc", variable_names=["Aw", "Mw", "fs"])
    print(files[0].name, *s06.notes(m), file=sys.stderr)
    native = np.floor(record.ticks * float(m["fs"]) / 10 + 0.5).astype(int)
    ok = (0 <= native) & (native < min(len(m["Aw"]), len(m["Mw"])))
    result = np.full(record.ticks.shape, np.nan)
    a, b = (np.asarray(m[k][native[ok]], float) for k in ("Aw", "Mw"))
    with np.errstate(invalid="ignore", divide="ignore"):
        length = np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
        sine = np.einsum("ij,ij->i", a, b) / length
        dip = np.degrees(np.arcsin(np.clip(sine, -1, 1)))
        valid = np.isfinite(dip) & np.isfinite(length) & (length > 0)
        other = np.degrees(np.arctan2(np.sum(a*b, axis=1),
                                      np.linalg.norm(np.cross(a, b), axis=1)))
    assert np.allclose(other[valid], dip[valid], atol=1e-9, rtol=0)
    result[ok] = np.where(valid, dip, np.nan)
    return result


def favorable(intervals):
    """Maximum simultaneous interval coverage, counting both endpoints."""
    events = [(a, 1) for a, b in intervals if a <= b]
    events += [(b, -1) for a, b in intervals if a <= b]
    active, best = 0, 0
    for _, step in sorted(events, key=lambda pair: (pair[0], -pair[1])):
        active += step
        best = max(best, active)
    brute = max((sum(a <= x <= b for a, b in intervals) for x, _ in events), default=0)
    assert best == brute
    return best


def report(root):
    data = records(root, "acc")
    counts = defaultdict(Counter)
    print(f"r={RADIUS:.6f} deg")
    print("tag panel scope cases missing fixed_minus38 best_tag individually_possible")
    for record in data:
        dip = angle_measurements(root, record)
        for panel in (1, 3):
            selected = [e for e in record.events if e.panel == panel]
            if not selected:
                continue
            ranges = defaultdict(list)
            for e in selected:
                idx = np.searchsorted(record.ticks, e.at[:, None] + OFFSETS)
                for name, values in (("post", dip[idx[0, -2:]]), ("set", dip[idx].ravel())):
                    if np.isfinite(values).all():
                        ranges[name].append((max(-90, values.max() - RADIUS),
                                             min(90, values.min() + RADIUS)))
            for name in LABELS:
                boxes = ranges[name]
                c = dict(cases=len(selected), missing=len(selected) - len(boxes),
                         fixed=sum(a <= -38 <= b for a, b in boxes),
                         best=favorable(boxes), possible=sum(a <= b for a, b in boxes))
                assert c["fixed"] <= c["best"] <= c["possible"]
                counts[panel, name].update(c)
                print(record.label, panel, name, *c.values())
    for (panel, name), c in sorted(counts.items()):
        print("total", panel, name, *c.values())


if __name__ == "__main__":
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit("Usage with assertions enabled: support.py INPUT_ROOT")
    report(Path(sys.argv[1]))
