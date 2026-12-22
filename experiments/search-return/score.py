"""T-496. Predict B's next ten seconds of turning. See plan.md."""
import argparse
import csv
from collections import Counter
from hashlib import file_digest
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Add centiseconds to the second instrument. #429, EXACT. T-13 release times.
DEV = {"14_119ab": 187017, "15_061bc": 383384, "15_078ac": 246684, "15_090ab": 144972}
APRIL = {"15_091ab": 201147}
RELEASE = {"119a": 33470, "119b": 31620, "061b": 26830, "078a": 35600, "090b": 32485}
NS = 10**9
PINS = {p: h for h, p in map(str.split, Path(__file__).with_name("files.sha256")
                             .read_text().splitlines())}


def verified(root, name):
    path = root / name
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError(f"Check version of {name}")
    return path


def names(day):
    return ["sw" + day[:-2] + suffix for suffix in day[-2:]]


def read(root, days):
    rows = {name: [] for day in days for name in names(day)}
    with verified(root, "clall.txt").open("rb") as f:
        if next(f).split() != [b'"sss"', b'"tag"', b'"z"']:
            raise ValueError("Wrong click fields")
        for i, line in enumerate(f, 2):
            _, s, tag, z = line.split()
            key = tag[1:-1].decode()
            if key in rows:
                rows[key].append((round(float(s)*NS), i, float(z)))
    return rows


def shared(x, y):
    """When was a near-copy knowable on both tags?"""
    left = y[:-4].searchsorted(x[:-4] - 3*NS)
    right = y[:-4].searchsorted(x[:-4] + 3*NS, "right")
    found = []
    for i in np.flatnonzero(right > left):
        offsets = y[left[i]:right[i]] - x[i]
        ok = np.ones(len(offsets), dtype=bool)
        for k in range(1, 5):
            new = y[left[i]+k:right[i]+k] - x[i+k]
            ok &= abs(new - offsets) <= 3_000_000
            offsets = new
        if ok.any():
            found.extend(np.maximum(x[i+4], y[left[i]+4:right[i]+4][ok]))
    return np.unique(np.asarray(found, dtype=np.int64))


def returns(gaps):
    regular = (gaps >= NS//5) & (gaps <= 3*NS//2)
    long = (gaps >= 2*NS) & (gaps <= 20*NS)
    # Indices into click times. The fourth click confirms a return.
    return regular, np.flatnonzero(long[:-2] & regular[1:-1] & regular[2:]) + 3


def angle(a, b):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b)), a @ b))


