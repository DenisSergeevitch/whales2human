"""One representative per donor component for Norwegian tag comparisons."""
import hashlib
import runpy
from fractions import Fraction
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import numpy as np

EXP = Path(__file__).resolve().parents[1]
PARENT = EXP / "hunt-clocks/audit.py"
EXPECTED = {"sw19_241a": .5084, "sw19_259b": .6220}


def check(ok, field):
    if not ok:
        raise ValueError(field)


check(hashlib.sha256(PARENT.read_bytes()).hexdigest() ==
      "0d4ed1d07b5e3a24961ee6d520a643e40fc45fc93ea07e40dc925b12417b0648", PARENT)
base = SimpleNamespace(**runpy.run_path(str(PARENT)))


def donors_by_group(tags):
    """Include the components that have no simultaneous pair, too."""
    comp = {k: {k} for k in tags}
    for i, a in tags.items():
        for j, b in tags.items():
            if abs(a.start-b.start) <= 43200 or max(a.start,b.start) < min(a.end,b.end):
                block = comp[i] | comp[j]
                for k in block:
                    comp[k] = block
    blocks = {}
    for k, t in tags.items():
        if len(t.buzz) >= 50:
            name = min(comp[k], key=lambda x: (-len(tags[x].buzz), x))
            blocks.setdefault(name, []).append(k)
    return blocks


def votes(b, other):
    """Return two fractions or NaN for no placements."""
    day, hunt = [], []
    for t, i, u in other.donations:
        nearest = (b.lo + b.hi - 2*t + 86399) // 172800
        q = t + nearest * 86400
        if b.lo <= q <= b.hi:
            day.append(q)
        if i < len(b.hunts):
            a, z = b.hunts[i]
            q = base.sec(a + u*(z-a))
            if b.lo <= q <= b.hi:
                hunt.append(q)
    return [b.share(v) if v else np.nan for v in [day, hunt]]


def recount(tags, pair, shift, donors):
    """Enumerate days and use exact fractions for the extremal witness."""
    answer = Fraction()
    for a, b, dt in [(*pair, shift), (*pair[::-1], -shift)]:
        receiver = tags[b]
        lo, hi = receiver.lo, receiver.hi

        def vote(times):
            valid = [v for v in times if lo <= v <= hi]
            hits = sum(any(s <= v <= e for s, e in receiver.grid) for v in valid)
            return Fraction(hits, len(valid)) if valid else None

        w0, w1 = [], []
        for key in donors:
            rows = tags[key]
            days, hunts = [], []
            for index, (s, e) in enumerate(rows.hunts):
                for t in rows.buzz:
                    if s <= t <= e:
                        start = base.sec(t)
                        offset = (lo - start) // 86400
                        images = [start + (offset + k) * 86400 for k in range(4)]
                        days.append(min(images, key=lambda q: (abs(2*q - lo - hi), q)))
                        if index < len(receiver.hunts):
                            x, y = receiver.hunts[index]
                            hunts.append(base.sec(x + (t - s) / (e - s) * (y - x)))
            for times, pool in ((days, w0), (hunts, w1)):
                v = vote(times)
                if v is not None:
                    pool.append(v)
        low, high = sum(w0) / len(w0), sum(w1) / len(w1)
        actual = vote([base.sec(t) + dt for t in tags[a].buzz
                       if tags[a].lo <= base.sec(t) <= tags[a].hi])
        check(high - low >= Fraction(1, 20), "width")
        answer += (actual - low) / (high - low) / 2
        print("  direct", a, "to", b, "f", actual, "W0", f"{float(low):.9f}", "W1", high,
              "used", len(w0), len(w1))
    print("  exact score", answer)
    return float(answer)


def references(tags, blocks, own, b, reps, expected):
    donors = [d for name, vals in blocks.items() if name != own for d in vals]
    tag_votes = {d: votes(tags[b], tags[d]) for d in donors}
    values = np.array(list(tag_votes.values()))
    tag_mean = np.nanmean(values, axis=0)
    missing = np.isnan(values).sum(axis=0)
    if expected is not None:
        check(np.max(np.abs(tag_mean - expected[:2])) <= 1e-6 and
              (len(donors), *missing) == expected[2:], b)
    comp_mean = []
    for name, block in blocks.items():
        if name != own:
            group = np.array([tag_votes[d] for d in block])
            comp_mean.append([np.nanmean(v) if np.isfinite(v).any() else np.nan for v in group.T])
    roster_votes = np.array([[tag_votes[d] for d in r if d in tag_votes] for r in reps])
    roster = np.nanmean(roster_votes, axis=1)
    used = np.isfinite(roster_votes[:, :, 0]).sum(axis=1)
    print("  receiver", b, "W0", f"{tag_mean[0]:.6f}",
          f"{roster[:,0].min():.6f}..{roster[:,0].max():.6f}",
          "available", used.min(), used.max())
    return np.vstack([tag_mean, np.nanmean(comp_mean, axis=0), roster])


