"""T-1484. Export matched indices on Python 3.8, score them on Python 3.11."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys

import numpy as np


def pinned(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(path)
    return runpy.run_path(str(path))


def export(root, pulse):
    sys.argv = ["replay", str(root), str(Path(__file__).with_name("id_waveform.py"))]
    with redirect_stdout(io.StringIO()):
        p = pinned(pulse, "fc08fe9500aa6a4cb396340703cd7e09c65844794589035b309c1663a47b5e5e")
    g = p["g"]
    assert len(g["idx"]) == 231
    with (root/"S01/DominicaCodas.csv").open(encoding="utf-8-sig") as src:
        types = {i:r["CodaType"] for i,r in enumerate(csv.DictReader(src),2)}
    rows = {}
    for i in g["idx"]:
        line = g["links"][i][0]
        marks = list(p["peaks"](i))
        if g["dc"][line]["n"] == len(marks) == 5 and types[line] != "5-NOISE":
            rows[i] = [g["day"][i], types[line], g["labels"][i], marks]
    assert len(rows) == 146
    print(json.dumps(rows, sort_keys=True))


if __name__ == "__main__" and sys.argv[1] == "export":
    export(Path(sys.argv[2]), Path(sys.argv[3]))
    sys.exit(0)


def conflicts(audio, times):
    w = 1102
    blocks = defaultdict(list)
    for i,x in audio.items():
        for k in range(0,len(x)-w+1,w):
            b = x[k:k+w]
            if np.ptp(b):
                blocks[b @ b].append((i,k))
    keys = np.array(sorted(blocks))
    matches = set()
    for i,x in audio.items():
        prefix = np.r_[0,np.cumsum(x*x)]
        energy = prefix[w:]-prefix[:-w]
        idx = np.searchsorted(keys,energy)
        for k in np.flatnonzero(np.r_[keys,-1][idx] == energy):
            for j,h in blocks[energy[k]]:
                if i != j and np.array_equal(x[k:k+w],audio[j][h:h+w]):
                    matches.add(tuple(sorted((i,j))))
    similar = {(i,j) for i,j in combinations(times,2)
               if max(abs(np.diff(times[i])-np.diff(times[j]))) <= 88}
    print("PCM and gap pairs", len(matches), len(similar))
    return {i for pair in matches | similar for i in pair}


def select(audio, times, rows):
    keep = sorted(set(rows)-conflicts(audio, times),
                  key=lambda i: sha256(str(i).encode("ascii")).digest())
    assert len(keep) == 75
    used = set()
    for i,j in combinations(keep,2):
        if i in used or j in used or rows[i][:2] != rows[j][:2]:
            continue
        t = np.sort(np.r_[times[i]-times[i][0],times[j]-times[j][0]+2205])
        if min(np.diff(t)) > 264.6:
            used.update([i,j])
            yield i,j


def mix(i,j,audio,times):
    offset = max(times[i][0], times[j][0]-2205)
    starts = [offset-times[i][0], offset+2205-times[j][0]]
    out = np.zeros(max(start+len(audio[q]) for start,q in zip(starts,(i,j))))
    marks = []
    for side,(start,q) in enumerate(zip(starts,(i,j))):
        x = audio[q].astype(float)
        cuts = x[times[q][:,None]+np.arange(-88,89)]
        dev = abs(cuts-cuts.mean(axis=1,keepdims=True)).max(axis=1)
        assert np.all(dev > 0)
        out[start:start+len(x)] += x/np.exp(np.mean(np.log(dev)))
        marks.extend((int(t+start),side) for t in times[q])
    t, origin = zip(*sorted(marks))
    return out, np.array(t), origin


def features(x,t,fs,h):
    if fs == 96000:
        f = h["features"](x,np.rint(t*320/147).astype(int),96)
    else:
        now = [h["pulse"](x,k,44) for k in t]
        earlier = [h["pulse"](x,k-1323,44) for k in t]
        if None in now+earlier:
            return None
        def shapes(v):
            return [max(abs(np.correlate(v[i][1],v[j][1],"full")[77:100]))
                    for i,j in h["PAIRS"]]
        f = np.r_[np.zeros(3), [abs(now[i][0]-now[j][0]) for i,j in h["PAIRS"]],
                  shapes(now),shapes(earlier)]
    if f is not None:
        f[:3] = np.log(np.diff(t)/44100)
    return f


def review(train, trials, h, pred, actual, y):
    """Post-score diagnostic. Capture only the frozen model's query softmax."""
    func = h["predict"]
    ns = func.__globals__
    original = ns["log_softmax"]
    scores = []

    def capture(values, axis):
        result = original(values, axis=axis)
        if len(values) == len(trials):
            scores.append(result.copy())
        return result

    assert len(trials) != len(train)
    ns["log_softmax"] = capture
    try:
        assert np.array_equal(func(train,trials),pred)
    finally:
        ns["log_softmax"] = original
    assert len(scores) == 4
    for name,s in zip(("T","TL","TLS"),scores[:3]):
        top = s.argmax(1)
        assert np.array_equal(np.where(np.exp(s.max(1)) >= .8,top,0),
                              pred[:,list(h["FEATURES"]).index(name)])
        forced = 1+s[:,1:].argmax(1)
        print("review",name,"copy alerts",sum((top > 0) & ~actual),
              "forced ties",sum((s[:,1] == s[:,2]) & actual & (y > 0)))
        for kind in (0,1,2):
            mask = actual & (y == kind)
            print("class",kind,"frozen",np.bincount(pred[mask,list(h["FEATURES"]).index(name)],minlength=3),
                  "top",np.bincount(top[mask],minlength=3),
                  "forced hits",sum(forced[mask] == kind) if kind else "-")


