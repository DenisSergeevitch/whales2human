"""T-210. Predict B's depth from paired arrivals. See recipient-sex-plan.md."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, product
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

SEC = 10_000_000  # S01 has up to seven decimal places
MS = SEC // 1000
LAGS = np.r_[0, 10:181:5]
# Tønnesen et al. Table 1, joined to S19A by name, nonzero ID and date.
ROSTER = {
    "119a": ("SALLY", 6052, "29-04-2014"), "119b": ("TBB", 5759, "29-04-2014"),
    "078a": ("FORK", 5151, "19-03-2015"), "078c": ("TWEAK", 6070, "19-03-2015"),
    "090a": ("PINCHY", 5560, "31-03-2015"), "090b": ("FORK", 5151, "31-03-2015"),
    "091a": ("TBB", 5759, "01-04-2015"), "091b": ("SAM", 5726, "01-04-2015"),
}
MALE = "078c"  # only Tweak, also the only juvenile
RELEASE = {"119a": 33470, "119b": 31620, "078a": 35600, "090b": 32485}
EXTRA = {
    "Assayag/roles.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S06/sw15_091aprh10.mat": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "S06/sw15_091bprh10.mat": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}


def checked(root, name):
    manifest = Path(__file__).with_name("inputs.sha256").read_text(encoding="utf-8")
    hashes = {p: h for h, p in map(str.split, manifest.splitlines())}
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != (hashes | EXTRA)[name]:
            raise ValueError(f"Wrong input version: {name}")
    return path


@dataclass(frozen=True)
class Call:
    line: int
    tag: str
    start: int
    gaps: tuple
    wearer: bool

    @property
    def span(self):
        return sum(self.gaps[:2]) / SEC

    @property
    def k(self):
        return self.start // (SEC // 10)


def key(r):
    def ticks(field):
        return round(Decimal(r[field]) * SEC)
    return ticks("TsTo"), tuple(ticks(f"ICI{i}") for i in range(1, int(r["nClicks"])))


def read_calls(root, tags):
    lookup = defaultdict(list)
    names = defaultdict(set)
    with checked(root, "Assayag/roles.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            tag = r["Tag"][2:]
            if tag not in tags:
                continue
            if int(r["IDN"]):
                names[tag].add((r["Name"], int(r["IDN"]), r["Date"].replace("מרץ", "03")))
            start, gaps = key(r)
            ipi = [float(r[f"IPI{i}"] or 0) for i in (1, 2, 3)]
            valid = [v for v in ipi if 1 <= v <= 6]
            lookup[tag, start, gaps[:2]].append((bool(float(r["Focal"])),
                                                 median(valid) if len(valid) >= 2 else None))
    if any(names[t] != {ROSTER[t]} for t in tags):
        raise ValueError("Wearer roster mismatch")
    calls, ipis = defaultdict(list), {}
    with checked(root, "S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][2:6]
            if tag in tags:
                start, gaps = key(r)
                x = Call(i, tag, start, gaps, int(r["Whale"]) == 1)
                calls[tag].append(x)
                labels = lookup[tag, start, gaps[:2]]
                if len(gaps) >= 2 and len(labels) == 1 and labels[0][0] == x.wearer:
                    ipis[i] = labels[0][1]  # key present even when pulse marks are absent
    return calls, ipis


def matches(x, y, n, tolerance=MS):
    return all(abs(a-b) <= tolerance for a, b in zip(x.gaps[:n], y.gaps[:n], strict=True))


def link(left, right, n):
    def eligible(x):
        g = x.gaps[:n]
        return len(g) == n and min(g) >= 15*MS and sum(g) <= (2*SEC if n == 4 else 1200*MS)
    bins = defaultdict(list)
    for x, y in product(filter(eligible, left), filter(eligible, right)):
        if matches(x, y, n):
            bins[(x.start-y.start+SEC//2)//SEC].append((x, y))
    return bins


def clean(x, calls):
    end = x.start + 1500*MS
    first = list(accumulate(x.gaps[:2], initial=x.start))
    for y in calls:
        if y == x or y.start > end:
            continue
        if (len(y.gaps) >= 2 and abs(y.start-x.start) <= SEC
                and y.start+sum(y.gaps[:2]) <= end and matches(x, y, 2, 2*MS)):
            return False
        for t in accumulate(y.gaps, initial=y.start):
            if t > end:
                break
            if any(abs(t-u) <= 2*MS for u in first):
                return False
    return True


def pulse_check(links, calls, ipis, tags):
    linked = {x.line for pair in links for x in pair}
    refs = {}
    for tag in tags:
        values = [ipis[x.line] for x in calls[tag] if x.wearer and
                  x.line not in linked and ipis.get(x.line) is not None]
        print(tag, "unlinked pulse references", len(values), median(values) if values else "-")
        if len(values) >= 3:
            refs[tag] = median(values)

    def support(a, b):
        vals = [ipis[a.line], ipis[b.line]]
        if len(refs) < 2 or None in vals or abs(refs[a.tag]-refs[b.tag]) < .20:
            return "unclear"
        near = [tag for tag, ref in refs.items() if all(abs(v-ref) <= .10 for v in vals)]
        return ("A" if near[0] == a.tag else "B") if len(near) == 1 else "unclear"
    return support


def trace(root, tag):
    path = checked(root, f"S06/sw{ROSTER[tag][2][-2:]}_{tag}prh10.mat")
    data = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "fs"])
    if data["fs"] != 10:
        raise ValueError("Expected 10 Hz")
    raw = np.column_stack((data["p"], np.degrees(data["pitch"])))
    return raw[:10*(RELEASE[tag]-30)] if tag in RELEASE else raw


def covered(x, raw):
    return x.k >= 2000 and x.k+80 < len(raw) and np.isfinite(raw[x.k-2000:x.k+81]).all()


def select(tags, calls, ipis, traces, details):
    left, right = [calls[t] for t in tags]
    anchors = link(left, right, 4)
    peak = max(map(len, anchors.values()), default=0)
    centers = [c for c in anchors if len(anchors[c]) == peak]
    if peak < 5 or len(centers) != 1:
        print(tags, "abstain: no clock anchor")
        return
    center, = centers
    bins = link(left, right, 2)
    pairs = sorted(bins[center], key=lambda p: (p[0].start, p[0].line))
    decoys = sum(len(bins.get(center+i, [])) for i in range(-10, 11) if i)
    print(tags, "calls/clicks", [(len(g), sum(len(x.gaps)+1 for x in g)) for g in (left, right)],
          "clock/anchors", center, peak, "prefix links all/in bin/decoys",
          sum(map(len, bins.values())), len(pairs), decoys)
    support = pulse_check(pairs, calls, ipis, tags)
    degree = Counter(x.line for p in pairs for x in p)
    counts = Counter()
    last = [-6*SEC, -6*SEC]
    for x, y in pairs:
        a, b = (x, y) if x.wearer else (y, x)
        if degree[x.line] != 1 or degree[y.line] != 1:
            reason = "ambiguous"
        elif x.wearer == y.wearer:
            reason = "double" if x.wearer else "neither"
        elif x.line not in ipis or y.line not in ipis:
            reason = "labels"
        elif not all(clean(z, calls[z.tag]) for z in (x, y)):
            reason = "competing"
        elif a.tag == MALE:
            reason = "male-caller"
        elif not all(covered(z, traces[z.tag]) for z in (x, y)):
            reason = "coverage"
        elif x.start-last[0] < 6*SEC or y.start-last[1] < 6*SEC:
            reason = "spacing"
        else:
            reason = "kept"
            last = [x.start, y.start]
            yield a, b, support(a, b)
        counts[reason] += 1
        if details and reason != "kept":
            print("exclude", x.line, y.line, reason)
    print("screen", dict(counts))

def state(x, raw, starts, delay, shift, earlier):
    """Movement at this time and at past comparison times. Delay in seconds."""
    k = x.k + 10*(delay-earlier-LAGS) + shift

    def measure(offset, field=0):
        indices = k[:, None] + offset - np.arange(10)
        if indices.min() < 0 or indices.max() >= len(raw):
            raise ValueError("Control outside sensor coverage")
        return np.median(raw[indices, field], axis=1)

    old, recent, now = (np.maximum(0, measure(i)) for i in (-100, -50, 0))
    end = x.start + (delay-earlier-LAGS)*SEC
    activity = np.searchsorted(starts, end) - np.searchsorted(starts, end-10*SEC)
    feats = np.column_stack((now/5, (now-recent)/1.5, (recent-old)/1.5,
                             measure(0, 1)/10, activity/3))
    pre = [max(0, measure(i-10*delay)[0]) for i in (-100, -50, 0)]
    return now, now[0]-recent[0], feats, np.diff(pre)


@dataclass(frozen=True)
class Trial:
    a: Call
    b: Call
    pulse: str
    underway: bool
    actual: float
    hold: float
    h: float
    linear: float
    donor: float

    @property
    def female(self):
        return self.b.tag != MALE

    @property
    def weight(self):
        return .125 / (.25 + self.b.span)

    def predictions(self):
        w, f, h, l, d = self.weight, self.female, self.h, self.linear, self.donor
        return np.array([h, h+w*f*(d-h), h+w*(d-h), h+w*(not f)*(d-h),
                         h+.25*f*(d-h), l, l+w*f*(d-l), self.hold])


def forecast(pair, traces, starts, shift=0, earlier=0):
    a, b, support = pair
    az, da, af, ap = state(a, traces[a.tag], starts[a.tag], 0, 0, earlier)
    bz, db, bf, bp = state(b, traces[b.tag], starts[b.tag], 2, shift, earlier)
    features = np.column_stack((af, bf, abs(az-bz)/2))
    distance = abs(features[1:]-features[0]).sum(axis=1)
    near = 1 + np.argsort(distance, kind="stable")[:5]
    # All five historical outcomes end at least five seconds before decision.
    def depth(i):
        end = b.k + 70 + shift - 10*(earlier+LAGS[i])
        return max(0, np.median(traces[b.tag][end-9:end+1, 0]))

    h = max(0, bz[0] + median(depth(i)-bz[i] for i in near))
    before = abs(ap-bp)
    return Trial(a, b, support, before[1] < before[0], depth(0), bz[0],
                 h, max(0, bz[0]+db), max(0, bz[0]+da))


def weights(group):
    counts = Counter(t.a.tag[:3] for t in group)
    return np.array([1/(len(counts)*counts[t.a.tag[:3]]) for t in group])


def report(name, group):
    if not group:
        print(name, "empty")
        return
    errors = np.array([abs(t.predictions()-t.actual) for t in group])
    mae = weights(group) @ errors
    wins = Counter(np.sign(errors[:, 0]-errors[:, 1]))
    print(name, len(group), *(f"{e:.6f}" for e in mae),
          f"gain {mae[0]-mae[1]:+.6f}", "W/T/L", *(wins[i] for i in (1, 0, -1)))


def bound(name, group):
    """Each absolute residual is piecewise linear. Check all zero crossings."""
    if not group:
        return
    p = weights(group)
    residual = np.array([t.actual-t.h for t in group])
    delta = np.array([t.donor-t.h for t in group])
    for kind, step, limit in [("tempo", delta*[t.weight for t in group], 2),
                              ("constant", delta, 1)]:
        ok = step != 0
        grid = np.unique(np.clip(np.r_[0, limit, residual[ok]/step[ok]], 0, limit))
        loss = np.abs(residual-grid[:, None]*step) @ p
        print("bound", name, kind, "coefficient/MAE/saving",
              *(f"{v:.8f}" for v in (grid[loss.argmin()], loss.min(), loss[0]-loss.min())))


def rotations(group, past):
    rng = np.random.default_rng(83)
    blocks = defaultdict(list)
    for t, old, p in zip(group, past, weights(group)):
        blocks[t.a.tag].append((t, old, p))
    tables, draws = [], np.zeros(9999)
    for block in blocks.values():
        rows, earlier, p = zip(*block)
        w = [t.weight*t.female for t in rows]

        def gains(cases, own=False):
            y = np.array([t.actual-t.h for t in cases])
            d = np.array([(t.linear if own else t.donor)-t.h for t in cases])
            return np.array([(abs(y)-abs(y-np.roll(w, i)*d)) @ p for i in range(len(w))])

        donor, own = gains(rows), gains(rows, True)
        draws += rng.choice(donor, len(draws))
        tables.append(np.column_stack((donor, own, gains(earlier), donor-own)))
    # At most 12,800 combinations for these fixed inputs. First is unshifted.
    exact = np.array([sum(parts) for parts in product(*tables)])
    print("rotation observed/mean/tail", f"{exact[0,0]:.8f}", f"{draws.mean():.8f}",
          f"{1+sum(draws >= exact[0,0]-1e-12)}/10000")
    for label, values in zip(("A", "own", "past", "A-minus-own"), exact.T):
        print("exact", label, f"{values[0]:.8f}", f"{values.mean():.8f}",
              f"{sum(values >= values[0]-1e-12)}/{len(values)}")


def challenges(trials):
    """Descriptive controls specified after development. Keep all cases."""
    values = []
    for t in trials:
        h, l, d, w = t.h, t.linear, t.donor, t.weight
        values.append([*t.predictions()[:3], h+w*(l > 0)*(d-h), h+w*(d > 0)*(d-h),
                       h+w*t.female*(l-h), h+.25*t.female*(l-h)])
    pred = np.array(values)
    errors = abs(pred - np.array([t.actual for t in trials])[:, None])
    print("challenges: H female all L>0 D>0 ownTempo ownFlat")
    print("identical to female", *(pred == pred[:, 1:2]).sum(axis=0))
    print("equal dates", *(f"{v:.8f}" for v in weights(trials) @ errors))
    print("equal cases", *(f"{v:.8f}" for v in errors.mean(axis=0)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--spent", action="store_true", help="April 1 alone")
    args = parser.parse_args()
    pairs = [("091a", "091b")] if args.spent else [
        ("119a", "119b"), ("078a", "078c"), ("090a", "090b")]
    tags = [tag for pair in pairs for tag in pair]
    calls, ipis = read_calls(args.root, tags)
    starts = {tag: sorted(x.start for x in calls[tag]) for tag in tags}
    traces = {tag: trace(args.root, tag) for tag in tags}
    selected = [z for pair in pairs for z in select(pair, calls, ipis, traces, args.details)]
    trials = [forecast(z, traces, starts) for z in selected]
    print("group n | MAE (m) H female all male flatFemale L Lfemale hold | H-female")
    if not trials:
        return
    for first, _ in pairs:
        day = first[:3]
        report(day, [t for t in trials if t.a.tag.startswith(day)])
        if not args.spent:
            report("omit-"+day, [t for t in trials if not t.a.tag.startswith(day)])
    for name, group in [("primary", trials), ("F", [t for t in trials if t.female]),
                        ("M", [t for t in trials if not t.female])]:
        report(name, group)
        bound(name, group)
    for tag in tags:
        group = [t for t in trials if t.a.tag == tag]
        if group:
            report("from-"+tag, group)
    fork = [t for t in trials if ROSTER[t.a.tag][0] == "FORK"]
    report("Fork", fork)
    print("Fork cross-sex pairs / matched gaps",
          len([1 for x in fork for y in fork if x.female and not y.female]),
          sum(matches(x.b, y.b, 2, 10*MS) for x in fork for y in fork if x.female and not y.female))
    report("no-prior-convergence", [t for t in trials if not t.underway])
    print("pulse", dict(Counter(t.pulse for t in trials)))
    report("pulse-A", [t for t in trials if t.pulse == "A"])
    for shift in (-2, 2):
        shifted = [forecast(z, traces, starts, shift=shift) for z in selected]
        report(f"B-shift{shift:+d}", shifted)
        print("L>0 agrees", sum((t.linear > 0) == t.female for t in shifted), "/", len(shifted))
    past = [forecast(z, traces, starts, earlier=10) for z in selected]
    report("past", past)
    rotations(trials, past)
    challenges(trials)
    if args.details:
        print("key rowA rowB tagA tagB pulse underway span actual H female all male flatFemale L Lfemale hold D gain")
        for t in trials:
            pred = t.predictions()
            gain = abs(pred[0]-t.actual)-abs(pred[1]-t.actual)
            print("case", t.a.line, t.b.line, t.a.tag, t.b.tag, t.pulse, int(t.underway),
                  *(f"{v:.9f}" for v in [t.b.span, t.actual, *pred, t.donor, gain]))


if __name__ == "__main__":
    main()
