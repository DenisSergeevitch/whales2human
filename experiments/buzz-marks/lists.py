"""How many of the wearer's buzzes does each click list of S429C hold? Rules: plan.md.

python3 -I lists.py compare CLALL S101B PAGES.npz S160W S148M [recordings.csv]
    list by list against the buzzes that a person marked
python3 -I lists.py same CLALL
    which two lists hold clicks at the same second: every pair, every click
python3 -I lists.py clean CLALL FOLDER
    writes three copies of the archive. FOLDER/nobad: without sw19_243a. FOLDER/not13: without the 13 lists that failed.
    FOLDER/whole: only the 27 lists that passed. The 110 lists that nobody could compare are in the first two.

CLALL is clall.txt (S429C), S101B the archive with IsojunnoMiller_2018_btab.csv, PAGES.npz comes from plots.py,
S160W is Supplementary_data.Rdata, S148M Manuscript_mtab_etab.Rd. Needs NumPy and rdata. Each step takes about a minute.
"""
import csv
import hashlib
import io
import sys
import zipfile
from array import array
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))     # python3 -I leaves this folder out
from plots import TWIN, Plots, tables  # noqa: E402

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
FOREIGN = "sw19_243a"                   # holds the clicks of sw19_241a, see the step "same"
SHORT = ("sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw10_147a sw10_149a sw17_186a "
         "sw19_241b sw19_245a sw19_248a sw19_259b").split()
WHOLE = ("sw05_196a sw09_142a sw09_153a sw09_160a sw10_150a sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b "
         "sw16_135a sw16_136a sw17_180a sw17_182a sw17_182b sw17_184a sw17_186b sw17_188a sw17_191a sw19_241a "
         "sw19_248b sw19_250a sw19_253b sw19_253c sw19_254a sw19_255b sw19_255c").split()
FAST, RUN, APART, DEEP, ENOUGH = .1, 10, 1., 100, .8


def pinned(path):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            sys.exit(f"{path} is not the pinned release of S429C")


def load(path):
    """Seconds since tag on and depth of every click, by recording, in order and without repeats."""
    pinned(path)
    found = {}
    with open(path) as f:
        next(f)
        for row in f:
            _, t, tag, z = row.split()[:4]
            if t != "NA":
                if tag not in found:
                    found[tag] = array("d"), array("d")
                found[tag][0].append(float(t))
                found[tag][1].append(np.nan if z == "NA" else float(z))
    out = {}
    for k, (t, z) in found.items():
        a = np.c_[np.array(t), np.array(z)]
        a = a[np.argsort(a[:, 0], kind="stable")]
        out[k.strip('"')] = a[np.r_[True, np.diff(a[:, 0]) > 0]]
    return out


def runs(clicks):
    """Start and end of the listed buzzes: ten gaps in a row below 0.1 s, runs less than 1 s apart joined, median depth
    of 100 m or more."""
    t, z = clicks.T
    e = np.diff(np.r_[0, np.diff(t) < FAST, 0].astype(int))
    a, b = np.flatnonzero(e == 1), np.flatnonzero(e == -1)
    a, b = a[b - a >= RUN], b[b - a >= RUN]
    if not len(a):
        return np.zeros((0, 2))
    j = np.flatnonzero(np.r_[True, t[a[1:]] - t[b[:-1]] > APART])
    a, b = a[j], b[np.r_[j[1:] - 1, len(b) - 1]]
    deep = np.array([np.nanmedian(z[i:k + 1]) >= DEEP for i, k in zip(a, b)])
    return np.c_[t[a], t[b]][deep]


def second_zero(clicks, table):
    """Unix time of second 0 of a list: the shift that lays its depths on the minute depths of the table."""
    t, z = clicks.T
    tm, depth = table[0], table[1]
    tm, depth = tm[np.isfinite(depth)], depth[np.isfinite(depth)]

    def miss(o):
        s = tm - o
        j = np.clip(np.searchsorted(t, s), 1, len(t) - 1)
        near = t[j] - t[j - 1] < 3
        return np.median(abs(np.interp(s[near], t, z) - depth[near])) if near.sum() > 40 else np.inf

    best = min(tm[0] + np.arange(-6 * 3600, 6 * 3600, 5.), key=miss)
    best = min(best + np.arange(-6, 6.01, .1), key=miss)
    return best, miss(best)


def audited(path):
    """Buzzes at 100 m or deeper that the authors of S101B marked: start and end in seconds since tag on, a second wider
    on both sides, because the clocks of the two archives differ by up to half a second."""
    z = zipfile.ZipFile(path)
    name = next(n for n in z.namelist() if n.endswith("btab.csv") and "__MACOSX" not in n)
    found = {}
    for r in csv.DictReader(io.TextIOWrapper(z.open(name), "utf-8")):
        if not {r["sfromtot"], r["duration"], r["depth_mean"]} & {"", "NA"} and float(r["depth_mean"]) >= DEEP:
            a = float(r["sfromtot"])
            found.setdefault(r["ind"], []).append((a - 1, a + float(r["duration"]) + 1))
    return {k: np.array(sorted(v)) for k, v in found.items()}


