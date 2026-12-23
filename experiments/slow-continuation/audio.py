"""Re-extract receiver marks in four prespecified examples. No network access."""
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "adeon")]
import lander
import score


def angle_gap(a, b):
    return abs((a - b + 180) % 360 - 180)


def thin(arrivals):
    kept = []
    for t in arrivals:
        if not kept or t - kept[-1] >= .25:
            kept.append(t)
    return np.array(kept)


def activity(times, k):
    counts = np.histogram(times, bins=np.arange(k-3, k+5)*5)[0]
    # np.histogram includes the right edge in the final bin.
    counts[-1] -= np.count_nonzero(times == 5*(k+4))
    return "".join(str(int(v >= 2)) for j, v in enumerate(counts) if j != 3)


def replay(path, spec, cal, r, bouts):
    with path.open("rb") as f:
        if (path.stat().st_size != int(spec["bytes"]) or
                hashlib.file_digest(f, "sha256").hexdigest() != spec["sha256"]):
            raise ValueError("audio version mismatch")
    x, rate = sf.read(path, dtype="float32")
    if rate != 16000 or x.shape[1] != 4:
        raise ValueError("unexpected rate or channels")
    span = x[(r.k-3)*5*rate:(r.k+4)*5*rate, :]
    clipped = np.count_nonzero(np.abs(span) >= .999)
    if lander.quiet(x.T, lander.SOS)[0]:
        raise ValueError("unexpected quiet recording")
    d = lander.usable(lander.detect(x.T)[0]).astype("f4")
    d, u = lander.directions(d, cal, 11.8)
    az = lander.azel(u, cal["up"])[0]
    t = d[:, 0].astype(float)
    near = t[angle_gap(az, r.a.angle) < 6] - r.a.start/100
    offset = min(near, key=abs, default=float("nan"))
    b_mask = angle_gap(az, r.b.angle) < 6
    for a in bouts:
        b_mask &= angle_gap(az, a.angle) > 15
    b = np.sort(t[b_mask])
    s = r.b.active
    target = s[r.k-3:r.k] + s[r.k+1:r.k+4]
    found, spaced = activity(b, r.k), activity(thin(b), r.k)
    print(r.season, "lines", r.a.row, r.b.row, f"residual={1000*offset:+.3f}ms",
          f"clipped={clipped}", "table/replayed/thinned", target, found, spaced,
          "bins disagreeing", sum(a != b for a, b in zip(target, found)))


def main(data, sound=None):
    score.verify(data)
    with (data / "sha256.csv").open() as f:
        manifest = {r["recording"]: r for r in csv.DictReader(f)}
    arrays = json.loads((data / "array.json").read_text())
    for season in score.MAIN:
        records = list(score.read(data, season))
        all_bouts = {name: a for _, name, _, a, _ in records}
        rows, _ = score.cases(records)
        cal = {k: np.array(v) for k, v in arrays[season].items()}
        for y in (0, 1):
            r = min((r for r in rows if r.past and r.y == y),
                    key=lambda r: (r.name, r.a.start, r.b.angle))
            spec = manifest[r.name]
            if sound is None:
                print(spec["file"])
            else:
                replay(sound / Path(spec["file"]).name, spec, cal, r, all_bouts[r.name])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