def audit(clean):
    print("Excluding row 4922" if clean else "As supplied")
    tags = base.records(clean)
    ref, counts, means = base.previous()
    blocks = donors_by_group(tags)
    reps = list(product(*blocks.values()))
    print("records, donors, donor blocks, rosters", len(tags),
          sum(map(len, blocks.values())), len(blocks), len(reps))
    for k, v in blocks.items():
        if len(v) > 1:
            print("  choices", k, *v)
    groups = {}
    for name, group, pairs in base.groups(tags):
        check(set(blocks[name]) <= group, "component")
        refs = {b: references(tags, blocks, name, b, reps, None if clean else ref[b])
                for b in sorted({tag for p in pairs for tag in p})}
        arrays = []
        for i, j in pairs:
            for a, b, direction in [(i, j, 1), (j, i, -1)]:
                n, k, overlap = base.scores(tags[a], tags[b])
                if not clean:
                    check((n[300], k[300]) == counts[a, b], (a, b))
                take = slice(None, None, direction) if name in EXPECTED else slice(300, 301)
                low, high = refs[b].T
                valid = (n[take] >= 20) & (overlap[take] >= 3600) & ((high-low >= .05)[:, None])
                if name == "sw19_253c" or not valid.any():
                    print("  no eligible score", a, b)
                    continue
                check(valid.all(), ("changed eligibility", a, b, valid.sum()))
                arrays.append((k[take]/n[take] - low[:, None]) / (high-low)[:, None])
        if not arrays:
            continue
        table = np.mean(arrays, axis=0)
        center = groups[name] = table[:, table.shape[1]//2]
        if not clean:
            check(abs(center[0] - means[name]) <= 1e-6, name)
        print(name, len(arrays), "directions. Recorded tag / component / min / max",
              *(f"{x:+.8f}" for x in (*center[:2], center[2:].min(), center[2:].max())))
        if name in EXPECTED:
            if not clean:
                check(round(float(table[0].min()), 4) == EXPECTED[name], name)
            scores = table[2:]
            r, s = np.unravel_index(scores.argmin(), scores.shape)
            chosen = [d for d in reps[r] if d not in group]
            print("  shifts, min/max tag / component / roster", *(f"{x:.9f}" for m in
                  (table[0], table[1], scores) for x in (m.min(), m.max())))
            print("  rosters reaching <=.5", (scores.min(axis=1) <= .5).sum(), "of", len(scores))
            crossing = np.flatnonzero(scores.min(axis=0) <= .5) - 300
            if len(crossing):
                nearest = min(crossing, key=lambda k: (abs(k), k))
                print("  additional diagnostic, nearest crossing", nearest,
                      "minimum here", f"{scores[:, nearest+300].min():.9f}",
                      "minimum within 15 seconds", f"{scores[:,285:316].min():.9f}")
            print("  minimum shift", s-300, "roster excluding own", *chosen)
            actual = recount(tags, pairs[0], int(s)-300, chosen)
            check(abs(actual - scores[r, s]) <= 1e-12, name)
    check(set(groups) == set(means), "targets")
    print("medians (omit target only) tag_mean component_mean minimum_roster maximum_roster")
    for omit in [None, *groups]:
        med = np.median([v for k, v in groups.items() if k != omit], axis=0)
        print(omit or "all", *(f"{x:+.8f}" for x in (*med[:2], med[2:].min(), med[2:].max())))


if __name__ == "__main__":
    check(hashlib.sha256(base.ROWS.read_bytes()).hexdigest() ==
          "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d", base.ROWS)
    check(hashlib.sha256(base.PRINT.read_bytes()).hexdigest() ==
          "a36dcc1e21a6eab6360ef89651786c50011ca759ca2458da71227dc10d4039cc", base.PRINT)
    for clean in (False, True):
        audit(clean)
