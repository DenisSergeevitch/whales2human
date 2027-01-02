"""When a sperm whale ends a long stay between two hunts, had a companion just left? See plan.md.

long_stay.py D --count      stays, companions and their departures; not whether they fall at the end of a stay
long_stay.py D --planted    false alarms and power on companions' records slid in time
long_stay.py D --score      the planned score
D holds clicks/clall.txt and GOC/ (accessory.csv.zip, gps.csv). Needs NumPy, SciPy and pandas. Prints totals only.
"""
import hashlib
import sys
from itertools import permutations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "far-depth"))
import far_depth as f  # noqa: E402

SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
LONG, WINDOW, STEP = 20, 10, .25                        # min since the last hunt; min after a companion's departure; grid
NEAR = ["4400837", "4405841", "4405843", "4405963"]
# s to add to a tag's clock to bring it to that of its date: Dominica as in T-1229 and #2023, the others from the times of day in S429C's deployments (as in T-2899)
CLOCK = {"sw14_106a": 0, "sw14_106b": 12898, "sw14_114a": 0, "sw14_114b": 4286, "sw14_119a": 0, "sw14_119b": 1870, "sw15_061b": 0, "sw15_061c": 3834, "sw15_078a": 0, "sw15_078b": 1224,
         "sw15_078c": 2467, "sw15_090a": 0, "sw15_090b": 1450, "sw15_091a": 0, "sw15_091b": 2011, "sw15_100a": 0, "sw15_100b": 2751, "sw18_140a": 0, "sw18_140b": 2093, "sw21_215a": 0, "sw21_215b": 13570,
         "pm10_222a": 0, "pm10_222b": 960, "pm10_228a": 0, "pm10_228b": 6600, "sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055}


def clicked(D):
    """hunts by clicks: {date: {whale: (n, 2) minutes}} and whether the first start is a true one"""
    path, out, true = Path(D) / "clicks/clall.txt", {}, {}
    with open(path, "rb") as h:
        assert hashlib.file_digest(h, "sha256").hexdigest() == SHA256, "another version of clall.txt"
    d = pd.read_csv(path, sep=" ").dropna()
    for tag, g in d[d.tag.isin(CLOCK)].groupby("tag"):
        s = np.unique(g["sss"].to_numpy(float))
        if tag == "sw15_078c":
            s = s[s < 16316]                                    # the tag came off (T-2407)
        k = np.flatnonzero(np.diff(s) >= 480)
        h = [(i, j) for i, j in zip(np.r_[0, k + 1], np.r_[k, len(s) - 1]) if j - i > 300]
        if tag.startswith("sw02_254"):
            h = [(i, j) for i, j in h if s[i] + CLOCK[tag] >= 55200]    # the clocks of that date are sure only from here on (T-2899)
        if h:
            out.setdefault(tag[:8], {})[tag] = np.array([[s[i], s[j]] for i, j in h]) / 60 + CLOCK[tag] / 60
            true[tag] = s[h[0][0]] >= 480
    return {k: v for k, v in out.items() if len(v) > 1}, true


def deep(D):
    """hunts by depth: dives of ten whales of the Gulf of California"""
    A = f.load(str(Path(D) / "GOC"))
    return {w: f.dives(*v)[:, :2] / 60 for w, v in A.items()}


def stays(whales, true, block, pairs=None):
    """every stay of LONG minutes or more beside every companion on record at its end: minutes at which it was going on, whether the companion had left within WINDOW, and the same at the end"""
    out = []
    for a, b in pairs or permutations(sorted(whales), 2):
        u, v = whales[a], whales[b]
        gone = v[:, 0] if true.get(b, True) else v[1:, 0]
        for n in range(1, len(u)):
            s, e = u[n - 1, 1] + LONG, u[n, 0]
            if e < s or not v[0, 0] <= e <= v[-1, 1]:
                continue
            t = np.arange(e, max(s, v[0, 0]) - 1e-9, -STEP)
            out.append((block(e), a, b, n, t, gone))
    return out


def recent(t, gone, window=None):
    """had the companion left in the last WINDOW minutes?"""
    k = np.searchsorted(gone, t, "left")                        # a departure at the very same moment does not count
    return t - np.r_[-np.inf, gone][k] <= (window or WINDOW)


def tell(S, window=None):
    """ends of stays with a companion gone just before, as many expected if the end fell at any minute of the same stay, and the difference in 100 stays with its 95% range over blocks left out"""
    if not S:
        return 0, 0, 0., 0., np.nan, np.nan, 0
    x = np.array([(recent(t[:1], g, window)[0], recent(t, g, window).mean()) for _, _, _, _, t, g in S], float)
    g = pd.DataFrame({"b": [s[0] for s in S], "d": x[:, 0] - x[:, 1], "n": 1.}).groupby("b").sum().to_numpy()
    m, k = 100 * g[:, 0].sum() / g[:, 1].sum(), len(g)
    one = 100 * (g[:, 0].sum() - g[:, 0]) / (g[:, 1].sum() - g[:, 1]) if k > 1 else np.array([np.nan])
    h = student.ppf(.975, k - 1) * np.sqrt((k - 1) / k * ((one - one.mean()) ** 2).sum()) if k > 2 else np.nan
    return len(S), int(x[:, 0].sum()), x[:, 1].sum(), m, m - h, m + h, k


def load(D):
    H, true = clicked(D)
    G = deep(D)
    first = min(G[w][0, 0] for w in NEAR)
    near = stays({w: G[w] for w in NEAR}, {}, lambda e: f"Gulf of California {int((e - first) // 720)}")
    heard = [s for d, w in sorted(H.items()) for s in stays(w, true, lambda e, d=d: d)]
    far = stays({w: v for w, v in G.items() if w not in NEAR}, {}, lambda e: f"far {int(e // 720)}")
    return H, true, G, near, heard, far


def slide(H, true, G, rng, follow=0.):
    """companions' records slid by a random time inside their own span, so that nobody follows; then a share `follow` of the stays going on at a companion's departure end within WINDOW minutes of it"""
    out = []
    first = min(G[w][0, 0] for w in NEAR)
    groups = [({w: G[w] for w in NEAR}, {}, lambda e: f"Gulf of California {int((e - first) // 720)}")] + [(w, true, lambda e, d=d: d) for d, w in sorted(H.items())]
    for whales, sure, block in groups:
        for a, b in permutations(sorted(whales), 2):
            u, v = whales[a], whales[b]
            lo, hi = v[0, 0], v[-1, 1]
            gone = v[:, 0] if sure.get(b, True) else v[1:, 0]
            gone = np.sort(lo + (gone - lo + rng.uniform(0, hi - lo)) % (hi - lo))
            for n in range(1, len(u)):
                s, e = u[n - 1, 1] + LONG, u[n, 0]
                if e < s or not lo <= e <= hi:
                    continue
                for g in gone[(gone >= max(s, lo)) & (gone < e)]:
                    if rng.random() < follow:
                        e = min(e, g + rng.uniform(.1, WINDOW))
                        break
                out.append((block(e), a, b, n, np.arange(e, max(s, lo) - 1e-9, -STEP), gone))
    return out


def verdict(v):
    return "a companion's departure foretells the end" if v[4] > 0 else "hardly" if v[5] < 10 else "open"


def say(name, S, window=None):
    v = tell(S, window)
    print(f"   {name}: {v[0]} stays beside a companion, {v[6]} blocks; companion gone in the {window or WINDOW} min before the end in {v[1]}, expected {v[2]:.1f}; {v[3]:+.1f} in 100 stays ({v[4]:+.1f} to {v[5]:+.1f})", flush=True)
    return v


def world(job):
    D, follow, seed, times = job
    H, true, G, *_ = load(D)
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(times):
        S = slide(H, true, G, rng, follow)
        out.append([tell(S)[3:6], tell([s for s in S if not s[0].startswith("Gulf")])[3:6]])
    return out


def main():
    D = sys.argv[1]
    H, true, G, near, heard, far = load(D)
    if "--count" in sys.argv:
        for name, S in (("Gulf of California, four near whales, by depth", near), ("thirteen dates by clicks", heard), ("Gulf of California, six other whales, by depth", far)):
            g = [np.sum((s[5] >= s[4][-1]) & (s[5] < s[4][0])) for s in S]
            print(f"{name}: {len({(s[1], s[3]) for s in S})} stays of {LONG} min or more, {len(S)} beside a companion on record, {len({s[0] for s in S})} blocks, {sum(g)} departures of companions while they went on, median length {np.median([(s[4][0] - s[4][-1]) + LONG for s in S]):.0f} min")
        print("by date: " + ", ".join(f"{d} {sum(s[0] == d for s in heard)}" for d in sorted({s[0] for s in heard})))
    if "--planted" in sys.argv:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(6) as pool:
            for follow in (0., .1, .2, .3, .5):
                v = np.array(sum(pool.map(world, [(D, follow, [5, i], 50) for i in range(6)]), []))
                print(f"{follow:.0%} of the stays end within {WINDOW} min of a companion's departure: " + " | ".join(
                    f"{n} {v[:, k, 0].mean():+.1f}, range above 0 in {np.mean(v[:, k, 1] > 0):.0%}, below 10 in {np.mean(v[:, k, 2] < 10):.0%}" for k, n in enumerate(("all", "by clicks only"))) + f" of {len(v)} worlds", flush=True)
    if "--score" in sys.argv:
        print(f"PLANNED. Stays of {LONG} min or more, companion gone within {WINDOW} min before the end")
        v = say("all near companions", near + heard)
        print("   VERDICT:", verdict(v))
        print("BESIDE, no vote")
        say("by clicks only, companions one could hear", heard)
        say("four near whales by depth", near)
        say("six whales of the same sea, not near", far)
        for w in (2, 5, 20):
            say("all near companions", near + heard, w)
            say("not near", far, w)


if __name__ == "__main__":
    main()
