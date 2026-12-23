"""T-891 second implementation, written by OpenAI Codex (gpt-6.3-astra) from
listener-sensitivity-plan.md at 8c65e163 only, without reading injected_response.py.

Run from the repository root:
python -I -B experiments/injected_response_check.py INPUT_ROOT --reps 200
Only the three pinned design modules are imported from experiments/.
The replicate table is written to a temporary file and rendered by
injected_response_check_report.py.
"""
import os
for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"
import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import io
import math
import multiprocessing as mp
from pathlib import Path
import sys
import time
from types import SimpleNamespace as NS

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.io import loadmat
import recipient_turn as turn
import acceleration as acc
import rhythm_disruption as rhythm

GRID = {13: (0, 2, 5, 10, 20, 40), 18: (0, .10, .25, .50, 1.), 874: (0, .05, .10, .20, .40)}
NAMES = {13: "#13", 18: "#18", 874: "T-874"}
DAYS = list(turn.PRIMARY.values())
TAGS = list(acc.DEPLOYMENTS)
assert TAGS == ["sw"+t for t in turn.PRIMARY]
assert DAYS == [v[0] for v in acc.DEPLOYMENTS.values()]


def bins(ids):
    return [np.flatnonzero(ids == d) for d in np.unique(ids)]



def rotation_labels(b, events):
    # The previous code is fixed within a T-874 stratum, so moving a contour
    # permutes its disruption count exactly. Preserve the script's insertion order.
    strata = defaultdict(list)
    if b.id == 13:
        groups = bins(b.date)
    else:
        for i, e in sorted(enumerate(events), key=lambda p: (p[1]["date"], p[1]["fifth"])):
            strata[e["date"], e["prev"], e["change"]].append(i)
        groups = list(strata.values())
    rng = np.random.default_rng(0)
    shifts = np.array([[rng.integers(len(g)) for g in groups] for _ in range(999)])
    out = np.empty((len(events), 999))
    for g, k in zip(groups, shifts.T):
        out[g] = b.cue[g][(np.arange(len(g))[:, None] - k) % len(g)]
    return out


def block_shifts(events):
    blocks = defaultdict(list)
    counts = Counter(e.date for e in events if e.fast)
    for i, e in enumerate(events):
        blocks[e.date, e.block].append(i)
    rng = np.random.default_rng(20261220)
    draws = []
    for (date, _), g in sorted(blocks.items()):
        fast = np.array([events[i].fast for i in g])
        if fast.any():
            rotations = np.array([np.roll(fast, k) for k in range(len(g))])
            draws.append((g, rotations, rng.choice(np.arange(len(g)), 9999), counts[date], len(counts)))
    return draws


def prepare_turn(root, calls):
    b = NS(id=13)
    events, vectors, ticks = [], [], []
    for tag, date in turn.PRIMARY.items():
        rows = [(c.row, 1 if c.wearer else 2, c.clicks) for c in calls["sw"+tag]]
        kept, audit = turn.select(root, tag, date, rows)
        starts = {n: t[0] for n, _, t in rows}
        data = loadmat(turn.checked(root, f"S06/sw{date[2:4]}_{tag}prh10.mat"),
                       variable_names=["pitch", "head"], squeeze_me=True)
        i = np.array([int(e.fifth*10) for e in kept])
        f = np.array([int(starts[e.row]*10) for e in kept])
        # Include the two pre-onset diagnostics as well as predictors and outcome.
        ends = np.stack([i, i-100, i-200, i-20, f, i+100, f-100, f-30], axis=1)
        ix = ends[:, :, None] + np.arange(-9, 1)
        p, h = data["pitch"][ix], data["head"][ix]
        vectors.append(np.stack([np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p)], axis=-1))
        ticks.append(ix)
        events.extend(kept)
    b.ticks, b.forward = np.concatenate(ticks), np.concatenate(vectors)
    b.date = np.array([DAYS.index(e.day) for e in events])
    b.cue = np.array([e.slow for e in events])
    b.groups = bins(b.date)
    b.x = np.array([e.history for e in events])
    b.y = np.array([e.turn for e in events])
    b.since = np.array([e.since_onset for e in events])
    b.rows = np.array([e.row for e in events])
    b.scale = np.median(b.y)
    b.labels = rotation_labels(b, events)
    b.support = min(b.cue.sum(), (~b.cue).sum()) >= 20 and sum(
        0 < b.cue[g].sum() < len(g) for g in b.groups) >= 4 and len(b.groups) == 7
    return b


