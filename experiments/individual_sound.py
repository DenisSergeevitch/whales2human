"""An individualized acoustic prediction and a separate next-role forecast."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

DEV = {"106", "114", "119", "061", "078", "085", "090"}
FLAGS = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
         "106a": 30655, "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
NS = 10**9
MS = 10**6


def ns(t):
    return round(float(t) * NS)


def dump(out, name, rows):
    with (out / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


@dataclass
class Call:
    tag: str
    name: str
    rec: str
    row: int
    code: int
    start: int
    gaps: tuple
    focal: bool
    valid: bool
    disputed: bool = False
    collision: bool = False
    onset_conflict: bool = False

    @property
    def end(self):
        return self.start + sum(self.gaps)


def sources(root):
    paths = {}
    manifest = Path(__file__).with_name("individual-sound.sha256")
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        path = root / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(name)
        if name.startswith("S06/"):
            paths[path.name[5:9]] = path

    with (root / "codamd.csv").open() as f:
        labels = {int(r["codanum"]): r for r in csv.DictReader(f)}
    bands = defaultdict(dict)
    with (root / "clickspec.csv").open() as f:
        reader = csv.reader(f)
        freq = np.array(next(reader)[2:], float)
        masks = [(freq >= lo) & (freq < lo + 1000) for lo in range(2000, 10000, 1000)]
        for code, k, *values in reader:
            p = np.array(values, float)
            b = np.array([p[m].sum() for m in masks])
            if int(k) in bands[int(code)] or not np.all(np.isfinite(b) & (b > 0)):
                raise ValueError((code, k))
            bands[int(code)][int(k)] = 10 * np.log10(b)

    calls, wearers = defaultdict(list), defaultdict(list)
    with (root / "dswp-2014-2016-retagged-maor-2025.csv").open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag, focal = r["Tag"][2:], r["Focal"] == "1.0"
            n = int(r["nClicks"])
            gaps = tuple(ns(r[f"ICI{k}"]) for k in range(1, min(n, 41)))
            valid = (2 <= n <= 41 and min(gaps) > 0 and r["Focal"] in ("1.0", "0.0")
                     and focal == (int(r["Whale"]) == 1))
            a = Call(tag, r["Name"], r["REC"], i, int(r["codaNUM2018"]),
                     ns(r["TsTo"]), gaps, focal, valid)
            if focal and 4 <= n <= 41:
                wearers[tag[:3], n].append(a)
            if tag in paths:
                calls[tag].append(a)

    # A same-day focal match is a veto, never evidence of another identity.
    for block in wearers.values():
        for a in block:
            a.disputed = any(a.tag != b.tag and all(abs(x-y) <= 2*MS
                              for x, y in zip(a.gaps, b.gaps)) for b in block)
    for block in calls.values():
        block.sort(key=lambda c: (c.start, c.row))
        marks = sorted((t, c.row, k, c) for c in block
                       for k, t in enumerate(accumulate(c.gaps, initial=c.start)))
        for i, (t, row, k, a) in enumerate(marks):
            j = i + 1
            while j < len(marks) and marks[j][0] <= t + 2*MS:
                _, other, h, b = marks[j]
                if row != other:
                    a.collision = b.collision = True
                    a.onset_conflict |= k == 0
                    b.onset_conflict |= h == 0
                j += 1
    return paths, labels, bands, calls


@dataclass
class Sound:
    call: Call
    kind: str
    context: np.ndarray
    shape: np.ndarray
    other: list


def sound(a, motion, labels, bands):
    if not a.valid or a.disputed or a.collision:
        return "assignment_or_marks"
    r = labels.get(a.code)
    if (not r or r["focal"] != "True" or not a.name or r["whale"] != a.name
            or abs(ns(r["Duration"]) - sum(a.gaps)) > MS):
        return "metadata"
    n = len(a.gaps) + 1
    powers = bands.get(a.code, {})
    if set(powers) != set(range(1, n+1)):
        return "spectra"
    y = np.array([powers[k] for k in range(1, n+1)])
    shape = y.mean(0) - y.mean()
    fs = float(motion["fs"])
    k, j = (int(np.floor((a.start - offset*NS) * fs / NS)) for offset in (0, 5))
    if (j < 0 or k >= len(motion["p"]) or a.end + 400*MS >=
            NS * (FLAGS.get(a.tag, np.inf) - 30)):
        return "motion"
    z, old = motion["p"][[k, j]]
    pitch, prev = motion["pitch"][[k, j]]
    roll = motion["roll"][k]
    if not np.all(np.isfinite([z, old, pitch, prev, roll])):
        return "motion"
    gaps = np.array(a.gaps) / NS
    context = np.array([np.log1p(max(z, 0)/10), (z-old)/5, pitch, np.sin(roll),
                        np.cos(roll), np.log(sum(gaps)), 10*gaps[0], 10*gaps[-1], n/3])
    return Sound(a, r["codatype"], context, shape, [z, pitch-prev, gaps.std(), y.mean()])


def rms(x):
    return np.sqrt(np.mean(x*x))


def project(x, prior):
    space = np.array([p.context for p in prior])
    kinds = np.array([p.kind for p in prior])
    shapes = np.array([p.shape for p in prior])
    d2 = ((space - x.context)**2).sum(axis=1) + (kinds != x.kind)
    # prior runs from most recent onset to earliest, resolving ties.
    best = np.argsort(d2, kind="stable")[:5]
    stats = dict(personal=rms(x.shape-shapes[best].mean(0)),
                 recent=rms(x.shape-shapes[:5].mean(0)), typical=rms(x.shape-shapes.mean(0)),
                 last=rms(x.shape-shapes[0]), distance=d2[best].mean())
    return stats, " ".join(str(prior[k].call.code) for k in best)


def next_start(rec, i):
    a = rec[i]
    now = a.end + 400*MS
    if i+1 == len(rec) or rec[i+1].start > now + 6*NS:
        return "no_next"
    b = rec[i+1]
    if b.start <= now or any(p.end >= a.start for p in rec[:i]):
        return "ongoing"
    if (not b.valid or b.disputed or b.onset_conflict
            or (i+2 < len(rec) and rec[i+2].start == b.start)):
        return "unclear_target"
    return b


def select(data, lag):
    paths, labels, bands, calls = data
    trials, ledger, counts = [], [], []
    for tag in sorted(calls):
        motion = loadmat(paths[tag], squeeze_me=True, variable_names=["fs", "pitch", "p", "roll"])
        recs, where, hist = defaultdict(list), {}, []
        for a in calls[tag]:
            where[a.row] = len(recs[a.rec])
            recs[a.rec].append(a)
        count = Counter({k: 0 for k in ("wearer", "assignment_or_marks", "metadata", "spectra",
                                        "motion", "history", "no_next", "ongoing",
                                        "unclear_target", "scored")})
        for a in calls[tag]:
            if not a.focal:
                continue
            count["wearer"] += 1
            x = sound(a, motion, labels, bands)
            if isinstance(x, str):
                count[x] += 1
                continue
            past = [v for v in reversed(hist) if v.call.end <= a.start-lag*NS]
            hist.append(x)
            if len(past) < 5:
                count["history"] += 1
                continue
            stats, ids = project(x, past)
            rec, i = recs[a.rec], where[a.row]
            b = next_start(rec, i)
            reason = b if isinstance(b, str) else "scored"
            count[reason] += 1
            row = dict(tag=tag, name=a.name, anchor=a.code, source_row=a.row, history=len(past),
                       nearest=ids, **stats, status=reason)
            ledger.append(row)
            if reason != "scored":
                continue
            previous = ("wearer" if rec[i-1].focal else "other") if i else "none"
            feats = [*x.context, *x.other, np.log(len(past)), stats["distance"],
                     *x.shape, stats["last"]]
            for role in (True, False):
                ages = [(a.start-p.start)/NS for p in rec[:i]
                        if p.focal == role and a.start-p.start <= 10*NS]
                feats.extend([len(ages), min(ages, default=10)])
            detail = dict(tag=tag, name=a.name, anchor=a.code, target=b.code,
                          gap=(b.start-a.end)/NS, other=int(not b.focal), personal=stats["personal"],
                          recent=stats["recent"])
            trials.append((detail, feats, x.kind, previous, a.rec))
        counts.append(dict(tag=tag, **count))
    return trials, ledger, counts


def fit(x, y, tr, te):
    train = x[tr]
    beta = np.zeros(x.shape[1])
    reg = 5 * np.eye(len(beta))
    reg[0, 0] = 0
    for _ in range(80):
        p = expit(train @ beta)
        grad = train.T @ (p - y[tr]) + reg @ beta
        curvature = (train.T * (p*(1-p))) @ train + reg
        step = np.linalg.solve(curvature, grad)
        beta -= step
        if abs(step).max() < 1e-9:
            return expit(x[te] @ beta), beta[-1]
    raise ArithmeticError("Convergence")


def standard(x, tr):
    std = x[tr].std(axis=0)
    return (x - x[tr].mean(axis=0)) / np.where(std > 1e-10, std, 1)


def outcome(rows, title, out=None):
    info, u, kinds, previous, recs = zip(*rows)
    y = np.array([a["other"] for a in info], float)
    cues = np.array([[a["personal"], a["recent"]] for a in info])
    day = np.array([a["tag"][:3] for a in info])
    early = np.isin(day, list(DEV))
    preds = np.empty((len(y), 3))
    splits = []
    summary = []
    for key in sorted(set(day)):
        te = day == key
        tr = early & ~te
        cats = []
        for field in (kinds, previous):
            v = np.array(field)
            cats.extend(v == k for k in np.unique(v[tr]))
        x = np.column_stack([np.ones(len(y)), standard(np.asarray(u), tr), *cats])
        preds[te, 0], _ = fit(x, y, tr, te)
        scaled = standard(cues, tr)
        preds[te, 1], beta = fit(np.column_stack([x, scaled[:, 0]]), y, tr, te)
        preds[te, 2], _ = fit(np.column_stack([x, scaled[:, 1]]), y, tr, te)
        err = ((preds[te] - y[te, None])**2).mean(axis=0)
        splits.append((tr, te, x))
        summary.append(dict(period="early" if key in DEV else "late", day=key,
                            n=int(te.sum()), other=int(y[te].sum()), coef=beta,
                            baseline=err[0], personal=err[1], recent=err[2]))
    means = np.array([[r[k] for k in ("baseline", "personal", "recent")] for r in summary])
    print(title, len(y), "cases", len(set(recs)), "recording IDs")
    if out:
        dump(out, "by-date.csv", summary)
        results = [dict(**a, base_p=p[0], personal_p=p[1], recent_p=p[2],
                        saving=(p[0]-a["other"])**2 - (p[1]-a["other"])**2)
                   for a, p in zip(info, preds)]
        dump(out, "calls.csv", results)
        # Negative control. Rotate the distance, leaving response and other predictors fixed.
        groups = defaultdict(list)
        for i, a in enumerate(info):
            groups[a["tag"], kinds[i]].append(i)
        movable = [ix for ix in groups.values() if len(ix) > 1]
        rng = np.random.default_rng(854)
        print("rotatable", sum(map(len, movable)), "in", len(movable), "groups")
        shuffled = []
        for _ in range(199):
            replace = cues[:, 0].copy()
            for ix in movable:
                replace[ix] = np.roll(replace[ix], rng.integers(len(ix)))
            losses = []
            for tr, te, x in splits:
                pr, _ = fit(np.column_stack([x, standard(replace, tr)]), y, tr, te)
                losses.append(((pr - y[te])**2).mean())
            shuffled.append(losses)
    for period in ("early", "late"):
        idx = [j for j, r in enumerate(summary) if r["period"] == period]
        if not idx:
            continue
        scores = means[idx].mean(0)
        gains = means[idx, 0] - means[idx, 1]
        n = len(idx)
        print(period, sum(summary[j]["n"] for j in idx), "base, personal, recent",
              scores, "gain", gains.mean(), "date wins", sum(gains > 0), "/", n)
        if n > 1:
            omit = (gains.sum()-gains)/(n-1)
            print("omit one date", omit.min(), omit.max())
        if out:
            tail = ((np.asarray(shuffled)[:, idx].mean(1) <= scores[1]).sum()+1)/200
            print("rotation tail", tail)
    return summary


def acoustic(ledger, out):
    groups = defaultdict(list)
    for r in ledger:
        groups[r["tag"], r["name"]].append(r)
    tags = []
    for (tag, name), block in sorted(groups.items()):
        errors = {k: np.mean([r[k] for r in block]) for k in ("personal", "recent", "typical", "last")}
        tags.append(dict(tag=tag, name=name, sounds=len(block),
                         forecasts=sum(r["status"] == "scored" for r in block), **errors))
    dump(out, "by-wearer.csv", tags)
    for early in (True, False):
        days = defaultdict(list)
        for r in ledger:
            if (r["tag"][:3] in DEV) == early:
                days[r["tag"][:3]].append([r[k] for k in ("personal", "recent", "typical", "last")])
        print("early" if early else "late", sum(map(len, days.values())), "sounds",
              "mean dB error personal/recent/all/last, dates equally",
              np.mean([np.mean(block, axis=0) for block in days.values()], axis=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    data = sources(args.inputs)
    trials, ledger, counts = select(data, 10)
    dump(args.out, "selection.csv", counts)
    dump(args.out, "acoustics.csv", ledger)
    acoustic(ledger, args.out)
    primary = outcome(trials, "primary", args.out)
    largest = max((r for r in primary if r["period"] == "early"), key=lambda r: r["n"])["day"]
    outcome([r for r in trials if r[0]["tag"][:3] != largest], "without "+largest)
    outcome([r for r in trials if r[0]["gap"] >= 1], "one second lead")
    outcome(select(data, 60)[0], "60 s history lag")


if __name__ == "__main__":
    main()
