"""Independent chain and paired-control recount, reading files in 20 s chunks."""
from collections import Counter
from hashlib import sha256
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

gaps = dict(S=(2800,4700,4), R=(650,1350,7), B=(40,200,10))


def path(pts, kind):
    # Explicit prefixes. min on negative length breaks ties by earliest end,
    # then earliest predecessor, recursively.
    low, high, minimum = gaps[kind]
    candidates = []
    for x in pts:
        prev = min((p for p in candidates if low <= x-p[0] <= high),
                   key=lambda p: (-len(p), p), default=())
        candidates.append((x,)+prev)
    a = min(candidates, key=lambda p: (-len(p), p), default=())
    return set(a) if len(a) >= minimum else set()


def both(pts, order):
    left = path(pts, order[0])
    right = path(sorted(set(pts)-left), order[1])
    if not (left and right):
        return 0
    return int(sum(min(right) <= t <= max(right) for t in left) >= 2 and
               sum(min(left) <= t <= max(left) for t in right) >= 2)


def files(root):
    rows = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    labels = Counter()
    steady = []
    whole = []
    for row in rows[:6]:
        digest, name = row.split()
        f = root / name
        assert sha256(f.read_bytes()).hexdigest() == digest
        same = []
        with sf.SoundFile(f) as source:
            hz = source.samplerate
            assert hz == 44100 and source.channels == 1
            filt = signal.butter(3,[1000,9000],fs=hz,btype="band",output="sos")
            for _ in range(source.frames // (hz*40)):
                a = source.read(20*hz)
                b = source.read(20*hz)
                raw = np.r_[a,b]
                assert np.isfinite(raw).all() and raw.reshape(-1,hz).any(1).all()
                # 441 samples per ten bins. Use a separate sum for each width.
                z = signal.sosfiltfilt(filt,raw).reshape(-1,441)
                en = np.column_stack([(p*p).sum(1) for p in np.split(
                    z, [44,88,132,176,220,264,308,352,396], axis=1)]).reshape(40,-1)
                en /= np.maximum(np.quantile(en, .5, axis=1)[:,None],1e-16)
                t = signal.find_peaks(en.flatten(), distance=35, height=10)[0].tolist()
                whole.append(both(t,"RS"))
                for start in [0,20000]:
                    h = [v-start for v in t if start <= v < start+20000]
                    code = "".join(k for k in gaps if path(h,k)) or "-"
                    labels[code] += 1
                    if code == "S":
                        same.append(h)
        for i in range(1,len(same),2):
            serial = same[i-1] + [20000+v for v in same[i]]
            steady.append((both(serial,"RS"),both(serial,"SR")))
    print("halves",sorted(labels.items()))
    print("whole",sum(whole),len(whole))
    print("same S",len(steady),"fast first",sum(a for a,b in steady),
          "slow first",sum(b for a,b in steady))


if __name__ == "__main__":
    files(Path(sys.argv[1]))
