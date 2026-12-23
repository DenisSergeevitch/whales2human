"""T-338. Can a specific example of a local rhythm beat its usual timing?"""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations, pairwise, product
from pathlib import Path
from statistics import median

import numpy as np

S = 10**9
MS = S // 1000
# T-37 tag choices and suspected release times (seconds, apply 30 s buffer).
DEV = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
               (30655, 23390, 31620, 26830, 35600, 34260, 32485)))
RETAG = "dswp-2014-2016-retagged-maor-2025.csv"
HASH = {f: h for name in ("inputs.sha256", "paired-opening.sha256", "may-audio.sha256")
        for h, f in (line.split() for line in Path(__file__).with_name(name).read_text().splitlines())}
EXTRA = {f"sw140b_Coda_{i}" for i in (19, 21, 26)}
for line in Path(__file__).with_name("sensor-shape.sha256").read_text().splitlines():
    digest, filename = line.split()
    if Path(filename).stem in EXTRA:
        HASH["S04/"+filename] = digest


def checked(root, name):
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != HASH[name]:
            raise ValueError(f"Check version of {name}")
    return path


def table(root, name):
    with checked(root, name).open(encoding="utf-8-sig", newline="") as f:
        yield from enumerate(csv.DictReader(f), 2)


def ns(t):
    return round(float(t)*S)


def intervals(r, n):
    return tuple(ns(r[f"ICI{i}"] or 0) for i in range(1, n))


def regular(g):
    return (len(g) >= 4 and 360*MS <= sum(g[:4]) <= 600*MS
            and 2*max(g[:4]) <= 3*min(g[:4]))


def form(g):
    if len(g) < 4 or min(g[:4]) < 15*MS or sum(g[:4]) > 2*S:
        return "short/invalid"
    a, b, c, d = g[:4]
    if min(a, b) > max(c, d) and 5*(a+b) >= 7*(c+d):
        return "split"
    if regular(g):
        return "regular"
    return "other"


def shape(g):
    return np.cumsum(g[:3]) * (100 / sum(g[:4]))


def groups(items, key):
    bins = defaultdict(list)
    for item in items:
        bins[key(item)].append(item)
    return bins


def fmt(x):
    return " ".join(f"{z:.6f}" for z in x)


def reference(root):
    """Only historical Dominica contributes to the forecasts."""
    pools = defaultdict(list)
    for _, r in table(root, "S01/DominicaCodas.csv"):
        if 2005 <= int(r["Date"][-4:]) <= 2012 and r["nClicks"] == "5":
            pools["Dominica"].append((r["Date"], intervals(r, 5)))
    for _, r in table(root, "S02/pacific_coda_data.csv"):
        if r["nclicks"] == "5":
            item = r["date"], intervals(r, 5)
            pools["Pacific"].append(item)
            pools[r["clan_name"]].append(item)
    centers = {}
    for region, rows in pools.items():
        days = groups(rows, lambda r: r[0])
        for kind in ("split", "regular"):
            test = regular if kind == "regular" else lambda g: form(g) == "split"
            hits = [[shape(g) for _, g in day if test(g)] for day in days.values()]
            rate = np.mean([len(h)/len(d) for h, d in zip(hits, days.values())])
            means = [np.mean(h, axis=0) for h in hits if h]
            center = np.mean(means, axis=0) if means else []
            print(region, kind, f"{sum(map(len,hits))}/{len(rows)}",
                  f"days={len(means)}/{len(days)}", f"rate={rate:.6f}", fmt(center))
            if region == "Dominica":
                centers[kind] = center
    return centers


@dataclass
class Call:
    row: int
    tag: str
    rec: str
    focal: bool
    t: tuple
    pulse: float | None = None
    blocked: bool = False
    catalog_id: str | None = None

    @property
    def g(self):
        return tuple(b-a for a, b in pairwise(self.t))


def near(g, h, tolerance=2*MS):
    return len(g) == len(h) and all(abs(a-b) <= tolerance for a, b in zip(g, h))


