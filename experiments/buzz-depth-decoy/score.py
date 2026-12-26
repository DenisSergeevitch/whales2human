"""T-2061 replay and simultaneous depth alternative, one spent trio."""
import hashlib
import importlib.util
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location(
    "parent", Path(__file__).resolve().parents[1] / "towards-buzz/towards_buzz.py")
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
DATE = "2003-09-10 Mediterranean"


def read(path):
    rows = {k: [] for k in parent.NEAR[DATE]}
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != parent.SHA["clall.txt"]:
            raise ValueError("Wrong S429C digest")
        f.seek(0)
        for line in f:
            if b'"sw03_253' in line:
                _, t, tag, z = line.split()
                key = tag.decode().strip('"')
                if key in rows:
                    rows[key].append((float(t), float(z)))
    return {k[-1]: np.array(sorted(v)).T for k, v in rows.items()}


def residual(a, g):
    return a.depth(g + 60) - a.depth(g) - a.past(g) @ a.w


def last(w, t):
    i = np.searchsorted(w.t, t, 'right') - 1
    return w.z[i] if i >= 0 and t - w.t[i] <= 10 else np.nan


def competing(w, left, right):
    return np.any((w.buzz[:, 0] <= right) & (w.buzz[:, 1] >= left))


def cases(a, sender, alt, name, verbose):
    pair = parent.Pair(DATE, sender, a)
    g = pair.g
    n = len(g)
    assert n > 96
    z = a.depth(g)
    sign = np.sign(sender.depth(g - 5) - z)
    other = alt.depth(g - 5)
    usable = (np.isfinite(alt.hunt(g - 5)) & (other >= 200) & (abs(other - z) >= 30))
    opposite = usable & (sign != np.sign(other - z))
    hunts = a.hunt(g)
    ids = np.searchsorted(g, sender.buzz[:, 1] + 5)
    seen = (ids < n) & (g[ids.clip(max=n-1)] < sender.buzz[:, 1] + 10)
    assert np.array_equal(ids[seen], pair.at)
    if verbose:
        print(name, "eligible ticks", n, "buzzes", len(ids), "missed grid", sum(~seen))
    for j in np.flatnonzero(seen):
        i = ids[j]
        t = g[i]
        start = sender.buzz[j, 0]
        flags = ''.join(k for k, w in [('a', a), ('alternative', alt)]
                        if competing(w, start - 5, t))
        kind = 'missing' if not usable[i] else 'opposite' if opposite[i] else 'same'
        chance = pair.s[(i + np.arange(24, n - 24)) % n].mean()
        row = dict(key=f"{name}{j+1}", hunt=np.searchsorted(a.start, hunts[i])+1,
                   kind=kind, flags=flags, s=pair.s[i], excess=pair.s[i]-chance)
        if opposite[i] and not flags:
            early = np.array([start - 60])
            h = a.hunt(early)
            pre = (sign[i] * residual(a, early)[0]
                   if h == a.hunt(early+60) and early - h >= 60 else np.nan)
            matched = (opposite & (hunts == hunts[i]) & (sign == sign[i])
                       & (abs(g-t) >= 120))
            null = pair.s[matched].mean() if matched.any() else np.nan
            x, y, w = last(a, t), last(sender, t-5), last(alt, t-5)
            stable = (x >= 200 and y >= 200 and w >= 200 and
                      (y-x)*sign[i] >= 30 and (x-w)*sign[i] >= 30)
            row.update(pre=pre, null=null, controls=sum(matched), stable=stable,
                       direction="down" if sign[i] > 0 else "up")
        yield row


def avg(rows, field):
    return np.mean([r[field] for r in rows]) if rows else np.nan


def report(rows):
    print("group    geometry     n  flagged  mean S  mean excess  contribution (m)")
    for name in ['b', 'c', 'both']:
        group = [r for r in rows if name == 'both' or r['key'][0] == name]
        for kind in ['same', 'missing', 'opposite', 'all']:
            part = [r for r in group if kind == 'all' or r['kind'] == kind]
            share = sum(r['excess'] for r in part) / len(group)
            print(f"{name:8} {kind:9} {len(part):4} {sum(bool(r['flags']) for r in part):7}"
                  f" {avg(part,'s'):8.3f} {avg(part,'excess'):12.3f} {share:12.3f}")
    print("Flagged opposite:", [(r['key'], r['flags']) for r in rows
                                if r['flags'] and r['kind'] == 'opposite'])
    print("case hunt toward   S(m) pre(m) control(m) ticks last-depth agrees")
    for r in rows:
        if 'pre' in r:
            print("{key:5} {hunt:3} {direction:6} {s:7.2f} {pre:7.2f} {null:10.2f}"
                  " {controls:5} {stable}".format(**r))


def contrast(primary):
    print("opposite unflagged", len(primary), "wins/ties/losses",
          [sum(int(np.sign(r['s']) == k) for r in primary) for k in (1, 0, -1)],
          "mean advantage (m)", round(2*avg(primary,'s'), 3))
    for name in 'bc':
        sub = [r for r in primary if r['key'][0] == name]
        print(name, len(sub), "advantage", round(2*avg(sub, 's'), 3))
    for field, scale in [('pre', 2), ('null', 1)]:
        sub = [r for r in primary if np.isfinite(r[field])]
        print(field, len(sub), "paired observed, control, difference (m)",
              *(round(scale*x, 3) for x in (avg(sub, 's'), avg(sub, field),
                                            avg(sub, 's')-avg(sub, field))))
    for h in sorted({r['hunt'] for r in primary}):
        sub = [r for r in primary if r['hunt'] == h]
        rest = [r for r in primary if r['hunt'] != h]
        print("hunt", h, len(sub), "advantage, without", round(2*avg(sub,'s'),3),
              round(2*avg(rest,'s'),3))


def main(path):
    data = read(path)
    ref = {}
    for db, dc in [(0, 0), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
        verbose = db == dc == 0
        print("clock changes (s)", db, dc)
        whales = {k: parent.Whale(data[k], parent.NEAR[DATE]['sw03_253'+k] + d, None)
                  for k, d in zip('abc', [0, db, dc])}
        a = whales['a']
        a.learn(60)
        if verbose:
            for k, w in whales.items():
                print(k, len(w.t), "clicks", len(w.start), "hunts", len(w.buzz), "buzzes")
        rows = [r for k, other in ['bc', 'cb']
                for r in cases(a, whales[k], whales[other], k, verbose)]
        if verbose:
            report(rows)
        primary = [r for r in rows if 'pre' in r]
        contrast(primary)
        current = {r['key']: np.sign(r['s']) for r in primary}
        if verbose:
            ref = current
        else:
            print("lost", sorted(ref.keys()-current.keys()), "added",
                  sorted(current.keys()-ref.keys()), "flipped",
                  sorted(k for k in current.keys() & ref.keys() if current[k] != ref[k]))


if __name__ == "__main__":
    main(sys.argv[1])
