"""Reused acoustic histories. Run offline with Python, NumPy and SciPy."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from math import ceil, floor, log
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.stats import t

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRIALS = 4000
SEED = 587901


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    with (ROOT / "experiments" / name).open(newline="") as f:
        return list(csv.DictReader(f))


def pins():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        h, path = line.split()
        check(sha256((ROOT/path).read_bytes()).hexdigest() == h, path)


def groups(intervals):
    """Merge intervals of occupied calendar units, including any bridge."""
    labels, last = {}, -1
    for lo, hi, k in sorted(intervals):
        if lo > last:
            first = lo
        labels[k] = first
        last = max(hi, last)
    return labels


def rule(x, placebo):
    # Last axis is the group, each group gets one vote.
    n = x.shape[-1]
    m = x.mean(axis=-1)
    se = x.std(axis=-1, ddof=1) / n**.5
    failed = (se <= 0) | (n < 15) | ~np.isfinite(se)
    z = np.divide(m, se, out=np.zeros_like(m), where=~failed)
    keep = ((z >= t.ppf(.99, n-1)) & (x.sum(axis=-1)-x.max(axis=-1) > 0)
            & (m > placebo.mean(axis=-1)) & ~failed)
    return keep, failed


def show(name, x, p):
    n = len(x)
    se = x.std(ddof=1) / n**.5
    m = x.mean()
    w = t.ppf(.975, n-1)*se
    omit = (x.sum()-x)/(n-1)
    ok, failed = rule(x, p)
    prob = t.sf(m/se, n-1) if se else float("nan")
    print(f"{name} groups={n} pp={100*m:.4f} CI95=[{100*(m-w):.4f},{100*(m+w):.4f}]"
          f" one-sided-p={prob:.6f} placebo={100*p.mean():.4f}"
          f" omit=[{100*omit.min():.4f},{100*omit.max():.4f}]"
          f" verdict={'unresolved' if failed else 'lead' if ok else 'miss'}")


def simulate(name, x, p, sizes, weights, changes):
    """Weights within group, one slot per eligible case or echo line."""
    for drop in (False, True):
        ids = [j for j in range(len(x)) if not drop or j != np.argmax(sizes)]
        rng = np.random.default_rng(SEED)
        sign = rng.choice([-1., 1.], (TRIALS, len(ids)))
        null, control = sign*x[ids], sign*p[ids]
        for rate in (0., .1, .2, .4):
            z = null.copy()
            if rate:
                for col, j in enumerate(ids):
                    w = weights[j]
                    mask = rng.random((TRIALS, len(w))) < rate
                    if changes is not None:
                        mask = mask * rng.choice(changes, size=mask.shape)
                    z[:, col] += mask @ w
            ok, failed = rule(z, control)
            hit = ok.mean()
            err = 1.96*((hit*(1-hit)/TRIALS + .9604/TRIALS**2)**.5)/(1+3.8416/TRIALS)
            mid = (hit + 1.9208/TRIALS)/(1+3.8416/TRIALS)
            print(f"  {name} drop={int(drop)} rate={rate:.1f} {ok.sum()}/{TRIALS}"
                  f" ({100*hit:.2f}%, Wilson95 {max(0,100*(mid-err)):.2f} to"
                  f" {min(100,100*(mid+err)):.2f}) failed={failed.sum()}")


def panels():
    east, west = [], []
    for year in (2022, 2024):
        f = f"slow-listeners/{year}-"
        seconds = {r["recording"]:int(r["seconds"]) for r in read(f+"recordings.csv")}
        starts, tracks = defaultdict(list), defaultdict(list)
        for r in read(f+"bouts.csv"):
            starts[r["recording"]].append(float(r["begin"]))
        for r in read(f+"listeners.csv"):
            if r["who"] == "listener":
                tracks[r["recording"]].append(r["clicks_in_5s"])
        for file, times in starts.items():
            prev = -1e6
            for s in sorted(times):
                if 60 <= s <= seconds[file]-60 and s-prev > 90:
                    east.extend((file, s, seconds[file], a) for a in tracks[file])
                prev = s
    for r in read("slow-listeners-gulf/cases.csv"):
        s, d = float(r["begin"]), int(r["seconds"])
        if r["who"] == "listener" and 60 <= s <= d-60:
            west.append((r["recording"], s, d, r["clicks_in_5s"]))
    check((len(east), len(west)) == (1047, 386), "original sample")
    return east, west


def stamp(name):
    return int(datetime.strptime(name.split('.')[1], '%Y%m%dT%H%M%SZ')
               .replace(tzinfo=timezone.utc).timestamp())


def event(a, s, offset=0):
    i, j = floor(s/5), ceil((s+.5)/5) + offset
    check(i >= 2 and j+4 <= len(a), "coverage")
    pre = min(a[i-2:i]) >= 2
    gap = max(a[j:j+2]) < 2
    returns = max(a[j+2:j+4]) >= 2
    return np.array([pre and gap and returns, pre, pre and gap,
                     pre and sum(a[j:j+2]) >= 2*sum(a[i-2:i]),
                     pre and not gap and returns], dtype=int)


def acoustic(name, panel, exclude=None):
    weeks, days, raw = [], set(), []
    baseline = []
    for f, s, d, seq in panel:
        start = stamp(f)
        a = [int(k, 36) for k in seq]
        pos = round(s/5)
        check(12 <= pos <= len(a)-12, "parent window")
        b = [int(k >= 2) for k in a]
        baseline.append(sum(b[pos:pos+12])-sum(b[pos-12:pos]))
        if s < 70 or (f.startswith("AMAR370") and start+d >= stamp("x.20250412T042100Z")):
            continue
        used = {start//86400, (start+d-1)//86400}
        if exclude and used & exclude:
            continue
        days.update(used)
        weeks.append((start//604800, (start+d-1)//604800, f))
        v = [event(a, s-h) for h in (0, 30, 60)]
        lag = [event(a, s-h, 1)[0] for h in (0, 30, 60)]
        raw.append((f, s, np.column_stack((v, lag))))
    labels = groups(weeks)
    by = defaultdict(list)
    for f, _, v in raw:
        by[labels[f]].append(v)
    vectors = [np.stack(by[k]) for k in sorted(by)]
    z = np.stack([v.mean(axis=0) for v in vectors])
    x, p = z[:, 0]-z[:, 1], z[:, 1]-z[:, 2]
    print(name, "parent", len(panel), "60s pp", round(100*mean(baseline)/12, 5),
          "retained", len(raw), "starts", len({(f,s) for f,s,_ in raw}),
          "files", len(labels), "days", len(days))
    print("  now/-30/-60 counts: gap-return active gap double injectable lagged")
    print(np.vstack(vectors).sum(axis=0))
    show(name, x[:, 0], p[:, 0])
    if exclude is None:
        for j, desc in [(2,"gap"), (3,"double"), (5,"delayed")]:
            show(name+"-diagnostic-"+desc, x[:,j], p[:,j])
        sizes = list(map(len, vectors))
        simulate(name, x[:, 0], p[:, 0], sizes, [a[:,0,4]/len(a) for a in vectors], None)
    return days


def scores(r):
    a, b, c, d = float(r["strength"]), float(r["last"]), log(float(r["age"])), float(r["before"])
    y = float(r["way"]) - d
    hush = -.407+.350*a+.441*b+.050*c-.335*abs(d)-float(r["next"])
    turn = abs(y)-(.194-.042*a+.006*b+.004*c+.377*abs(d))
    sink = y-(-.072+.050*a+.002*b-.015*c-.094*abs(d))
    return np.array([hush, turn, sink, -sink])


def gulf():
    records = read("gulf-mended/after-a-call/listeners.csv")
    rejects = {r["call"] for r in read("after-a-call/looks.csv") if r["eye"] == "not"}
    times, train, quiet = defaultdict(list), set(), []
    moments = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    counts, missing = Counter(), Counter()
    for r in records:
        e, s = int(r["encounter"]), float(r["moment"])
        times[e].append(s)
        check(not ("_s9" in r["deployment"] and s >= stamp("x.20200402T000000Z")), "S9")
        if r["training"] == "1":
            train.add(e)
        what = r["what"]
        if what not in ("bout", "quiet", "120 s before") or r["call"] in rejects:
            continue
        if not r["delay"] or r["own_ms"]:
            continue
        if not np.isfinite(scores(r)).all():
            missing[r["training"], what] += 1
            continue
        if r["training"] == "1":
            if what == "quiet":
                quiet.append(scores(r))
        else:
            counts[what] += 1
            moments[e][what][s].append(scores(r))
    print("nonfinite lines excluded",dict(missing))
    gid = groups([((min(z)-1200)//86400, (max(z)+1200)//86400, e) for e,z in times.items()])
    shared = {gid[e] for e in train}
    cut = np.sort(quiet, axis=0)[ceil(.90*len(quiet))-1]
    print("Mexico all/training", len(times), len(train), "eligible lines", dict(counts))
    print("training quiet", len(quiet), "thresholds", np.round(cut, 7))
    by = defaultdict(list)
    for e, m in moments.items():
        if m["bout"] and m["120 s before"] and len(m["quiet"]) >= 5:
            by[gid[e]].append(e)
    ids = sorted(by)
    independent = [k for k,g in enumerate(ids) if g not in shared]
    print("eligible encounters", sum(map(len,by.values())), "groups", len(ids),
          "without training overlap", len(independent))
    measures, plain, weights, sizes = [], [], [], []
    for g in ids:
        w, events, residuals = [], [], []
        for e in by[g]:
            ev, raw = [], []
            for k in ("bout", "quiet", "120 s before"):
                mm = list(moments[e][k].values())
                ev.append(np.mean([np.mean(np.array(z)>cut, axis=0) for z in mm], axis=0))
                raw.append(np.mean([np.mean(z, axis=0) for z in mm], axis=0))
                if k == "bout":
                    for z in mm:
                        w.extend([1/(len(by[g])*len(mm)*len(z))]*len(z))
            events.append(ev)
            residuals.append(raw)
        measures.append(np.mean(events, axis=0))
        plain.append(np.mean(residuals, axis=0))
        check(abs(sum(w)-1) < 1e-9, "weight")
        weights.append(np.array(w))
        sizes.append(len(w))
    for k in ("bout", "quiet", "120 s before"):
        cells = [z for entries in by.values() for e in entries for z in moments[e][k].values()]
        print(k, "moments", len(cells), "lines", sum(map(len,cells)),
              "tail counts", (np.vstack(cells)>cut).sum(axis=0)[:3])
    a = np.array(measures)
    print("equal-group percentages bout/quiet/lead", np.round(100*a.mean(axis=0)[:,:3], 4))
    print("mean residual differences", np.round(np.mean(plain,axis=0)[0,:3]-np.mean(plain,axis=0)[1,:3],6))
    planted = defaultdict(dict)
    for r in read("after-a-call/planted.csv"):
        key = r["encounter"], r["moment"], r["listener"]
        if np.isfinite(scores(r)).all():
            planted[key][r["answer"]] = (scores(r) > cut).astype(int)
    check(all(len(v) == 7 for v in planted.values()), "unpaired injection")
    for j, (name, scenario) in enumerate([("weak","silent for 15 s"),
                                        ("turn","turns by .4 ms/s, up or down"),
                                        ("sink","comes up by .4 ms/s more")]):
        x, p = a[:,0,j]-a[:,1,j], a[:,2,j]-a[:,1,j]
        show(name, x, p)
        if len(independent) >= 2:
            show(name+"-no-overlap", x[independent], p[independent])
        h = 3 if j == 2 else j
        shifts = [(r[scenario]-r["none"])[h] for r in planted.values()]
        print("paired training increments (-1/0/+1)", *(shifts.count(i) for i in (-1,0,1)))
        simulate(name if j != 2 else "reverse-proxy", x, p, sizes, weights, shifts)


if __name__ == "__main__":
    pins()
    east, west = panels()
    days = acoustic("entrance", east)
    acoustic("interior", west)
    acoustic("interior-disjoint", west, days)
    gulf()