def scale_pairs(b):
    # Primary: adjacent forecasts only. Also show two alternative pair conventions.
    diffs = [[], [], []]
    for g in bins(b.date):
        v = b.v[g]
        y = b.y[g]
        assert np.all(np.diff(v) >= 0)
        diffs[0].extend(np.abs(np.diff(y))[np.diff(v) >= 100])
        kept = [0]
        for j in range(1, len(g)):
            if v[j] >= v[kept[-1]] + 100:
                kept.append(j)
        diffs[1].extend(abs(np.diff(y[kept])))
        for j, k in enumerate(np.searchsorted(v, v+100)):
            if k < len(g):
                diffs[2].append(abs(y[j] - y[k]))
    return [(len(x), np.median(x)) for x in diffs]


def prepare_activity(root, calls):
    with redirect_stdout(io.StringIO()):
        original = acc.events(root)
    records = rhythm.build(root)
    clocks = {c.row: (tag, c.clicks[0], c.clicks[4]) for tag in TAGS for c in calls[tag]
              if len(c.clicks) >= 5}
    parts = [acc.measurements(root, tag)[:, 0] for tag in TAGS]
    magnitudes = np.concatenate(parts)
    bounds = np.cumsum([0]+[len(m) for m in parts])
    result = {}
    for design in (18, 874):
        b = NS(id=design, m=magnitudes)
        events = original[0] if design == 18 else records
        b.rows = np.array([e.row if design == 18 else e["row"] for e in events])
        keys = [(TAGS.index(clocks[n][0]), clocks[n][2], n) for n in b.rows]
        assert keys == sorted(keys)
        b.date = np.array([d for d, _, _ in keys])
        b.stop = bounds[b.date+1]
        b.f = bounds[b.date] + [int(10*clocks[n][1]) for n in b.rows]
        b.v = bounds[b.date] + [int(10*clocks[n][2]) for n in b.rows]
        if design == 18:
            b.x = {s: np.array([e.features for e in ev]) for s, ev in original.items()}
            b.y = np.array([e.target for e in events])
            b.cue = np.array([e.fast for e in events])
            b.isolated = np.array([e.isolated for e in events])
            b.spaced = np.array([e.spaced for e in events])
            b.blocks = block_shifts(events)
            b.support = b.cue.sum() >= 20 and len(np.unique(b.date[b.cue])) >= 4 and (~b.cue).sum() >= 20
            for shift, ev in original.items():
                x, y = readings18(b, b.m, shift)
                np.testing.assert_allclose(x, b.x[shift], atol=1e-13, rtol=0)
                np.testing.assert_allclose(y, [e.target for e in ev], atol=1e-13, rtol=0)
        else:
            b.x = np.array([e["x"] for e in events])
            b.y = np.array([e["y"] for e in events])
            b.cue = np.array([rhythm.disruption(e["cur"], e["prev"]) for e in events])
            b.fold = np.unique([e["fold"] for e in events], return_inverse=True)[1]
            b.both = np.array([e["px"] is not None and e["py"] is not None for e in events])
            b.px = np.array([e["px"] for e, ok in zip(events,b.both) if ok])
            b.labels = rotation_labels(b, events)
            b.support = sum(np.sum(b.cue[g]>0) >= 40 for g in bins(b.date)) >= 4
            for placebo in [False, True]:
                x, y = readings874(b, b.m, placebo)
                np.testing.assert_allclose(x, b.px if placebo else b.x, atol=1e-13, rtol=0)
                np.testing.assert_allclose(y, [e["py"] for e,ok in zip(events,b.both) if ok]
                                           if placebo else b.y, atol=1e-13, rtol=0)
        b.pairs = scale_pairs(b)
        b.scale = b.pairs[0][1]
        result[design] = b
    return result, records


def draws(b, r):
    rng = np.random.default_rng([b.id, r])
    if b.id == 13:
        # Row-major pairs take latency then azimuth for each slow opening.
        a = rng.random((int(b.cue.sum()), 2))
        return np.rint(10*(5*a[:,0])).astype(int), 2*np.pi*a[:,1]
    n = int(b.cue.sum()) if b.id == 18 else len(b.cue)
    return np.rint(10*rng.uniform(0, 2, n)).astype(int)


def rodrigues(u, radians):
    x, y, z = u
    skew = np.array([[0., -z, y], [z, 0., -x], [-y, x, 0.]])
    return np.eye(3) + np.sin(radians)[...,None,None]*skew + (1-np.cos(radians))[...,None,None]*(skew @ skew)