class Tag:
    def __init__(self, root, name, rows, offset):
        self.name = name
        self.offset = offset * (NS//100)
        times, lines, depths = map(np.asarray, zip(*rows))
        local, idx = np.unique(times, return_index=True)
        self.times, self.lines = local + self.offset, lines[idx]
        gaps = np.diff(local)
        regular, ri = returns(gaps)
        self.reg, self.gaps = self.times[1:][regular], gaps[regular]
        self.flags, self.loc = self.times[ri], self.lines[ri]

        m = loadmat(verified(root, f"S06/{name}prh10.mat"),
                    variable_names=["fs", "p", "pitch", "head"], squeeze_me=True)
        p, pitch, head = (m[k] for k in ("p", "pitch", "head"))
        if m["fs"] != 10 or not (p.shape == pitch.shape == head.shape):
            raise ValueError("Check sensor format")
        samples = local // (NS//10)
        valid = (samples >= 0) & (samples < len(p))
        med = np.median(abs(depths[idx[valid]] - p[samples[valid]]))
        if not med <= 2:
            raise ValueError(f"Check {name} clock")
        print(name, "marks, distinct, regular, returns, median depth error",
              len(rows), len(local), len(self.reg), len(ri), round(med, 4))
        stop = 10*(RELEASE[name[-4:]]-30) if name[-4:] in RELEASE else None
        self.p = p[:stop]
        self.end = self.offset + (len(self.p)-1)*(NS//10)
        self.axis = np.column_stack([np.cos(pitch)*np.cos(head),
                                     np.cos(pitch)*np.sin(head), np.sin(pitch)])

    def clicks(self, u):
        # u and times in ns. A right endpoint at u belongs to this window.
        n = self.times.searchsorted(u, "right")
        i, j = self.reg.searchsorted([u-10*NS, u], "right")
        if not n or self.times[n-1] <= u-2*NS or j-i < 3:
            return None
        a, b, c = self.flags.searchsorted([u-40*NS, u-10*NS, u], "right")
        return (np.log(np.median(self.gaps[i:j])/NS), b-a, int(c > b),
                self.lines[n-1], self.loc[c-1] if c > b else 0, c-b)

    def state(self, when):
        k = (when - self.offset) // (NS//10)
        if not 9 <= k < len(self.p):
            return None
        section = slice(k-9, k+1)
        v = self.axis[section].mean(axis=0)
        z = self.p[section]
        if not np.isfinite(z).all() or not np.linalg.norm(v) > 1e-8:
            return None
        return np.median(z), v / np.linalg.norm(v)


def movement(states):
    """Speed, absolute speed and log turn across equally spaced states."""
    v = (states[-1][0] - states[0][0]) / (5*(len(states)-1))
    turn = sum(angle(a[1], b[1]) for a, b in zip(states, states[1:]))
    return [v, abs(v), np.log1p(turn)]


def history(tag, u, clicks):
    s = [tag.state(u + i*NS) for i in range(-30, 1, 5)]
    if None in s:
        return None
    row = []
    for i in (0, 2, 4):
        z, axis = s[i+2]
        row.extend([z, abs(np.arcsin(np.clip(axis[2], -1, 1)))])
        row.extend(movement(s[i:i+3]))
    return row + list(clicks[:2])

def trials(day, tags, bad, lag=5, wide=False):
    first, second = tags
    counts = Counter()
    start = (second.offset + 10*NS-1) // (10*NS)
    stop = min(t.end for t in tags) // (10*NS)
    rows = []
    for sec in range(10*start, 10*stop+1, 10):
        t, u = sec*NS, (sec-lag)*NS
        counts["grid"] += 2
        pad = 30*NS if wide else 0
        left = bad.searchsorted(u-60*NS-pad)
        if left < len(bad) and bad[left] <= u+pad:
            counts["copy"] += 2
            continue
        clicks = [tag.clicks(u) for tag in tags]
        if None in clicks:
            counts["clicks"] += 2
            continue
        h = [history(tag, u, c) for tag, c in zip(tags, clicks)]
        if None in h:
            counts["history"] += 2
            continue
        z = [row[10] for row in h]  # depth at u
        if min(z) < 100:
            counts["shallow"] += 2
            continue
        for a, b in ((0, 1), (1, 0)):
            target = tags[b]
            now = [target.state(t+i*NS) for i in (-10, -5, 0)]
            if None in now:
                counts["history"] += 1
                continue
            future = [now[-1], target.state(t+5*NS), target.state(t+10*NS)]
            if None in future:
                counts["follow"] += 1
                continue
            recent = movement(now[1:]) + movement(now)
            feat = (h[a] + h[b] + [abs(z[0]-z[1])] + recent
                    + [clicks[b][2], clicks[a][2]])
            # Earlier turn ends at the opening boundary of the flag window.
            info = [day, sec, tags[a].name, target.name, clicks[a][3], clicks[b][3],
                    clicks[a][4], clicks[b][4], clicks[a][5], abs(z[0]-z[1]),
                    h[b][9], recent[-1], movement(future)[-1]]
            rows.append((info, feat))
    counts["scored"] = len(rows)
    print(day, "lag", lag, "wide", wide, dict(counts))
    return rows


def ridge(x, y, train, test, day):
    """One vote per training date. Return predictions and raw-unit slopes."""
    groups, count = np.unique(day[train], return_counts=True)
    w = 1 / (len(groups)*count[groups.searchsorted(day[train])])
    xx, yy = x[train], y[train]
    mu, intercept = w @ xx, w @ yy
    sd = np.sqrt(w @ (xx-mu)**2)
    sd[sd < 1e-12] = 1
    z = (xx-mu)/sd
    gram = (z.T*w) @ z
    beta = np.linalg.solve(gram + .01*np.eye(len(mu)), (z.T*w) @ (yy-intercept)) / sd
    return intercept + (x[test]-mu) @ beta, beta


def predict(x, y, day, groups, later):
    pred = np.full(len(y), np.nan)
    coef = []
    for d in groups:
        test = day == d
        train = np.isin(day, list(DEV)) if later else np.isin(day, groups) & ~test
        pred[test], beta = ridge(x, y, train, test, day)
        coef.append(beta[-1])
    return pred, np.asarray(coef)


def average(values, day, groups):
    return np.mean([np.mean(values[day == d]) for d in groups])


def gain(y, base, full, day, groups):
    return 100*(1-average((y-full)**2, day, groups)/average((y-base)**2, day, groups))


def evaluation(rows, later, output=None, controls=False):
    info, features = zip(*rows)
    x = np.asarray(features)
    day, sec, source = (np.array([r[i] for r in info]) for i in range(3))
    y = np.array([r[-1] for r in info])
    groups = list(APRIL if later else DEV)
    selfless, _ = predict(x[:, :-2], y, day, groups, later)
    base, own = predict(x[:, :-1], y, day, groups, later)
    full, other = predict(x, y, day, groups, later)
    flag = x[:, -1] == 1
    saving = gain(y, base, full, day, groups)
    print("day n A B both wins | neither, history, plus A | gain% B and A slopes")
    for d, cb, ca in zip(groups, own, other):
        k = day == d
        b = x[:, -2] == 1
        print(d, k.sum(), (flag & k).sum(), (b & k).sum(), (b & flag & k).sum(),
              (abs(y[k]-full[k]) < abs(y[k]-base[k])).sum(),
              *(f"{np.mean((y[k]-p[k])**2):.8f}" for p in (selfless, base, full)),
              f"{gain(y, base, full, day, [d]):.6f} {cb:.6f} {ca:.6f}")
    print("equal date", *(f"{average((y-p)**2, day, groups):.8f}"
                          for p in (selfless, base, full)), "gain%", round(saving, 6))
    if output:
        with output.open("w", newline="", encoding="utf8") as f:
            writer = csv.writer(f)
            writer.writerow("day sec A B lastA lastB returnA returnB countA separation "
                            "pre_log recent_log target_log neither history plusA".split())
            for i in np.flatnonzero(np.isin(day, groups)):
                writer.writerow(info[i] + [selfless[i], base[i], full[i]])
    if not controls:
        return

    # Optimal nonnegative additive increment for the fixed history forecast.
    size = average(flag, day, groups)
    best = max(0., average(flag*(y-base), day, groups)/size)
    print("best increase, gain%", best, gain(y, base, base + best*flag, day, groups))
    planted = y + np.log(2)*flag
    plain, _ = predict(x[:, :-1], planted, day, groups, later)
    plus, coef = predict(x, planted, day, groups, later)
    print("planted gain%, slopes", gain(planted, plain, plus, day, groups), coef)
    if later:
        return
    for d in groups:
        keep = [g for g in groups if g != d]
        ref, _ = predict(x[:, :-1], y, day, keep, False)
        alt, _ = predict(x, y, day, keep, False)
        print("omit", d, "gain%", gain(y, ref, alt, day, keep))

    rng = np.random.default_rng(496)
    blocks = {}
    for i, key in enumerate(zip(source, sec//600)):
        blocks.setdefault(key, []).append(i)
    movable = [np.array(idx) for idx in blocks.values() if 0 < flag[idx].sum() < len(idx)]
    null = []
    shuffled = x.copy()
    for _ in range(999):
        for idx in movable:
            shuffled[idx, -1] = np.roll(flag[idx], rng.integers(len(idx)))
        alt, _ = predict(shuffled, y, day, groups, False)
        null.append(gain(y, base, alt, day, groups))
    print("mobile flags", sum(flag[ix].sum() for ix in movable), "of", flag.sum(),
          "shifts >= observed", sum(value >= saving for value in null),
          "p05/50/95", np.percentile(null, [5, 50, 95]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--later", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    days = DEV | APRIL if args.later else DEV
    data = read(args.root, days)
    versions = {(5, False): [], (10, False): [], (5, True): []}
    for day, clock in days.items():
        tags = [Tag(args.root, name, data[name], offset)
                for name, offset in zip(names(day), [0, clock])]
        bad = shared(tags[0].times, tags[1].times)
        for (lag, wide), rows in versions.items():
            rows.extend(trials(day, tags, bad, lag, wide))
    for (lag, wide), rows in versions.items():
        primary = lag == 5 and not wide
        print("lag", lag, "wide", wide)
        evaluation(rows, args.later, args.out if primary else None, primary)


if __name__ == "__main__":
    main()
