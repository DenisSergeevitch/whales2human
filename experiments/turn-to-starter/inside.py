"""Does the faint train that the gate found go on in rhythm through the last 10 s before the beginning? If another whale had stopped and the beginner had clicked faintly for some seconds only, it would not.
Rules of other.py. The two parts, seconds 1 to 51 and from there to 0.05 s before the first loud click, are linked apart. Run from the root of the repository

    python3 inside.py run  LIST.json BEFORE AFTER RESULTS JOBS
    python3 inside.py tell RESULTS"""
import collections, json, multiprocessing, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).parent)]
import gate, other, train
from gate import rows, unit, week, write


def pair(y, v, pace, cut, last, g):
    a, b = other.chain(y, v, pace, 1, cut)[0], other.chain(y, v, pace, cut, last)[1]
    if len(a) < 7: return "no train", "", ""
    if len(b) < 7: return "too few clicks after the cut", "", ""
    x = other.rhythm(a, b, pace); return ("more than 4 steps apart", "", "") if x is None else ("read", x, other.swapped(a, b, pace, g))


def one(a):
    b, before, after = a; v, pace, g = train.axes(unit(b["bearing"], b["height"]), b["recording"]), b["pace"], np.random.default_rng(int(b["begin"] * 100)); z = train.band(np.load(after / f"a-{b['recording']}-{b['begin']:.2f}.npy"))[:, train.FS:]
    p, q = pair(gate.before(before, b), v, pace, 51, 60.95, g), pair(z, v, pace, 41, 51, g); return dict(recording=b["recording"], begin=b["begin"], state=p[0], rhythm=p[1], swapped=p[2], loud_state=q[0], loud_rhythm=q[1])


def run(list_, before, after, out, jobs):
    B = json.load(open(list_))["beginnings"]
    with multiprocessing.Pool(int(jobs)) as pool: write(pathlib.Path(out) / "inside.csv.gz", pool.map(one, [(b, pathlib.Path(before), pathlib.Path(after)) for b in B], chunksize=4))


def tell(out):
    R = rows(pathlib.Path(out) / "inside.csv.gz"); num = lambda k: np.array([float(r[k] or "nan") for r in R]); x, s, l = num("rhythm"), num("swapped"), num("loud_rhythm"); x[np.isnan(s)] = np.nan; W = np.array([week(r["recording"]) for r in R]); by = [np.flatnonzero(W == w) for w in np.unique(W)]; g = np.random.default_rng(0)
    f = lambda i: (np.nanmean(x[i]) - np.nanmean(s[i])) / (np.nanmean(l[i]) - np.nanmean(s[i])); lo, hi = np.nanpercentile([f(np.concatenate([by[k] for k in g.integers(len(by), size=len(by))])) for _ in range(4000)], (2.5, 97.5))
    print("From the 50 s of the gate into the last 10 s:", dict(collections.Counter(r["state"] for r in R))); print(f"score {np.nanmean(x):+.2f} of {(~np.isnan(x)).sum()}, another whale {np.nanmean(s):+.2f}, the loud train cut 40 s after the beginning {np.nanmean(l):+.2f} of {(~np.isnan(l)).sum()}\nthe same whale: {f(np.arange(len(R))):.0%} (95% over weeks {lo:.0%} to {hi:.0%})")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["run"]: run(*a[1:])
    elif a[:1] == ["tell"]: tell(a[1])
    else: sys.exit(__doc__)