def turn_windows(b, size, random):
    if not size:
        return b.x, b.y, b.since
    delay, azimuth = random
    theta = np.deg2rad(size)*(1-np.cos(np.pi*np.arange(1,31)/30))/2
    forward = b.forward.copy()
    cursor = 0
    for g in b.groups:
        loc = g[b.cue[g]]
        end = cursor + len(loc)
        i = b.ticks[loc, 0, -1]
        start = i + 1 + delay[cursor:end]
        assert np.all(i[1:] >= start[:-1]+29)
        # Ramps do not intersect because of the 10 s lockout. Compose the full
        # rotations in time order, evaluating the series only at queried samples.
        mats = np.empty((len(loc)+1, 3, 3))
        mats[0] = np.eye(3)
        axes = []
        for j, (row, phi) in enumerate(zip(loc, azimuth[cursor:end])):
            a, c, z = mats[j] @ b.forward[row,0,-1]
            length = math.hypot(a,c)
            if length:
                tx, ty = -c/length, a/length
            else:
                tx, ty = 1., 0.
            first = np.array([tx, ty, 0.])
            second = np.array([-z*ty, z*tx, a*ty-c*tx])
            u = math.cos(phi)*first + math.sin(phi)*second
            u /= np.linalg.norm(u)
            axes.append(u)
            mats[j+1] = rodrigues(u, theta[-1]) @ mats[j]
        ticks = b.ticks[g].ravel()
        vec = b.forward[g].reshape(-1,3)
        k = np.searchsorted(start, ticks, side="right")
        dest = np.einsum("nij,nj->ni", mats[k], vec)
        if len(loc):
            age = ticks - start[k-1]
            ramp = np.flatnonzero((k > 0) & (age < 29))
            if len(ramp):
                j = k[ramp]-1
                prior = np.einsum("nij,nj->ni", mats[j], vec[ramp])
                u = np.asarray(axes)[j]
                angle = theta[age[ramp], None]
                dest[ramp] = (prior*np.cos(angle) + np.cross(u, prior)*np.sin(angle)
                              + u*np.sum(u*prior,axis=1,keepdims=True)*(1-np.cos(angle)))
        forward[g] = dest.reshape(len(g),8,10,3)
        cursor = end
    assert cursor == len(delay)
    pitch = np.arcsin(np.clip(forward[...,2], -1, 1))
    heading = np.arctan2(forward[...,1], forward[...,0])
    axis = np.stack([np.cos(pitch)*np.cos(heading), np.cos(pitch)*np.sin(heading),
                     np.sin(pitch)], axis=-1).mean(axis=2)
    axis /= np.linalg.norm(axis,axis=2,keepdims=True)
    def angle(a,c):
        return np.rad2deg(np.arccos(np.clip(np.sum(axis[:,a]*axis[:,c],axis=1), -1, 1)))
    x = b.x.copy()
    x[:,:5] = np.column_stack([angle(1,0), angle(2,1), angle(3,0),
                               pitch[:,0,-1], abs(pitch[:,0,-1])])
    y, since = angle(0,5), angle(4,0)
    valid = np.isfinite(np.column_stack([x, y, since, angle(6,4), angle(7,4)])).all(axis=1)
    assert valid.all(), ("invalid #13", b.rows[~valid])
    return x, y, since


def overlaps(starts, ends):
    # Count unordered intersecting interval pairs and distinct involved intervals.
    order = np.argsort(starts)
    a, z = starts[order], ends[order]
    assert np.all(np.diff(z) >= 0)
    right = np.searchsorted(a,z,side="left") - 1 - np.arange(len(a))
    left = np.arange(len(a)) - np.searchsorted(z,a,side="right")
    return int(right.sum()), int(np.count_nonzero(left+right))


def inject_activity(b,size,random):
    if not size:
        return b.m, {}
    rows = np.flatnonzero(b.cue) if b.id == 18 else np.arange(len(b.y))
    begin = b.v[rows]+10+random
    end = np.minimum(begin+100, b.stop[rows])
    m = b.m.copy()
    active = b.cue[rows] > 0
    neg_writes = 0
    for i, lo, hi in zip(rows, begin, end):
        w = m[lo:hi]
        if b.cue[i] > 0:
            mu = w.mean()
            w[:] = mu + (1 + size*b.cue[i])*(w-mu)
            if w.min() < 0:
                neg_writes += int(np.sum(w<0))
    pairs, involved = overlaps(begin[active], end[active])
    all_pairs, all_involved = overlaps(begin,end)
    minimum = float(min(0,np.nanmin(m))) if neg_writes else 0.0
    info = dict(min_negative=minimum, pairs=pairs, involved=involved, all_pairs=all_pairs, all_involved=all_involved,
                truncated=int(np.sum(end-begin < 100)), neg_writes=neg_writes,
                neg_final=int(np.count_nonzero(m<0)) if neg_writes else 0)
    return m, info


