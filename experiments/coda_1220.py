"""T-1220. Use three previous delays to locate an injected direct arrival."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


def source(path, manifests):
    pins = {}
    for book in ("inputs.sha256", "may-audio.sha256"):
        for line in (manifests/book).read_text().splitlines():
            digest, name = line.split()
            if name.startswith("S04/"):
                pins[Path(name).name] = digest
    names = sorted(k[:-5] for k in pins if k.endswith(".flac"))
    assert len(names) == 27
    for key in names:
        for ext in (".flac", ".xls"):
            file = path/(key+ext)
            if sha256(file.read_bytes()).hexdigest() != pins[file.name]:
                raise ValueError("Check " + file.name)
        tab = xlrd.open_workbook(str(file)).sheet_by_index(0)
        marks = [round(t*60000) for i in range(1, tab.nrows)
                 for t in tab.row_values(i)[4:] if t != ""]
        pcm, fs = sf.read(path/(key+".flac"), dtype="int16")
        assert fs == 60000 and pcm.ndim == 1
        yield key, pcm.astype(float), marks


def donor(x, marks):
    for t in marks:
        if t < 84 or t+84 >= len(x) or abs(x[t-84:t+85]).max() >= 32735:
            continue
        u = x[t-60:t+61]
        p = t-60 + abs(u-u.mean()).argmax()
        a = np.hanning(48)*(x[p-24:p+24] - x[p-24:p+24].mean())
        a -= a.mean()
        if np.linalg.norm(a):
            return a/np.linalg.norm(a)


def blocks(x, marks, count):
    n = len(x)//1920
    count["full"] += n
    count["tail samples"] += len(x)-n*1920
    z = x[:n*1920].reshape(n,1920)
    mask = np.ones(n, bool)
    for t in marks:
        mask[max(0,(t-600)//1920):(t+600)//1920+1] = False
    count["marked"] += n-mask.sum()
    rail = (z.max(1) >= 32735) | (z.min(1) <= -32735)
    count["rail"] += (rail & mask).sum()
    mask &= ~rail
    flat = np.ptp(z, axis=1) == 0
    count["flat"] += (flat & mask).sum()
    idx = np.flatnonzero(mask & ~flat)
    count["retained"] += len(idx)
    if len(idx) < 384:
        return
    starts = np.linspace(0, len(idx)-4, 96).astype(int)
    w = z[idx[starts[:, None]+np.arange(4)]]
    return (w-w.mean(-1, keepdims=True))/w.std(-1, keepdims=True)


def simulate(z, a, b, c, start, lag, step, late):
    old = []
    for k in range(3):
        t = 72+lag-(3-k)*step
        x = z[k].copy()
        x[72:120] += 6*a
        x[t:t+48] -= 9*a
        old.append(60+np.correlate(x[132:840], -a).argmax())
    estimate = sorted(old)[1]
    q = start+lag*late
    base = z[3].copy()
    base[q:q+48] += 7*b
    for swap in (False, True):
        clean = base.copy()
        if swap:
            clean[start+lag:start+lag+48] += 9*c
        signal = clean.copy()
        signal[start:start+48] += 6*a
        if not swap:
            signal[start+lag:start+lag+48] -= 9*a
        for hit, x in enumerate((clean, signal)):
            m = np.correlate(x[72:1775], a)
            direct = m[:936]
            pair = (direct-1.5*m[estimate:estimate+936])/np.sqrt(3.25)
            oracle = (direct-1.5*m[lag:lag+936])/np.sqrt(3.25)
            yield swap, hit, estimate, np.stack((direct, pair, oracle))


def score(data, cuts):
    # Strongest direct, earliest direct, proposed pair and true lag.
    rows = []
    for name, j, start, lag, step, late, swap, hit, estimated, m in data:
        choices = np.where(m.max(1)>cuts, m.argmax(1)+72, -1)
        s, p, oracle = choices
        first = 72+(m[0]>cuts[0]).argmax() if s >= 0 else -1
        picks = np.array([s, first, p, oracle])
        error = picks-start
        rows.append((name, j, start, lag, step, late, swap, hit, estimated, picks,
                     picks>=0, abs(error)<=15, abs(error-lag)<=15))
    return rows


def show(data, train, local):
    control = np.stack([m.max(1) for *_, swap, hit, _, m in train if not swap and not hit])
    cuts = np.sort(control, axis=0)[-1-len(control)//20]
    print("local" if local else "transfer", "cutoffs", cuts.round(5))
    rows = score(data, cuts)
    for swap in (False, True):
        pop = [r for r in rows if r[6] == swap and r[7]]
        off = [r for r in rows if r[6] == swap and not r[7]]
        print("decoy" if swap else "copy", len(pop),
              "hits", np.sum([r[11] for r in pop], 0),
              "late", np.sum([r[12] for r in pop], 0),
              "missed", np.sum([~r[10] for r in pop], 0),
              "alarms", np.sum([r[10] for r in off], 0))
        if local or swap:
            continue
        print("lag within 15", sum(abs(r[3]-r[8])<=15 for r in pop))
        for drift in (False, True):
            for late in (False, True):
                q = [r for r in pop if bool(r[4]) == drift and r[5] == late]
                print("drift", int(drift), "B late", int(late), len(q),
                      np.sum([r[11] for r in q], 0), "late", np.sum([r[12] for r in q], 0))
        def margins(sub):
            rate = np.mean([r[11] for r in sub], 0)
            return rate[2]-rate[:2]
        files = sorted({r[0] for r in pop})
        omit = np.array([margins([r for r in pop if r[0]!=f]) for f in files])
        print("margins", margins(pop), "omissions", omit.min(0), omit.max(0))
        for r in (next((v for v in pop if v[12][2]), None),
                  next((v for v in pop if v[11][0] and not v[11][2]), None)):
            if r:
                print("failure", *r[:6], "estimated", r[8], "picks", r[9])


def run(path, manifests):
    rng = np.random.default_rng(121815)
    groups = {"sw140": {}, "sw143": {}}
    counts = {k:Counter() for k in groups}
    for name, x, marks in source(path, manifests):
        groups[name[:5]][name] = (donor(x, marks), blocks(x, marks, counts[name[:5]]))
    all_data = {}
    for day, g in groups.items():
        data = all_data[day] = []
        targets = [f for f, (_, z) in g.items() if z is not None]
        donors = [f for f, (a, _) in g.items() if a is not None]
        print(day, {k:int(v) for k,v in counts[day].items()}, "files", len(targets), len(donors))
        if len(targets) < 4 or len(donors) < 4:
            raise ValueError("inconclusive coverage")
        for name in targets:
            pool = [f for f in donors if f != name]
            for j, z in enumerate(g[name][1]):
                a,b,c = [g[pool[(j+k)%len(pool)]][0] for k in range(3)]
                start = int(rng.integers(72,1008))
                lag = (60,240,480,720)[j%4]
                step = (12 if lag>360 else -12) if (j//4)%2 else 0
                late = (j//8)%2
                for v in simulate(z, a,b,c, start, lag, step, late):
                    data.append((name, j, start, lag, step, late, *v))
    for day, data in all_data.items():
        print("test", day)
        show(data, next(v for d,v in all_data.items() if d!=day), False)
        show(data, data, True)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent)