def sheet_calls(root, name):
    import xlrd

    path = checked(root, name)
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    omit = (path.stem in EXTRA or path.stem == "sw140b_Coda_27"
            or not set(sheet.col_values(1)[1:]) <= {0, 1})
    for i in range(1, sheet.nrows):
        row = sheet.row_values(i)
        times = tuple(ns(t) for t in row[4:] if t != "")
        yield Call(i+1, path.stem[2:6], path.stem, row[1] == 1, times, blocked=omit)


def read(root, transfer):
    """Resolve credits before selecting one view per development date."""
    calls, omitted = [], set()
    retag = defaultdict(list)
    dates = {"103"} if transfer else {tag[:3] for tag in DEV}
    for j, r in table(root, RETAG):
        tag = r["Tag"][2:]
        if tag[:3] not in dates:
            continue
        # Development uses S19A only to check prefixes. Row 396 reports
        # more clicks than the table has columns for.
        n = int(float(r["nClicks"]))
        g = intervals(r, n if transfer else min(n, 5))
        pulse = [float(r[f"IPI{i}"] or 0) for i in range(1, 6)]
        measured = [v for v in pulse if 0 < v < 65535]
        c = Call(j, tag, r["REC"], float(r["Focal"]) == 1,
                 tuple(accumulate(g, initial=ns(r["TsTo"]))),
                 median(measured) if len(measured) >= 3 else None)
        c.catalog_id = r["codaNUM2018"]
        retag[tag].append(c)
    if transfer:
        calls.extend(retag["103a"])
        for name in sorted(HASH):
            if not (name.startswith("S04/") and name.endswith(".xls")):
                continue
            rows = list(sheet_calls(root, name))
            if rows[0].blocked:
                omitted.add(rows[0].rec)
                print("omit", rows[0].rec, len(rows))
            calls.extend(rows)  # Even omitted sheets can contest wearer credits.
    else:
        for j, r in table(root, "S01/sperm-whale-dialogues.csv"):
            tag = r["REC"][2:6]
            if tag[:3] not in dates:
                continue
            g = intervals(r, int(r["nClicks"]))
            t = tuple(accumulate(g, initial=ns(r["TsTo"])))
            c = Call(j, tag, r["REC"], r["Whale"] == "1", t)
            peers = [p for p in retag[tag] if abs(p.t[0]-t[0]) <= MS and near(g[:4], p.g[:4], MS)]
            if len(peers) == 1 and peers[0].focal == c.focal:
                c.pulse = peers[0].pulse
                c.catalog_id = peers[0].catalog_id
            else:
                c.blocked = True
            calls.append(c)
    credits = groups([c for c in calls if c.focal and len(c.t) >= 5],
                     lambda c: (c.tag[:3], len(c.t)))
    for pool in credits.values():
        for a, b in combinations(pool, 2):
            if a.tag != b.tag and near(a.g, b.g):
                a.blocked = b.blocked = True
    kept = [c for c in calls if c.rec not in omitted and (c.tag in DEV or transfer)]
    return groups(kept, lambda c: (c.tag[:3], c.rec)), calls


@dataclass
class Trial:
    day: str
    rec: str
    p: Call
    a: Call
    b: Call
    activity: int

    @property
    def rows(self):
        return self.p.row, self.a.row, self.b.row

    def support(self):
        p, a, b = self.p.pulse, self.a.pulse, self.b.pulse
        if None in (p, a, b):
            return "missing"
        if abs(p-b) <= .10000001 and min(abs(a-p), abs(a-b)) > .10000001:
            return "support"
        return "uncertain"


def screen(p, a, b, marks):
    now = b.t[0]
    if p is None or now-p.t[0] > 16*S or p.t[-1] >= now:
        return "no prior"
    if a is None or now-a.t[0] > 8*S:
        return "no cue"
    if len(a.t) < 5 or not p.t[0] < a.t[4] <= now-100*MS:
        return "timing"
    if form(a.g) == form(p.g) == "split":
        kind = "split"
    elif regular(a.g) and regular(p.g):
        kind = "regular"
    else:
        return "other histories"
    if form(b.g) == "short/invalid":
        return kind+" no target"
    if b.tag in DEV and b.t[4] >= (DEV[b.tag]-30)*S:
        return kind+" release"
    if any(c.blocked for c in (p, a, b)):
        return kind+" credit"
    if any(abs(t-u) <= 2*MS and i != c.row for c in (p, a, b)
           for t in c.t[:5] for u, i in marks):
        return kind+" clash"
    if any(near(a.g[:4], c.g[:4]) for c in (p, b)):
        return kind+" copy risk"
    return kind


