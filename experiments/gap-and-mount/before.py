"""Prior motion in ordinary, double and longer gaps. See before-plan.md."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs
import tags
import windows

SEC = 10**9


def prefixes(ns):
    past = np.lib.stride_tricks.sliding_window_view(np.diff(ns), 5)
    period = np.sort(past, axis=1)[:, 2]
    spread = abs(past-period[:, None]).max(1)
    ok = ((period >= 400000000) & (period <= SEC) & (spread*5 <= period)
          & (past.min(1) >= SEC//4) & (past.max(1) <= 3*SEC//2))
    return ok, period, spread/period


def features(a, p, k):
    def depth(offset):
        return p[k[:, None]-offset+np.arange(-5, 6)].mean(1)
    rate = (depth(110)-depth(160))/5
    # Compute only at the two requested times. No central +1 s sensitivity here.
    def motion(j):
        level = [p[j[:, None]+o+np.arange(-5, 6)].mean(1) for o in (-50, 0, 50)]
        bend = abs(level[2]-2*level[1]+level[0])/5
        tilt = tags.angle(a[j[:, None]+np.arange(-50, -29)].mean(1),
                          a[j[:, None]+np.arange(30, 51)].mean(1))
        return bend, tilt
    b, tilt = motion(k-55)
    early, early_tilt = motion(k-255)
    return rate, np.array([b, early, tilt, early_tilt]).T


def screen(tag, ts, dives, wear, a, p, cuts):
    ns = np.rint(ts*SEC).astype(np.int64)
    assert np.all(np.diff(ns) > 0) and len(a) == len(p) >= int(wear["off_whale_s"])*10
    key = tag[-4:]
    keep, beat, jitter = prefixes(ns)
    cuts["too_short"] += 5
    cuts["irregular"] += int((~keep).sum())
    t = ns[5:]
    left, right5 = t-32*SEC, 5*t+11*beat
    step = windows.STEP.get(key, -1000)

    def cut(eligible, name):
        cuts[name] += int((keep & ~eligible).sum())
        keep[:] &= eligible

    if key == "091a":
        cut((left > step*SEC) | (right5 < 5*step*SEC), "raw_step")
        adjust = (left > step*SEC)*11230000000
        left, right5, t = left-adjust, right5-5*adjust, t-adjust
    cut((left >= (int(wear["on_whale_s"])+30)*SEC)
        & (right5 < (int(wear["off_whale_s"])-30)*5*SEC), "wear")
    cut((left > (step+30)*SEC) | (right5 < (step-30)*5*SEC), "skip")
    dive = np.full(len(t), -1)
    for k, row in enumerate(dives):
        inside = (left >= int(row["start_s"])*SEC) & (right5 < 5*int(row["end_s"])*SEC)
        assert np.all(dive[inside] < 0)
        dive[inside] = k
    cut(dive >= 0, "dive")
    i = t//(SEC//10)-1
    bad = np.r_[0, np.cumsum(~np.isfinite(p) | ~np.isfinite(a).all(1))]
    cut(bad[(i-310).clip(0, len(p))] == bad[(i+1).clip(0, len(p))], "invalid")
    for start, end in windows.FAULT.get(key, ()):
        cut((i < start-10) | (i-310 > end+10), "fault")
    cut(np.arange(len(t)) != len(t)-1, "censored")
    u = np.flatnonzero(keep)
    ind = i[u]
    rate, motion = features(a, p, ind)
    if len(u):
        # Alter later readings and all later stamps for one accepted prefix per tag.
        r = len(u)//2
        k, pos = ind[r], u[r]+5
        alt = ns.copy()
        alt[pos+1:] += 10*SEC
        assert all(x[pos-5] == y[pos-5] for x, y in zip(prefixes(ns), prefixes(alt)))
        short_rate, short_motion = features(a[:k+1], p[:k+1], np.array([k]))
        assert i[u[r]]*(SEC//10) < t[u[r]]
        assert rate[r] == short_rate[0] and np.array_equal(motion[r], short_motion[0])

    # The first access to the following gap for classification.
    p5 = 5*(ns[u+6]-ns[u+5])
    b = beat[u]
    labels = np.select([(4*b <= p5) & (p5 <= 6*b), (9*b <= p5) & (p5 <= 11*b),
                        p5 > 11*b], ["O", "R", "L"], "other")
    cuts.update(labels.tolist())
    obs = np.rec.fromarrays([u+6, dive[u], ns[u+5], p[ind], rate, b, jitter[u], labels],
                            names="id,dive,t,depth,rate,beat,jitter,kind")
    return obs, motion


def contrasts(obs, motion, key, report, counts, example):
    totals = Counter()
    for j in np.flatnonzero(obs.kind == "R"):
        row = obs[j]
        dt = abs(obs.t-row.t)
        ok = ((obs.dive == row.dive) & (dt >= 32*SEC) & (dt <= 180*SEC)
              & (abs(obs.depth-row.depth) <= 25) & (abs(obs.rate-row.rate) <= .2)
              & (abs(obs.beat-row.beat) <= SEC//20) & (abs(obs.jitter-row.jitter) <= .05))
        regular, longer = [np.flatnonzero(ok & (obs.kind == kind)) for kind in ("O", "L")]
        if not len(regular):
            continue
        totals["R"] += 1
        counts["O"].append(len(regular))
        totals["uses"] += len(regular)
        nearest = regular[np.argmin(dt[regular])]
        choices = {"R-O": regular, "nearest": [nearest]}
        if len(longer):
            totals["both"] += 1
            counts["L"].append(len(longer))
            choices.update(common_O=regular, common_L=longer)
        for label, ix in choices.items():
            diff = motion[j]-motion[ix]
            wins = (diff > 0) + .5*(diff == 0)
            report[label].append((key, np.r_[wins.mean(0), diff.mean(0)]))
        if not example:
            other = regular[motion[regular, 0] > motion[j, 0]]
            if len(other):
                example.extend([key, int(row.id), int(obs.id[other[0]])])
    print(key, *(int((obs.kind == v).sum()) for v in ("O", "R", "L", "other")),
          totals["R"], totals["uses"], totals["both"])


def run(root):
    inputs.tags(root)
    times = windows.ticks(root/"clall.txt")
    wear = {r["tag"]: r for r in inputs.rows(inputs.WEAR)}
    dives = inputs.rows(inputs.NOSE)
    cuts, report, counts, example = Counter(), defaultdict(list), defaultdict(list), []
    print("tag O R L other matched_R O_uses both_R")
    for tag in inputs.TAGS:
        mat = loadmat(root/"S06"/(tag+"prh10.mat"), squeeze_me=True,
                      variable_names=["fs", "A", "p"])
        assert mat["fs"] == 10
        ds = [row for row in dives if row["tag"] == tag]
        obs, motion = screen(tag, times[tag], ds, wear[tag], mat["A"], mat["p"], cuts)
        contrasts(obs, motion, tag[-4:], report, counts, example)
    print("all", sorted(cuts.items()))
    assert sum(cuts.values()) == 512475
    print("contrary tag R O (last mark ordinals)", example)
    for name, sizes in counts.items():
        print(name, "min median max uses", min(sizes), np.median(sizes), max(sizes), sum(sizes))
    print("ranks then differences, each B B-20 A A-20")
    for label in ("R-O", "nearest", "common_O", "common_L"):
        tags.compare(report[label], label, label == "R-O", label != "nearest")


if __name__ == "__main__":
    p = np.zeros(311)
    p[250:261] = 2.5
    a = np.ones((311, 3))
    assert features(a, p, np.array([310]))[1][0].tolist() == [1, 0, 0, 0]
    run(Path(sys.argv[1]))
