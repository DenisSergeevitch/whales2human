"""Post hoc, 2026-12-26. No vote: the frozen verdict stays as printed by score.py. Nothing in score.py is changed.

#2964 (experiments/buzz-marks/README.md) found that the S429C list named sw19_243a holds the clicks of sw19_241a and
that 13 of the 40 lists it could compare hold under 80% of the buzzes a person marked. This script checks both points
for the 48 lists used here and scores the frozen test again without the lists concerned.

python3 -I -u click_lists.py check CLALL_TXT TAG_LIST S160W S148M OUT
    1. Which two of the 48 lists hold clicks at the same second since the start (2 ms), and whose depths they carry.
    2. The minutes in which a person marked a buzz start, and how many of them hold a listed buzz (3 s of slack for the
       clocks). In each hunt: does the first listed buzz come in the first marked minute?
    S160W is Supplementary_data.Rdata, S148M Manuscript_mtab_etab.Rd. Needs rdata. A few minutes.
python3 -I -u click_lists.py score CLALL_TXT TAG_LIST OUT
    The frozen score again, then the same rule on fewer lists. A development list that goes changes the fit, a held-out
    list does not. Each version starts from the seeds of score.py and sonar.py, so version 0 repeats their bounds. The
    bounds for gaps on common rows use other draws than review.py. The version whose numbers the page quotes beside the
    frozen ones is the one without sw19_243a, as in #2964. recount.py scores that version once more with its own code.
    Version 2 keeps the clicks under the other name, where they carry the depths of another whale (see check).
    Added on 26 December after a review, no vote either: version 6, which also leaves out the whole lists on which under
    80% of the listed buzzes were marked by a person (the line of #2964, turned round), the site-year bounds of every
    version, the fit without each development list in turn, and the gap alone against a constant rate.

OUT is written by this program and holds what it prints.
"""
import hashlib
import os
import sys
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import pandas as pd

import explore
import recount
import score as s
import sonar