def select(data):
    counts, samples = defaultdict(Counter), defaultdict(list)
    for (day, rec), calls in sorted(data.items()):
        calls.sort(key=lambda c: (c.t[0], c.row))
        marks = [(t, c.row) for c in calls for t in c.t]
        counts[day].update(files=1, series=len(calls), clicks=len(marks))
        p = a = None
        for b in calls:
            if not b.focal:
                a = b
                continue
            why = screen(p, a, b, marks)
            counts[day].update(["B", why])
            if why in ("split", "regular"):
                n = sum(0 < b.t[0]-c.t[0] <= 10*S for c in calls)
                samples[why].append(Trial(day, rec, p, a, b, n))
                if why == "split" and regular(p.g) and regular(a.g):
                    samples["regular"].append(samples[why][-1])
                    counts[day]["also regular"] += 1
            p = b
    for day, n in counts.items():
        print("screen", day, dict(n))
    print("total", dict(sum(counts.values(), Counter())))
    return samples


def disjoint(trials):
    used = set()
    for trial in trials:
        keys = {(trial.rec, row) for row in trial.rows}
        if keys.isdisjoint(used):
            yield trial
            used.update(keys)


def other_tags(trials, calls):
    """List all development prefix links, even when full lengths differ."""
    by_day = groups(calls, lambda c: c.tag[:3])
    coverage = Counter()
    for t in trials:
        peers = [v for v in by_day[t.day] if v.tag != t.b.tag]
        if not peers:
            continue
        linked = 0
        for c in (t.p, t.a, t.b):
            hits = [v for v in peers if near(c.g[:4], v.g[:4])]
            linked += bool(hits)
            for v in hits:
                worst = max(abs(x-y) for x, y in zip(c.g[:4], v.g[:4]))
                print("other tag", *t.rows, "link", c.row, v.rec, v.row,
                      "focal", c.focal, v.focal, "full", near(c.g, v.g),
                      "offset and worst gap ms", fmt([(v.t[0]-c.t[0])/MS, worst/MS]),
                      "median IPI", c.pulse, v.pulse)
        coverage[linked] += 1
    print("other tag available", sum(coverage.values()), "linked slots", dict(coverage))


def arrays(trials, center):
    p, a, b = (np.array([shape(getattr(t, key).g) for t in trials]) for key in "pab")
    return p, a, b, (p+center)/2, (p+a)/2


def rotations(trials, center):
    # Precompute each recording's contribution to the equal-date loss for
    # every cyclic alignment. No trial count is treated as a sample size.
    sizes = Counter(t.day for t in trials)
    losses = []
    for rec in groups(trials, lambda t: t.rec).values():
        p, a, b, _, _ = arrays(rec, center)
        weight = 1 / (3*len(sizes)*sizes[rec[0].day])
        losses.append([np.sum(((p+np.roll(a, k, axis=0))/2-b)**2)*weight
                       for k in range(len(rec))])
    total = math.prod(map(len, losses))
    real = sum(v[0] for v in losses)
    if total <= 100_000:
        null = [sum(x) for x in product(*losses)]
    else:
        rng = random.Random(763)
        null = [real]+[sum(rng.choice(v) for v in losses) for _ in range(9999)]
    print("rotations", sum(len(v) > 1 for v in losses), "of", len(losses), "movable recordings",
          f"{sum(v <= real+1e-10 for v in null)}/{len(null)}", "mean", fmt([np.mean(null)]))