def evaluate(train, trials, h):
    arm = np.array([r["arm"] for r in trials])
    y = np.array([r["y"] for r in trials])
    dates = np.array([r["day"] for r in trials])
    same = np.array([r["same"] for r in trials])
    actual = arm == "AB"
    assert (sum(actual),sum(actual & (y > 0))) == (207,183)
    valid = np.array([r["x"] is not None for r in trials])
    pred = np.zeros((len(trials),4),dtype=int)
    pred[valid] = h["predict"](train,[r for r in trials if r["x"] is not None])
    print("missing",sum(~valid),"copy path pairs",sum(~actual & (y>0)))

    for tag in ("AB","AA","BB"):
        print("TLS emitting pairs",tag,Counter(r["pair"] for r,z in zip(trials,pred[:,2])
                                              if r["arm"] == tag and z))
    for r in trials:
        a,b,c,d = r["ids"]
        assert r["y"] == (1 if a != b and (a,b) == (c,d)
                           else 2 if a != b and (a,b) == (d,c) else 0)

    def report(label,mask):
        ab = mask & actual
        pos = sum(ab & (y>0))
        cells = []
        for p in pred.T[:3]:
            hit = sum(ab & (p == y) & (y>0))
            issued = sum(ab & (p>0))
            a,b = [sum(mask & (arm == side) & (p>0)) for side in ("AA","BB")]
            path = sum(mask & ~actual & (p>0) & (y>0))
            cells.append((int(hit),int(issued),int(a),int(b),int(path),
                          round(float(2*hit/(pos+issued+.5*(a+b))),6)))
        print(label,"AB pos AA BB",int(sum(ab)),int(pos),
              *[int(sum(mask & (arm == side))) for side in ("AA","BB")],cells)
    report("all",actual | ~actual)
    report("same",same)
    report("different",~same)
    for day in sorted(set(dates)):
        report(day,dates == day)
        report("omit "+day,dates != day)
    assert valid.all()
    review(train, trials, h, pred, actual, y)


def main(root, bootstrap):
    from scipy.io import wavfile
    from scipy.signal import resample_poly
    payload = sys.stdin.buffer.read()
    assert sha256(payload).hexdigest() == "2c4fc99a5566062b3e2a411bf9edde4781cdbfd217e64aa4578f0a01f2771ca2"
    rows = {int(i):r for i,r in json.loads(payload).items()}
    times = {i:np.array(r[3]) for i,r in rows.items()}
    digest = sha256(b"".join(sha256((root/"S07"/f"{i}.wav").read_bytes()).digest()
                              for i in range(1,363)))
    assert digest.hexdigest() == "3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3"
    audio = {}
    for i in rows:
        fs,x = wavfile.read(root/"S07"/f"{i}.wav")
        assert fs == 44100 and x.dtype == np.int16 and x.ndim == 1
        audio[i] = x.astype(np.int64)
    pairs = list(select(audio,times,rows))
    assert len({k for pair in pairs for k in pair}) == 64
    counts = Counter((rows[i][0],rows[i][2]==rows[j][2]) for i,j in pairs)
    print("pairs",counts)
    assert len(pairs) == 32 and sum(rows[i][2]==rows[j][2] for i,j in pairs) == 21
    h = pinned(bootstrap, "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9")
    train = h["load"](root,False)[0]
    for rate in (96000,44100):
        print("rate",rate)
        trials = []
        for i,j in pairs:
            for arm,u,v in (("AB",i,j),("AA",i,i),("BB",j,j)):
                x,marks,ids = mix(u,v,audio,times)
                if rate == 96000:
                    x = resample_poly(x,320,147)
                for k in range(7):
                    t = marks[k:k+4]
                    if t[3]-t[0] <= 26460 and min(np.diff(t)) > 264.6:
                        trials.append(dict(pair=(i,j),day=rows[i][0],same=rows[i][2]==rows[j][2],
                                           arm=arm,ids=ids[k:k+4],y=h["label"](ids[k:k+4]),
                                           x=features(x,t,rate,h)))
        evaluate(train,trials,h)


if __name__ == "__main__":
    main(Path(sys.argv[2]),Path(sys.argv[3]))
