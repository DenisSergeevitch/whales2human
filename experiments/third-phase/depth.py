"""T-3048. Retrospective surface and depth checks on the two FORK dates."""
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"tools")]
import s06
from score import Data, S, FORK, pairs, report

DIGEST = {
    "sw078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw085a": "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
}


def windows(p, fs, instant):
    def segment(a, b):
        lo, hi = [-(-((instant+x*S)*fs)//S) for x in (a, b)]
        assert 0 <= lo < hi <= len(p) and hi-lo == fs*(b-a)
        assert np.all(np.isfinite(p[lo:hi]))
        return p[lo:hi]

    base, prev, short, long = [float(np.median(segment(a, a+1))) for a in (-1,-5,3,9)]
    return base, base-prev, short-base, long-base, float(min(segment(-7,12)))


def run(root):
    data = Data(root)
    panel = pairs([r for r in data.entries() if r.who == FORK])
    assert {c.b.tag for c, _ in panel} == set(DIGEST)
    for c, rr in panel:
        tag = c.b.tag
        f = root/"S06"/("sw15_"+tag[2:]+"prh10.mat")
        assert sha256(f.read_bytes()).hexdigest() == DIGEST[tag]
        m = s06.loadmat(f, variable_names=["p","fs"], repair=("faults","end"))
        p, rate = m["p"].ravel(), m["fs"].item()
        assert int(rate) == rate
        print(tag, rate, s06.notes(m))
        print("shift role phase prior change-pre change-4 change-10 min shallow matched Y Z")
        for shift in (0,-1,1):
            keep = []
            for r in [c]+rr:
                vals = windows(p, int(rate), r.t+shift*S)
                if r == c:
                    target = vals
                similar = abs(vals[0]-target[0]) <= 10 and abs(vals[1]-target[1]) <= 2
                if similar and r != c:
                    keep.append(r)
                print(shift, "C" if r.third else "R", r.phase,
                      *[f"{v:.2f}" for v in vals], int(vals[-1] < 2),
                      int(similar), data.value(r,"Y"), data.value(r,"Z"))
            report(data, "depth", [(c, keep)])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
