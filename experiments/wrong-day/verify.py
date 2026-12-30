"""Independent recount. Scan each target against a time-sorted bank, no flank index."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np
from scipy.signal import sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import prepare

MANIFEST = prepare.roster()
CUTOFF = np.cos(np.pi/30)
CLOCKS = "q half linear mirror early late".split()


def group(t):
    return MANIFEST[t]["date"]


def device(t):
    return MANIFEST[t]["device"]


def endpoint(t):
    return 2752000 if t.startswith("B") else 3712000


def cones(t, u, stop):
    for i, a in enumerate(t):
        if 128000 <= a < stop:
            first, last = bisect_left(t, a-22400), bisect_right(t, a+60800)
            ok = (u[first:last]*u[i]).sum(axis=1) >= CUTOFF
            yield int(a), t[first:last][ok]


def trains(t, u, stop):
    for a, local in cones(t, u, stop):
        before = local[local <= a-2400]
        if not len(before):
            continue
        values = [int(before[-1]), a]
        for x in local:
            if x >= values[-1]+2400:
                values.append(int(x))
                if len(values) == 5:
                    break
        if len(values) == 5:
            x, y, z, w = sorted(b-a for a, b in zip(values, values[1:]))
            if x >= 5600 and w <= 19200 and 5*x >= 2*(y+z) and 5*w <= 3*(y+z):
                yield tuple(values)


def bank(out, site):
    result = {}
    for w in MANIFEST:
        if w[0] == site:
            with np.load(out / "marks" / (w+".npz"), allow_pickle=False) as f:
                seq = list(trains(f["t"], f["u"], endpoint(w)))
                assert seq == list(map(tuple, f["w"])), w
                result[w] = seq
    return result


def candidates(t, all_w, marks):
    """Look up predicted centers on the local timeline, just as in the parent."""
    allowed = {w: seqs for w, seqs in all_w.items() if device(t) != device(w)
               and (group(t) != group(w) or MANIFEST[t]["window"] == MANIFEST[w]["window"])}
    offers = {w:[] for w in allowed}
    data = sorted((s[1], w, s) for w, seqs in allowed.items() for s in seqs)
    if not data:
        return offers, {}
    centers = np.array([r[0] for r in data])
    relative = np.array([r[2] for r in data])[:, [0, 3, 4]]-centers[:, None]
    contexts = {}
    for a, vals in cones(marks.t, marks.u, endpoint(t)):
        if len(vals) < 4 or vals[0] > a-5504 or vals[-1] < a+16704:
            continue
        x, y = bisect_left(centers, a-32000), bisect_right(centers, a+32000)
        pos = a+relative[x:y]
        left = vals.searchsorted(pos-96)
        right = vals.searchsorted(pos+97)
        for j in np.flatnonzero((right-left == 1).all(axis=1)):
            p, b, n = map(int, vals[left[j]])
            if any(bisect_left(vals, g+2400) < bisect_right(vals, h-2400)
                   for g, h in ((p, a), (b, n))):
                continue
            mid = vals[bisect_left(vals, a+2400):bisect_right(vals, b-2400)]
            _, w, seq = data[x+j]
            offers[w].append((seq, (p, a, b, n), mid))
            if len(mid) == 0 and group(t) == group(w):
                contexts[a] = vals
    return offers, contexts


def controls(seq, f):
    P, A, M, B, N = seq
    p, a, b, n = f
    q = Fraction((B-M)*a+(M-A)*b, B-A)
    times = [q, Fraction(a+b, 2), Fraction(4*a+4*b-p-n, 6), a+b-q, q-1920, q+1920]
    line = Fraction(n-p, N-P)
    drift = max(abs(a-p-line*(A-P)), abs(b-p-line*(B-P))) <= 16
    flat = all(abs(y-x-a+A) <= 16 for x, y in zip((P, B, N), (p, b, n)))
    return [round(x) for x in times], int(drift), int(flat)


def other_times(others, f, local):
    p, a, b, n = f
    if not others:
        return []
    samples, tags = others
    diff = samples[:, [0, 3, 4]] - samples[:, 1:2] - [p-a, b-a, n-a]
    result = []
    for idx in np.flatnonzero((abs(diff) <= 96).all(axis=1)):
        P, A, M, B, N = seq = tuple(map(int, samples[idx]))
        if any(np.count_nonzero(abs(local-(k+a-A)) <= 96) != 1 for k in (P, B, N)):
            continue
        result.append((sum(abs(diff[idx])), tags[idx], A, seq,
                       Fraction((B-M)*a+(M-A)*b, B-A)))
    return result


def different_days(all_w, t):
    banks = {}
    for dev in set(map(device, all_w)) - {device(t)}:
        data = [(seq, w) for w, seqs in all_w.items() if device(w) == dev
                and group(t) != group(w) for seq in seqs]
        banks[dev] = (np.array([x for x, w in data]), [w for x, w in data]) if data else ()
    return banks


def details(raw, y, marks, origin, times, peak, shifts, row):
    """Cross-check the diagnostics at the reported peak without the Probe class."""
    import check
    assert int(row["clear"]) == all(np.all(abs(marks.t-k) > 64) for k in times[:4])
    q = times[0]-origin
    centers = q+np.arange(-64, 65)
    # Direct sums. Use each point's own second even when the search spans two.
    quiet = True
    for sec in np.unique(centers//16000):
        j = centers[centers//16000 == sec]
        start = sec*16000-4
        block = y[:, start:start+16000].reshape(4, -1, 8)
        limit = 15*np.median(np.square(block).sum(axis=(0, 2)))
        sums = np.square(y[:, j[:, None]+np.arange(-4, 4)]).sum(axis=(0, 2))
        quiet &= bool(np.all(sums <= limit))
    assert int(row["below"]) == quiet

    grid = np.arange(-64, 65)
    z = [np.interp(np.arange(-12, 20)+s, grid, channel[peak+grid])
         for s, channel in zip(shifts, y)]
    beam = sum(z[:3])
    k = (q//16000)*16000-4
    noise = np.median(np.square(y[:3, k:k+16000].reshape(3, -1, 8)).sum(axis=(0, 2)))
    power = np.square(beam[8:16]).sum()/noise if noise > 0 else 0
    side = min(check.cosine(z[i], z[(i+1)%3]) for i in range(3))
    fourth = check.cosine(z[3], beam)
    assert int(row["clip"]) == np.any(abs(raw[:, peak-32:peak+32]) >= .999)
    for name, value, unit in (("power", power, 1e-4), ("side", side, 1e-5), ("fourth", fourth, 1e-5)):
        assert abs(float(row[name])-value) <= .501*unit, (name, row[name], value)


def waveform(raw, y, marks, f, origin):
    import check
    i, j = [np.flatnonzero(marks.t == x).item() for x in f[1:3]]
    direction = -(marks.v[i]+marks.v[j])*16000/3000
    delays = np.array([sum(direction*d) for d in check.lander.VERT])
    def inspect(c, rev=False):
        return check.inspect(raw, y, c-origin, -delays if rev else delays)

    return inspect, delays


def verify_twin(twins, key, w, f, local, alternatives, inspect):
    pool = other_times(alternatives[device(w)], f, local)
    if not pool:
        assert key not in twins
        return
    row = twins.pop(key)
    _, tag, _, source, q = min(pool)
    assert row["w"] == tag and int(row["donors"]) == len(pool)
    assert tuple(int(row[k]) for k in "wP wA wM wB wN".split()) == source
    seq = sorted(d[-1] for d in pool)
    median = (seq[len(seq)//2]+seq[(len(seq)-1)//2])/2
    for k, center in (("nearest", round(q)), ("median", round(median))):
        assert int(row["at_"+k]) == center
        assert inspect(center) == (int(row[k]), int(row["off_"+k]))


def replay(t, all_w, out, caches, audio, links, cal, flows, gaps, twins):
    raw = prepare.read(MANIFEST[t], caches, audio)
    origin = int(MANIFEST[t]["origin"])
    marks = links.detect(raw, cal, origin)
    with np.load(out / "marks" / (t+".npz"), allow_pickle=False) as f:
        for k, x in zip(("t", "u", "v"), marks):
            assert np.array_equal(f[k], x)
    offers, contexts = candidates(t, all_w, marks)
    y = None
    totals, seen, alternatives = defaultdict(Counter), set(), {}
    for w, data in offers.items():
        day = group(w)
        cnt = totals[day]
        cnt.update(directions=1, trains=len(all_w[w]), trials=len(data))
        by_source = Counter(s[2] for s, f, m in data)
        by_target = Counter(f[1:3] for s, f, m in data)
        for seq, f, mid in data:
            if by_source[seq[2]] != 1 or by_target[f[1:3]] != 1:
                continue
            p, a, b, n = f
            cnt["unique"] += 1
            same = day == group(t)
            first = (same, a, b) not in seen
            seen.add((same, a, b))
            label = ("gaps", "visible", "crowded")[min(2, len(mid))]
            cnt[label if first else "duplicate"] += 1
            times, drift, flat = controls(seq, f)
            if len(mid):
                if first and len(mid) == 1:
                    for k, z in zip(CLOCKS, times):
                        cnt["time_"+k] += int(abs(z-mid[0]) <= 64)
                    if abs(times[0]-mid[0]) <= 64:
                        cnt["time_drift"] += drift
                        cnt["time_flat"] += flat
                continue
            row = gaps.pop((t, w, a, b))
            assert tuple(int(row[k]) for k in "wP wA wM wB wN p a b n".split()) == seq+f
            assert (int(row["keep"]), int(row["drift"]), int(row["flat"])) == (first, drift, flat)
            if y is None:
                y = sosfilt(links.lander.SOS, raw, axis=1).astype("f4").astype(float)
            inspect, shifts = waveform(raw, y, marks, f, origin)
            for k, when in zip(CLOCKS, times):
                ok, off = inspect(when)
                assert int(row[k]) == ok, (t, w, a, k)
                if k == "q":
                    assert int(row["at_q"]) == when and int(row["offset"]) == off
            peak = times[0]-origin+int(row["offset"])
            details(raw, y, marks, origin, times, peak, shifts, row)
            assert int(row["reverse"]) == inspect(times[0], True)[0]
            if same and first:
                if not alternatives:
                    alternatives = different_days(all_w, t)
                verify_twin(twins, (t, a, b), w, f, contexts[a], alternatives, inspect)
    for day, counts in totals.items():
        row = flows.pop((t, day))
        assert all(int(row[k]) == counts[k] for k in row if k not in ("t", "wday")), (t, day)


def main(out, caches):
    audio, links = prepare.parents(prepare.stage(out))
    cals = {r["amar"][-3:]:links.calibration(r)
            for r in audio.rows(audio.INDEX / "recorders.csv") if r["recorder"] in audio.UNITS}
    norway = {"T": np.eye(3)*(links.lander.EDGE*1468)/(.385*links.lander.C)}

    def load(name, key):
        data = prepare.rows(out/(name+".csv"))
        table = {key(r): r for r in data}
        assert len(table) == len(data)
        return table

    flows = load("flow", lambda r: (r["t"], r["wday"]))
    gaps = load("gaps", lambda r: (r["t"], r["w"], int(r["a"]), int(r["b"])))
    twins = load("twins", lambda r: (r["t"], int(r["a"]), int(r["b"])))
    for site in "BN":
        all_w = bank(out, site)
        for i, t in enumerate(all_w, 1):
            replay(t, all_w, out, caches, audio, links, cals.get(device(t), norway),
                   flows, gaps, twins)
            if i%16 == 0:
                print(site, i, "verified", flush=True)
    assert not (flows or gaps or twins)
    print("Trains, candidates, retained links, visible times, waveform hits and donors agree.")


if __name__ == "__main__":
    main(*prepare.options(sys.argv))
