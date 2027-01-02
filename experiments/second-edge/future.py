"""Keep the whole shared grid. Change a single noise scalar on each pass."""
import csv
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shift import (FS, H, D, lander, sound, angles, tables, beat, selected,
                   prepared, detect)

KEYS = ("week season recording case sample displacement single "
        "oldG newG oldP newP Ggain GgainGate Gloss GlossGate "
        "Pgain PgainGate Ploss PlossGate gainPower gainSNR lossPower lossSNR").split()


def settings(x, u, cal):
    a = (u//FS-2)*FS
    y, e = prepared(x[:, a:a+5*FS])
    z = (u-a)//8*8
    start = z-FS//2
    orig, den = detect(y, e, cal, start)
    # Estimate the same scalar separately from the squared signal.
    def level(left):
        chunks = y[:, left-4:left+FS-4].astype(float).reshape(4, -1, 8)
        return np.median((chunks**2).sum(axis=(0, 2))/8)

    assert np.isclose(den, level(start), rtol=1e-12, atol=0)
    prior = level(z-FS)
    assert prior > 0
    i = start % FS
    j = i + (len(e)-i)//FS * FS

    def gate(energy, nf, threshold, mind):
        block = (start-i)//FS
        assert nf[block] == den
        nf[block] = prior
        return D.pick(energy, nf, threshold, mind)

    old = lander._band, lander._energy, lander._pick
    try:
        lander._band = lambda row, sos: row
        lander._energy = lambda yy, width: e[i:j]
        lander._pick = gate
        d, levels = lander.detect(y[:, i:j])
    finally:
        lander._band, lander._energy, lander._pick = old
    t, az, snr, _ = angles(d, cal)
    new = np.rint(t*FS).astype(int)+i, az, snr
    return y, z, orig, new, den, prior


def measure(bundle, sector):
    y, z, orig, new, den, prior = bundle

    def cut(t):
        return {int(i) for i in t if z-3*H <= i < z-H}

    def events(stream):
        t, az, snr = stream
        p = cut(t[abs(beat.turn(az-sector)) < 6])
        g = cut(np.rint(beat.hunting(t/FS, az, snr, sector)*FS))
        assert g <= p
        return g, p

    go, po = events(orig)
    gn, pn = events(new)

    def verify(changes, present, absent):
        crossing, power, snr = set(), set(), set()
        for i in changes:
            value = (y[:, i-4:i+4].astype(float)**2).sum()/8
            assert value > 15*present and np.float32(10*np.log10(value/present)) > np.float32(11.8)
            if value <= 15*absent:
                power.add(i)
            if np.float32(10*np.log10(value/absent)) <= np.float32(11.8):
                snr.add(i)
        crossing = power | snr
        return crossing, power, snr

    up, up_p, up_s = verify(pn-po, prior, den)
    down, down_p, down_s = verify(po-pn, den, prior)
    return list(map(len, [go, gn, po, pn, gn-go, (gn-go)&up, go-gn, (go-gn)&down,
                          pn-po, up, po-pn, down, up_p, up_s, down_p, down_s]))


def one(job):
    folder, work, r = job
    k = r["recording"]
    cal = tables(r["season"])[0]
    x = sound(folder, r)
    with np.load(work / (k+".npz")) as f:
        positions = f["positions"]
    out, cache, chosen = [], {}, {}
    for case, sector, s in positions:
        chosen[s] = min(chosen.get(s, case), case)
    for case, sector, s in positions:
        for offset in (0, -2, 2):
            u = int(s) + offset*FS
            if u not in cache:
                cache[u] = settings(x, u, cal)
            out.append([r["week"], r["season"], k, int(case), int(s), offset,
                        int(chosen[s] == case), *measure(cache[u], sector)])
    return out


if __name__ == "__main__":
    folder, work = map(Path, sys.argv[1:3])
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(KEYS)
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        for rows in pool.map(one, [(folder, work, r) for r in selected()]):
            w.writerows(rows)
            sys.stdout.flush()
