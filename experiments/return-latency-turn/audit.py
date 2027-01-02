"""Second reconstruction for T-4059. No shared reader, event selector or solver."""

from bisect import bisect_left
from collections import defaultdict
from math import atan2, cos, degrees, log, pi, sin
from pathlib import Path
import gzip
import hashlib
import re
import struct
import sys

import numpy as np

SETS = (("199a", "199b", "199c"), ("182a", "182b"), ("186a", "186b"),
        ("244a", "245a"), ("255b", "255c"), ("259a", "259b"), ("241b", "241a"))
NAMES = {f"sw{year:02d}_{tag}": tag for year, block in zip(
    [5, 17, 17, 19, 19, 19, 19], SETS) for tag in block}


def text_vector(blob, at, n):
    for _ in range(n):
        size = struct.unpack_from(">i", blob, at+4)[0]
        at += 8
        yield blob[at:at+max(0, size)].decode("latin1")
        at += max(0, size)


def table(file, start, end, size, wanted):
    """Discover column offsets by length signatures, join to serialized names."""
    file.seek(start)
    raw = file.read(end - start + 4096)
    count = struct.unpack_from(">I", raw, 4)[0]
    names = list(text_vector(raw, end-start+8, count))
    pattern = b"[\x0a\x0d\x0e\x10]" + re.escape(struct.pack(">I", size))
    locations = [m.start() for m in re.finditer(pattern, raw[:end-start])]
    assert len(locations) == count
    out = {}
    for key in wanted.split():
        pos = locations[names.index(key)]
        if raw[pos] == 16:
            values = list(text_vector(raw, pos+5, size))
        else:
            fmt = "d" if raw[pos] == 14 else "i"
            values = struct.unpack_from(f">{size}{fmt}", raw, pos+5)
            if key == "ind":
                loc = raw.index(struct.pack(">II", 16, 44), pos+5+4*size)
                levels = list(text_vector(raw, loc+8, 44))
                values = [levels[i-1] for i in values]
        out[key] = values
    return zip(*out.values())


