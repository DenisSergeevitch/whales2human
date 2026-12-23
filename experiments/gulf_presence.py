"""T-397. Forecast a missing fast label in a covered five-minute bin."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np

PIN = "df0703b558ea9c68c70cd8ce35d6b381145b519450ac861477002f956a071ec0"
SITES = ("DT", "GC", "MC")
FIELDS = ("AdultFemale_Offspring", "Mid-size", "Adult_Male")


def read(path, later):
    digest = hashlib.sha256()
    rows = []
    with ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if not name.endswith(".xml"):
                continue
            data = z.read(name)
            digest.update(name.encode()+b"\0"+hashlib.sha256(data).digest())
            if not later and name[9:13] >= "2014":
                continue
            site = SITES.index(name[:2])
            for v in ET.fromstring(data).findall("./OnEffort/Detection"):
                ts = v.findtext("Start")
                assert ts[:7].replace("-", "") == name[9:15]
                assert ts[16:] == ":00.000Z" and int(ts[14:16]) % 5 == 0
                day = int(ts[:10].replace("-", ""))
                slot = int(ts[11:13])*12+int(ts[14:16])//5
                n = int(v.findtext("Count"))
                fields = {a.tag: a.text for a in v.find("./Parameters/UserDefined")}
                assert all((k in fields) == (n > 0) for k in FIELDS)
                values = [fields.get(k, "0") for k in FIELDS]
                c = (sum(int(v) << i for i, v in enumerate(values))
                     if all(v in ("0", "1") for v in values) else -1)
                full = float(fields["Bin_Effort_sec"]) == 300
                rows.append((site, day, slot, n, c, full))
    if digest.hexdigest() != PIN:
        raise ValueError("Check GRIIDC UDI and XML release")
    return np.array(sorted(rows), dtype=np.int32).T


def means(d, vals):
    _, j = np.unique(d, return_inverse=True)
    return np.bincount(j, vals)/np.bincount(j)


def mid_warnings(eligible, a, middle, run):
    ix = np.flatnonzero(eligible & ~a & ~np.roll(a, 1) & middle & ~np.roll(middle, 1))
    return ix[np.unique(run[ix], return_index=True)[1]]


def context(site, day, slot, count, code, full, later, reverse=False, zeros=False):
    year = day//10000
    delta = -1 if reverse else 1
    same = (np.diff(day) == 0) & (np.diff(site) == 0)
    duplicate = same & (np.diff(slot) == 0)
    observed = (full == 1) & ~np.r_[False, duplicate] & ~np.r_[duplicate, False]
    valid = observed & (count > 0) & (code >= 0)
    connected = np.r_[False, same & (np.diff(slot) == delta)] & np.roll(valid, 1)
    left = connected & valid
    right = np.roll(connected & (observed & (code >= 0) if zeros else valid), -1)
    test = (year >= 2014) == later
    b, middle, a = [(code & (1 << k)) != 0 for k in range(3)]
    run = np.arange(len(day))
    run = np.maximum.accumulate(np.where(left & b & np.roll(b, 1), -1, run))
    age = np.arange(len(day))-run+1
    history = b & (age >= 2)
    eligible = history & right
    y = ~np.roll(b, -1)
    band = np.searchsorted([50, 150, 300], count, side="right")
    coarse = site*4+np.searchsorted([3, 6, 12], age, side="right")
    cell = (((coarse*4+band)*4+np.roll(band, 1))*2+middle)*2+(slot < 144)
    clean = eligible & ~a & ~np.roll(a, 1)
    p = np.zeros(len(day))
    for fold in np.unique(year[test]):
        learn = clean & (year < 2014) & (year != fold)
        use = test & (year == fold) & eligible
        def pool(k, size):
            return np.bincount(k[learn], minlength=size), np.bincount(k[learn & y], minlength=size)
        n, hits = pool(coarse, 12)
        rate = (1+hits)/(n+2)
        n, hits = pool(cell, 12*64)
        p[use] = (hits[cell[use]]+20*rate[coarse[use]])/(n[cell[use]]+20)
    eligible &= test
    first = np.flatnonzero(eligible & a & ~np.roll(a, 1))
    w = first[np.unique(run[first], return_index=True)[1]]
    ix = np.sort(np.r_[w, np.flatnonzero(clean & test)])
    flag = a[ix]
    def errors(indices, shift):
        return (y[indices]-np.clip(p[indices]+shift, 0, 1))**2
    def saved(indices):
        return errors(indices, 0)-errors(indices, .1)
    def score(i, delta):
        if not len(i):
            return []
        return [round(float(means(day[i], errors(i, v)).mean()), 7) for v in delta]
    def report(label, i):
        print(label, len(i), "dates", len(np.unique(day[i])), "breaks", int(y[i].sum()),
              "errors", score(i, (0, .1, -.1)))
    print("order", "backward" if reverse else "forward", "zero outcomes", zeros)
    report("warned", w)
    if zeros or reverse:
        return
    print("rows, repeated slots, full unique, positive full, history, with target, no recent A",
          test.sum(), duplicate[test[1:]].sum(), (test & observed).sum(), (test & valid).sum(),
          (test & history).sum(), eligible.sum(), (test & clean).sum())
    print("combinations positive", np.bincount(code[test & (count > 0) & (code >= 0)], minlength=8),
          "unknown", (test & (code < 0)).sum())
    print("joint full, with history, with target, entry, first", (test & valid & b & a).sum(),
          (test & history & a).sum(), (eligible & a).sum(), len(first), len(w))
    print("all", len(ix), "breaks", y[ix].sum(), "dates", len(np.unique(day[ix])),
          "errors", score(ix, (0, .1*flag, .1, -.1*flag)))
    both = test & valid & b & a
    print("joint with <2, <4 counts, smallest", (both & (count < 2)).sum(),
          (both & (count < 4)).sum(), int(min(count[both], default=0)))
    for i in np.flatnonzero(both & (count < 4))[:3]:
        print("few", SITES[site[i]], day[i], slot[i], count[i], code[i])
    print("all mixed, <two marks per group")
    for value in (3, 5, 6, 7):
        multi = test & valid & (code == value)
        print(value, multi.sum(), (multi & (count < 2*value.bit_count())).sum())
    report("retained slow", w[a[w+1]])
    report("lost slow", w[~a[w+1]])
    report("middle entry", mid_warnings(eligible, a, middle, run))
    for k in sorted(set(year[test])):
        report(str(k), w[year[w] == k])
    for k, label in enumerate(SITES):
        report(label, w[site[w] == k])
        report("omit "+label, w[site[w] != k])
    print("neighbors (prior,current,next)", Counter((int(code[i-1]), int(code[i]),
                                                    int(code[i+1])) for i in w))
    for i in w:
        print("trial", SITES[site[i]], day[i], slot[i], *code[i-1:i+2], count[i-1],
              count[i], age[i], int(y[i]), round(float(p[i]), 9))
    report("issue one later", w[eligible[w+1]]+1)
    fake = np.flatnonzero(eligible & (code == 1) & (np.roll(code, -1) == 4) & ~np.roll(a, 1))
    report("planted", fake)
    for k, label in enumerate(SITES):
        for other in (4, 2):
            now = np.flatnonzero(test & (site == k) & left & np.roll(left, 1) & right &
                                 (code == other) & (np.roll(code, 1) == 1) & (np.roll(code, 2) == 1))
            long = now[np.roll(right, -1)[now] & np.roll(right, -2)[now]]
            print("switch", label, other, "return", b[now+1].sum(), len(now),
                  "within three", (b[long+1] | b[long+2] | b[long+3]).sum(), len(long))
    rng = np.random.default_rng(397)
    if len(w):
        dates = np.unique(day[w])
        boot = means(day[w], saved(w))
        _, month = np.unique(dates//100, return_inverse=True)
        totals, sizes = np.bincount(month, boot), np.bincount(month)
        draw = rng.integers(len(sizes), size=(1999, len(sizes)))
        print("saved, month bootstrap", boot.mean(),
              np.quantile(totals[draw].sum(1)/sizes[draw].sum(1), [.025, .975]))
    # Rotate only stretches with at least one A. Retain all other slots implicitly.
    starts = np.maximum.accumulate(np.where(left, -1, np.arange(len(day))))
    ends = np.minimum.accumulate(np.where(np.roll(left, -1), len(day), np.arange(len(day)))[::-1])[::-1]
    src = np.flatnonzero(test & valid & a)
    blocks, block = np.unique(starts[src], return_inverse=True)
    size = ends[blocks]-blocks+1
    observed_gain = means(day[w], saved(w)).mean() if len(w) else np.nan
    joint, nw, gain = [], [], []
    for _ in range(999):
        rot = rng.integers(size)
        dest = np.sort(blocks[block]+(src-starts[src]+rot[block]) % size[block])
        joint.append(b[dest].sum())
        candidates = dest[eligible[dest] & (np.diff(dest, prepend=-2) > 1)]
        chosen = candidates[np.unique(run[candidates], return_index=True)[1]]
        nw.append(len(chosen))
        if len(chosen):
            gain.append(means(day[chosen], saved(chosen)).mean())
    print("shift mean joint, warnings, draws with warnings", np.mean(joint), np.mean(nw), len(gain))
    if len(w):
        print("shift upper tail", (1+sum(v >= observed_gain-1e-12 for v in gain))/(len(gain)+1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive", type=Path)
    ap.add_argument("--later", action="store_true")
    args = ap.parse_args()
    data = read(args.archive, args.later)
    context(*data, args.later)
    context(*data, args.later, zeros=True)
    context(*data[:, ::-1], args.later, reverse=True)
