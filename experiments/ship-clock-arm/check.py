"""Clock and hull source grid on prior AMAR384 windows. Print aggregates only."""
from datetime import datetime
from functools import reduce
from hashlib import sha256
from itertools import product
from operator import xor
from pathlib import Path
import sys
import tarfile

import numpy as np


EARLY = "40c1d50d19fc6df5e927bdde9cd0bc2e2be6c3f63af647a57543715247c2288d"
RESULT = "27a47fad05a3d58decbf515c5cfb0860f3a9d21b84d0128e9aeeb18198d2193f"
BEAM = "61414b4bd8a6975030de3621a67e9fef5d1505a8a78b4bda99b9703b144adf77"
PINS = dict(line.split() for line in """ar20191027_0500.HDT c4d7d5b504b950137321de1594804d81f83d805e76ac07d490f3a953a3be0dcc
ar20191027_0900.HDT d97acd635d409c0e9a5ac494f397ee52a64a7427eadcb4c1193b1283c618edc6
ar20191027_1100.HDT 589462c19eb95868d624564be15ee634b26c2483f54535ea77c69b70c8f6a2bf
ar20191027_1200.HDT 8d070435cfadf6a473cb6243463c2d3572aa72758f5051d60ad2958d3e643197
ar20191027_2200.HDT 58bd9b563bd81d2c8e8b22c3549df551e47c9ae10df8943e6c05912f92aaef0a
ar20191028_0000.HDT e7915a875a113dd66e2c1a80e1229f7dc60fd13f35b1439e53745e99dbbf0bd3
ar20191028_0100.HDT 44d4c2c37fcba877ae5715cb538adcf66ff97ce2acc4fb8f4839a8463a83d133
ar20191028_0200.HDT 677a521da58c9d0efafa509d940fad7843ac971edb38f219910d9c14a0d2af39
ar20191028_0300.HDT 0bc61418ad5e99067cc133795b9498933e3b2f4ef0341ab980bf7b20d194d277
ar20191028_0600.HDT ddaa44eb1191dec47afbd87c408aa62df1f4d2e2d4ab333326e74c2184c98f58""".splitlines())
LAGS = np.array(sorted([*range(-10, 61, 5), 2, 51]))
ARMS = np.array(list(product(np.arange(-4, 5)/4, np.arange(-2, 3)/2)))
ZERO = np.flatnonzero((ARMS == 0).all(axis=1)).item()
NOMINAL = list(LAGS).index(2)


