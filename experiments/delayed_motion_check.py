"""Independent arithmetic for T-391. Rebuild the profiles and the primary forecast."""
import argparse
import csv
from collections import defaultdict, namedtuple
from fractions import Fraction
from hashlib import file_digest
from math import log
from pathlib import Path

import numpy as np
from scipy.io import loadmat

DEV = "106a 119b 078a 090b".split()
EXTRA = "106b 119a 078b 078c 090a".split()
TEST = "114b 061b 085a 103a".split()
# Last usable file second after the 30 s buffer, where flagged.
END = dict(zip("106a 106b 114b 119a 119b 061b 078a 085a 090b".split(),
               (30625, 32145, 23360, 33440, 31590, 26800, 35570, 34230, 32455)))
SEC = 10**18
MS = SEC // 1000
Call = namedtuple("Call", "tag rec row focal gaps clicks start end")


def ticks(x):
    v = Fraction(x) * SEC
    assert v.denominator == 1
    return int(v)


def alike(a, b):
    return len(a.gaps) == len(b.gaps) and all(
        abs(x-y) <= 2*MS for x, y in zip(a.gaps, b.gaps))


def inventory(path, tags, retagged=False):
    days = {t[:3] for t in tags}
    data = defaultdict(list)
    for extra, key in enumerate(("S01/sperm-whale-dialogues.csv", "S19A/sw103a.csv")):
        if (retagged and not extra) or (extra and "103a" not in tags and not retagged):
            continue
        with path(key).open(encoding="utf-8-sig", newline="") as f:
            for i, r in enumerate(csv.DictReader(f), 2):
                t = r["REC"][2:6]
                if t[:3] not in days or extra != (retagged or t == "103a"):
                    continue
                focal = float(r["Focal" if extra else "Whale"]) == 1
                n = int(float(r["nClicks"]))
                if retagged and n > 40:
                    continue
                gaps = [ticks(r["ICI"+str(j)]) for j in range(1, n)]
                if retagged and any(g <= 0 for g in gaps):
                    continue
                start = ticks(r["TsTo"])
                clicks = [start + sum(gaps[:k]) for k in range(len(gaps)+1)]
                data[t].append(Call(t, r["REC"], i, focal, gaps, clicks, start, clicks[-1]))
    return data


def order95(x):
    x = sorted(x)
    i, r = divmod(19*(len(x)-1), 20)
    return x[i] + r/20 * (x[min(i+1, len(x)-1)] - x[i])