def log_sd(m, starts, length, rows):
    z = m[starts[:,None]+np.arange(length)].std(axis=1)
    valid = np.isfinite(z) & (z > 0)
    assert valid.all(), ("invalid activity", rows[~valid])
    return np.log(z)


def readings18(b, m, shift):
    x = b.x[shift].copy()
    f, v = b.f+shift, b.v+shift
    x[:,0] = log_sd(m,f-210,100,b.rows)
    x[:,1] = log_sd(m,f-110,100,b.rows)
    return x, log_sd(m,v+10,100,b.rows)


def readings874(b, m, placebo):
    if placebo:
        f, v, rows = b.f[b.both], b.v[b.both], b.rows[b.both]
        s = v-f+120
        f, v = f-s, v-s
        x = b.px.copy()
    else:
        f, v, rows = b.f, b.v, b.rows
        x = b.x.copy()
    x[:,0] = log_sd(m,f-210,100,rows)
    x[:,1] = log_sd(m,f-110,100,rows)
    lengths = v-f+10
    assert min(lengths) >= 5
    for g in bins(lengths):
        x[g,6] = log_sd(m, f[g]-10, lengths[g[0]], rows[g])
    return x, log_sd(m,v+10,100,rows)

def null_gains(b, x, y):
    """Refit 999 ridge extensions in parallel via block elimination.

    Every shift permutes within date and hence within fold, keeping the
    training cue mean and scale fixed. For standardized baseline Z, cue C,
    A=Z'Z+10I, B=Z'C, the added coefficient is
    (C'y - B' A^-1 Z'y) / (C'C + 10 - B' A^-1 B) per draw.
    """
    is_turn = b.id == 13
    folds = b.date if is_turn else b.fold
    weights = np.zeros(len(y))
    groups = bins(b.date)
    for g in groups:
        weights[g] = 1/(len(groups)*len(g))
    result = np.zeros(b.labels.shape[1])
    for g in bins(folds):
        train = np.ones(len(y),bool)
        train[g] = False
        xt = x[train]
        scale = xt.std(axis=0)
        scale[scale == 0] = 1
        z = (x - xt.mean(axis=0))/scale
        zt = z[train]
        yt = y[train]
        intercept = yt.mean()
        yt = yt-intercept
        original = b.cue[train]
        mean, sd = original.mean(), original.std() or 1
        ct = (b.labels[train]-mean)/sd
        cross = zt.T @ ct
        a = zt.T @ zt + 10*np.eye(x.shape[1])
        beta = np.linalg.solve(a, zt.T @ yt)
        correction = np.linalg.solve(a, cross)
        denom = np.sum(((original-mean)/sd)**2)+10 - np.einsum("ij,ij->j",cross,correction)
        added = (yt @ ct - beta @ cross) / denom
        base = intercept + z[g] @ beta
        adjusted = base[:,None] + ((b.labels[g]-mean)/sd - z[g] @ correction)*added
        if is_turn:
            loss = abs(y[g] - base.clip(0,180))
            alt = abs(y[g,None] - adjusted.clip(0,180))
        else:
            loss = (y[g] - base)**2
            alt = (y[g,None] - adjusted)**2
        result += weights[g] @ (loss[:,None] - alt)
    return result


def compare13(x, y, dates, cue):
    base, _ = turn.predict(x,y,dates)
    alt, slopes = turn.predict(np.column_stack([x,cue]),y,dates)
    mae = np.array([[abs(y[g]-base[g]).mean(), abs(y[g]-alt[g]).mean()]
                    for g in bins(dates)]).mean(axis=0)
    return mae[0]-mae[1], min(slopes.values()), *mae


