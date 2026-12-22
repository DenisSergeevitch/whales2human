"""Reconstruct T-151 development predictions and vary only the target duration."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, product
from pathlib import Path

import numpy as np

TAGS = "106a 114b 119b 061b 078a 085a 090a".split()
DAYS = {tag[:3] for tag in TAGS}
NS = 10**9
MS = NS//1000
HASHES = ("1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
          "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")


@dataclass
class Series:
    tag: str
    rec: str
    role: int
    t: int
    gaps: tuple
    complete: bool
    clean: bool
    stated: int

    @property
    def end(self):
        return self.t+sum(self.gaps)

    @property
    def duration(self):
        return sum(self.gaps)/NS

    def prefix(self):
        return [v/NS for v in self.gaps[:2]]


def load(path, source):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[source]:
        raise ValueError(f"{path.name}: check source revision")
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            if tag[:3] not in DAYS:
                continue
            n = int(r["nClicks"])
            gaps = tuple(round(float(r[f"ICI{k}"])*NS) for k in range(1, min(n, 41)))
            valid = 2 <= n <= 41 and min(gaps) > 0
            role = int(r["Whale"])
            clean = valid and (not source or r["Focal"] == str(float(role == 1)))
            if source and r["Tag"] != "sw"+tag:
                raise ValueError(f"Check recorder on line {i}")
            rows[i] = Series(tag, r["REC"], role, round(float(r["TsTo"])*NS), gaps, valid, clean,
                             round(float(r["Duration"])*NS))
    return rows


def cases(rows):
    """Keep side and conflicting credit checks from T-151, including other tag views."""
    credits, groups = defaultdict(list), defaultdict(list)
    for i, c in rows.items():
        if c.clean and c.role == 1 and len(c.gaps) >= 3:
            previous = credits[c.tag[:3], len(c.gaps)]
            for other in previous:
                if c.tag != other.tag and max(abs(x-y) for x, y in zip(other.gaps, c.gaps)) <= 2*MS:
                    c.clean = other.clean = False
            previous.append(c)
        if c.tag in TAGS:
            groups[c.rec].append(i)

    status, forecasts = {}, {}
    for ids in groups.values():
        order = sorted(ids, key=lambda i: (rows[i].t, i))
        marks = [(t, i) for i in order for t in accumulate(rows[i].gaps, initial=rows[i].t)]
        for pos, i in enumerate(order):
            b = rows[i]
            if pos == 0:
                status[i] = "first"
                continue
            a = rows[order[pos-1]]
            prior = next((k for k in reversed(range(pos)) if rows[order[k]].role == b.role), None)
            p = None if prior is None else rows[order[prior]]
            if (a.role == 1) == (b.role == 1):
                status[i] = "same-side"
            elif b.t-a.t > 5*NS:
                status[i] = "late"
            elif p is None or b.t-p.t > 30*NS or len(p.gaps) < 2:
                status[i] = "no-history"
            elif not all(rows[j].clean for j in order[prior:pos+1]):
                status[i] = "invalid"
            elif b.t-p.end < 400*MS:
                status[i] = "ongoing"
            elif any(b.t-2*MS <= t <= b.t and j != i for t, j in marks):
                status[i] = "collision"
            elif len(a.gaps) < 2 or b.t-a.t-sum(a.gaps[:2]) < 100*MS:
                status[i] = "unavailable"
            else:
                recent = [rows[j] for j in order[:pos] if b.t-rows[j].t <= 30*NS]
                done = [c for c in recent if c is not a and c.clean and b.t-c.end >= 400*MS]
                history = [p.duration, *p.prefix(), int(b.role == 1), (b.t-p.t)/NS,
                           (b.t-a.t)/NS, len(recent),
                           np.mean([c.duration for c in done if c.role == b.role]),
                           np.mean([c.duration for c in done])]
                forecasts[i] = (order[prior], order[pos-1], history+a.prefix())
                status[i] = "scored"
    return forecasts, status


def match(retag, original, shift=0, onset=False):
    """Select on starts and two usable gaps, ignoring roles and endings."""
    buckets = defaultdict(list)
    for j, a in original.items():
        if len(a.gaps) >= 2 and min(a.gaps[:2]) > 0:
            buckets[a.tag, (a.t+shift*NS)//MS].append(j)
    candidates = []
    for i, b in retag.items():
        if len(b.gaps) < 2 or min(b.gaps[:2]) <= 0:
            continue
        for k in range(b.t//MS-1, b.t//MS+2):
            for j in buckets[b.tag, k]:
                a = original[j]
                if abs(a.t+shift*NS-b.t) <= MS and (onset or
                        all(abs(a.gaps[l]-b.gaps[l]) <= MS for l in (0, 1))):
                    candidates.append((i, j))
    f = Counter(i for i, _ in candidates)
    r = Counter(j for _, j in candidates)
    return {i: j for i, j in candidates if f[i] == r[j] == 1}


def predict(features, outcome, dates):
    """Leave out each date. Penalize the standardized slopes by one."""
    pred = np.empty((len(outcome), 3))
    pred[:, 0] = features[:, 0]
    for tag in sorted(set(dates)):
        test = dates == tag
        for col, x in enumerate((features[:, :-2], features), 1):
            center = x[~test].mean(axis=0)
            scale = x[~test].std(axis=0)
            active = scale > 1e-12
            z = (x-center)[:, active]/scale[active]
            design = np.vstack((z[~test], np.eye(sum(active))))
            y = outcome[~test]
            target = np.r_[y-y.mean(), np.zeros(sum(active))]
            beta = np.linalg.lstsq(design, target, rcond=None)[0]
            pred[test, col] = y.mean()+z[test]@beta
    return pred


def errors(pred, outcome):
    loss = (pred-outcome[:, None])**2
    return np.column_stack((loss, loss[:, 1]-loss[:, 2]))


def mean_date(x, days):
    return np.mean([x[days == d].mean(0) for d in sorted(set(days))], axis=0)


def scores(name, days, loss):
    r, h, u, gain = mean_date(loss, days)
    print(name, len(days), len(set(days)), *(f"{v:.9f}" for v in (r, h, u, gain)),
          "saving % vs history/repeat", f"{100*gain/h:.4f}", f"{100*(1-u/r):.4f}")


def compare(name, mapping, ids, rows, other, features, outcome, dates, pred, details):
    use = np.array([i in mapping and other[mapping[i]].complete for i in ids])
    paired = [i for i in ids if i in mapping and other[mapping[i]].complete]
    missing = [i for i in ids if i not in paired]
    print(name, "linked/all scored", len(paired), len(ids), "missing", missing)
    old, d, p = outcome[use], dates[use], pred[use]
    new = np.array([other[mapping[i]].duration for i in paired])
    before, after = errors(p, old), errors(p, new)
    change = after[:, 3]-before[:, 3]
    if not np.allclose(change, 2*(p[:, 2]-p[:, 1])*(new-old), atol=1e-13, rtol=0):
        raise ValueError("Check endpoint loss identity")
    bounds = np.sort(np.column_stack((before[:, 3], after[:, 3])), axis=1)
    count_change = np.array([len(rows[i].gaps) != len(other[mapping[i]].gaps) for i in paired])
    large = np.array([abs(sum(rows[i].gaps)-sum(other[mapping[i]].gaps)) > MS for i in paired])
    flip = np.sign(before[:, 3]) != np.sign(after[:, 3])
    print(name, "length/span>1ms/winner changes", sum(count_change), sum(large), sum(flip))
    weight = np.array([1/(len(set(d))*sum(d == tag)) for tag in d])
    strongest = np.argmax(abs(change*weight))
    for k, i in enumerate(paired):
        if large[k] or flip[k] or count_change[k] or k == strongest:
            print(name, "change", d[k], i, mapping[i], len(rows[i].gaps)+1,
                  len(other[mapping[i]].gaps)+1, f"{old[k]:.9f}", f"{new[k]:.9f}",
                  "gain", f"{before[k,3]:.9f}", f"{after[k,3]:.9f}",
                  "weighted delta", f"{change[k]*weight[k]:.12f}")
    print(name, "largest weighted change", paired[strongest])
    for label, y, loss in (("S19A", old, before), ("S01", new, after)):
        scores(name+" "+label, d, loss)
        wearer = features[use, 3] == 1
        scores(name+" wearer "+label, d[wearer], loss[wearer])
        refit = predict(features[use], y, d)
        scores(name+" refit "+label, d, errors(refit, y))
        if details:
            for i, v in zip(paired, refit):
                print("refit", name, label, i, *(f"{t:.12f}" for t in v))
    print(name, "gain bounds", *(f"{v:.9f}" for v in mean_date(bounds, d)))
    for day in sorted(set(d)):
        pick = d == day
        print(name, "date", day, sum(pick), sum(pick & large), "gain",
              *(f"{v:.9f}" for v in (before[pick, 3].mean(), after[pick, 3].mean())),
              "omit", *(f"{mean_date(t[~pick, 3], d[~pick]):.9f}" for t in (before, after)))
    if set(d) != set(TAGS):
        print(name, "inconclusive: lost date")


def follow_up(ids, rows, original, links, forecast, dates, pred):
    """Keep predictions fixed; each target may use either of its two durations."""
    if not all(i in links and original[links[i]].complete for i in ids):
        raise ValueError("Check coverage before computing the bound")
    choices = []
    keep = np.array([i != 3608 for i in ids])
    for label, src, index in (("S19A", rows, ids), ("S01", original, [links[i] for i in ids])):
        y = np.array([src[j].duration for j in index])
        losses = errors(pred, y)
        choices.append(losses[:, 1:3])
        scores("omit 3608 "+label, dates[keep], losses[keep])
        print(label, "scored Duration conflicts >1ms",
              [j for j in index if abs(sum(src[j].gaps)-src[j].stated) > MS])
    h, u = np.array(choices).transpose(2, 0, 1)
    best = mean_date(np.max(.95*h-u, axis=0), dates)
    print("best 0.95 H - U", f"{best:.12f}")
    # Only twelve distinct choices. Hold every other loss constant.
    changed = [k for k, i in enumerate(ids)
               if sum(rows[i].gaps) != sum(original[links[i]].gaps)]
    if len(changed) != 12:
        raise ValueError("Check endpoint count before enumeration")
    weights = np.array([1/(len(set(dates))*sum(dates == tag)) for tag in dates])
    base = weights @ choices[0]
    deltas = (choices[1]-choices[0])[changed]*weights[changed, None]
    combinations = np.array(list(product((0, 1), repeat=len(changed))))
    history, update = (base+combinations @ deltas).T
    ratio = 100*(1-update/history)
    if abs(max(.95*history-update)-best) > 1e-12:
        raise ValueError("Endpoint enumeration disagrees with bound")
    print("combinations", len(ratio), "saving % range", f"{min(ratio):.6f}", f"{max(ratio):.6f}",
          "reach 5%", sum(ratio >= 5))
    a, b = rows[3608], original[links[3608]]
    for j, c in ((3608, a), (links[3608], b)):
        print("endpoint", j, "n", len(c.gaps)+1, "Duration/sum", c.stated/NS, c.duration)
    print("same onset and first four gaps", (a.t, a.gaps[:4]) == (b.t, b.gaps[:4]))
    missed, late = [], []
    for i in ids:
        j = forecast[i][0]
        if j not in links or not original[links[j]].complete:
            missed.append((i, j))
            continue
        lead = rows[i].t-rows[j].t-sum(original[links[j]].gaps)
        if lead < 400*MS:
            late.append((i, j, links[j], (rows[i].t-rows[j].end)/NS, lead/NS))
    print("P unavailable", missed)
    print("P below 400 ms: B/P/alternate P/old lead/new lead", late)


def main(args):
    rows = load(args.retagged, 1)
    original = load(args.dialogues, 0)
    forecast, status = cases(rows)
    ids = sorted(forecast, key=lambda i: (rows[i].tag, rows[i].rec, rows[i].t, i))
    dates = np.array([rows[i].tag for i in ids])
    features = np.array([forecast[i][2] for i in ids])
    y = np.array([rows[i].duration for i in ids])
    pred = predict(features, y, dates)
    loss = errors(pred, y)
    print("flow", sorted(Counter(status.values()).items()))
    print("columns: cases dates MSE-repeat MSE-history MSE-update gain")
    scores("published", dates, loss)
    if (Counter(dates) != dict(zip(TAGS, (18, 18, 5, 293, 47, 113, 60))) or
            not np.allclose(mean_date(loss, dates)[:3], [.090883, .05012739, .04849269],
                            atol=5e-7, rtol=0)):
        raise ValueError("Reconcile T-151 before checking S01")
    for tag in TAGS:
        scores("original "+tag, dates[dates == tag], loss[dates == tag])
    links = match(rows, original)
    if args.details:
        for i in sorted(status):
            print("screen", i, status[i])
        for i, prediction in zip(ids, pred):
            j = links.get(i)
            print("case", rows[i].tag, i, *forecast[i][:2], rows[i].role,
                  f"{rows[i].duration:.9f}", *(f"{v:.12f}" for v in prediction),
                  j or "-", f"{original[j].duration:.9f}" if j and original[j].complete else "-")
    for shift in (-30, 30):
        decoy = match(rows, original, shift)
        found = sorted(forecast.keys() & decoy.keys())
        print("decoy", shift, len(decoy), "targets", found)
        if found:
            print("inconclusive: shifted target")
    for label, pairs in (("prefix", links), ("onset", match(rows, original, onset=True))):
        print(label, "all links", len(pairs))
        compare(label, pairs, ids, rows, original, features, y, dates, pred, args.details)
    follow_up(ids, rows, original, links, forecast, dates, pred)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("--details", action="store_true")
    main(parser.parse_args())
