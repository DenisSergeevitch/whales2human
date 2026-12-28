"""Frozen transfer of the prior pressure calculation to sw17_196a."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import before
import inputs
from tags import fmt

N = 10**9


def files(root):
    pins = dict(inputs.pins("echo-clock.sha256"))
    pins.update(inputs.pins("echo-audit.sha256"))
    names = ("sw17_196a_data.mat", "sw17_196a_dive.mat")
    return [inputs.verified(root / name, pins[name]) for name in names]


def records(root):
    one, two = files(root)
    whales = loadmat(one, squeeze_me=True, struct_as_record=False)["whale"]
    dives = loadmat(two, squeeze_me=True, struct_as_record=False)["diving"]
    assert len(whales) == len(dives) == 27
    retained = []
    for no, (w, d) in enumerate(zip(whales, dives), 1):
        assert w.dive_no == no and d.name == "sw17_196a" and d.depth_fs == 25
        size, length = len(d.depth_data), d.dive_end-d.dive_start
        assert size == len(d.pitch_data)
        stamps = np.unique(w.CLclean[np.isfinite(w.CLclean)]-d.dive_start)
        if abs(size-(round(25*length)+1)) > 1:
            print("truncated", no, "samples expected marks", size, round(25*length)+1, len(stamps))
        else:
            retained.append((no, stamps, length, d.depth_data))
    assert [x[0] for x in retained] == list(range(1, 27))
    assert sum(len(x[1]) for x in retained) == 152269
    return retained


def rows(stamps, length, native, cuts):
    t = np.rint(stamps*N).astype(np.int64)
    assert (np.diff(t) > 0).all()
    ok, beats, jitter = before.prefixes(t)
    cuts["too_short"] += 5
    cuts["pace"] += int((~ok).sum())
    inside = (t[5:] >= 62*N) & (5*t[5:]+11*beats < (length-30)*5*N)
    cuts["coverage"] += int((ok & ~inside).sum())
    ok &= inside
    grid = np.arange(2*(len(native)-1)//5+1)*2.5
    depth = np.array([np.interp(grid+shift, np.arange(len(native)), native,
                                left=np.nan, right=np.nan) for shift in (0, -1, 1)])
    k = (t[5:]//(N//10))-1
    bad = np.r_[0, np.cumsum(~np.isfinite(depth).all(axis=0))]
    valid = bad[(k-310).clip(0, len(grid))] == bad[(k+1).clip(0, len(grid))]
    cuts["nonfinite"] += int((ok & ~valid).sum())
    ok &= valid
    cuts["terminal"] += int(ok[-1])
    ok[-1] = False
    ids = np.flatnonzero(ok)
    i = k[ids]
    period = beats[ids]
    future = 5*(t[ids+6]-t[ids+5])
    label = np.select([(4*period <= future) & (future <= 6*period),
                       (9*period <= future) & (future <= 11*period),
                       future > 11*period], ["O", "R", "L"], "other")
    cuts.update(label.tolist())

    def p(offset):
        return depth[:, i[:, None]-offset+np.arange(-5, 6)].mean(-1)

    def bend(offset):
        return abs(p(offset-50)-2*p(offset)+p(offset+50))/5

    obs = np.rec.fromarrays([ids+6, t[ids+5], period, jitter[ids], depth[0, i],
                             (p(110)[0]-p(160)[0])/5, label],
                            names="id,t,period,jitter,depth,rate,kind")
    return obs, np.vstack([bend(55), bend(255)[0]]).T


def report(rows, tag):
    if not rows:
        print(tag, "no matches")
        return
    dives, matrix = zip(*rows)
    score = np.array(matrix)
    print(tag, len(rows), "dives", len(set(dives)), fmt(score.mean(0)))
    if len(set(dives)) > 1:
        drops = [score[np.array(dives) != d].mean(0) for d in set(dives)]
        print("drop_min", fmt(np.min(drops, 0)))
        print("drop_max", fmt(np.max(drops, 0)))


def run(root):
    cuts, output, total, example = Counter(), defaultdict(list), 0, None
    data = records(root)
    print("dive marks O R L other matched controls both rank")
    for no, stamps, duration, z in data:
        obs, motion = rows(stamps, duration, z, cuts)
        ranks, uses, both = [], 0, 0
        for j in np.flatnonzero(obs.kind == "R"):
            x = obs[j]
            dt = abs(obs.t-x.t)
            close = ((32*N <= dt) & (dt <= 180*N) & (abs(obs.period-x.period) <= N//20)
                     & (abs(obs.jitter-x.jitter) <= .05) & (abs(obs.depth-x.depth) <= 25)
                     & (abs(obs.rate-x.rate) <= .2))
            o, l = [np.flatnonzero((obs.kind == kind) & close) for kind in ("O", "L")]
            if len(o):
                uses += len(o)
                options = {"all": o, "nearest": [o[np.argmin(dt[o])]]}
                if len(l):
                    both += 1
                    options.update(shared_O=o, shared_L=l)
                for key, ix in options.items():
                    delta = motion[j]-motion[ix]
                    vote = (delta > 0)+.5*(delta == 0)
                    output[key].append((no, np.r_[vote.mean(0), delta.mean(0)]))
                    if key == "all":
                        ranks.append(vote[:, 0].mean())
                        if example is None and (vote[:, 0] == 0).any():
                            example = no, int(x.id), int(obs.id[ix[np.argmin(vote[:, 0])]])
        total += uses
        print(no, len(stamps), *(int((obs.kind == lab).sum()) for lab in ("O", "R", "L", "other")),
              len(ranks), uses, both, f"{np.mean(ranks):.6f}" if ranks else "-")
    assert sum(cuts.values()) == 152269
    print("cuts", sorted(cuts.items()))
    print("uses", total, "contrary dive R O", example)
    print("ranks then differences, each B B(-1 tick at 25Hz) B(+1 tick) B-20s")
    for key in ("all", "nearest", "shared_O", "shared_L"):
        report(output[key], key)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
