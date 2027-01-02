"""Post hoc: remove all edits except one future cut, including all earlier edits."""
import csv
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import FS, detect, get, mix, near, pcm, sector, span


def check(folder, out):
    with (out / "dates.csv").open() as f:
        days = {r["week"]: r for r in csv.DictReader(f)}
    with (out / "trials.csv").open() as f:
        rows = list(csv.DictReader(f))
    sound, source, base = {}, {}, {}
    for w, d in days.items():
        d["a"] = float(d["a"])
        d["sector"] = float(d["sector"])
        x = pcm(get(folder, d))
        sound[w] = x[:, 43*FS:90*FS].copy()
        source[w] = x[:, 120*FS:].copy()
        base[w] = detect(sound[w])
    for kind in ("slow", "prior"):
        for ms in (90, 400):
            cases, hits = [], 0
            for r in rows:
                if r["kind"] != kind or int(r["ms"]) != ms or not r["samples"]:
                    continue
                w, j = r["host"], r["donor"]
                d = days[j]
                seq = [tuple(map(int, q.split("/"))) for q in d["series"].split()]
                shift = 32000 + int(r["phase"])*2000 - seq[0][0]
                centres = [v+shift for s, v in seq if s <= seq[1][0] + 371200]
                for t in map(int, r["samples"].split()):
                    c = min(centres, key=lambda a: abs(a-t))
                    if c < t:
                        continue
                    left = c - ms*8
                    assert left - t > 800
                    cut = c - shift - (span(d)[0]+120)*FS - (0 if kind == "slow" else 2*FS)
                    x = mix(sound[w], source[j], [c], [cut], ms)
                    assert np.array_equal(x[:, :left], sound[w][:, :left])
                    b = days[w]["sector"]
                    clean, noise = base[w]
                    assert t in sector(clean, b)
                    normal, _ = detect(x)
                    fixed, _ = detect(x, noise)
                    gone = not near(np.array([t]), sector(normal, b))[0]
                    back = near(np.array([t]), sector(fixed, b))[0]
                    hits += int(gone and back)
                    cases.append((left-t, w, j, r["phase"], t))
            print(kind, ms, "verified / candidates", hits, len(cases),
                  "unique", len({(w, t) for _, w, _, _, t in cases}),
                  "hosts", len({r[1] for r in cases}),
                  "max lead (samples), host, donor, phase, peak", max(cases, default=None), flush=True)


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent)
