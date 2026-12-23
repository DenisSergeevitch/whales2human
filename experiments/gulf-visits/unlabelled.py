"""S397G: where do bins with clicks carry no class label, and does T-397 depend on them?

Own reader and own visit rule, no code shared with gulf_visits.py. For 2014-2017 only labelling
is printed. No visit length, and no count from which one follows, is printed for those years.
"""
import contextlib, hashlib, io, pathlib, re, sys, zipfile
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import gulf_presence as t397

SITES = "DT", "GC", "MC"
NAMES = {1: "small", 2: "middle", 4: "large"}
FIELD = re.compile(rb"<(Start|Count|Bin_Effort_sec|AdultFemale_Offspring|Mid-size|Adult_Male)>([^<]+)<")
HOLD = 36                                                 # bins of five minutes: 3 h
BANDS = (1, 10, 50, 150, 300, 10**9)


def read(path):
    """Rows: site, bin since 2010, clicks, class code (0 none, -1 flags not known), full effort."""
    rows, digest = [], hashlib.sha256()
    with zipfile.ZipFile(path) as z:
        for name in sorted(n for n in z.namelist() if n.endswith(".xml")):
            data = z.read(name)
            digest.update(name.encode() + b"\0" + hashlib.sha256(data).digest())
            for part in data.split(b"<Detection>")[1:]:
                f = dict(FIELD.findall(part))
                t = int((np.datetime64(f[b"Start"][:19].decode()) - np.datetime64("2010-01-01T00:00:00")).astype(int)) // 300
                flags = [f.get(k, b"0") for k in (b"AdultFemale_Offspring", b"Mid-size", b"Adult_Male")]
                code = sum((x == b"1") << i for i, x in enumerate(flags)) if set(flags) <= {b"0", b"1"} else -1
                rows.append((SITES.index(name[:2]), t, int(f[b"Count"]), code, f.get(b"Bin_Effort_sec") == b"300"))
    assert digest.hexdigest() == t397.PIN, "other release"
    return np.array(sorted(rows))