FOREIGN, ORIGINAL = "sw19_243a", "sw19_241a"
SHA = {"clall": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
       "tags": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
       "s160w": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
       "s148m": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"}
SAME, SLACK, WHOLE = .002, 3.0, .8


class Tee:
    def __init__(self, *files):
        self.files = files

    def write(self, text):
        for f in self.files:
            f.write(text)

    def flush(self):
        for f in self.files:
            f.flush()


def pinned(path, name):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA[name]:
            sys.exit(f"the {name} input is not the pinned release")
    return path


def load(clall, tags):
    """The 48 eligible tags exactly as in score.py."""
    raw = pd.read_csv(pinned(clall, "clall"), sep=" ")
    tl = pd.read_csv(pinned(tags, "tags"), sep=" ")
    sites, data = dict(zip(tl.tag, tl.location)), {}
    for tag, v in raw.groupby("tag"):
        v = v.drop_duplicates("sss").sort_values("sss")
        tt, zz = v.sss.to_numpy(float), v.z.to_numpy(float)
        ok = np.isfinite(tt) & np.isfinite(zz)
        tt, zz = tt[ok], zz[ok]
        ons, hs = s.buzz_onsets(tt), s.hunts(tt, zz)
        nb = [((ons >= tt[a]) & (ons <= tt[b - 1])).sum() for a, b in hs]
        site, year = s.site_year(tag, sites)
        if len(hs) >= 3 and np.median(nb) >= 4:
            data[tag] = (tt, zz, hs, ons, site, year)
    return data


def shares():
    """From the table of #2964: share of the marked buzzes that a list holds, whether it calls the list whole, and the
    share of the listed buzzes that a person marked."""
    r = pd.read_csv(os.path.join(HERE, "..", "buzz-marks", "recordings.csv"))
    return dict(zip(r.recording, r.share)), dict(zip(r.recording, r.whole == "yes")), dict(zip(r.recording, r.listed_marked / r.listed.clip(1)))


# ---------------------------------------------------------------- check

def equal(x, y):
    """For each time in x: the nearest index in y, and whether it lies within 2 ms."""
    i = np.clip(np.searchsorted(y, x), 1, len(y) - 1)
    j = np.where(abs(y[i] - x) < abs(y[i - 1] - x), i, i - 1)
    return j, abs(y[j] - x) < SAME


def minutes(s160w, s148m):
    """Start of the minute, first depth and buzz mark of every recording in the two minute tables."""
    import rdata
    warnings.filterwarnings("ignore")
    out = {}
    for path, name, tag, cols in ((s148m, "s148m", "Tag_ID", ("Start_UTC", "depth_first", "nBUZZ")),
                                  (s160w, "s160w", "ind", ("datetime", "depth_first", "BUZZ_pres"))):
        m = rdata.read_rda(pinned(path, name))["mtab"]
        for k, g in m.groupby(m[tag].astype(str)):
            out[k] = [g[c].to_numpy(dtype=float, na_value=np.nan) for c in cols]
    return out


def lay(tt, zz, table):
    """Shift that lays a list's depths on a table's minute depths, and the median depth error left."""
    tm, d = table[0][np.isfinite(table[1])], table[1][np.isfinite(table[1])]

    def miss(o):
        q = tm - o
        j = np.clip(np.searchsorted(tt, q), 1, len(tt) - 1)
        near = tt[j] - tt[j - 1] < 3
        return np.median(abs(np.interp(q[near], tt, zz) - d[near])) if near.sum() > 40 else np.inf

    best = min(tm[0] + np.arange(-6 * 3600, 6 * 3600, 5.), key=miss)
    best = min(best + np.arange(-6, 6.01, .1), key=miss)
    return best, miss(best)


def check(clall, tags, s160w, s148m):
    data, tab, (share, whole, true) = load(clall, tags), minutes(s160w, s148m), shares()
    print("1. Clicks at the same second since the start, all ordered pairs of the", len(data), "lists")
    found = sorted(((equal(data[x][0], data[y][0])[1].mean(), x, y) for x in data for y in data if x != y), reverse=True)
    for p, x, y in found[:5]:
        shifted = np.mean([equal(data[x][0] + d, data[y][0])[1].mean() for d in (.31, -.47, 1.13)])
        print(f"   {x} on {y}: {p:.1%} of {len(data[x][0])} clicks, {shifted:.1%} after a small shift")
    x, y = data[FOREIGN], data[ORIGINAL]
    j, m = equal(x[0], y[0])
    print(f"   depth listed for the shared clicks: median difference {np.median(abs(x[1][m] - y[1][j[m]])):.0f} m")
    for k in (FOREIGN, ORIGINAL):
        for t in (FOREIGN, ORIGINAL):
            print(f"   depths of the list {k} against the minute depths of the whale {t}: median error {lay(data[k][0], data[k][1], tab[t])[1]:.1f} m")
    first = {k: np.array([q[0] for a, b in hs if len(q := ons[(ons >= tt[a]) & (ons <= tt[b - 1])])])
             for k, (tt, _, hs, ons, *_) in ((FOREIGN, x), (ORIGINAL, y))}
    print(f"   listed buzzes on {FOREIGN}: {len(x[3])}, of them starting within 2 ms of a listed buzz on {ORIGINAL}: {equal(x[3], y[3])[1].sum()}")
    print(f"   first buzzes of a hunt on {FOREIGN}: {len(first[FOREIGN])}, of them a listed buzz on {ORIGINAL}: {equal(first[FOREIGN], y[3])[1].sum()}, "
          f"the first of a hunt there too: {equal(first[FOREIGN], first[ORIGINAL])[1].sum()}")

    print("2. Minutes with a marked buzz start, and hunts by their first buzz")
    print("   'earlier' and 'later': the first listed buzz lies more than 10 s before or after the first marked minute")
    total = {}
    for k, (tt, zz, hs, ons, site, year) in data.items():
        if k not in tab:
            continue
        o, err = lay(tt, zz, tab[k])
        t, mark = tab[k][0] - o, tab[k][2] > 0
        seen = mark & (t >= tt[0] - 600) & (t <= tt[-1] + 600)
        held = np.array([((ons >= a - SLACK) & (ons < a + 60 + SLACK)).any() for a in t])
        n = dict(same=0, earlier=0, later=0, unmarked=0, unlisted=0)
        for a, b in hs:
            q, p = ons[(ons >= tt[a]) & (ons <= tt[b - 1])], t[mark & (t + 60 > tt[a]) & (t < tt[b - 1])]
            if len(q) and len(p):
                n["later" if q[0] > p[0] + 70 else "earlier" if q[0] < p[0] - 10 else "same"] += 1
            elif len(q) or len(p):
                n["unmarked" if len(q) else "unlisted"] += 1
        kind = "foreign" if k == FOREIGN else "short" if share.get(k, 1) < WHOLE else "other"
        kinds = [kind] + ["unmarked"] * (whole.get(k, False) and true[k] < WHOLE)
        for c in n:
            for q in kinds:
                total.setdefault(q, dict.fromkeys(n, 0))[c] += n[c]
        print(f"   {k} {'dev ' if year <= 2013 else 'held'} depth error {err:4.1f} m | marked minutes {seen.sum():3d}, with a listed buzz {(held & seen).sum() / seen.sum():4.0%}"
              f" | #2964 {'%.0f%%' % (100 * share[k]) if k in share else 'none'} | first buzz " + ", ".join(f"{c} {v}" for c, v in n.items()))
    many = [k for k in data if whole.get(k, False) and true[k] < WHOLE]
    print("   whole lists on which a person marked under 80% of the listed buzzes (#2964):", ", ".join(f"{k} ({true[k]:.0%})" for k in many))
    for kind, n in total.items():
        both = n["same"] + n["earlier"] + n["later"]
        name = {"unmarked": f"of the other lists, these {len(many)}"}.get(kind, f"{kind} lists")
        print(f"   {name} together: first listed buzz later than the first marked minute in {n['later']} of {both} hunts that have both, earlier in {n['earlier']}")
    none = [k for k in data if k not in tab]
    print(f"   no minute table for {len(none)} lists: {' '.join(none)}")


# ---------------------------------------------------------------- score

def rule(data, label):
    """The frozen rule of score.py on the lists in data, with the seed of score.py."""
    s.rng = np.random.default_rng(1)
    df, _ = s.build(data, 10.0, 60.0)
    a = s.score(df, f"{label} | (t+10, t+70]")
    b = s.score(s.build(data, 30.0, 60.0)[0], f"{label} | (t+30, t+90]")
    ok = [a[0] < 0, a[1] > 0 and a[2] > 0, sum(g > 0 for g in a[3].values()) >= 2, b[1] > 0]
    word = "HELD" if all(ok) else "INCONCLUSIVE" if ok[1] else "NOT HELD"
    print(f"[{label}] rules 1 to 4: {' '.join('yes' if k else 'no' for k in ok)} -> {word}")
    return df, a, b, word


def fitted(df):
    """Gain of each held-out row under the two models fitted on the development rows of df."""
    dev, held = df[df.year <= 2013], df[df.year >= 2014].reset_index(drop=True)
    X, y = held[sonar.COLS].to_numpy(), held.y.to_numpy()
    R, F = (s.fit(s.design(dev[sonar.COLS].to_numpy(), c), dev.y.to_numpy()) for c in (False, True))
    return held, s.loss(R, s.design(X, False), y) - s.loss(F, s.design(X, True), y)


def groups(data, label):
    """Held-out gain with and without known sonar exposure, seeds and order of sonar.py."""
    sonar.rng = np.random.default_rng(11)
    for gap, name in ((10.0, "(t+10, t+70]"), (30.0, "(t+30, t+90]")):
        held, diff = fitted(s.build(data, gap, 60.0)[0])
        mark = held.tag.isin(sonar.SONAR).to_numpy()
        for m, word in ((~mark, "no known exposure"), (mark, "sonar exposure")):
            lo, hi = sonar.date_ci(diff[m], held.date.to_numpy()[m])
            ev = held[m & (held.y == 1)].groupby(["tag", "hunt"]).ngroups
            print(f"[{label} | {name}] {word}: tags {held.tag[m].nunique()} dates {held.date[m].nunique()} points {m.sum()} ({m.mean():.1%}) "
                  f"first buzzes {ev} gain {diff[m].mean():+.5f}  95% date CI {lo:+.5f} .. {hi:+.5f}")


def seasons(data, label):
    """Bounds of the gain with held-out dates grouped by site and year, seed of review.py."""
    held, diff = fitted(s.build(data, 10.0, 60.0)[0])
    u, inv = np.unique((held.site + ":" + held.year.astype(str)).to_numpy(), return_inverse=True)
    sums, n, rng = np.bincount(inv, weights=diff), np.bincount(inv), np.random.default_rng(7)
    bs = [sums[k].sum() / n[k].sum() for k in (rng.integers(0, len(u), len(u)) for _ in range(2000))]
    print(f"[{label}] {len(u)} site-years: 95% {np.percentile(bs, 2.5):+.5f} .. {np.percentile(bs, 97.5):+.5f}; " + ", ".join(f"{k} {a / b:+.5f}" for k, a, b in zip(u, sums, n)))


def bounds(diff, held):
    """Gain and date bounds, seed of score.py."""
    sonar.rng = np.random.default_rng(1)
    lo, hi = sonar.date_ci(diff, held.date.to_numpy())
    return f"{diff.mean():+.5f} ({lo:+.5f} .. {hi:+.5f})"


def one_out(data):
    """The fit without each development list in turn, on three held-out sets."""
    df, _ = s.build(data, 10.0, 60.0)
    pick = {"all 36": lambda h: h.tag != "", f"without {FOREIGN}": lambda h: h.tag != FOREIGN,
            "no known exposure": lambda h: ~h.tag.isin(sonar.SONAR)}
    seen = {n: [] for n in pick}
    for tag in [None] + sorted(df.tag[df.year <= 2013].unique()):
        held, diff = fitted(df[df.tag != tag])
        text = []
        for n, f in pick.items():
            m = f(held).to_numpy()
            text.append(f"{n} {bounds(diff[m], held[m])}")
            if tag:
                seen[n].append((diff[m].mean(), tag))
        print(f"   development without {tag or 'none':9s} | " + " | ".join(text))
    for n, v in seen.items():
        print(f"   {n}: from {min(v)[0]:+.5f} ({min(v)[1]}) to {max(v)[0]:+.5f} ({max(v)[1]}), below zero in {sum(g < 0 for g, _ in v)} of {len(v)}")


def alone(data):
    """The gap alone, and the two models, against the constant rate of the development points."""
    for gap, name in ((10.0, "(t+10, t+70]"), (30.0, "(t+30, t+90]")):
        df, _ = s.build(data, gap, 60.0)
        dev = df[df.year <= 2013]
        X, y, rate = dev[sonar.COLS].to_numpy(), dev.y.to_numpy(), dev.y.mean()
        models = (("gap alone", lambda a: a[:, 5:6]), ("R", lambda a: s.design(a, False)), ("F", lambda a: s.design(a, True)))
        for label, out in (("all 36", []), (f"without {FOREIGN}", [FOREIGN]), ("no known exposure", list(sonar.SONAR))):
            h = df[(df.year >= 2014) & ~df.tag.isin(out)]
            base = -np.where(h.y > 0, np.log(rate), np.log(1 - rate))
            print(f"   {name} {label}: gain over the constant, " + ", ".join(
                f"{n} {bounds(base - s.loss(s.fit(f(X), y), f(h[sonar.COLS].to_numpy()), h.y.to_numpy()), h)}" for n, f in models))


def counts(data, label):
    for name, late in (("development", False), ("held out", True)):
        sub = {k: v for k, v in data.items() if (v[5] >= 2014) == late}
        df, ab = s.build(sub, 10.0, 60.0)
        print(f"[{label}] {name}: tags {len(sub)} dates {df.date.nunique()} hunts {df.groupby(['tag', 'hunt']).ngroups} "
              f"first buzzes {df[df.y == 1].groupby(['tag', 'hunt']).ngroups} points {len(df)} positive {int(df.y.sum())} abstained {ab}")


def others(data, label):
    """The checks without a vote that the page quotes, on the lists in data."""
    df, _ = s.build(data, 10.0, 60.0)
    held = df[df.year >= 2014]
    X, y = held[sonar.COLS].to_numpy(), held.y.to_numpy()
    R, F = s.fit(s.design(X, False), y), s.fit(s.design(X, True), y)
    print(f"[{label}] refitted on held out: slope {F[2][-1] / F[1][-1]:+.3f}, in-sample gain {(s.loss(R, s.design(X, False), y) - s.loss(F, s.design(X, True), y)).mean():+.5f}; "
          f"median gap Norway {np.exp(df.g[df.site == 'Norway'].median()):.3f} s, Azores {np.exp(df.g[df.site == 'Azores'].median()):.3f} s")
    for gap, win in ((10.0, 30.0), (10.0, 120.0)):
        print(f"[{label}] (t+10, t+{10 + win:.0f}]: gain {fitted(s.build(data, gap, win)[0])[1].mean():+.5f}")
    s.rng = np.random.default_rng(1)
    s.score(explore.relative(data), f"{label} | relative pace")
    old = s.build(data, 10.0, 60.0, stale=True)[0]
    both = df.merge(old[["tag", "hunt", "e", "g"]].rename(columns={"g": "old"}), on=["tag", "hunt", "e"])
    s.rng = np.random.default_rng(1)
    s.score(both, f"{label} | current gap, common rows", extra=False)
    s.score(both.assign(g=both.old), f"{label} | gap 60-90 s old, common rows", extra=False)


def rescore(clall, tags):
    data, (share, whole, true) = load(clall, tags), shares()
    short = [k for k in data if k in whole and not whole[k]]
    late = [k for k in short if data[k][5] >= 2014]
    print("lists here that #2964 calls not whole:", ", ".join(f"{k} ({share[k]:.0%})" for k in short))
    seen = {m: [k for k in data if data[k][5] >= 2014 and (k in sonar.SONAR) == m] for m in (True, False)}
    for m, word in ((False, "without known exposure"), (True, "with sonar exposure")):
        print(f"held-out lists {word}: {len(seen[m])}, whole {sum(whole.get(k, False) for k in seen[m])}, "
              f"not whole {sum(k in short for k in seen[m])}, not compared by #2964 {sum(k not in whole for k in seen[m])}")
    early = [k for k in data if data[k][5] <= 2013]
    print(f"development lists: {len(early)}, whole {sum(whole.get(k, False) for k in early)}, not whole {sum(k in short for k in early)}, not compared {sum(k not in whole for k in early)}")
    sets = {"0 frozen, all 48 lists": [],
            f"1 without {FOREIGN}": [FOREIGN],
            f"2 without {ORIGINAL}, {FOREIGN} kept": [ORIGINAL],
            f"3 without the {len(late)} held-out short lists": late,
            f"4 without all {len(short)} short lists, refitted": short,
            "5 held-out lists that are whole": [k for k in data if data[k][5] >= 2014 and not whole.get(k, False)],
            "6 those of 5 with 80% of their buzzes marked": [k for k in data if data[k][5] >= 2014 and not (whole.get(k, False) and true[k] >= WHOLE)]}
    lines = []
    for label, out in sets.items():
        sub = {k: v for k, v in data.items() if k not in out}
        print(f"\n--- {label} ---")
        counts(sub, label)
        _, a, b, word = rule(sub, label)
        groups(sub, label)
        seasons(sub, label)
        lines.append((label, a, b, word))
        if label[0] in "01":
            others(sub, label)
        if label[0] == "1":
            print("recount.py, its own code and draws:")
            r = {k: v for k, v in recount.read(clall, tags).items() if k != FOREIGN}
            rng = np.random.default_rng(20261223)
            c, d = recount.report(r, 10, "primary", rng), recount.report(r, 30, "+30 s", rng)
            ok = [c[0] < 0, c[1] > 0 and c[2] > 0, sum(v > 0 for v in c[3].values()) >= 2, d[1] > 0]
            print("rules 1 to 4:", " ".join("yes" if k else "no" for k in ok), "->", "HELD" if all(ok) else "INCONCLUSIVE" if ok[1] else "NOT HELD")
    print("\n--- together ---")
    for label, a, b, word in lines:
        print(f"{label}: slope {a[0]:+.3f}, gain {a[1]:+.5f} (change {a[1] - lines[0][1][1]:+.5f}), lower bound {a[2]:+.5f}, "
              f"sites above zero {sum(g > 0 for g in a[3].values())} of {len(a[3])}, 30 s lead {b[1]:+.5f} -> {word}")
    print("\n--- the fit without each development list in turn, gain at (t+10, t+70] with 95% date CI ---")
    one_out(data)
    print("\n--- against a constant rate fitted on development, with 95% date CI ---")
    alone(data)


if __name__ == "__main__":
    step, need = {"check": (check, 5), "score": (rescore, 3)}.get("".join(sys.argv[1:2]), (None, 0))
    if step is None or len(sys.argv) - 2 != need:
        sys.exit(__doc__)
    with open(sys.argv[-1], "w") as f:
        sys.stdout = Tee(sys.__stdout__, f)
        step(*sys.argv[2:-1])
        sys.stdout = sys.__stdout__
