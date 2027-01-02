"""Recount at identical lags on the same five seconds of filtered sound."""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from native import FS, D, lander, sound, angles, tables, beat, selected

Q = FS//4
H = FS//8
HEAD = ("week season recording case sample displacement full "
        "ordinary0 ordinaryBefore ordinaryAfter fixed0 fixedBefore fixedAfter "
        "shared split rawShared rawSplit mirrorShared mirrorSplit "
        "noise_dB mirror_dB").split()


def prepared(x):
    y = np.stack([D.band(row, lander.SOS) for row in x])
    return y, D.energy(y, 8)


def detect(y, e, cal, left, fixed=None):
    """Reuse identical filter and energy. Keep only complete aligned blocks."""
    i = left % FS
    j = i + (len(e)-i)//FS * FS

    def gate(energy, nf, threshold, mind):
        if fixed is not None:
            nf[:] = fixed
        return D.pick(energy, nf, threshold, mind)

    old = lander._band, lander._energy, lander._pick
    try:
        lander._band = lambda row, sos: row
        lander._energy = lambda yy, width: e[i:j]
        lander._pick = gate
        d, nf = lander.detect(y[:, i:j])
    finally:
        lander._band, lander._energy, lander._pick = old
    t, az, snr, _ = angles(d, cal)
    return (np.rint(t*FS).astype(int) + i, az, snr), nf[(left-i)//FS]


def settings(x, u, cal):
    a = (u//FS-2)*FS
    y, e = prepared(x[:, a:a+5*FS])
    assert len(e) == 5*FS
    v = u-a
    z = v//8*8
    fixed = np.median(e[z-6*Q:z-2*Q:8])
    assert fixed > 0
    orig, _ = detect(y, e, cal, 0)
    flat, _ = detect(y, e, cal, 0, fixed)
    shared, both = detect(y, e, cal, z-2*Q)
    right, later = detect(y, e, cal, z+H)
    left, earlier = detect(y, e, cal, z-H-FS)
    return (v, z, orig, flat, shared, right, left,
            10*np.log10(both/later), 10*np.log10(both/earlier))


def groups(stream, sector):
    t, az, snr = stream
    return beat.hunting(t/FS, az, snr, sector)*FS


def count(t, start):
    times = np.rint(t).astype(int)
    return np.count_nonzero((times >= start) & (times < start+Q))


def measure(bundle, sector):
    v, z, orig, flat, shared, right, left, db, past_db = bundle
    vals = []
    for stream in (orig, flat):
        g = groups(stream, sector)
        vals.extend(count(g, v+i*Q) for i in (0, -1, 1))
    sh, ri, le = [groups(stream, sector) for stream in (shared, right, left)]
    vals.extend([count(sh, z+H), count(ri, z+H)])
    for t, az, _ in (shared, right):
        vals.append(count(t[abs(beat.turn(az-sector)) < 6], z+H))
    vals.extend([count(sh, z-3*H), count(le, z-3*H), f"{db:.9f}", f"{past_db:.9f}"])
    return vals


def one(job):
    folder, work, r = job
    k = r["recording"]
    cal = tables(r["season"])[0]
    x = sound(folder, r)
    with np.load(work / (k+".npz")) as f:
        t, az, snr, positions = (f[n] for n in ("t", "az", "snr", "positions"))
    out, cache, bysector = [], {}, {}
    for case, sector, s in positions:
        if sector not in bysector:
            bysector[sector] = beat.hunting(t, az, snr, sector)*FS
        for offset in (0, -2, 2):
            u = int(s) + offset*FS
            if u not in cache:
                cache[u] = settings(x, u, cal)
            out.append([r["week"], r["season"], k, int(case), int(s), offset,
                        count(bysector[sector], u), *measure(cache[u], sector)])
    return out


if __name__ == "__main__":
    folder, work = map(Path, sys.argv[1:3])
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(HEAD)
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        for rows in pool.map(one, [(folder, work, r) for r in selected()]):
            writer.writerows(rows)
            sys.stdout.flush()