def third_source(clicks, plots, k="sw19_255b"):
    """Do the lost minutes of S160W hold a listed buzz too? For the one of the two whales that has a click list."""
    t, _, y, _ = plots.tab[k]
    n, covered = plots.minutes(k)
    q = runs(clicks[k]) + second_zero(clicks[k], plots.tab[k])[0]
    heard = np.array([((q[:, 0] < a + 60) & (q[:, 1] >= a)).any() for a in t])
    kinds = {"lost": plots.lost(k), "with a mark and a plotted start": covered & (y > 0) & (n > 0),
             "empty in both": covered & (y == 0) & (n == 0)}
    for name, m in kinds.items():
        print(f"{k}, minutes {name}: {(m & heard).sum()} of {m.sum()} hold a listed buzz")


def compare(clall, s101b, npz, new, old, out=None):
    clicks, people, plots = load(clall), audited(s101b), Plots(npz, tables(new, old))
    rows = []
    for k in sorted(clicks):
        by, clock = "", 0.
        if k in people:
            by, buzz, seen = "S101B", people[k], [(people[k][0, 0] - 600, people[k][-1, 1] + 600)]
        elif k.startswith("sw19"):
            other = TWIN.get(k, k)
            start, seen = plots.starts(other)
            if len(start) >= 10:
                by = "plots" if other == k else f"plots of {other}"
                clock, miss = second_zero(clicks[k], plots.tab[other])
                if other != k:                                      # the second tag came off sooner
                    start = start[(start >= clock + clicks[k][0, 0]) & (start <= clock + clicks[k][-1, 0])]
                buzz = np.c_[start - 5, start + 5] - clock          # the plots give the start alone, to about a second
                seen = [(a - clock, b - clock) for a, b in seen]
        if not by:
            continue
        q = runs(clicks[k])
        hit = np.array([((q[:, 0] <= b) & (q[:, 1] >= a)).any() for a, b in buzz])
        on = np.array([any(a <= s and e <= b for a, b in seen) for s, e in q], bool)
        true = np.array([((buzz[:, 0] <= e) & (buzz[:, 1] >= s)).any() for s, e in q], bool)
        both, whole = int((on & true).sum()), k != FOREIGN and hit.mean() >= ENOUGH
        rows.append(dict(recording=k, marked_by=by, marked=len(buzz), on_the_list=int(hit.sum()),
                         share=f"{hit.mean():.3f}", listed=int(on.sum()), listed_marked=both,
                         second_zero=f"{clock:.1f}" if clock else "", whole="yes" if whole else "no"))
        print(f"{k}  marked {len(buzz):4d} ({by}), on the list {hit.mean():6.1%} | listed {on.sum():4d}, "
              f"marked {both / max(on.sum(), 1):4.0%} | {'whole' if whole else 'NOT WHOLE'}", flush=True)
    a = [r for r in rows if r["marked_by"] == "S101B"]
    print("S101B together:", sum(r["marked"] for r in a), "marked at 100 m or deeper,",
          sum(r["on_the_list"] for r in a), "on the lists")
    short = [r["recording"] for r in rows if r["whole"] == "no"]
    print(len(rows), "of", len(clicks), "lists compared;", len(short), "not whole:", *short)
    if sorted(short) != sorted(SHORT + [FOREIGN]) or {r["recording"] for r in rows} - set(short) != set(WHOLE):
        print("NOT the lists named in this program")
    third_source(clicks, plots)
    if out:
        with open(out, "w", newline="") as f:
            w = csv.DictWriter(f, rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


def same(clall):
    """Clicks of one list that stand on another within 2 ms, for every pair in both directions and every click. Chance:
    the same with three shifts, for each pair that shares more than 0.5%."""
    t = {k: v[:, 0] for k, v in load(clall).items()}

    def equal(a, b):
        i = np.clip(np.searchsorted(b, a), 1, len(b) - 1)
        return np.mean(np.minimum(abs(b[i] - a), abs(b[i - 1] - a)) < .002)

    found = sorted(((equal(t[x], t[y]), x, y) for x in t for y in t if x != y), reverse=True)
    more = []
    for share, x, y in found:
        if share > .005:
            chance = np.mean([equal(t[x] + d, t[y]) for d in (.31, -.47, 1.13)])
            more.append((share - chance, share, chance, x, y))
    print(len(found), "comparisons of one list with another,", sum(f[0] > .03 for f in found), "share more than 3%")
    for _, share, chance, x, y in sorted(more, key=lambda r: -r[1])[:8]:
        print(f"{x} on {y}: {share:.1%} of {len(t[x])} clicks, {chance:.1%} by chance")
    over = sorted(more, reverse=True)[2]
    print(f"most above chance after the first two: {over[3]} on {over[4]}, {over[0]:.1%} of {len(t[over[3]])} clicks")


def clean(clall, folder):
    pinned(clall)
    keep = dict(nobad=lambda k: k != FOREIGN, not13=lambda k: k not in (FOREIGN, *SHORT), whole=lambda k: k in WHOLE)
    for name, good in keep.items():
        to, kept = Path(folder) / name, set()
        to.mkdir(parents=True, exist_ok=True)
        with open(clall, newline="") as f, open(to / "clall.txt", "w", newline="") as w:
            w.write(next(f))
            for row in f:
                k = row.split()[2].strip('"')
                if good(k):
                    kept.add(k)
                    w.write(row)
        print(name, "has", len(kept), "lists")


if __name__ == "__main__":
    todo = dict(compare=(compare, 5, 6), same=(same, 1, 1), clean=(clean, 2, 2))
    if "--help" in sys.argv:
        print(__doc__)
        sys.exit()
    step, least, most = todo.get("".join(sys.argv[1:2]), (None, 0, 0))
    if step is None or not least <= len(sys.argv) - 2 <= most:
        sys.exit(__doc__)
    step(*sys.argv[2:])
