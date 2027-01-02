"""Would a whale that clicks fast still be found if it clicked half as fast? For each fast track of the tables: halved.csv.gz. The rules are in halved-plan.md

    python3 halved.py check MIXES CHOSEN.json the same on the mixes of found.py, where every second click was silenced in the sound: halved-check.csv
    python3 halved.py say                     do both ways say the same? From halved-check.csv
    python3 halved.py table OUT PROCESSES     OUT: what listen.py kept, OUT/RECORDER/*.npz. No sound is needed
    python3 halved.py entrance                the planned question, from halved.csv.gz and the tables
    python3 halved.py strict FOLDER           the tables three times more, for any program that reads them: does its answer stay? FOLDER/loud has only the whales of 20 dB or more. FOLDER/first and
                                              FOLDER/second leave out the fast ones that are not found with this half of their clicks, or that are good for questions of pace and their half is not.
                                              Nothing in a row is changed

Every second click of the track is taken out of the list of clicks, once the even and once the odd ones, with all else that comes from its bearing until its next click. Then the whales of the
recording are looked for as before"""

import csv
import datetime
import gzip
import io
import json
import multiprocessing
import pathlib
import shutil
import sys
from collections import Counter

import found
import listen
import numpy as np
import pace
import tables
from listen import lander

FAST, SLOW = (0.40, 0.60), (0.80, 1.20)  # s from click to click
MOST = 0.66  # the table goes on to here
BESIDE = 10  # degrees of bearing around the whale in which its clicks and their echoes off the surface come in
ALONE = 20  # degrees to the next whale of the recording
LIMIT, SMALL = 0.10, 0.15  # how near nothing both ends of a range have to lie: list against sound, faint against loud
CLASSES = (("up to 18 dB", 0, 18), ("18 to 22 dB", 18, 22), ("over 22 dB", 22, 99))
of = lambda t, true: np.mean(np.abs(true[np.clip(np.searchsorted(true, t), 1, len(true) - 1)[:, None] - [1, 0]] - t[:, None]).min(1) < found.SAME_CLICK) if len(true) > 1 and len(t) else 0


def without(d, cal, whale, first):
    """The clicks of the recording without every second one of this whale, and those of its own that are left"""
    s, g, t = whale
    slots, heard = found.every(t)
    usual = np.median(np.diff(slots))
    begin = slots - np.where(heard, 0.01, 0.2 * usual)
    end = np.minimum(np.r_[begin[1:], slots[-1] + usual], begin + 3 * usual)
    k = np.searchsorted(begin, d[:, 0], side="right") - 1
    inside = (k >= 0) & (d[:, 0] < end[np.maximum(k, 0)]) & (k % 2 == first)
    v = d[:, 2:5].astype(float) @ cal["T"].T
    side = lander.azel(v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None], cal["up"])[0]
    way = np.interp(d[:, 0], s, np.unwrap(lander.azel(g, cal["up"])[0], period=360))
    gone = inside & (found.off(side, way) <= BESIDE)
    return d[~gone], slots[heard & (np.arange(len(slots)) % 2 != first)]


def again(d, cal, seconds, left):
    """The longest whale of whose clicks half or more are these, as the tables would have it: interval, steady, uneven, loud. Nothing if none is found"""
    t = max((t for *_, t in tables.alone(listen.whales(d, cal, seconds)) if of(t, left) >= 0.5), key=len, default=None)
    if t is None:
        return None
    steady = pace.pace(t)[0]
    own = d[np.searchsorted(d[:, 0], t.astype("f4"))]
    uneven = tables.uneven(t, np.median(steady)) if len(steady) else np.nan
    return [round(float(np.median(steady)), 3) if len(steady) else np.nan, len(steady), round(float(uneven), 1), round(float(np.median(own[:, 1])), 1)]


def counts(half, fit):
    """Would this half pass as a slow whale that is good for questions of pace?"""
    return half is not None and half[1] >= 60 and 0.5 <= half[2] < 10 and fit >= 70 and SLOW[0] <= half[0] <= SLOW[1]


def one(job):
    recorder, name, path = job
    cal = listen.array(recorder, name.split(".")[1])
    with np.load(path) as z:
        d, seconds = z["d"], len(z["noise"])
    rows = []
    for i, whale in enumerate(tables.alone(listen.whales(d, cal, seconds))):
        steady = pace.pace(whale[2])[0]
        if len(steady) and round(float(np.median(steady)), 3) <= MOST:  # as the tables round it
            for first in (1, 0):
                e, left = without(d, cal, whale, first)
                half = again(e, cal, seconds, left)
                rows.append([recorder, name.split(".")[1], i, 2 - first, "no" if half is None else "yes", *([""] * 4 if half is None else half)])
    return rows


