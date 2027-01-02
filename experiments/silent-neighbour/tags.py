#!/usr/bin/env python3
"""What does a silence in regular clicking mean? Counted on tagged whales, and how often it comes there and at the development recorder.

  tags.py CLALL [FOLDER]     CLALL is clall.txt of S429C, FOLDER the one that silent.py fetch has filled for BLE2018-384

On a tag every click is heard, buzz clicks too. A recorder far away hears the slow clicks only. So the silence is looked for
in the slow clicks alone, by the rule of plan.md, and then we see whether a buzz began there. Prints counts, no click times.
"""
import argparse, csv, pathlib
import numpy as np

# 27 lists off Norway that hold at least 80% of the buzzes a person marked (#2964), and 27 lists off Dominica, which hold hardly any buzz clicks
NORWAY = """sw05_196a sw09_142a sw09_153a sw09_160a sw10_150a sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a sw17_180a
sw17_182a sw17_182b sw17_184a sw17_186b sw17_188a sw17_191a sw19_241a sw19_248b sw19_250a sw19_253b sw19_253c sw19_254a sw19_255b sw19_255c""".split()
DOMINICA = """sw14_092a sw14_106a sw14_106b sw14_114a sw14_114b sw14_119a sw14_119b sw15_061a sw15_061b sw15_061c sw15_078a sw15_078b sw15_078c sw15_078d
sw15_085a sw15_090a sw15_090b sw15_090c sw15_091a sw15_091b sw15_097a sw15_100a sw15_100b sw16_103a sw16_115b sw17_119c sw18_083a""".split()
DEEP = 100  # m


def read(path):
    out = {k: ([], []) for k in NORWAY + DOMINICA}
    with open(path) as f:
        next(f)
        for row in csv.reader(f, delimiter=" "):
            if row[2] in out: out[row[2]][0].append(float(row[1])); out[row[2]][1].append(float(row[3]) if row[3] != "NA" else np.nan)
    return {k: tuple(np.array(v)[np.argsort(a[0], kind="stable")] for v in a) for k, a in out.items()}


def slow(t, z):
    """Beginnings of the buzzes (11 clicks or more less than 0.2 s apart), and the clicks 0.3 to 2 s from one beside them that lie in none."""
    g = np.diff(t); e = np.diff(np.r_[0, (g < 0.2).astype(int), 0]); a, b = np.flatnonzero(e == 1), np.flatnonzero(e == -1); ok = b - a >= 10; inside = np.zeros(len(t), bool)
    for x, y in zip(a[ok], b[ok]): inside[x:y + 1] = True
    s = (np.r_[False, (g >= 0.3) & (g <= 2)] | np.r_[(g >= 0.3) & (g <= 2), False]) & ~inside; return t[a[ok]], t[s], z[s]


def silences(t):
    """Silences of 8 s or more by the rule of plan.md: index of the last click and last four intervals over the usual. And the hours of steady clicking."""
    g = np.diff(np.r_[t, np.inf]); busy = np.arange(len(t)) + 1 - np.searchsorted(t, t - 60) >= 20; out = []
    for i in np.flatnonzero((g >= 8) & busy):
        w = g[max(0, i - 30):i]; w = w[(w > 0.2) & (w < 3)]
        if i >= 14 and len(w) >= 10: out.append((i, np.median(g[i - 4:i]) / np.median(w)))
    return out, np.minimum(g, 8)[busy].sum() / 3600


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("clall", type=pathlib.Path); p.add_argument("folder", nargs="?", type=pathlib.Path)
    a = p.parse_args(); lists = read(a.clall)
    for place, names in (("Norway", NORWAY), ("Dominica", DOMINICA)):
        rows, hours, buzzes = [], 0, 0
        for k in names:
            begin, t, z = slow(*lists[k]); found, h = silences(t); hours += h; buzzes += len(begin)
            rows += [(r, ((begin >= t[i] - 1) & (begin <= t[i] + 8)).any()) for i, r in found if z[i] >= DEEP]
        rows = np.array(rows, float); print(f"{place}: {len(names)} tags, {hours:.0f} hours of steady clicking, {len(rows)} silences below {DEEP} m, {len(rows) / hours:.0f} an hour; {buzzes} buzzes")
        if place == "Norway":
            for title, k in (("any silence", rows[:, 0] > 0), ("after a speed-up", rows[:, 0] < 0.9), ("without one (0.95 or more)", rows[:, 0] >= 0.95)): print(f"   {title}: {k.sum()}, a buzz begins between 1 s before the last click and 8 s after it in {rows[k, 1].mean():.0%}")
    if a.folder:
        z = np.load(a.folder / "BLE2018-384.npz"); n = hours = 0
        for i in range(len(z["names"])):
            t, w = z[f"t{i}"], z[f"w{i}"]
            for k in range(w.max() + 1):
                if (w == k).sum() >= 60: found, h = silences(t[w == k]); n += len(found); hours += h
        print(f"BLE2018-384: {hours:.0f} hours of steady clicking, {n} silences, {n / hours:.0f} an hour")


if __name__ == "__main__": main()