def report(label, trials, center, full=False, details=False):
    if not trials:
        print(label, 0)
        return
    p, a, b, local, copy = arrays(trials, center)
    costs = np.array([np.mean((x-b)**2, axis=1) for x in (p, center, local, copy)]).T
    gain = costs[:, 2]-costs[:, 3]
    days = groups(range(len(trials)), lambda i: trials[i].day)
    scores = np.array([costs[idx].mean(axis=0) for idx in days.values()])
    saved = scores[:, 2]-scores[:, 3]
    print(label, len(trials), "wins", sum(gain > 0), "repeat template local copy saved",
          fmt([*scores.mean(axis=0), saved.mean()]))
    if not full:
        return
    calls = {(t.rec, c.row): len(c.t) for t in trials for c in (t.p, t.a, t.b)}
    versus_repeat = costs[:, 0]-costs[:, 3]
    print("unique series and marks", len(calls), sum(calls.values()),
          "copy vs repeat wins ties losses", sum(versus_repeat > 0),
          sum(versus_repeat == 0), sum(versus_repeat < 0))
    for (day, idx), line, g in zip(days.items(), scores, saved):
        print("date", day, len(idx), "wins vs local", sum(gain[idx] > 0),
              "vs repeat", sum(versus_repeat[idx] > 0), fmt([*line, g]))
    if len(days) > 1:
        print("omit each date", fmt((saved.sum()-saved)/(len(days)-1)))
        delta = scores[:, 0]-scores[:, 3]
        print("omit each date vs repeat", fmt((delta.sum()-delta)/(len(days)-1)))
    # Cost of local + w*(copy-local) minus cost of local is q*w^2 - 2*r*w.
    q, r = [np.mean([m[idx].mean() for idx in days.values()])
            for m in ((copy-local)**2, (copy-local)*(b-local))]
    w = np.clip(r/q, 0, 1) if q else 0
    print("oracle q r weight saving", fmt([q, r, w, 2*w*r-w*w*q]))
    print("target forms", dict(Counter(form(t.b.g) for t in trials)),
          "pulse", dict(Counter(t.support() for t in trials)))
    rotations(trials, center)
    if details:
        for t, obs, pred, alt, delta, r, prior, cue in zip(trials, b, local, copy, gain, versus_repeat, p, a):
            print("case", t.rec, *t.rows, t.support(), "A5 lead ms", fmt([(t.b.t[0]-t.a.t[4])/MS]),
                  "observed", fmt(obs), "local", fmt(pred), "copy", fmt(alt),
                  "saved", fmt([delta]), "vs repeat", fmt([r]), "P", fmt(prior), "A", fmt(cue))
    report("P finished before A", [t for t in trials if t.p.t[-1] < t.a.t[0]], center)
    report("no reuse", list(disjoint(trials)), center)
    report("IPI support", [t for t in trials if t.support() == "support"], center)


def motion(root, trials, center):
    from scipy.io import loadmat

    data = {}
    for t in trials:
        tag = t.b.tag
        if tag not in data:
            year = "14" if tag.startswith("1") else "15"
            path = checked(root, f"S06/sw{year}_{tag}prh10.mat")
            d = loadmat(path, variable_names=["p", "pitch", "fs"], squeeze_me=True)
            if d["fs"] != 10:
                raise ValueError(tag)
            data[tag] = np.column_stack((d["p"], d["pitch"]))
    features, sample = [], []
    for t in trials:
        x = data[t.b.tag]
        k = (t.a.t[0]*10-1)//S
        if k < 20 or k >= len(x) or not np.isfinite(x[k-20:k+1]).all():
            continue
        features.append([*shape(t.p.g), sum(t.p.g[:4])/S, sum(t.a.g[:4])/S,
                         (t.b.t[0]-t.p.t[0])/S, (t.b.t[0]-t.a.t[4])/S, t.activity,
                         *x[k], *(x[k]-x[k-20])])
        sample.append(t)
    days = np.array([t.day for t in sample])
    print("context coverage", len(sample), len(trials))
    if len(set(days)) < 2:
        return
    _, _, b, local, copy = arrays(sample, center)
    x = np.array(features)
    residual = b-local
    rows = []
    for day in sorted(set(days)):
        train = days != day
        z = (x-x[train].mean(axis=0))/np.maximum(x[train].std(axis=0), 1e-9)

        def adjust(errors):
            intercept = errors[train].mean(axis=0)
            beta = np.linalg.solve(z[train].T@z[train]+5*np.eye(z.shape[1]),
                                   z[train].T@(errors[train]-intercept))
            return intercept+z[~train]@beta

        correction = adjust(residual)
        costs = [np.mean((v[~train]+correction-b[~train])**2) for v in (local, copy)]
        costs.append(np.mean((copy[~train]+adjust(b-copy)-b[~train])**2))
        print("context", day, fmt(costs))
        rows.append(costs)
    print("context local copy separately-adjusted-copy", fmt(np.mean(rows, axis=0)))