def decode(rdata, clicks):
    for path, digest in zip([rdata, clicks], [
        "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9",
        "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    ]):
        with open(path, "rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Expected {digest}")

    rows, exposures = defaultdict(dict), defaultdict(list)
    buzz, rc = defaultdict(list), defaultdict(list)
    origin, audit = {}, defaultdict(list)
    with gzip.open(rdata) as f:
        for record in table(f, 177151528, 230734150, 37301,
                            "Deploy datetime depth_mean pitch_mean head_mean odba_rms "
                            "Session UPAS SON aud_deploy audits tagon sfromtot tagoff"):
            name, when, depth, pitch, head, effort, phase, extra, sonar, who, ok, on, s, off = record
            if name not in NAMES:
                continue
            k, t = NAMES[name], round(1000*when) + 60000
            if phase != "Baseline" or extra or sonar > 0:
                exposures[k].append((t, phase != "Baseline", bool(extra or sonar > 0)))
            if name == who and ok == 1 and on <= s and s+60 <= off:
                assert t not in rows[k]
                rows[k][t] = (depth, pitch, head, effort)
        for tag, start, dt, d, label, focal in table(
                f, 527381899, 534988661, 53567, "ind GMTtime sfromtot duration label FC"):
            if tag not in NAMES:
                continue
            k = NAMES[tag]
            origin.setdefault(k, round(1000*(start-dt)))
            left = round(1000*start)
            if k == "241b" and label in ("SOA", "EOA", "SON"):
                audit[label].append(left)
            if focal == 1 and np.isfinite(d) and d > 0 and label in ("RC", "BUZZ"):
                seq = rc if label == "RC" else buzz
                seq[k].append((left, round(1000*(start+d))))
    times = defaultdict(set)
    lookup = {name.encode(): k for name, k in NAMES.items()}
    with open(clicks, "rb") as f:
        next(f)
        for line in f:
            parts = line.split(b'"')
            if parts[3] in lookup:
                k = lookup[parts[3]]
                x = parts[2].strip()
                if x != b"NA" and np.isfinite(float(x)):
                    times[k].add(origin[k] + round(1000*float(x)))
    marks = {k: sorted(times[k]) for k in NAMES.values()}
    return rows, exposures, buzz, rc, marks, audit


def angle(first, second):
    d = second - first
    return degrees(atan2(sin(d), cos(d)))


def movement(seq):
    z, p, h, a = np.array(seq).T
    x = []
    for field in [z, np.rad2deg(p), np.log(a)]:
        x += [field[-1], np.diff(field)[-1], field[-1]-field[0], field.mean()]
    changes = np.rad2deg(np.angle(np.exp(1j * np.diff(h))))
    return x + [changes[-1], abs(changes[-1]), np.abs(changes).mean()]


def trains(tag, end, buzz, rc):
    out = []
    for n in (60000, 300000):
        bounds = [(max(a, end-n), min(b, end)) for a, b in rc[tag] if b > end-n and a < end]
        # Integrate the union by sweeping +1/-1 edges.
        changes = sorted([(a, 1) for a, _ in bounds] + [(b, -1) for _, b in bounds])
        active, prev, total = 0, end-n, 0
        for stamp, step in changes:
            if active:
                total += stamp-prev
            active += step
            prev = stamp
        out.extend([sum(0 <= end-b < n for _, b in buzz[tag]), total/1000])
    return out


def reconstruct(data, lag=15000, check=True):
    """Start with buzz ends, assign each to its only possible B boundary."""
    rows, exposures, buzz, rc, marks, audit = data
    for block in SETS:
        alerts = [rec for k in block for rec in exposures[k]]
        stop = min((end for end, leave, _ in alerts if leave), default=np.inf)
        for a in block:
            b = block[(block.index(a)+1) % len(block)]
            if b == "241b":
                continue
            boundaries = sorted(rows[b])
            choices = defaultdict(list)
            for s, e in buzz[a]:
                j = bisect_left(boundaries, e+lag+20000)
                if j < len(boundaries) and boundaries[j] < e+lag+80000:
                    choices[boundaries[j]].append((e, s))
            for t, options in sorted(choices.items()):
                c = t - lag
                e, s = max(options)
                if t >= stop or any(son and 0 <= t-end <= 3600000 for end, _, son in alerts):
                    continue
                if a == "241b":
                    u = c
                    if c-300000 < min(audit["SOA"]) or c > max(audit["EOA"]) or t >= min(audit["SON"]):
                        continue
                else:
                    u = max((x for x in rows[a] if x <= c), default=0)
                    if c-u >= 60000:
                        continue
                if s < u-300000 or any(0 <= z-e < 20000 for z, _ in buzz[a]):
                    continue
                if any(end <= t and max(abs(end-e), abs(start-s)) <= 1000 for start, end in buzz[b]):
                    continue
                choices_rc = [x for x, y in rc[a] if x >= e and min(y, e+20000) - x >= 3000]
                if not choices_rc:
                    continue
                r = min(choices_rc)
                click = marks[a]
                hits = click[bisect_left(click, r):bisect_left(click, r+3000)]
                usable = [(x, y, z) for x, y, z in zip(hits, hits[1:], hits[2:])
                          if 250 < y-x <= 2000 and 250 < z-y <= 2000]
                if check and not usable:
                    continue
                try:
                    A = [rows[a][u-j*60000] for j in reversed(range(5))] if a != "241b" else []
                    B = [rows[b][t-j*60000] for j in reversed(range(8))]
                except KeyError:
                    continue
                if not np.isfinite(A+B).all() or min(v[3] for v in A+B) <= 0:
                    continue
                if any(d < 100 or abs(p) > pi/3 for d, p, _, _ in A[-1:]+B[-1:]):
                    continue
                if (t+60000 not in rows[b] or not np.isfinite(rows[b][t+60000][2])
                        or any(t < end < t+120000 for end, _, _ in alerts)
                        or (a == "241b" and min(audit["SON"]) < t+60000)):
                    continue

                def features(history):
                    now = t if len(history) == 8 else t-180000
                    phase = (t % 86400000) * (pi/43200000)
                    vec = movement(history[-5:]) + trains(b, now, buzz, rc) + [sin(phase), cos(phase)]
                    vec += trains(a, c, buzz, rc)
                    vec += [(t-e)/1000, (e-s)/1000, len(options),
                            sum(20000 <= c-y < 80000 for _, y in buzz[b])]
                    if A:
                        vec += movement(A) + [abs(angle(history[-1][2], A[-1][2])),
                                              abs(history[-1][0]-A[-1][0])]
                    return vec

                target = rows[b][t+60000]
                y = abs(angle(B[-1][2], target[2]))
                y0 = abs(angle(B[4][2], B[5][2]))
                companion = marks[b]
                copy = False
                for x, y1, z in usable:
                    lo = bisect_left(companion, x-15000)
                    hi = bisect_left(companion, min(t, x+18000+10)+1)
                    seq = companion[lo:hi]
                    for i, j, k in zip(seq, seq[1:], seq[2:]):
                        if abs(i-x) <= 15000 and max(abs((j-y1)-(i-x)), abs((k-z)-(i-x))) <= 10:
                            copy = True
                flags = (abs(angle(B[-2][2], B[-1][2])) <= 30,
                         all(y > t or y <= t-120000 for _, y in buzz[b]),
                         abs(target[1]) <= pi/3,
                         "missing" if not companion else "match" if copy else "clear")
                yield ((a, b, t, u, e, r, int(r-e <= 7000)), features(B), y, features(B[:5]), y0, flags)


def regress(x, train, response):
    """Augment a free-intercept design with ridge pseudo-observations and solve by SVD."""
    mean = np.average(x[train], axis=0)
    z = x - mean
    sd = np.sqrt(np.mean(z[train]**2, axis=0))
    keep = sd >= 1e-9
    design = np.column_stack((np.ones(len(z)), z[:, keep] / sd[keep]))
    n = design.shape[1]
    prior = np.eye(n)[1:, :] * np.sqrt(train.sum() / 10)
    X = np.vstack([design[train], prior])
    Y = np.vstack([response[train], np.zeros((n-1, response.shape[1]))])
    return design[~train] @ np.linalg.lstsq(X, Y, rcond=None)[0]


def separate_fit(samples, pre=False, close=False, rotations=0):
    width = 29 if close else 46
    group = np.array([next(g[0][:3] for g in SETS if key[0] in g) for key, *_ in samples])
    x = np.array([v[1+2*pre][:width] for v in samples])
    y = np.array([v[2+2*pre] for v in samples])
    observed = np.array([v[0][-1] for v in samples])
    a = np.array([v[0][0] for v in samples])
    cues = np.tile(observed[:, None], (1, rotations+1))
    rng = np.random.default_rng(429)
    for col in range(1, rotations+1):
        for tag in np.unique(a):
            p = np.where(a == tag)[0]
            idx = (np.arange(len(p)) - rng.integers(0, len(p))) % len(p)
            cues[p, col] = observed[p[idx]]

    pred = np.zeros((len(y), 5+rotations))
    slope = np.zeros(len(y))
    for k in (["241"] if close else np.unique(group)):
        train = group != k
        pred[~train, 0] = y[train].mean()
        pred[~train, 1] = x[~train, 13]
        pred[~train, 2] = regress(x[:, :21], train, y[:, None]).ravel().clip(0, 180)
        joint = regress(x, train, np.column_stack((y, cues)))
        pred[~train, 3] = joint[:, 0].clip(0, 180)
        change = cues[~train] - np.clip(joint[:, 1:], 0, 1)
        slope[~train] = change[:, 0]
        pred[~train, 4:] = (pred[~train, 3:4] + 10*change).clip(0, 180)
    test = group == "241" if close else np.ones(len(group), dtype=bool)
    return group[test], y[test], pred[test], slope[test]


def test_prefix(db, issued, cases):
    """Truncate rows and clip ongoing intervals, including at the edges of a decision."""
    for q in issued:
        keys = next(list(block) for block in SETS if q.a in block)
        truncated = {}
        for tag in keys:
            tr = db[tag]
            end = q.t - (15000 if tag == q.a else 0)
            truncated[tag] = tr._replace(
                minutes=[m for m in tr.minutes if m.start+60000 <= q.t],
                buzz=[(s, min(e, end+1)) for s, e in tr.buzz if s <= end],
                rc=[(s, min(e, end)) for s, e in tr.rc if s < end],
                clicks=tr.clicks[tr.clicks <= end])
        test = cases.issue(cases.Screen(truncated, keys), q.a, q.b, q.t)
        # Whole-list availability is a retrospective copy diagnostic only.
        if isinstance(test, str) or test[:-1] != q[:-1]:
            raise AssertionError(f"History changed at {q.a} {q.t}")
    print("Unchanged after removing later observations:", len(issued))


def audit(rdata, clicks):
    if not __debug__:
        raise RuntimeError("Run without -O")
    raw = decode(rdata, clicks)
    samples = list(reconstruct(raw))
    core = [v for v in samples if v[0][0] != "241b"]
    result = separate_fit(core, rotations=999)

    # Only now access the first implementation.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import cases
    import score
    from bound import compare_bounds

    db = score.read(rdata, clicks)
    def check_keys(samples, **options):
        scored, issued, _ = cases.enumerate_cases(db, **options)
        assert len(scored) == len(samples)
        for v, (key, x, y, x0, y0, flags) in zip(scored, samples):
            q = v.issue
            assert key == (q.a, q.b, q.t, q.u, q.e, q.r, q.early)
            assert flags == (q.straight, q.quiet, v.level, q.copies)
            np.testing.assert_allclose(x + [y] + x0 + [y0], q.x + [v.y] + q.pre + [q.y0],
                                       rtol=0, atol=1e-8)
        return scored, issued

    def check_fit(label, second, first):
        group, y, forecasts, _ = second
        np.testing.assert_array_equal(group, first[0])
        np.testing.assert_allclose(y, first[2], atol=1e-8, rtol=0)
        np.testing.assert_allclose(forecasts, first[3], atol=1e-8, rtol=0)
        loss = np.mean([np.mean((forecasts[group == g] - y[group == g, None])**2, axis=0)
                        for g in np.unique(group)], axis=0)
        print(f"{label:13} {len(group):4}  shared {loss[3]:.6f}  timing {loss[4]:.6f}")
        return loss

    scored, issued = check_keys(samples)
    base = [v for v in scored if v.issue.a != "241b"]
    test_prefix(db, issued, cases)
    loss = check_fit("primary", result, score.forecast(base, draws=999))
    print("Rotations at least as good:", np.count_nonzero(loss[5:] <= loss[4]))
    check_fit("past", separate_fit(core, pre=True), score.forecast(base, pre=True))
    check_fit("close", separate_fit(samples, close=True), score.forecast(scored, close=True))
    for k in sorted(set(result[0])):
        left = [v for v, g in zip(core, result[0]) if g != k]
        right = [v for v in base if v.issue.group != k]
        check_fit("omit " + k, separate_fit(left), score.forecast(right))
    for label, params, settings in [("buffer 30", {"lag": 30000}, {"buffer": 30000}),
                                    ("labels only", {"check": False}, {"check": False})]:
        samples2 = list(reconstruct(raw, **params))
        scored2, _ = check_keys(samples2, **settings)
        check_fit(label, separate_fit([v for v in samples2 if v[0][0] != "241b"]),
                  score.forecast([v for v in scored2 if v.issue.group != "241"]))
    print("Keys and flags identical. Features, outcomes and predictions agree within 1e-8.")
    g, y, pred, slope = result
    compare_bounds(g, y, pred[:, 3], slope)


if __name__ == "__main__":
    audit(*sys.argv[1:])
