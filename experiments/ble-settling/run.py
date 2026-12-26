"""Aggregate acoustic stability diagnostics. Four permitted recordings, no navigation."""
import hashlib
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import soundfile as sf

FS, STEP = 16000, 80000
FILES = {
    "150618": ("384", "28253f153a59d9be86a954c0b0e8b84261e64c089b9e407f9bd80a7d63f2e3de"),
    "145956": ("705", "fe1eec8206a481f33faadc48f007a59c67119938db436ad62cdf811cdbf31c1a"),
    "151956": ("705", "eecfd36f355730c34c118135b0f8c4e6916ca791cebfc255b37c1ab88f7565ad"),
    "153956": ("705", "e1a776516e74677c9f566ebd0746944a4c6ed553e3d6282969e6875beb196724"),
}
PHASE = ((400, 3500), (800, 3000))
LOW = ((20, 100), (30, 80), (20, 150))


def read_phase_and_power(folder, stamp):
    serial, digest = FILES[stamp]
    path = folder / f"AMAR{serial}.20191028T{stamp}Z.flac"
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("input mismatch")
    i, j = np.array(list(combinations(range(4), 2))).T
    fi = np.fft.rfftfreq(1024, 1/FS)
    fl = np.fft.rfftfreq(STEP, 1/FS)
    offsets = np.arange(0, STEP-1024, 512)[:, None] + np.arange(1024)
    assert len(offsets) == 155
    low, phase, previous = [], [], None
    with sf.SoundFile(path) as f:
        assert (f.samplerate, f.channels) == (FS, 4)
        for _ in range(len(f)//STEP):
            x = f.read(STEP, dtype="float64").T
            spectrum = np.fft.rfft(x[:, offsets]*np.hanning(1024))
            c = np.mean(spectrum[j]*spectrum[i].conj(), axis=1)
            p = c/(np.abs(c)+1e-20)
            if previous is not None:
                agree = (p*previous.conj()).real
                phase.append([1 - agree[:, (fi >= a) & (fi <= b)].mean()
                              for a,b in PHASE])
            previous = p
            low.append([])
            fraw = np.fft.rfft(x*np.hanning(STEP))
            for a, b in LOW:
                y = fraw[:, (fl >= a) & (fl <= b)]
                res = np.sum(abs(y-y.mean(axis=0))**2)
                total = np.sum(abs(y)**2)
                low[-1].append(10*np.log10(max(1e-30,res)/max(1e-30,total)))
        print(stamp, "blocks", len(low), "unused samples", len(f)%STEP)
    return np.array(phase).T, np.array(low).T


def pairing(data):
    def midpoints(s, correction):
        n = data[s][1].shape[1]
        h, m, sec = int(s[:2]), int(s[2:4]), int(s[4:])
        return 3600*h + 60*m + sec + correction + 2.5 + 5*np.arange(n)
    a, b = midpoints("150618", -51), midpoints("145956", 0)
    distance = abs(a[:,None]-b[None,:])
    nearest = np.argmin(distance, axis=1)
    ai = np.flatnonzero(distance.min(axis=1) <= 2.5)
    bi = nearest[ai]
    assert all(np.all(np.diff(indices)==1) for indices in (ai,bi))
    return ai, bi


def split(v, l, refs):
    if len(l) < 24 or len(v) != len(l)-1 or not np.isfinite(np.r_[l, v]).all():
        raise ValueError("insufficient data")
    cuts = np.arange(12, len(l)-11)
    before_v = np.array([np.median(v[:k-1]) for k in cuts])
    after_v = np.array([np.median(v[k:]) for k in cuts])
    before_l = np.array([np.median(l[:k]) for k in cuts])
    after_l = np.array([np.median(l[k:]) for k in cuts])
    j = np.minimum((before_v-after_v)/.10, (before_l-after_l)/3)
    best = np.argmax(j)
    ok = j >= 1
    for ref_v, ref_l in refs:
        ok &= (after_v <= ref_v+.05) & (abs(after_l-ref_l) <= 3)
    choices = cuts[ok]
    values = (before_v[best], after_v[best], before_l[best], after_l[best])
    return cuts[best], j[best], values, choices


def score(d, vi, li):
    ai, bi = pairing(d)
    def series(stamp, indices):
        v, l = d[stamp]
        return v[vi,indices[:-1]], l[li,indices]
    early = d["145956"][0][vi], d["145956"][1][li]
    others = [(d[s][0][vi], d[s][1][li]) for s in ("151956","153956")]
    refs = [(np.median(v),np.median(l)) for v,l in others]
    print("phase", PHASE[vi], "low", LOW[li], "matched", len(ai))
    print("later medians V,L", *(f"{v:.5f},{l:.4f}" for v,l in refs))
    print("series cut_s J V_pre V_post L_pre L_post qualifying first_s last_s")
    tests = [early, *others, series("150618",ai), series("145956",bi)]
    competitors = []
    for name, (v, l) in zip(("early", "later1","later2","A-part","B-part"), tests):
        k, j, vals, eligible = split(v, l, refs)
        start = {"A-part":ai[0], "B-part":bi[0]}.get(name, 0)
        bounds = (eligible[[0,-1]]+start)*5 if len(eligible) else ("-", "-")
        print(name,(k+start)*5, f"{j:.5f}", *(f"{x:.5f}" for x in vals),
              len(eligible), *bounds)
        if name == "early":
            main_k, main_j, valid = k, j, k in eligible
        elif name != "B-part":
            competitors.append(j >= 1)
    v, l = early
    n = sum(split(v, np.roll(l, t), refs)[1] >= main_j for t in range(1,len(l)))
    post = sum(bi >= main_k)
    passed = valid and not any(competitors) and n*10 < len(l)-1 and post >= 12
    print("rotations >= observed", n, "of", len(l)-1, "matched post", post,
          "chosen qualifies", bool(valid), "rivals", sum(competitors), "pass", bool(passed))


def main(folder):
    data = {s:read_phase_and_power(folder, s) for s in FILES}
    for vi,li in ((0,0),(0,1),(0,2),(1,0)):
        score(data,vi,li)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