def evaluate13(b, size, random):
    x, y, since = turn_windows(b, size, random)
    gain, slope, h, c = compare13(x,y,b.date,b.cue)
    def restricted(m):
        return compare13(x[m], y[m], b.date[m], b.cue[m])[0]
    omit = min(restricted(b.date != d) for d in np.unique(b.date))
    settled = (x[:,0]<10) & (since<5)
    quiet = restricted(settled)
    null = null_gains(b,x,y)
    tail = (1 + np.sum(null >= gain-1e-10))/1000
    checks = dict(support=b.support, saving=gain>=1, slopes=slope>0, deletions=omit>0,
                  tail=tail<=.05, settled=quiet>0)
    change = (y-b.y)[b.cue]
    metrics = dict(history=h, cue=c, gain=gain, min_slope=slope, min_delete=omit,
                   tail=tail, null_mean=null.mean(), settled=quiet, n_settled=settled.sum())
    shifts = dict(change=change.mean(), abs_change=abs(change).mean(),
                  pos=np.sum(change>0), neg=np.sum(change<0), zero=np.sum(change==0),
                  plus=change[change>0].sum(), minus=change[change<0].sum())
    return checks, shifts, metrics


def residuals18(x,y,dates):
    residual = np.empty_like(y)
    for g in bins(dates):
        train = np.ones(len(y),bool)
        train[g] = False
        assert train.sum() == np.count_nonzero(dates != dates[g[0]])
        scale = x[train].std(axis=0)
        assert np.all(scale>0)
        z = (x - x[train].mean(axis=0))/scale
        a = z[train]
        mu = y[train].mean()
        beta = np.linalg.solve(a.T @ a + 10*np.eye(a.shape[1]), a.T @ (y[train]-mu))
        residual[g] = y[g] - (mu + z[g] @ beta)
    assert np.isfinite(residual).all()
    return residual


def gains18(res):
    return res**2 - (res-acc.LOG_INCREASE)**2


def evaluate18(b,size,random):
    m, info = inject_activity(b,size,random)
    x,y = readings18(b,m,0)
    res = residuals18(x,y,b.date)
    gains = gains18(res)
    def score(mask):
        return acc.date_means(b.date, gains, b.cue & mask).mean()
    gain = score(b.cue)
    isolated, stable, spaced = score(b.isolated), score(x[:,1]-x[:,0]<=acc.LOG_INCREASE), score(b.spaced)
    def refit(x,y,mask):
        dates = b.date[mask]
        r = residuals18(x[mask],y[mask],dates)
        return acc.date_means(dates, gains18(r), b.cue[mask]).mean()
    omit = min(refit(x,y,b.date!=d) for d in np.unique(b.date))
    minus,plus = [refit(*readings18(b,m,s),np.ones(len(y),bool)) for s in (-5,5)]
    null = np.zeros(9999)
    for g, rolls, draws_, n, nd in b.blocks:
        null += (rolls @ gains[g])[draws_] / n / nd
    tail = (1+np.sum(null>=gain-1e-12))/10000
    checks = dict(support=b.support, valid=True, training=True, gain=gain>=.01, deletions=omit>0,
                  tail=tail<=.05, isolated=isolated>0, stable=stable>0, spaced=spaced>0,
                  minus5=minus>0, plus5=plus>0)
    h,c = acc.date_means(b.date, np.column_stack([res**2,(res-acc.LOG_INCREASE)**2]), b.cue).mean(axis=0)
    metrics = dict(history=h, cue=c, gain=gain, min_delete=omit, tail=tail, null_mean=null.mean(),
                   isolated=isolated, stable=stable, spaced=spaced, minus5=minus, plus5=plus)
    return checks, dict(change=(y-b.y)[b.cue].mean(),**info), metrics


def compare874(x,y,dates,folds,cue):
    base,_ = rhythm.fit(x,y,folds)
    alt,slopes = rhythm.fit(np.column_stack([x,cue]),y,folds)
    h = rhythm.date_mse(dates,y,base)
    d = rhythm.date_mse(dates,y,alt)
    return h-d, h, d, sum(v>0 for v in slopes.values())


