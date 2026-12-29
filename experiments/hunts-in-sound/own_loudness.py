"""A trial made after the answer was known, on practice sound only: hunting rows as loud from click to click as the tag on the same whale heard them.

python3 own_loudness.py CLALL.txt SHEET2,SHEET3 KEEP ../own-clicks/practice.csv LAYINGS PROCESSES OWN.csv EVEN.csv

S429C has the times of the clicks and S243C has their loudness, for 17 tags that stand in both. A hunting row has its own loudness if four in five of its clicks or more stand in S243C at the same time.
The two clocks can differ by up to .6 s: for each row the shift that fits most clicks is taken, and then a click may lie 4 ms off. Clicks without a match get what lies between their neighbours.
OWN.csv: these rows with their own loudness. EVEN.csv: the same rows at the same places with the same clicks, as loud all along as their first nine clicks. Each row is laid LAYINGS times.
All else is lay.py, unchanged. The numbers of the rows are new, so places, clicks and loudness are drawn anew."""
import csv
import sys
import zipfile
from collections import Counter
from multiprocessing import Pool

import numpy as np

import lay

SHIFT, NEAR, SHARE, FIRST = .6, .004, .8, 6                          # s, s, share of the clicks, and the first free round of 577 numbers on practice sound


def rows_with_times(source):
    """The same rows as lay.hunts, each with the time of its first click on the clock of S429C."""
    theirs, start, last, before = lay.module("rows", lay.HERE.parent / "hunting-rows" / "rows.py"), [], None, 0.
    for line in open(source).read().splitlines()[1:]:                # a row begins where tagged() of T-3316 begins one: a new tag, .6 s without a click, or a step back in time
        _, t, tag, _ = line.split(" ")
        t = float(t)
        if tag != last or t - before >= theirs.PAUSE or t < before:
            start.append([tag.strip('"'), t, 0])
        start[-1][2] += 1
        last, before = tag, t
    begin = iter([s for s in start if s[2] > 8])
    for tag, g, depth in theirs.tagged(source):
        name, t, clicks = next(begin)
        assert name == tag and clicks == len(g) + 1, (name, tag, clicks, len(g))
        if depth >= 100 and tag not in theirs.SHORT and tag != "sw19_243a" and theirs.opening(g) is not None:
            yield tag, t + np.r_[0, np.cumsum(g / 1000)]


def levels(sheets):
    """Times and loudness of the clicks of every tag of S243C."""
    reader, out = lay.module("buzzes", lay.HERE.parent / "ending-without-listener" / "buzzes.py"), {}
    for sheet in sheets:
        z = zipfile.ZipFile(sheet)
        for name in z.namelist():
            if "C_table" in name:
                d = reader.load(z.read(name))
                t, i = np.unique(d["sfromtot"].ravel(), return_index=True)
                out[name.split("C_table_")[1][:-4]] = t, d["ppeak"].ravel()[i].astype(float)
    return out


def matched(t, times, db):
    """How loud each click of a row was, or None."""
    a, b = np.searchsorted(times, [t[0] - 1, t[-1] + 1])
    times, db = times[a:b], db[a:b]
    if len(times) < 9:
        return None
    d = (times[None, :] - t[:, None]).ravel()
    d = d[abs(d) < SHIFT]
    if not len(d):
        return None
    many, edge = np.histogram(d, np.arange(-SHIFT, SHIFT + 1e-6, .002))
    i = many.argmax()
    u = t + np.median(d[(d >= edge[max(0, i - 1)]) & (d <= edge[min(len(edge) - 1, i + 2)])])
    j = np.clip(np.searchsorted(times, u), 1, len(times) - 1)
    j = np.where(abs(times[j] - u) < abs(times[j - 1] - u), j, j - 1)
    ok = (abs(times[j] - u) < NEAR) & np.isfinite(db[j])
    return np.interp(np.arange(len(t)), np.flatnonzero(ok), db[j][ok]) if ok.mean() >= SHARE else None


def own(t, trial, since):
    """In place of lay.bent, which gives dB fainter: so the sign is turned round."""
    if trial == "even":
        return np.zeros(len(t))
    db = OWN[t.tobytes()]
    return -(db - np.median(db[:9]))


def start(rows, loud, keep, table, courses):
    global OWN
    lay.start(rows, loud, keep, table)
    OWN, lay.bent, lay.stretched = courses, own, lambda curve, n: np.zeros(n)


if __name__ == "__main__":
    clicks, sheets, keep, table, layings, processes, *outs = sys.argv[1:]
    assert "practice" in table, "the loudness is bent on practice sound only"
    rows, loud, courses, which, jump = lay.hunts(clicks), levels(sheets.split(",")), {}, [], []
    whole = list(rows_with_times(clicks))
    assert [w[0] for w in whole] == [r[0] for r in rows], "not the same rows"
    for i, ((tag, gaps, _), (_, t)) in enumerate(zip(rows, whole)):
        db = matched(t, *loud[tag]) if tag in loud else None
        if db is not None:
            n = len(gaps) + 1
            u = np.r_[0, np.cumsum(gaps)]
            assert np.allclose(u, t[:n] - t[0], atol=1e-6)
            courses[u.tobytes()] = db[:n]
            which.append(i)
            _, k, _ = lay.words.forecast(u)
            if k is not None and n > k + 3:
                jump.append(np.median(db[k + 1:k + 4]) - np.median(db[k - 8:k + 1]))
    jump = np.array(jump)
    print(f"{len(which)} of {len(rows)} hunting rows have their own loudness, {len({rows[i][0] for i in which})} tags")
    print(f"In {len(jump)} of them three clicks or more follow the wide gap. The next three clicks against the nine before them: louder in {np.mean(jump > 0):.0%}, 6 dB louder or more in {np.mean(jump >= 6):.0%}, 6 dB fainter or more in {np.mean(jump <= -6):.0%}", flush=True)
    numbers = [len(rows) * (FIRST + k) + i for k in range(int(layings)) for i in which]
    with Pool(int(processes), start, (rows, [np.zeros(20)], keep, table, courses)) as pool:
        for trial, out in zip(("own", "even"), outs):
            done = sorted(pool.imap_unordered(lay.one, [("hunts", n, trial) for n in numbers]), key=lambda o: o["number"])
            print(f"{trial}: {len(done)} rows laid, {sum('error' in o for o in done)} without sound", flush=True)
            with open(out, "w", newline="") as f:
                w = csv.DictWriter(f, lay.COLUMNS, lineterminator="\n")
                w.writeheader()
                w.writerows(o for o in done if "error" not in o)