def challenge(root, trials, center, transfer):
    """Post-development sensitivities. None replace the original scores."""
    if not trials:
        return
    p, a, b, local, copy = arrays(trials, center)
    day = np.array([t.day for t in trials])
    rec = np.array([t.rec for t in trials])

    def score(matrix, mask=None):
        if mask is None:
            mask = np.ones(len(day), dtype=bool)
        return np.mean([matrix[(day == d) & mask].mean() for d in sorted(set(day[mask]))])

    print("absolute repeat local copy", fmt([score(abs(f-b)) for f in (p, local, copy)]))
    saved = (p-b)**2-(copy-b)**2
    for unit, ids in (("case", np.arange(len(day))), ("recording", rec)):
        keys = np.unique(ids)
        if len(keys) < 2:
            continue
        drops = sorted((score(saved, ids != k), k) for k in keys)
        for value, k in (drops[0], drops[-1]):
            where = (rec[k], *trials[k].rows) if unit == "case" else (k,)
            print("saving vs repeat without", unit, *where, fmt([value]))
    report("split targets only (hindsight)", [t for t in trials if form(t.b.g) == "split"], center)

    history, labels = [], {}
    for _, r in table(root, "S01/DominicaCodas.csv"):
        if 2005 <= int(r["Date"][-4:]) <= 2012:
            if r["nClicks"] == "5" and form(intervals(r, 5)) == "split":
                history.append(r)
        elif not transfer and r["Date"].endswith(("2014", "03/2015")):
            labels[r["codaNUM2018"]] = r
    span = np.array([sum(intervals(r, 5)) for r in history])
    shapes = np.array([shape(intervals(r, 5)) for r in history])
    for key in ("a", "p"):
        matched = []
        for t in trials:
            delta = abs(span-sum(getattr(t, key).g[:4]))
            matched.append(shapes[np.argsort(delta, kind="stable")[:25]].mean(axis=0))
        errors = ((p+matched)/2-b)**2
        print("match span", key, fmt([score(errors)]), "by date",
              fmt([score(errors, day == d) for d in sorted(set(day))]))
    named = groups([r for r in history if r["CodaType"] == "1+1+3"], lambda r: r["Date"])
    mu = np.mean([np.mean([shape(intervals(r, 5)) for r in rows], axis=0)
                  for rows in named.values()], axis=0)
    print("historical types", dict(Counter(r["CodaType"] for r in history)))
    print("historical 1+1+3", len(named), fmt(mu), "local loss", fmt([score(((p+mu)/2-b)**2)]))
    if transfer:
        return

    def label(c):
        r = labels.get(c.catalog_id)
        if r and int(r["nClicks"]) == len(c.t) and near(intervals(r, 5), c.g[:4], MS):
            return r["CodaType"]
        return "unverified"

    print("labels P A B", [dict(Counter(label(getattr(t, key)) for t in trials)) for key in "pab"])
    report("P and A labelled 1+1+3", [t for t in trials if label(t.p) == label(t.a) == "1+1+3"], center)
    earlier = {}
    for i, t in enumerate(trials):
        peers = [j for j in range(i) if rec[i] == rec[j] and
                 t.a.t[0]-60*S <= trials[j].a.t[0] and trials[j].a.t[-1] < t.a.t[0]]
        if peers:
            earlier[i] = peers[-1]
    if earlier:
        mask = np.isin(np.arange(len(day)), list(earlier))
        decoy = (p+a[[earlier.get(i, i) for i in range(len(day))]])/2
        print("earlier A", len(earlier), "dates", len(set(day[mask])), "repeat local copy decoy",
              fmt([score((f-b)**2, mask) for f in (p, local, copy, decoy)]))


