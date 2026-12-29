"""Measure recovery of known peaks. Only --fetch accesses NOAA."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys
import urllib.request

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
SRC = EXP / "slow-listeners"
FS = 16000
# Stamp, span in file seconds, sector B, range hash
FILES = [
    ("20220507T022110Z", 235, 327, -167, "bfce4c4fa744f01ea2d50bcf30d932c9ba17d066720bf7db84fbcb2b61e9067f"),
    ("20220825T220110Z", 322, 448, -137, "ee168919c3441511857eec41b0094cf805a4cb640042f27b59f8e821778caf82"),
]
for line in (HERE / "inputs.sha256").read_text().splitlines():
    digest, name = line.split()
    if hashlib.sha256((EXP.parent / name).read_bytes()).hexdigest() != digest:
        raise ValueError(name)
sys.path.insert(0, str(EXP / "adeon"))
import lander

CAL = {k: np.array(v) for k, v in json.loads((SRC / "array.json").read_text())["2022"].items()}
LAGS = np.arange(25) * 160


def row(table, stamp):
    with (SRC / table).open() as f:
        record, = (r for r in csv.DictReader(f) if r["recording"] == "AMAR511." + stamp)
    return record


def read(directory, spec, fetch):
    stamp, start, end, _, digest = spec
    path = directory / (stamp + ".pcm")
    size = (end - start) * FS * 12
    if fetch and not path.exists():
        manifest = row("sha256.csv", stamp)
        lo = 72 + start * FS * 12
        hi = lo + size - 1
        req = urllib.request.Request(lander.BASE + manifest["file"], headers={"Range": f"bytes={lo}-{hi}"})
        with urllib.request.urlopen(req, timeout=90) as reply:
            if reply.headers.get("Content-Range") != f"bytes {lo}-{hi}/{manifest['bytes']}":
                raise ValueError("unexpected range")
            data = reply.read(size + 1)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(stamp)
        directory.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    data = path.read_bytes()
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(path)
    # Sign-extend the high byte.
    q = np.frombuffer(data, np.uint8).reshape(-1, 4, 3)
    v = q[:, :, 2].view(np.int8).astype(np.int32) * 65536
    v += q[:, :, 1].astype(np.int32) * 256 + q[:, :, 0]
    return np.ascontiguousarray(v.T, dtype="f4") / np.float32(2**23)


def peaks(x):
    d, noise = lander.detect(x)
    d, u = lander.directions(lander.usable(d).astype("f4"), CAL, 11.8)
    angle = lander.azel(u, CAL["up"])[0]
    return np.rint(d[:, 0].astype(float) * FS).astype(int), angle, d, noise


def sector(angles, center):
    return abs((angles - center + 180) % 360 - 180) < 6


def power(d):
    return 10 ** ((float(d[1]) + float(d[5])) / 10)


def prepare(directory, spec, fetch):
    stamp, start, _, b, _ = spec
    x = read(directory, spec, fetch)
    t, az, d, noise = peaks(x)
    bout = row("2022-bouts.csv", stamp)
    begin, end, a = (float(bout[k]) for k in ("begin", "end", "bearing"))
    times = t / FS + start
    candidates = np.flatnonzero(sector(az, a) & (times >= begin - .05) &
                                (times <= end + .05) & (d[:, 9] > .55))
    kept = []
    for i in sorted(candidates, key=lambda i: -d[i, 1]):
        if all(abs(t[i] - t[j]) > 2.5 * FS for j in kept):
            kept.append(i)
    events = [(t[i], power(d[i])) for i in sorted(kept)]
    history = np.flatnonzero(sector(az, b) & (times >= begin - 40) & (times < begin - 5))
    if not events or not len(history) or np.max(abs(x)) >= 1:
        raise ValueError(stamp)
    j = history[d[history, 1].argmax()]
    print("#", stamp, "A candidates/kept", len(candidates), len(events),
          "B prior", len(history), "probe sample in file", t[j] + start * FS,
          "SNR", round(float(d[j, 1]), 2))
    return x, events, noise, t[sector(az, b)], t[j], power(d[j])


def clip(x, at, left, right, gain):
    n = left + right
    i = np.arange(n)
    taper = np.minimum(1, np.minimum(i, n - 1 - i) / 80)
    return (x[:, at-left:at+right] * (gain * taper)).astype("f4")


def scenes(x, t, noise, donor, other_t, p, shift):
    s = t // FS
    real = x[:, (s-1)*FS:(s+2)*FS]
    ref = x[:, (s-3)*FS:s*FS]
    yield "ref", ref
    yield "real", real
    center = FS + t % FS
    for level in (17, 23):
        gain = np.sqrt(noise * 10**(level / 10) / p)
        for kind, at, left, right in [("full", other_t, 800, 5600),
                                      ("sea", other_t + shift*FS, 800, 5600),
                                      ("short", other_t, 160, 160)]:
            y = ref.copy()
            y[:, center-left:center+right] += clip(donor, at, left, right, gain)
            yield kind + str(level), y


def targets(x, b):
    if np.max(abs(x)) >= 1:
        raise ValueError("clipping")
    t, az, _, _ = peaks(x)
    return t[sector(az, b)]


def trial(own, other, spec, shift):
    stamp, start, _, b, _ = spec
    x, events, noise, natural, probe, bp = own
    donor, foreign = other[:2]
    for i, (t, _) in enumerate(events):
        u, p = foreign[i % len(foreign)]
        n = noise[t // FS - 2]
        tests = dict(scenes(x, t, n, donor, u, p, shift))
        loc = FS + t % FS + LAGS
        existing = np.concatenate([targets(y, b) for y in tests.values()])
        valid = [k for k in loc if not np.any(abs(existing - k) <= 32)]
        before, at, after = np.searchsorted(natural, [t - 4000, t, t + 4000])
        print("#", stamp[:8], "file sample", t + start * FS, "natural B", at-before, after-at,
              "eligible", len(valid))
        for level in (14, 20):
            pulse = clip(x, probe, 160, 160, np.sqrt(n * 10**(level / 10) / bp))
            masks = []
            for y in tests.values():
                hits = []
                for k in loc:
                    if k not in valid:
                        hits.append("-")
                        continue
                    mixed = y.copy()
                    mixed[:, k-160:k+160] += pulse
                    hit = np.any(abs(targets(mixed, b) - k) <= 32)
                    hits.append("1" if hit else "0")
                masks.append("".join(hits))
            print(stamp[:8], i, level, *masks, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--later", action="store_true", help="post hoc background check")
    args = parser.parse_args()
    recordings = [prepare(args.directory, f, args.fetch) for f in FILES]
    print("date event B ref real full17 sea17 short17 full23 sea23 short23")
    for j, spec in enumerate(FILES):
        trial(recordings[j], recordings[1-j], spec, 2 if args.later else -2)
