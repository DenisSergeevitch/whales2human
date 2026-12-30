"""How often would the search for calls take the start of a hunt for a call? Click lists of tagged whales in seven seas: they should hold hunting clicks and no codas. Counts only.

python3 false_rows.py CLICKS.txt FOLDER       clicks of S429C, the 118 tags that met no sonar, by ../buzz-marks/holds.csv.
                                              FOLDER as for callers.py: how many hunts begin out of silence at Blake Escarpment, in the recordings without a call"""
import collections, concurrent.futures, csv, pathlib, sys
if __name__ == "__main__" and ("--help" in sys.argv or len(sys.argv) != 3): print(__doc__); raise SystemExit
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from steady import APART, SILENT, beside, cosd, steady, taken


def rows(t):
    """The softest rule of the search, T-3213: 5 to 14 clicks, each at most 0.5 s after the last, 0.06 to 0.35 s apart on average, and no other click for 1.5 s on either side."""
    cut = np.flatnonzero(np.diff(t) > .5); a, b = np.r_[0, cut + 1], np.r_[cut, len(t) - 1]; n = b - a + 1; gap = (t[b] - t[a]) / np.maximum(n - 1, 1); free = np.r_[np.inf, t[a[1:]] - t[b[:-1]], np.inf]
    ok = (n >= 5) & (n <= 14) & (gap >= .06) & (gap <= .35) & (free[:-1] >= 1.5) & (free[1:] >= 1.5); return a[ok], b[ok]


def tags(path):
    place = {r["recording"]: r["place"] for r in csv.DictReader(open(HERE.parent / "buzz-marks" / "holds.csv")) if "sonar" not in r["place"]}; clicks = collections.defaultdict(list); up = np.array([1.0, 0, 0])
    with open(path) as f:
        next(f)
        for line in f:
            _, t, tag, _ = line.split()[:4]
            if (tag := tag.strip('"')) in place: clicks[tag].append(float(t))
    print("place, tags, hunts that begin out of silence, such rows, of these just before a hunt, just after one"); all_ = collections.defaultdict(lambda: np.zeros(5, int))
    for tag, t in clicks.items():
        t = np.sort(t); a, b = rows(t); v = np.tile(up, (len(t), 1)); flag = steady(t, v, up, t[-1] + SILENT + 1, *taken(t, v, [(t[i], t[j], up) for i, j in zip(a, b)])); s = np.flatnonzero(flag[0]); hunts = 1 + (np.diff(s) > SILENT).sum() if len(s) else 0; x = beside(flag, t[a], t[b] - t[a]) if len(a) else np.zeros((0, 5), bool)
        all_[place[tag]] += [1, hunts, len(a), x[:, 2].sum(), x[:, 4].sum()]
    for p, v in sorted(all_.items()): print(f"  {p:18s}", *v)
    print("  all               ", *sum(all_.values()), flush=True)


def begin(job):
    """Hunts that begin after 45 s of silence and 3 s more in some recordings. One count for each direction, that of a whale's first twenty clicks."""
    import callers
    folder, name, long = job; n = 0
    for rec, (t, v, w) in callers.clicks(pathlib.Path(folder), name, sorted(long)).items():
        seen = []
        for k in np.unique(w[w >= 0]):
            if (w == k).sum() < 30: continue
            g = v[w == k][:20].mean(0); g /= np.linalg.norm(g)
            if any(g @ h > cosd(10) for h in seen): continue
            seen.append(g); s = np.flatnonzero(steady(t, v, g, long[rec])[0]); n += (s[np.diff(s, prepend=-SILENT - 1) > SILENT] >= SILENT + APART).sum()
    return n


if __name__ == "__main__":
    import callers
    tags(sys.argv[1]); F = callers.free(); jobs = [(sys.argv[2], name, {r: F[name][r] for r in sorted(F[name])[k::8]}) for name in F for k in range(8)]
    with concurrent.futures.ProcessPoolExecutor(4) as pool: print(f"Blake Escarpment: {sum(pool.map(begin, jobs))} hunts begin out of silence in {sum(map(len, F.values()))} recordings without a call")