def audio(root, trials):
    """T-108 pulse check, applied to both possible cross-voice links."""
    import soundfile as sf
    from scipy import ndimage, signal

    sos = signal.butter(4, [3000, 20000], fs=60000, btype="bandpass", output="sos")

    def pulse(f, t, radius):
        """Return a pulse window and offset in ms from the expected arrival."""
        k = round(t*60000/S)
        if k < 1800 or k+1800 > len(f):
            return None, None
        f.seek(k-1800)
        wave = signal.sosfiltfilt(sos, f.read(3600))
        power = ndimage.uniform_filter1d(wave**2, 15)
        peak = 1800-radius+np.argmax(power[1800-radius:1801+radius])
        if power[peak] <= 0 or power[peak] < 16*np.median(power):
            return None, None
        return wave[peak-42:peak+42], float(peak-1800)/60

    def match(a, b):
        ref = a[12:-12]
        windows = np.lib.stride_tricks.sliding_window_view(b, 60)
        norms = np.linalg.norm(ref)*np.linalg.norm(windows, axis=1)
        return np.max(abs(windows@ref)/np.maximum(norms, 1e-18))

    alt = [c for rec in sorted(EXTRA) for c in sheet_calls(root, f"S04/{rec}.xls")]
    for t in trials:
        if t.day == "103":
            continue
        if t.rec.startswith("sw140a"):
            for c in (t.p, t.a, t.b):
                for v in alt:
                    if near(c.g[:4], v.g[:4]):
                        print("prefix link", c.rec, c.row, v.rec, v.row,
                              "focal", v.focal, "full", near(c.g, v.g))
        with sf.SoundFile(checked(root, f"S04/{t.rec}.flac")) as f:
            if f.samplerate != 60000 or f.channels != 1:
                raise ValueError(t.rec)
            waves = [[pulse(f, u, 120)[0] for u in c.t[:2]] for c in (t.p, t.a, t.b)]
        print("audio", t.rec, *t.rows, end=" ")
        if any(w is None for pair in waves for w in pair):
            print("weak")
            continue
        p, a, b = waves
        within = min(match(*pair) for pair in waves)
        across = max(match(x, y) for x in a for y in p+b)
        passed = within >= .65 and across < .55
        print(fmt([within, across]), "pass" if passed else "uncertain")
        if passed:
            print("P vs B", fmt([match(x, y) for x in p for y in b]))

    # Post hoc coverage check around the sole waveform pass (a15).
    first = list(sheet_calls(root, "S04/sw140a_Coda_15.xls"))
    second = [c for c in alt if c.rec == "sw140b_Coda_19"]
    links = [(c, v) for c in first if c.row not in (16, 17, 18) and len(c.t) >= 4
             for v in second if near(c.g, v.g)]
    offset = median(v.t[0]-c.t[0] for c, v in links)
    print("b19 anchors", [(c.row, v.row) for c, v in links], "offset ms", offset/MS)
    with sf.SoundFile(checked(root, "S04/sw140b_Coda_19.flac")) as f:
        if f.samplerate != 60000 or f.channels != 1:
            raise ValueError(f.name)
        for c in first:
            if c.row not in (16, 17, 18):
                continue
            for shift in (0, -50, 50):
                times = [u+offset+shift*MS for u in c.t[:5]]
                peaks = [pulse(f, u, 600)[1] for u in times]
                marks = [[v.row for v in second if any(abs(m-u) <= 10*MS for m in v.t)]
                         for u in times]
                print("b19", c.row, shift, [None if v is None else round(v, 3) for v in peaks], marks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--transfer", action="store_true", help="later dates only")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--checks", action="store_true", help="add sensors or May audio")
    args = parser.parse_args()
    centers = reference(args.root)
    recordings, calls = read(args.root, args.transfer)
    sample = select(recordings)
    for kind, center in centers.items():
        report(kind, sample[kind], center, True, args.details)
    challenge(args.root, sample["split"], centers["split"], args.transfer)
    if args.details and not args.transfer:
        other_tags(sample["split"], calls)
    if args.checks:
        if args.transfer:
            audio(args.root, sample["split"])
        else:
            motion(args.root, sample["split"], centers["split"])