def rebuild(tag, data, path, profile):
    year = "16" if tag == "103a" else "14" if tag.startswith("1") else "15"
    mat = loadmat(path(f"S06/sw{year}_{tag}prh10.mat"), variable_names=["A", "p", "pitch"])
    a = mat["A"].astype(float)
    z, angle = (mat[k].flatten().astype(float) for k in ("p", "pitch"))
    j = np.r_[np.nan, 10*np.sqrt(sum((col[1:]-col[:-1])**2 for col in a.T))]
    last = min(len(j)-1, 10*END.get(tag, len(j)))
    valid = np.isfinite(j) & np.isfinite(z) & np.isfinite(angle)
    series = data[tag]
    other = [b for t in data if t[:3] == tag[:3] and t != tag for b in data[t] if b.focal]
    bad = [v for v in series if v.focal and any(alike(v, b) for b in other)]
    safe = [v for v in series if v not in bad]
    incoming = [v for v in series if not v.focal]
    lo = max(0, min(c.start for c in series)*10//SEC - 6000)
    hi = min(last, max(c.end for c in series)*10//SEC + 6000)
    span = j[lo:hi+1]
    level = order95(span[np.isfinite(span)])
    until = 0
    for c in sorted(incoming, key=lambda a: a.start):
        pre = c.start - 2100*MS
        u, v = pre*10//SEC, c.end*10//SEC
        if pre < until or u-119 < lo or v+60 > hi or not valid[u-119:v+61].all():
            continue
        if any(pre-30*SEC <= t <= c.end+2*SEC for b in bad for t in b.clicks):
            continue
        until = c.end + 2*SEC
        calc = [int(any(j[i+1:i+21] > level)) for i in (u-20, u, v, v+40)]
        assert profile.pop((tag, c.row)) == calc, (tag, c.row)
    if tag in EXTRA:
        return
    until = 0
    for c in sorted(incoming, key=lambda a: a.end):
        k, i = c.start*10//SEC, c.end*10//SEC
        if c.end < until or len(c.gaps) < 2 or min(c.gaps) < 15*MS:
            continue
        if k < 1200 or i+20 > last or not valid[k-1199:i+21].all():
            continue
        near = [b for b in series if b != c and b.end >= c.start-2*MS and b.start <= c.end+2*MS]
        if any(abs(x-y) <= 2*MS for b in near for y in b.clicks for x in c.clicks):
            continue
        if any(b != c and abs(b.start-c.start) <= SEC and b.end <= c.end+2*SEC
               and alike(b, c) for b in series):
            continue
        q = order95(j[k-1199:k+1])
        if q <= 0:
            continue
        until = c.end + 6*SEC
        if i+80 > last or not valid[i+21:i+81].all():
            continue
        if (tag, c.row) in {("114b", 3330), ("061b", 202)}:
            peaks = j[i+21:i+81].reshape(3, 20).max(axis=1)/q
            print("Example peak ratios", tag, c.row, peaks)
        for lag in (2, 4, 6):
            t = c.end + lag*SEC
            h = t*10//SEC
            x = []
            for n in (5, 20, 100):
                part = j[h-n+1:h+1]
                x.extend(log(max(u/q, 1.e-8)) for u in (sum(part)/n, max(part)))
            x.extend([z[h], z[h]-z[h-20], angle[h], angle[h]-angle[h-20]])
            x.extend(sum(b != c and b.focal == f and t-w*SEC < b.end <= t for b in safe)
                     for f in (False, True) for w in (2, 10))
            y = int(any(j[h+1:h+21] > q))
            yield (tag, c.rec, c.row, lag), x, y, int(max(j[h-19:h+1]) <= q)


def predict(a, b):
    """Newton updates on training dates only."""
    features = np.array([v[1] for v in a+b])
    mu, sd = features[:len(a)].mean(0), features[:len(a)].std(0)
    design = np.c_[np.ones(len(features)), (features-mu)/np.where(sd > 0, sd, 1)]
    x, y = design[:len(a)], np.array([v[2] for v in a])
    coef = np.zeros(15)
    ridge = np.diag([0]+[10]*14)
    for _ in range(50):
        p = 1/(1+np.exp(-x @ coef))
        step = np.linalg.solve((x.T*(p*(1-p))) @ x + ridge, x.T @ (y-p) - ridge @ coef)
        coef += step
        if max(abs(step)) < 1e-11:
            break
    else:
        raise ValueError("No convergence")
    return 1/(1+np.exp(-design[len(a):] @ coef))


def describe(test, prob):
    """Post-score audit. Use the same calls, with no change to the forecast."""
    ids = np.array([v[0][2] for v in test[1::3]])
    a, b, c = np.array([v[2] for v in test]).reshape(-1, 3).T
    print("Center forecast / observed", prob[1::3].mean(), b.mean())
    print("Center vs mean neighbors", np.mean(b-(a+c)/2),
          "with / without prior spike", a @ b, sum(a), (1-a) @ b, sum(1-a))
    for raise_by in (0, .05):
        yes = prob[1::3] + raise_by >= .5
        print("raise", raise_by, "false alarms", *ids[yes & (b == 0)])
        print("raise", raise_by, "misses", *ids[~yes & (b == 1)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("details", type=Path)
    parser.add_argument("--development", action="store_true")
    args = parser.parse_args()
    here = Path(__file__).parent
    digests = {k: v for key in ("inputs.sha256", "recipient/inputs.sha256")
               for v, k in map(str.split, (here/key).read_text().splitlines())}
    for line in (here/"lead-runs/inputs.tsv").read_text().splitlines():
        if line.startswith("S19A\t"):
            _, v, k, _ = line.split("\t")
            digests[k] = v

    def path(key):
        with (args.root/key).open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != digests[key]:
                raise ValueError(key)
        return args.root/key

    profile, report, match = {}, {}, {}
    for line in args.details.read_text(encoding="utf-8-sig").splitlines():
        w = line.split()
        if line.startswith("profile-row "):
            key = (w[1], int(w[2]))
            assert key not in profile
            profile[key] = list(map(int, w[3:]))
        if line.startswith("trial ") and w[1] != "columns:":
            match[w[1], int(w[3])] = int(w[4])
            for i, lag in enumerate((2, 4, 6)):
                key = (w[1], w[2], int(w[3]), lag)
                assert key not in report
                report[key] = (int(w[9+i]), int(w[6+i]), float(w[12+i]), float(w[15+i]))
    count = len(profile)
    dates = DEV + ([] if args.development else TEST)
    data = inventory(path, dates)
    labels = inventory(path, dates, retagged=True)
    rows = [r for t in dates+EXTRA for r in rebuild(t, data, path, profile)]
    assert count and not profile and len(rows) == len(report) > 0
    print("Profiles verified", count)
    err = []
    for t in dates:
        fit = [v for v in rows if v[0][0] in DEV and v[0][0] != t]
        test = [v for v in rows if v[0][0] == t]
        prob = predict(fit, test)
        gain = []
        for (key, _, y, quiet), p in zip(test, prob):
            y0, q0, p0, g0 = report.pop(key)
            assert (y, quiet) == (y0, q0), key
            d = min(1-p, .05)
            g = d*(2*y-2*p-d)
            gain.append(g)
            err.append(max(abs(p-p0), abs(g-g0)))
        print(t, len(test)//3, "gains", np.mean(np.reshape(gain, (-1, 3)), axis=0))
        if t != "103a":
            counts = defaultdict(int)
            for c in data[t]:
                if (t, c.row) not in match:
                    continue
                hits = [b for b in labels[t] if b.rec == c.rec and
                        abs(c.start-b.start) <= MS and alike(c, b)]
                kind = ("missing" if not hits else "multiple" if len(hits) > 1
                        else "disagrees" if hits[0].focal else "agrees")
                counts[kind] += 1
                assert match[t, c.row] == (kind == "agrees")
            print("Focal recheck", dict(counts))
        if t in TEST:
            describe(test, prob)
    assert not report and max(err) < 1.e-6, max(err)
    print("Verified", len(err), "forecasts, max difference", max(err))


if __name__ == "__main__":
    main()
