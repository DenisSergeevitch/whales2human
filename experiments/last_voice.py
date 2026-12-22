"""T-689. Forecast a previously selected role among all next marks."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from math import fsum, isfinite
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import identity_reply as source


@dataclass
class Mark:
    row: int
    role: str
    focal: str
    start: float
    gaps: list

    @property
    def end(self):
        return round(fsum([self.start, *self.gaps]), 9)

    def valid(self):
        return self.role.isdigit() and int(self.role) > 0 and len(self.gaps) >= 2 and all(
            isfinite(g) and g > 0 for g in self.gaps)


def sample(root):
    flagged, links = source.disputed_rows(root)
    records, counts = defaultdict(list), defaultdict(Counter)
    with source.checked(root, source.S19A).open(newline="", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"]
            if tag in source.DEV+source.LATER+source.UNSCORED:
                records[tag, r["REC"]].append(Mark(i, r["Whale"], r["Focal"],
                    float(r["TsTo"]), source.gaps_of(r, int(r["nClicks"]))))
    print("disputed marks and links", len(flagged), links)
    for (tag, rec), seq in sorted(records.items()):
        seq.sort(key=lambda c: c.start)
        repeated = Counter(c.start for c in seq)
        count = counts[tag]
        for j, a in enumerate(seq):
            past = [r for r in seq[:j] if r.start >= a.start-30]
            if any(not r.valid() or repeated[r.start] > 1 for r in past+[a]):
                count["invalid or tied"] += 1
                continue
            if any(r.row in flagged for r in past+[a]):
                count["dispute"] += 1
                continue
            if any(r.end >= a.start for r in past):
                count["active"] += 1
                continue
            other = [r for r in past if r.role != a.role]
            if not other or other[-1].start < a.start-8:
                count["no B"] += 1
                continue
            b = other[-1]
            if j+1 == len(seq) or seq[j+1].start > a.start+8:
                count["no next"] += 1
                continue
            y = seq[j+1]
            if y.start <= a.end:
                count["already started"] += 1
                continue
            if not y.valid() or repeated[y.start] > 1 or y.row in flagged:
                count["uncertain next"] += 1
                continue
            prior = [r for r in past if r.role == b.role]
            x = [a.end-a.start, len(a.gaps)+1, a.start-b.start, b.end-b.start,
                 sum(r.role == a.role for r in past), len(prior), len({r.role for r in past}),
                 int(b == past[-1]), b.start-prior[-2].start if len(prior)>1 else 0,
                 int(len(prior) == 1)]
            ratio = a.gaps[-1]/median(a.gaps[:-1])
            outcome = "B" if y.role == b.role else "A" if y.role == a.role else "third"
            focal = (b.focal == "1.0" and a.focal == "0.0" and
                     y.focal == ("1.0" if y.role == "1" else "0.0"))
            count[outcome] += 1
            yield tag, (rec, a.role), (b.row, a.row, y.row), x, ratio, outcome, focal
    for tag, count in sorted(counts.items()):
        print(tag, count.total(), count)


def run(cases, details):
    tags, keys, ids, x, r, outcome, focal = zip(*cases)
    tags, x, r, outcome = map(np.array, (tags, x, r, outcome))
    y = (outcome == "B").astype(float)
    train = np.isin(tags, source.DEV)
    later = np.isin(tags, source.LATER)

    def fit(z, use=train):
        mu, sd = z[use].mean(0), z[use].std(0)
        std = (z-mu)/np.where(sd > 0, sd, 1)
        m = y[use].mean()
        h = std[use]
        beta = np.linalg.solve(h.T@h+np.eye(h.shape[1]), h.T@(y[use]-m))
        raw = m+std@beta
        return np.clip(raw, 0, 1), raw, beta[-1], sd[-1]

    base = fit(x)[0]
    full, raw, slope, scale = fit(np.c_[x, r])
    binary = fit(np.c_[x, r >= 1.5])[0]
    predictions = np.array([np.zeros(len(x)), x[:, 7], base, full, binary])
    print("train n, B, slope", train.sum(), y[train].sum(), slope)

    def scores(label, mask, panel=source.LATER):
        losses = []
        for tag in panel:
            t = (tags == tag) & mask
            if t.any():
                err = ((predictions[:, t]-y[t])**2).mean(1)
                losses.append(err)
                print(label, tag, t.sum(), y[t].sum(), err, err[2]-err[3])
        if losses:
            avg = np.mean(losses, axis=0)
            print(label, "mean", avg, avg[2]-avg[3])
        return np.array(losses)

    losses = scores("test", later)
    scores("focal", later & focal)
    scores("drop third", later & (outcome != "third"))
    scores("separate", ~train, source.UNSCORED)
    gain = losses[:, 2]-losses[:, 3]
    print("drop date", (gain.sum()-gain)/(len(gain)-1))
    blocks = defaultdict(list)
    for i in np.flatnonzero(later):
        blocks[keys[i]].append(i)
    print("blocks, movable", len(blocks), sum(len(v) for v in blocks.values() if np.ptp(r[v])))
    rng = np.random.default_rng(669)
    test = [tags == t for t in source.LATER if t in tags]
    null = []
    for _ in range(499):
        fake = r.copy()
        for idx in blocks.values():
            if len(idx) > 1:
                fake[idx] = np.roll(r[idx], rng.integers(1, len(idx)))
        pred = np.clip(raw+(fake-r)*slope/scale, 0, 1)
        diff = (base-y)**2-(pred-y)**2
        null.append(np.mean([diff[t].mean() for t in test]))
    print("rotations median p95 >=observed", np.quantile(null, [.5, .95]), sum(null >= gain.mean()))
    # Diagnostic mixtures of fixed forecasts, never used to tune predictions.
    def by_day(values):
        return np.array([values[t].mean() for t in test])
    delta = full-base
    for label, values in (("linear", 2*(base-y)*delta), ("quadratic", delta**2),
                          ("always B", (1-y)**2), ("prevalence", (y[train].mean()-y)**2)):
        print(label, by_day(values), by_day(values).mean())
    reduced = train & (tags != "sw061b")
    b0 = fit(x, reduced)[0]
    b1, _, beta, _ = fit(np.c_[x, r], reduced)
    change = by_day((b0-y)**2-(b1-y)**2)
    print("without 061b", reduced.sum(), beta, change, change.mean())
    recs = np.array([key[0] for key in keys])
    omit = []
    for rec in sorted(set(recs[later])):
        use = recs != rec
        losses = (base-y)**2-(full-y)**2
        omit.append((np.mean([losses[t & use].mean() for t in test if (t & use).any()]), rec))
    print("omit REC", len(omit), min(omit), max(omit))
    if details:
        for i in range(len(x)):
            print("case", tags[i], *ids[i], *x[i], r[i], outcome[i], int(focal[i]),
                  base[i], full[i], binary[i])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    run(list(sample(args.root)), args.rows)