def verified(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("input digest mismatch")
    return raw


def module(path, digest):
    data = {"__name__": path.stem}
    exec(compile(verified(path, digest), str(path), "exec"), data)
    return data


def manifest(summary, base):
    rows = verified(summary, RESULT).decode().splitlines()
    base["checked"](("\n".join(rows[2:13])+"\n").encode(),
                    "ecce6ef3d6afbb9af91ffe7440dbc9c6d98711462ad6693d1ddfe1c5f8b613b0")
    files = []
    for line in rows[3:13]:
        key, _, _, _, _, size, md5 = line.split()
        second = (datetime.strptime(key, "%Y%m%dT%H%M%SZ") - base["EPOCH"]).total_seconds()
        digest, = [s.split()[1] for s in rows if s.startswith(key+" ") and len(s.split()) == 2]
        files.append((base["Candidate"](key, second, 0, 0, 0, 0, int(size), md5), digest))
    return sorted(files)


def records(path):
    logs = {}
    with tarfile.open(path, "r|gz") as arc:
        for m in arc:
            name = m.name.rsplit("/", 1)[-1]
            if name in PINS and m.name == "AR40/136187/data/"+name:
                buf = arc.extractfile(m).read()
                if sha256(buf).hexdigest() != PINS[name]:
                    raise ValueError("gyro digest mismatch")
                logs[name] = buf
                if len(logs) == len(PINS):
                    break
    assert set(logs) == set(PINS)
    return logs


def heading(log, date, start, q):
    series = {}
    for line in log.splitlines():
        parts = line.split()
        if len(parts) != 5 or parts[0] != b"NAV" or parts[3] != b"GYRO":
            continue
        if parts[1].replace(b"/", b"") != date.encode():
            continue
        h, m, s = parts[2].split(b":")
        sec = 3600*int(h)+60*int(m)+float(s)
        if not start-61 <= sec <= start+251:
            continue
        raw, _, checksum = parts[4].partition(b"*")
        if not raw.startswith(b"$HEHDT,") or not raw.endswith(b",T"):
            continue
        if f"{reduce(xor, raw[1:]):02X}".encode() != checksum.upper():
            continue
        angle = float(raw.split(b",")[1])
        if 0 <= angle < 360:
            series.setdefault(sec, angle)
    if not series:
        return np.full(q.shape, np.nan)
    t, a = np.array(sorted(series.items())).T
    j = np.searchsorted(t, q)
    left = np.maximum(j-1, 0)
    right = np.minimum(j, len(t)-1)
    best = np.where(abs(q-t[left]) <= abs(t[right]-q), left, right)
    return np.where(abs(t[best]-q) <= .5, a[best], np.nan)


def observations(f, digest, audio, logs, pos, nav, beam, base):
    verified(audio/("AMAR384."+f.stamp+".flac"), digest)
    day = int(f.second//86400)
    sound = base["observe"](audio, f, beam)
    hearing = beam["angles"](sound[:, :3], *base["TILTS"][day])[0] - base["NORTH"]
    t = f.second + base["MID"]

    def vector(q):
        r, bearing = beam["expected"](nav, pos, q)
        return r*np.exp(1j*np.deg2rad(bearing))  # north + i east

    r, expected = beam["expected"](nav, pos, t-2)
    near = (r >= 500) & (r <= 5000)
    original = near & (sound[:, 3] > .65)
    old = abs(beam["wrap"](hearing-expected))[original]
    q = t[:, None]-LAGS
    vessel = vector(q)
    key = "ar"+f.stamp[:8]+"_"+f.stamp[9:11]+"00.HDT"
    head = heading(logs[key], f.stamp[:8], f.second % 86400, q-day*86400)
    speed = abs(vector(t+3)-vector(t-7))/10
    keep = original & np.isfinite(speed) & np.isfinite(vessel+head).all(axis=1)
    print(f.stamp, "outside_or_missing weak accepted common",
          sum(~near), sum(near & ~original), len(old), sum(keep))
    data = hearing[keep], vessel[keep], head[keep], np.floor(speed[keep])
    return old, data


def day(files, *args):
    rows = []
    original = []
    for f, digest in files:
        old, group = observations(f, digest, *args)
        original.append(old)
        if len(group[0]) >= 8:
            rows.append(group)
    count = list(map(len, original))
    baseline = np.median([np.median(o) for o in original if len(o) >= 8])
    day_id = files[0][0].stamp[:8]
    targets = {"20191027": ([47, 13, 48, 47, 48], 4.643),
               "20191028": ([3, 48, 48, 48, 48], 4.812)}
    assert (count, round(baseline, 3)) == targets[day_id]
    print(day_id, "T-3429", f"{baseline:.3f}", "common files", len(rows))
    if len(rows) < 3:
        raise SystemExit("insufficient common files")
    return rows


def score(rows):
    sizes = [len(item[0]) for item in rows]
    heard, ship, head, bin_id = (np.concatenate(c) for c in zip(*rows))
    permutation = np.arange(len(heard))
    for speed in np.unique(bin_id):
        j = np.flatnonzero(bin_id == speed)
        permutation[j] = np.roll(j, -(len(j)//2))
    print("common blocks permuted", len(heard), np.sum(permutation != np.arange(len(heard))))
    hull = (238*ARMS[:, 0]+1j*50*ARMS[:, 1])*.3048  # WHOI dimensions in feet

    def matrix(h):
        points = ship[:, :, None]+np.exp(1j*np.deg2rad(h))[:, :, None]*hull
        err = abs((heard[:, None, None]-np.angle(points, deg=True)+180) % 360 - 180)
        cuts = np.split(err, np.cumsum(sizes)[:-1])
        return np.stack([np.median(x, axis=0) for x in cuts])

    return matrix(head), matrix(head[permutation])


def compare(fit, test):
    train, shuffled = [np.median(x, axis=0) for x in fit]
    candidates = list(product(range(len(LAGS)), range(len(ARMS))))
    families = {
        "fixed": [(NOMINAL, ZERO)],
        "clock": [k for k in candidates if k[1] == ZERO],
        "hull": [k for k in candidates if k[0] == NOMINAL],
        "joint": candidates,
        "permuted": candidates,
    }
    print("model train test leave_low leave_high test_file_errors")
    scores = {}
    for name, indices in families.items():
        perm = name == "permuted"
        errors = shuffled if perm else train

        def key(k):
            lag, arm = k
            a, b = ARMS[arm]
            return errors[k], abs(LAGS[lag]-2), a*a+b*b, LAGS[lag], a, b

        winner = min(indices, key=key)
        later = test[perm][:, winner[0], winner[1]]
        omit = [np.median(np.delete(later, j)) for j in range(len(later))]
        scores[name] = np.array([np.median(later), *omit])
        line = [errors[winner], np.median(later), min(omit), max(omit), *later]
        print(name, *(f"{x:.3f}" for x in line))
    delta = np.stack([x-scores["joint"] for k, x in scores.items() if k != "joint"])
    print("minimum gain overall leave_one", f"{delta[:, 0].min():+.3f}",
          f"{delta[:, 1:].min():+.3f}", "pass",
          bool(delta[:, 0].min() >= .5 and delta[:, 1:].min() > 0))
    close = train <= train.min()+.5
    later = np.median(test[0], axis=0)[close]
    delays = LAGS[close.any(axis=1)]
    print("near grid points lags min_s max_s hull_choices", close.sum(),
          len(delays), delays.min(), delays.max(), close.any(axis=0).sum())
    print("clock_only hull_only", bool(close[:, ZERO].any()), bool(close[NOMINAL].any()),
          "test_range", f"{later.min():.3f}", f"{later.max():.3f}")


def main(audio, folder, gyro, steering, selection, summary):
    base = module(selection, EARLY)
    beam = module(steering, BEAM)
    base["controls"](beam)
    files = manifest(summary, base)
    _, pos, nav = base["inputs"](folder)
    logs = records(gyro)
    args = audio, logs, pos, nav, beam, base
    train = day(files[:5], *args)
    test = day(files[5:], *args)
    compare(score(train), score(test))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("input validation requires assertions")
    main(*map(Path, sys.argv[1:]))
