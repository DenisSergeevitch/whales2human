"""Matched deletion of training vectors that use a held-out first gap."""
import argparse
import csv
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected pinned S19A CSV")
    with path.open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    tags = np.array([r["Tag"] for r in rows])
    times = np.array([float(r["TsTo"]) for r in rows])
    gaps = np.array([float(r["ICI1"]) for r in rows])
    roles = np.array([float(r["Focal"] or -1) for r in rows])
    assert all(int(r["nClicks"]) >= 3 for r in rows)
    assert sorted(zip(tags, times)) == list(zip(tags, times))
    dated = {(r["Tag"][:5], r["Date"][-4:]) for r in rows}
    assert len(dated) == len({t[:5] for t in tags})

    # Latest row of each local class before the adjacent pair.
    prior, chosen = {}, {}
    losses, kept = Counter(), []
    for a in range(len(rows) - 1):
        b = a + 1
        tag, t = tags[b], times[b]
        pa = prior.get((tag, roles[a]))
        pb = prior.get((tag, roles[b]))
        prior[tags[a], roles[a]] = a
        if tags[a] != tag or {roles[a], roles[b]} != {0, 1} or t-times[a] > 7:
            losses["no_switch"] += 1
        elif pa is None or pb is None or times[a]-times[pa] > 7 or t-times[pb] > 7:
            losses["history"] += 1
        elif min(gaps[q] for q in (pa, a, pb, b)) <= 0:
            losses["gap"] += 1
        elif any(times[q]+gaps[q] > t-.1 for q in (pa, a, pb)):
            losses["deadline"] += 1
        elif chosen.setdefault(tag[:5], tag) != tag:
            losses["other_tag"] += 1
        else:
            kept.append((pa, a, pb, b))
    print("marks", len(rows), "adjacencies", len(rows) - 1, dict(losses), "kept", len(kept))
    ids = np.array(kept)
    _, a, pb, b = ids.T
    features = np.column_stack([gaps[ids[:, :3]] / .1, (times[b]-times[a])/7,
                                (times[b]-times[pb])/7, roles[b]])
    return ids, tags[b], times[b], features, gaps[b]*1000


def controls(i, exposed, tag, time, role):
    # Each index denotes one example, identified by its B row.
    chosen = []
    for j in exposed:
        pool = np.flatnonzero((tag == tag[j]) & (role == role[j]) & (abs(time-time[j]) <= 60))
        clean = [p for p in pool if p != i and p not in exposed and p not in chosen]
        if not clean:
            return []
        chosen.append(min(clean, key=lambda p: (abs(time[p]-time[j]), p)))
    return chosen


def neighbors(x, i, allowed):
    idx = np.flatnonzero(allowed)
    d = ((x[idx] - x[i])**2).sum(axis=1)
    return idx[np.argsort(d, kind="stable")[:5]]


def fmt(values):
    return " ".join(f"{n:.6f}" for n in values)


def line_ids(rows):
    return ",".join(str(q+2) for q in rows) or "-"


def forecast(ids, tag, time, x, y, details):
    days = np.array([t[:5] for t in tag])
    full, matched = [], []
    stats = Counter()
    if details:
        print("case tag target actual keep date context repeat exposed controls top5 purge placebo replace")
    for i, target in enumerate(ids[:, -1]):
        row = np.arange(len(ids)) != i
        date = days != days[i]
        kn = neighbors(x, i, row)
        kd = neighbors(x, i, date)
        kc = neighbors(x[:, 2:], i, date)
        if min(len(kn), len(kd), len(kc)) < 5:
            stats["short"] += 1
            continue
        # The last input gap was divided by 100 ms when computing distances.
        preds = [y[kn].mean(), y[kd].mean(), y[kc].mean(), x[i, 2] * 100]
        full.append((tag[i], np.abs(np.array(preds) - y[i])))
        occurrences = ids[:, :3] == target
        exposed = np.flatnonzero(occurrences.any(axis=1))
        assert all(row[j] and not date[j] for j in exposed)
        sham = controls(i, exposed, tag, time, x[:, -1])
        extra = []
        if not len(exposed):
            stats["not_reused"] += 1
        elif not sham:
            stats["unmatched"] += 1
        elif row.sum() - len(exposed) < 5:
            stats["short_pair"] += 1
        else:
            stats["matched"] += 1
            stats["removed_per_arm"] += len(exposed)
            stats["reused_in_five"] += int(np.isin(kn, exposed).any())
            stats["control_in_five"] += int(np.isin(kn, sham).any())
            for remove in (exposed, sham):
                keep = row.copy()
                keep[remove] = False
                extra.append(y[neighbors(x, i, keep)].mean())
            masked = x.copy()
            rr, cc = np.where(occurrences)
            masked[rr, cc] = x[i, 2]
            extra.append(y[neighbors(masked, i, row)].mean())
            matched.append((tag[i], np.abs(np.array(preds + extra) - y[i])))
        if details:
            print("case", tag[i], target+2, fmt([y[i]]+preds),
                  line_ids(ids[exposed, -1]), line_ids(ids[sham, -1]),
                  line_ids(ids[kn, -1]), fmt(extra) or "-")
    print(dict(stats))
    return full, matched


def summarize(name, scores):
    if not scores:
        print(name, "no scores")
        return
    suffix = " purge placebo replace gain" if name == "matched" else ""
    print(name, "tag n keep date context repeat" + suffix)
    averages = []
    for tag in sorted({t for t, _ in scores}):
        errors = [e for t, e in scores if t == tag]
        avg = np.mean(errors, axis=0)
        if name == "matched":
            avg = np.append(avg, avg[4]-avg[5])
        averages.append(avg)
        print(name, tag, len(errors), fmt(avg))
    print(name, "equal", len(scores), fmt(np.mean(averages, axis=0)))
    if name == "matched":
        errors = np.array([e for _, e in scores])
        for label, diff in (("purge-placebo", errors[:, 4] - errors[:, 5]),
                            ("replace-keep", errors[:, 6] - errors[:, 0])):
            pos, neg = (diff > 1e-9).sum(), (diff < -1e-9).sum()
            print(label, "higher lower tied", pos, neg, len(diff)-pos-neg)
        g = np.array(averages)[:, -1]
        if len(g) >= 2:
            omit = (sum(g)-g)/(len(g)-1)
            print("omit range", fmt([min(omit), max(omit)]))
        signs = np.array(list(product((-1, 1), repeat=len(g))))
        print("two-sided flips", int(sum(abs(signs @ g) >= abs(sum(g))-1e-10)), len(signs))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    all_scores, paired = forecast(*read(args.csv), args.details)
    summarize("all", all_scores)
    summarize("matched", paired)