def visits(rows, lo, hi):
    """Bins with clicks no more than 3 h apart, after 3 h of recorded silence, up to a label of another class.

    Yields site, class of the first label, row numbers of the bins with clicks.
    """
    year = 2010 + (np.datetime64("2010-01-01") + rows[:, 1] // 288).astype("datetime64[Y]").astype(int) - 40
    for s in range(3):
        here = np.flatnonzero((rows[:, 0] == s) & (year >= lo) & (year <= hi))
        heard = {t for t, n, full in rows[here][:, [1, 2, 4]] if n or full}
        loud = here[rows[here, 2] > 0]
        for g in np.split(loud, np.flatnonzero(np.diff(rows[loud, 1]) > HOLD) + 1):
            start = rows[g[0], 1]
            if sum(start - k in heard for k in range(1, HOLD + 1)) < .9 * HOLD:
                continue
            c = rows[g, 3].clip(0)
            first = c[c > 0][:1]
            if not len(first) or first[0] not in NAMES:
                continue
            stop = np.flatnonzero((c > 0) & (c != first[0]))
            yield s, int(first[0]), g[:stop[0]] if len(stop) else g


def share(v, rows):
    return np.array([(rows[g, 3] <= 0).mean() for _, _, g in v])


def nearest(rows):
    """Class of the nearest single-class label within 3 h at the site, 0 if none (needs no visit)."""
    out = np.zeros(len(rows), int)
    for s in range(3):
        i = np.flatnonzero((rows[:, 0] == s) & (rows[:, 2] > 0))
        k = i[np.isin(rows[i, 3], (1, 2, 4))]
        t, lab = rows[i, 1], rows[k, 1]
        b = np.searchsorted(lab, t).clip(1, len(lab) - 1)
        b -= (t - lab[b - 1]) <= (lab[b] - t)
        out[i] = np.where(abs(lab[b] - t) <= HOLD, rows[k[b], 3], 0)
    return out


def rescore(path, later, fill):
    """T-397 with its own code; fill = {(site, day, slot): class} for bins without a label, None = leave out."""
    d = t397.read(path, later)
    if fill is not None:
        for j in np.flatnonzero((d[3] > 0) & (d[4] == 0)):
            d[4, j] = fill.get((d[0, j], d[1, j], d[2, j]), 0) if fill else -1
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        t397.context(*d, later)
        t397.context(*d, later, zeros=True)
        t397.context(*d[:, ::-1], later, reverse=True)
    return [x for x in text.getvalue().splitlines() if re.match(r"warned|all \d|order|saved", x)]


if __name__ == "__main__":
    path = sys.argv[1]
    rows = read(path)
    year = (np.datetime64("2010-01-01") + rows[:, 1] // 288).astype("datetime64[Y]").astype(int) + 1970
    loud = rows[:, 2] > 0
    of = lambda m, y: f" of {m.sum()}" if y < 2014 else ""   # a count beside the number of visits would give their length
    print("rows", len(rows), "| with clicks", loud.sum(), "| no label", (loud & (rows[:, 3] == 0)).sum(),
          "| flags not known", (loud & (rows[:, 3] < 0)).sum(), "| two or more classes", (loud & np.isin(rows[:, 3], (3, 5, 6, 7))).sum())

    print("\n1. Bins with clicks but no label inside a visit, by class of the visit: mean over visits (all bins pooled)")
    for lo, hi in ((2010, 2013), (2014, 2017)):
        v = list(visits(rows, lo, hi))
        for c, name in NAMES.items():
            w = [x for x in v if x[1] == c]
            q = share(w, rows)
            pooled = (rows[np.concatenate([g for *_, g in w]), 3] <= 0).mean()
            print(f"{lo}-{hi} {name:6s} {len(w):4d} visits  {q.mean():4.0%} ({pooled:4.0%})  mostly unlabelled {(q > .5).sum()}  | by site",
                  *(f"{SITES[s]} {np.mean(share([x for x in w if x[0] == s], rows)):.0%} of {sum(x[0] == s for x in w)}" for s in range(3) if any(x[0] == s for x in w)))
            n = [rows[g, 2] * np.c_[rows[g, 3] <= 0, np.ones(len(g))].T for *_, g in w]
            print("   of the clicks, in bins without a label: mean over visits "
                  f"{np.mean([a.sum() / b.sum() for a, b in n]):.0%}, pooled {sum(a.sum() for a, _ in n) / sum(b.sum() for _, b in n):.0%}")
        for y in range(lo, hi + 1):
            print("  ", y, *(f"{name} {np.mean(z):.0%} of {len(z)}  " for c, name in NAMES.items()
                             if len(z := share([x for x in v if x[1] == c and year[x[2][0]] == y], rows))))

    print("\n2. The same without visits: bins with clicks by the nearest single label within 3 h, share with no label")
    near = nearest(rows)
    for y in range(2010, 2018):
        print("  ", y, *(f"{name} {(rows[m, 3] == 0).mean():.0%}{of(m, y)}  " for c, name in NAMES.items() if (m := loud & (near == c) & (year == y)).any()),
              "" if y > 2013 else f"no label within 3 h: {(loud & (near == 0) & (year == y)).sum()} bins")

    print("\n3. Clicks per bin, labelled and not, by nearest label")
    for lo, hi in ((2010, 2013), (2014, 2017)):
        for c, name in NAMES.items():
            m = loud & (near == c) & (year >= lo) & (year <= hi)
            off = m & (rows[:, 3] == 0)
            on = m & (rows[:, 3] == c)
            print(f"{lo}-{hi} {name:6s} median clicks labelled {np.median(rows[on, 2]):.0f}, not {np.median(rows[off, 2]):.0f} | no label at",
                  *(f"{a}-{b - 1}: {(rows[k, 3] == 0).mean():.0%}{of(k, lo)};" if b < 10**9 else f"{a}+: {(rows[k, 3] == 0).mean():.0%}{of(k, lo)}"
                    for a, b in zip(BANDS, BANDS[1:]) if (k := m & (rows[:, 2] >= a) & (rows[:, 2] < b)).any()))

    print("\n4. T-397 scored again with its own code")
    day = (np.datetime64("2010-01-01") + rows[:, 1] // 288).astype(str)
    key = [(s, int(d.replace("-", "")), int(t % 288)) for s, t, d in zip(rows[:, 0], rows[:, 1], day)]
    of_visit = {}
    for lo, hi in ((2010, 2013), (2014, 2017)):
        for _, c, g in visits(rows, lo, hi):
            of_visit.update((key[i], c) for i in g if rows[i, 3] == 0)
    by_near = {key[i]: int(near[i]) for i in np.flatnonzero(loud & (rows[:, 3] == 0) & (near > 0))}
    for later in (False, True):
        for name, fill in (("as published", None), ("no label -> class of the visit", of_visit),
                           ("no label -> nearest label", by_near), ("no label -> not usable", {})):
            print("2014-2017" if later else "2010-2013", "|", name)
            print(*("   " + x for x in rescore(path, later, fill)), sep="\n")