def evaluate874(b,size,random):
    m,info = inject_activity(b,size,random)
    x,y = readings874(b,m,False)
    gain,h,d,npos = compare874(x,y,b.date,b.fold,b.cue)
    def subset(mask):
        return compare874(x[mask],y[mask],b.date[mask],b.fold[mask],b.cue[mask])
    omit = subset(b.date != DAYS.index("2015-03-02"))[0]
    gb,hb,_,_ = subset(b.both)
    px,py = readings874(b,m,True)
    gp,hp,_,_ = compare874(px,py,b.date[b.both],b.fold[b.both],b.cue[b.both])
    null = null_gains(b,x,y)
    tail = (1+np.sum(null>=gain))/1000
    checks = dict(support=b.support, folds=len(np.unique(b.fold))==6 and len(np.unique(b.date))==7,
                  gain=gain/h>=.02, slopes=npos>=5, tail=tail<=.05, omit=omit>0,
                  placebo=gp/hp<.02 and gp/hp<gb/hb, placebo2=gp/hp<.02, below=gp/hp<gb/hb)
    delta = y-b.y
    shifts = dict(change=delta[b.cue>0].mean(), all_rows=delta.mean(),
                  **{f"d{k}":delta[b.cue==k].mean() for k in range(4)}, **info)
    metrics = dict(history=h, cue=d, gain=gain, relative=gain/h, positive=npos, tail=tail,
                   null_mean=null.mean(), omit=omit, common_real=gb/hb, placebo=gp/hp)
    return checks, shifts, metrics


EVAL = {13:evaluate13,18:evaluate18,874:evaluate874}


def validate(data,records,zero):
    expected = {13:dict(history=7.020983, cue=7.261514),
                18:dict(history=.399618, cue=.428788, gain=-.029170, tail=.5086,
                        isolated=.021266, stable=.005529, spaced=-.021281, minus5=-.028843, plus5=-.030280),
                874:dict(gain=-.001367)}
    for design,b in data.items():
        stats = zero[design][2]
        print(NAMES[design],len(b.y),stats,file=sys.stderr,flush=True)
        for k,v in expected[design].items():
            assert round(float(stats[k]),6)==v, (design,k,v,stats[k])
        if design == 18:
            assert np.all(b.m[np.isfinite(b.m)] >= 0)
            continue
        null = null_gains(b,b.x,b.y)
        for j in [0,1,12,100,998]:
            ref = (compare13(b.x,b.y,b.date,b.labels[:,j])[0] if design==13
                   else rhythm.score(records,b.labels[:,j])[2])
            assert abs(ref-null[j])<1e-11, (design,j,ref,null[j])
    # Full reference T-874 rotation replay includes the script's original RNG loop.
    mean,tail = rhythm.rotations(records,zero[874][2]["gain"])
    assert tail == zero[874][2]["tail"] and abs(mean-zero[874][2]["null_mean"])<1e-11


def initialize(data):
    global DATA
    DATA = data


def replicate(r):
    result = {}
    for design,b in DATA.items():
        random = draws(b,r)
        result[design] = [EVAL[design](b,size,random) for size in GRID[design][1:]]
    return result

def main():
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("--reps",type=int,default=200)
    args = parser.parse_args()
    assert 1 <= args.reps <= 200
    start = time.monotonic()
    calls = acc.read_calls(args.root)
    data = {13: prepare_turn(args.root, calls)}
    activity,records = prepare_activity(args.root,calls)
    data.update(activity)
    zero = {k:EVAL[k](b,0,None) for k,b in data.items()}
    validate(data,records,zero)
    results = {k:[[zero[k]]] + [[] for _ in GRID[k][1:]] for k in data}
    print(f"Validated unaltered data in {time.monotonic()-start:.2f} s",file=sys.stderr,flush=True)
    begun = time.monotonic()
    with mp.get_context("spawn").Pool(8,initializer=initialize,initargs=(data,)) as pool:
        for i,run in enumerate(pool.imap(replicate,range(1,args.reps+1),chunksize=1),1):
            for k,values in run.items():
                for j,result in enumerate(values,1):
                    results[k][j].append(result)
            if i%10==0 or i==args.reps:
                print(f"{i}/{args.reps} in {time.monotonic()-begun:.2f} s",file=sys.stderr,flush=True)
    metadata = {k:dict(scale=b.scale, pairs=getattr(b,"pairs",[]),
                       counts=[np.bincount(b.cue[g].astype(int),minlength=4 if k==874 else 2).tolist()
                               for g in bins(b.date)], both=int(b.both.sum()) if k==874 else None)
                for k,b in data.items()}
    import tempfile
    path = Path(tempfile.mkdtemp()) / f"ls_{args.reps}.json"
    path.write_text(json.dumps([metadata,results],default=lambda obj:obj.item(),allow_nan=False))
    print("Saved",path.name,"in",round(time.monotonic()-start,2),"s",file=sys.stderr)
    from injected_response_check_report import render
    report = render(path,GRID)
    print(report,end="")


if __name__ == "__main__":
    main()