def table(out, processes):
    jobs = []
    for recorder, r in listen.recorders().items():
        with gzip.open(listen.HERE / "whales" / f"{recorder}.csv.gz", "rt") as f:
            names = sorted({w["recording"] for w in csv.DictReader(f) if w["interval"] and float(w["interval"]) <= MOST})
        jobs += [(recorder, f"{r['amar']}.{n}", str(pathlib.Path(out) / recorder / f"{r['amar']}.{n}.npz")) for n in names]
    with multiprocessing.Pool(int(processes)) as pool, gzip.GzipFile(listen.HERE / "halved.csv.gz", "wb", mtime=0) as z, io.TextIOWrapper(z, newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow("recorder recording whale half found interval steady uneven loud".split())
        for rows in pool.imap(one, jobs, chunksize=8):
            o.writerows(rows)


def compare(path):
    recorder, stamp = pathlib.Path(path).stem.split("_")
    cal, rows = listen.array(recorder, stamp), []
    with np.load(path) as z:
        seconds = int(z["seconds"])
        for level in found.LEVELS:
            whole, t = z[f"d all {level}"], z["true all"]
            whale = max((w for w in tables.alone(listen.whales(whole, cal, seconds)) if of(w[2], t) >= 0.5), key=lambda w: len(w[2]), default=None)
            for version, first in (("half", 1), ("other half", 0)):
                e, left = without(whole, cal, whale, first) if whale else (None, None)
                by_list = again(e, cal, seconds, left) if whale else None  # a whale that was not found at all cannot count, though its half might have been
                silenced = z[f"d {version} {level}"]
                by_sound = again(silenced, cal, seconds, z[f"true {version}"])
                rows.append([recorder, stamp, level, version, *(int(x) for x in (whale is not None, by_list is not None, by_sound is not None, counts(by_list, tables.fit(whole, cal)), counts(by_sound, tables.fit(silenced, cal)))), by_list[3] if by_list else 0, by_sound[3] if by_sound else 0])
    return rows


def check(mixes, chosen):
    fast = [c for c in json.loads(pathlib.Path(chosen).read_text()) if c["kind"] == "fast"]
    jobs = [str(pathlib.Path(mixes) / f"{c['recorder']}_{c['recording'].split('.')[1]}.npz") for c in fast]
    assert len(set(jobs)) == len(jobs) == len(fast) and all(pathlib.Path(j).exists() for j in jobs)
    with multiprocessing.Pool(6) as pool, open(listen.HERE / "halved-check.csv", "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow("recorder recording level half whole_found found_list found_sound passes_list passes_sound loud_list loud_sound".split())
        for rows in pool.imap(compare, jobs):
            o.writerows(rows)


def say():
    by = {}
    for r in csv.DictReader(open(listen.HERE / "halved-check.csv")):
        by.setdefault((r["recorder"], r["recording"]), []).append([float(r[k]) for k in ("level", "whole_found", "found_list", "found_sound", "passes_list", "passes_sound", "loud_list", "loud_sound")])
    jobs, rows = list(by), np.array(list(by.values()))  # whales, levels and halves, what
    print(f"{len(jobs)} fast whales, two halves each. Every second click taken out of the list, and silenced in the sound")
    for level in found.LEVELS:
        r = rows[rows[:, :, 0] == level]
        print(f"   {level:2d} dB: found whole {r[:, 1].mean():4.0%} | found halved: list {r[:, 2].mean():4.0%}, sound {r[:, 3].mean():4.0%}, the same answer in {np.mean(r[:, 2] == r[:, 3]):.0%} | counts as a slow whale: list {r[:, 4].mean():4.0%}, sound {r[:, 5].mean():4.0%}")
    draw = np.random.default_rng(1).integers(len(jobs), size=(10000, len(jobs)))
    mark = np.isin(rows[:, :, 0], found.MARK)

    def says(name, a, b):
        by = np.where(mark, a.astype(float) - b, 0).sum(1) / mark.sum(1)
        low, high = np.percentile(by[draw].mean(1), [2.5, 97.5])
        print(f"   {name}: list {np.where(mark, a, 0).sum() / mark.sum():.1%}, sound {np.where(mark, b, 0).sum() / mark.sum():.1%}, difference {by.mean():+.1%} ({low:+.1%} to {high:+.1%})")
        return -LIMIT < low and high < LIMIT
    print(", ".join(map(str, found.MARK)) + " dB together")
    good = [says("found", rows[:, :, 2], rows[:, :, 3]), says("counts as a slow whale", rows[:, :, 4], rows[:, :, 5])]
    for name, low, high in CLASSES:
        says(f"counts as a slow whale with `loud` {name}", (rows[:, :, 4] > 0) & (rows[:, :, 6] > low) & (rows[:, :, 6] <= high), (rows[:, :, 5] > 0) & (rows[:, :, 7] > low) & (rows[:, :, 7] <= high))
    print("By the plan: " + ("the list does as the sound" if all(good) else "NOT SHOWN that the list does as the sound"))
    lost = (rows[:, :, 1] == 0) & (rows[:, :, 5] == 1)
    print(f"Counts as a slow whale in the sound though the whole one was not found: {lost.sum()} of {int(rows[:, :, 5].sum())}")
    nature = [r for r in csv.DictReader(open(listen.HERE / "found.csv")) if r["kind"] == "slow" and int(r["level"]) in found.MARK]
    usual = {(w["recorder"], w["recording"]): float(w["interval"]) for w in csv.DictReader(open(listen.HERE / "found-list.csv"))}
    nature = [r for r in nature if SLOW[0] <= usual[r["recorder"], r["recording"]] <= SLOW[1]]
    passes = sum(r["found"] == "yes" and counts([float(r["interval"] or "nan"), int(r["steady"]), float(r["uneven"] or "nan")], float(r["fit"] or 0)) for r in nature)
    print(f"Other whales, slow by nature, a click every {SLOW[0]:.2f} to {SLOW[1]:.2f} s: {passes} of {len(nature)} count at these levels, of the silenced halves {int(np.where(mark, rows[:, :, 5], 0).sum())} of {mark.sum()}")


def entrance():
    halves, which = {}, lambda loud: sum(loud > low for _, low, _ in CLASSES)
    for r in csv.DictReader(gzip.open(listen.HERE / "halved.csv.gz", "rt")):
        halves.setdefault((r["recorder"], r["recording"], r["whale"]), []).append([float(r[k] or "nan") for k in ("interval", "steady", "uneven", "loud")] if r["found"] == "yes" else None)
    other = {(r["recorder"], r["day"]) for r in csv.DictReader(open(listen.HERE / "days.csv")) if r["kind"] == "other"}
    good = lambda w: int(w["steady"]) >= 60 and 0.5 <= float(w["uneven"] or 99) < 10
    rows, passed = [], []  # recorder and week, loudness, what: 0 fast as found, 1 halves of fast ones that pass, 2 slow; its weight; next whale
    for recorder in ("2022", "2023", "2024"):
        fit = {r["recording"]: float(r["fit"] or 0) for r in found.read("recordings", recorder)}
        whales, sides = found.read("whales", recorder), {}
        for w in whales:
            sides.setdefault(w["recording"], []).append(float(w["bearing"]))
        for w in whales:
            if (recorder, w["recording"][:8]) in other or fit[w["recording"]] < 70 or not w["interval"]:
                continue
            week = f"{recorder} {datetime.datetime.strptime(w['recording'][:8], '%Y%m%d'):%G%V}"
            interval, loud, alone = float(w["interval"]), float(w["loud"]), sum(found.off(float(w["bearing"]), b) < ALONE for b in sides[w["recording"]]) == 1
            if SLOW[0] <= interval <= SLOW[1] and good(w):
                rows.append([week, loud, 2, 1, alone])
            if FAST[0] <= interval <= FAST[1]:
                if good(w):
                    rows.append([week, loud, 0, 1, alone])
                yes = [h for h in halves[recorder, w["recording"], w["whale"]] if counts(h, fit[w["recording"]])]
                passed.append((len(yes), loud, [h[3] for h in yes]))
                rows += [[week, h[3], 1, 0.5, alone] for h in yes]
    weeks = sorted({r[0] for r in rows})
    at, x = np.array([weeks.index(r[0]) for r in rows]), np.array([r[1:] for r in rows], float)
    by = [np.array([k for k, w in enumerate(weeks) if w.startswith(r)]) for r in ("2022", "2023", "2024")]
    rng = np.random.default_rng(1)
    draw = np.concatenate([k[rng.integers(len(k), size=(10000, len(k)))] for k in by], 1)  # weeks of each recorder among themselves
    print(f"Entrance of the Gulf of Maine, {len(weeks)} weeks of three recorders. Fast: {FAST[0]:.2f} to {FAST[1]:.2f} s, slow: {SLOW[0]:.2f} to {SLOW[1]:.2f}. Share of the fast ones among both")
    print(f"Of {len(passed)} fast tracks both halves count in {sum(n == 2 for n, *_ in passed)}, one in {sum(n == 1 for n, *_ in passed)}, none in {sum(n == 0 for n, *_ in passed)}. "
          f"{sum(which(l) != which(h) for _, l, hs in passed for h in hs)} of the {sum(n for n, *_ in passed)} halves that count are in another class of loudness than the whole")

    def share(k, kind):
        fast, slow = (np.bincount(at[k & (x[:, 1] == c)], x[k & (x[:, 1] == c), 2], len(weeks)) for c in (kind, 2))
        a, b = fast[draw].sum(1), slow[draw].sum(1)
        with np.errstate(invalid="ignore"):
            return fast.sum() / (fast.sum() + slow.sum()), a / (a + b), fast.sum(), slow.sum()
    for title, some in (("all", np.ones(len(x), bool)), ("no other whale within 20 degrees, no vote", x[:, 3] == 1), ("another whale within 20 degrees, no vote", x[:, 3] == 0)):
        print(title)
        gaps = []
        for how, kind in (("as found", 0), ("only what passes with half of its clicks", 1)):
            got = {}
            for name, low, high in CLASSES:
                v, b, f, s = got[name] = share(some & (x[:, 0] > low) & (x[:, 0] <= high), kind)
                print(f"   {how}, `loud` {name}: {v:.0%} ({np.nanpercentile(b, 2.5):.0%} to {np.nanpercentile(b, 97.5):.0%}), {f:g} fast, {s:g} slow" + (f", {np.isnan(b).sum()} draws empty" if np.isnan(b).any() else ""))
            (v, b, *_), (u, c, *_) = got[CLASSES[0][0]], got[CLASSES[2][0]]
            low, high = np.nanpercentile(b - c, [2.5, 97.5])
            gaps.append((v - u, b - c))
            print(f"   {how}, faint less loud: {v - u:+.0%} ({low:+.0%} to {high:+.0%})" + ("" if kind == 0 or title != "all" else f". By the plan: the faint ones are {'still' if low > 0 else 'NOT SHOWN to be still'} fast more often, and the difference that is left is {'small' if -SMALL < low and high < SMALL else 'NOT SHOWN to be small'}"))
        (v, b), (u, c) = gaps
        print(f"   so much smaller than as found: {v - u:.1%} ({np.nanpercentile(b - c, 2.5):+.1%} to {np.nanpercentile(b - c, 97.5):+.1%})")


def strict(folder):
    if pathlib.Path(folder).resolve().is_relative_to(listen.HERE.parents[1]):
        sys.exit("FOLDER has to lie outside the repository")
    halves = {(r["recorder"], r["recording"], r["whale"], r["half"]): r for r in csv.DictReader(gzip.open(listen.HERE / "halved.csv.gz", "rt"))}
    good = lambda r: int(r["steady"] or 0) >= 60 and 0.5 <= float(r["uneven"] or 99) < 10
    for version, half in (("loud", ""), ("first", "1"), ("second", "2")):
        to = pathlib.Path(folder) / version
        for kind in ("whales", "minutes", "recordings", "hours", "slow"):
            shutil.copytree(listen.HERE / kind, to / kind)
        for name in ("days.csv", "recorders.csv", "moved.csv"):
            shutil.copy(listen.HERE / name, to / name)
        every = 0
        for recorder in listen.recorders():
            whales, kept = found.read("whales", recorder), set()
            for w in whales:
                if version == "loud":
                    stays = float(w["loud"]) >= 20
                elif w["interval"] and float(w["interval"]) <= MOST:  # a fast one that nobody could ask goes as well
                    h = halves.get((recorder, w["recording"], w["whale"], half))
                    stays = h is not None and h["found"] == "yes" and (good(h) or not good(w))
                else:
                    stays = True
                if stays:
                    kept.add((w["recording"], w["whale"]))
            every += len(kept)
            left = Counter(r for r, _ in kept)
            for kind, rows, stay in (("whales", whales, lambda r: (r["recording"], r["whale"]) in kept), ("minutes", found.read("minutes", recorder), lambda r: (r["recording"], r["whale"]) in kept),
                                     ("recordings", [r | {"whales": left[r["recording"]]} for r in found.read("recordings", recorder)], lambda r: True)):
                if rows:
                    with gzip.GzipFile(to / kind / f"{recorder}.csv.gz", "wb", mtime=0) as z, io.TextIOWrapper(z, newline="") as f:
                        o = csv.DictWriter(f, rows[0], lineterminator="\n")
                        o.writeheader()
                        o.writerows(filter(stay, rows))
        print(f"{to}: {every} whales are left")


if __name__ == "__main__":
    if sys.argv[1:2] == ["table"] and len(sys.argv) == 4:
        table(*sys.argv[2:])
    elif sys.argv[1:2] == ["check"] and len(sys.argv) == 4:
        check(*sys.argv[2:])
        say()
    elif sys.argv[1:] == ["say"]:
        say()
    elif sys.argv[1:] == ["entrance"]:
        entrance()
    elif sys.argv[1:2] == ["strict"] and len(sys.argv) == 3:
        strict(sys.argv[2])
    else:
        sys.exit(__doc__)
