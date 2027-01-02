"""POST HOC, after a second and a third independent review (26 December 2026).
Nothing here changes the planned verdict of hear_new_survey.py.

Written without importing hear_new_survey.py, so the coverage numbers below
are also a second implementation of those in posthoc.txt and posthoc2.txt.
The gate of merged T-1386 is run with its own published program, coda_1386.py.

A  Merged T-1386 (#1386) had already put these 2019-2020 rows through a
   95th-percentile gate around frozen 2005-2012 shapes: its share, this
   study's gate on the same rows, and its rule on all rows of this plan.
B  Recording files: names starting with DSWP19_ against the survey files, and
   Dominica against the other islands.
C  The same table by period, the DSWP rows of 2018 included, with differences
   between periods; and how far the 2005-2012 control repeats S01.
D  Other radius percentiles. The plan fixed the 95th.
E  The misses split in two: those that fit on rhythm and fail on duration, and
   those that fail on rhythm already, with the largest group of the latter.
F  The main numbers of posthoc.txt and posthoc2.txt again, with this code.
G  Units met more than once: 15 and 16 off St Lucia, and the fast and slow
   families of T-2657 (#2657).
"""
import argparse
import contextlib
import hashlib
import io
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coda_1386  # noqa: E402  (merged program of T-1386, unchanged)

SHA = {
    "dominica": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "s28v": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
}
ICI = [f"ICI{i}" for i in range(1, 12)]
DRAWS = 9999


def feats(G, mode):
    total = G.sum(axis=1)
    rhythm = G / total[:, None]
    tempo = np.log(total)[:, None]
    return {"full": np.hstack([rhythm, tempo]), "rhythm": rhythm, "tempo": tempo}[mode]


def build(train, mode="full", pct=95.0, least=20):
    """Per click count: list of (type, mean, scale, squared radius)."""
    by_n = defaultdict(list)
    for name, rows in train.groupby("CodaType"):
        if len(rows) < least:
            continue
        n = int(rows.nClicks.value_counts().idxmax())
        by_n[n].append((name, feats(rows.loc[rows.nClicks == n, ICI[:n - 1]].to_numpy(float), mode)))
    lib = {}
    for n, types in by_n.items():
        dev = np.vstack([x - x.mean(axis=0) for _, x in types])
        scale = np.sqrt((dev ** 2).sum(axis=0) / (len(dev) - len(types)))
        lib[n] = [(name, x.mean(axis=0), scale,
                   np.percentile((((x - x.mean(axis=0)) / scale) ** 2).sum(axis=1), pct))
                  for name, x in types]
    return lib


def apply(lib, G, n, mode="full"):
    """Inside any same-count region; name and ln-duration offset of the nearest."""
    good = np.isfinite(G).all(axis=1) & (G > 0).all(axis=1)
    inside = np.zeros(len(G), bool)
    near = np.array([""] * len(G), dtype=object)
    offset = np.full(len(G), np.nan)
    if n in lib and good.any():
        X = feats(G[good], mode)
        ratio = np.column_stack([(((X - mu) / sd) ** 2).sum(axis=1) / r2 for _, mu, sd, r2 in lib[n]])
        j = ratio.argmin(axis=1)
        inside[good] = ratio.min(axis=1) <= 1
        near[good] = [lib[n][k][0] for k in j]
        if mode == "full":
            offset[good] = X[:, -1] - np.array([lib[n][k][1][-1] for k in j])
    return inside, near, offset


def cover(lib, frame, col, mode="full"):
    out = pd.DataFrame({"inside": False, "near": "", "offset": np.nan}, index=frame.index)
    for n, rows in frame.groupby(col):
        a, b, c = apply(lib, rows[ICI[:int(n) - 1]].to_numpy(float), int(n), mode)
        out.loc[rows.index, "inside"] = a
        out.loc[rows.index, "near"] = b
        out.loc[rows.index, "offset"] = c
    return out


def draws(values, dates, seed=1):
    t = pd.DataFrame({"v": np.asarray(values, float), "d": list(dates)}).groupby("d", sort=False).v.agg(["sum", "size"])
    s, k = t["sum"].to_numpy(), t["size"].to_numpy(float)
    idx = np.random.default_rng(seed).integers(0, len(t), size=(DRAWS, len(t)))
    return s[idx].sum(axis=1) / k[idx].sum(axis=1), len(t)


def line(values, dates):
    b, k = draws(values, dates)
    lo, hi = np.percentile(b, [2.5, 97.5])
    return f"n={len(values)} dates={k} coverage {np.mean(values):.4f} [{lo:.4f}, {hi:.4f}]"


def contrast(x, y):
    """Coverage of x minus y; dates resampled separately in each."""
    a, _ = draws(x.inside, x.day, seed=1)
    b, _ = draws(y.inside, y.day, seed=2)
    lo, hi = np.percentile(a - b, [2.5, 97.5])
    return f"{x.inside.mean() - y.inside.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]"


def matched(P, Q, tol=0.002):
    """Rows of P with a row of Q on the same date, same count, all gaps within tol s."""
    bank = defaultdict(list)
    for day, n, g in Q:
        bank[day, n].append(g)
    bank = {k: np.array(v) for k, v in bank.items()}
    return np.array([(d, n) in bank and bool((np.abs(bank[d, n] - g).max(axis=1) < tol).any()) for d, n, g in P])


def shape_rule(s, new, least_clicks):
    """The rule of T-1386 written again, scored on every row of `new`.

    Shapes: S01 types with >= 10 codas on >= 2 dates, NOISE and unnamed units
    out, near copies out; gaps over duration; nearest shape by plain distance;
    inside if within its 95th percentile (nearest rank) of training distances.
    """
    void = ["", "NA", "#N/A", "UNK", "unclassified"]
    t = s[(s.Y <= 2012) & s.nClicks.between(least_clicks, 10) & ~s.CodaType.str.contains("NOISE")]
    t = t[~t.CodaType.isin(void) & ~t.Unit.fillna("").astype(str).isin(void)]
    seen, single = defaultdict(list), []
    for day, n, g in listed(t, "nClicks"):
        g = np.round(g * 1e9)
        fresh = not any((np.abs(g - h) < 2e6).all() for h in seen[day, n])
        if fresh:
            seen[day, n].append(g)
        single.append(fresh)
    t = t[np.array(single)]
    shapes = defaultdict(list)
    for (n, _), x in t.groupby(["nClicks", "CodaType"]):
        if len(x) >= 10 and x.day.nunique() >= 2:
            G = feats(x[ICI[:n - 1]].to_numpy(float), "rhythm")
            d = np.sort(np.linalg.norm(G - G.mean(axis=0), axis=1))
            shapes[n].append((G.mean(axis=0), d[math.ceil(.95 * len(d)) - 1]))
    inside = []
    for _, n, g in listed(new, "NumClicks"):
        if n not in shapes or not (np.isfinite(g).all() and (g > 0).all()):
            inside.append(False)
            continue
        d = [np.linalg.norm(g / g.sum() - mu) for mu, _ in shapes[n]]
        j = int(np.argmin(d))
        inside.append(bool(d[j] <= shapes[n][j][1]))
    return np.array(inside), sum(map(len, shapes.values()))


def listed(frame, col):
    return [(d, int(n), g[:int(n) - 1]) for d, n, g in
            zip(frame.day, frame[col], frame.reindex(columns=ICI).to_numpy(float))]


def main():
    ap = argparse.ArgumentParser()
    for name in ("--dominica", "--s28v", "--out"):
        ap.add_argument(name, required=True)
    a = ap.parse_args()
    for path, key in ((a.dominica, "dominica"), (a.s28v, "s28v")):
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA[key]:
            raise SystemExit(f"{key}: checksum does not match")
    out = ["POST HOC 3, after the second and third independent reviews (planned verdict unchanged)"]
    say = out.append

    s = pd.read_csv(a.dominica)
    s["day"] = pd.to_datetime(s.Date.str.replace("-", "/"), format="%d/%m/%Y").dt.strftime("%Y-%m-%d")
    s["Y"] = s.day.str[:4].astype(int)
    old = s[s.Y <= 2012]
    train = old[~old.CodaType.str.contains("NOISE")]
    lib = build(train)

    f = pd.read_excel(a.s28v, "FULL")
    f["day"] = pd.to_datetime(dict(year=f.Year, month=f.Month, day=f.Day)).dt.strftime("%Y-%m-%d")
    f["unit"] = f.FVUnit.astype(str)
    f["file"] = f.REC.astype(str)
    f = f.join(cover(lib, f, "NumClicks"))
    f["rhythm"] = cover(build(train, "rhythm"), f, "NumClicks", "rhythm").inside
    new = f[f.Year >= 2019]
    say(f"library: {sum(map(len, lib.values()))} types on {len(train)} rows; "
        f"2019-2020 again: {line(new.inside, new.day)}")

    say("")
    say("A. The gate of merged T-1386 (#1386) on the same 2019-2020 rows")
    with contextlib.redirect_stdout(io.StringIO()):
        t_rows = coda_1386.read(Path(a.dominica), "S01", set())
        shapes = coda_1386.fit(t_rows)
        kept = coda_1386.read(Path(a.s28v), "S28V", {g for _, _, g in t_rows})
        # the day is only carried along by assign(), so a row number can replace it
        groups = coda_1386.assign([(i, key, g) for i, (_, key, g) in enumerate(kept)], shapes)
    theirs = np.zeros(len(kept), bool)
    for part in groups.values():
        for i, _, ok in part:
            theirs[i] = ok
    days = [d.isoformat() for d, _, _ in kept]
    k = pd.DataFrame([list(np.array(g) / 1e9) + [np.nan] * (11 - len(g)) for _, _, g in kept], columns=ICI)
    k["n"] = [key[0] for _, key, _ in kept]
    ours = cover(lib, k, "n").inside.to_numpy()
    ours_r = cover(build(train, "rhythm"), k, "n", "rhythm").inside.to_numpy()
    say(f"  its shapes {len(shapes)} (5-10 clicks, rhythm only, nearest shape); rows kept {len(kept)} of {len(new)}, "
        f"{min(days)} to {max(days)}")
    say(f"  T-1386 gate: {int(theirs.sum())} inside; {line(theirs, days)}")
    say(f"  this study's gate, rhythm and tempo: {int(ours.sum())} inside; {line(ours, days)}")
    say(f"  this study's gate, rhythm alone:     {int(ours_r.sum())} inside; {line(ours_r, days)}")
    say(f"  inside both (T-1386 and rhythm-and-tempo) {int((theirs & ours).sum())}, only T-1386 {int((theirs & ~ours).sum())}, "
        f"only this study {int((~theirs & ours).sum())}, neither {int((~theirs & ~ours).sum())}")
    say(f"  its {int(theirs.sum())} codas over all {len(new)} rows: {theirs.sum() / len(new):.4f}")
    for least in (5, 3):
        c, count = shape_rule(s, new, least)
        y = [c[(new.Year == yy).to_numpy()].mean() for yy in (2019, 2020)]
        b, _ = draws(c, new.day)
        ok = c.mean() >= .8 and np.percentile(b, 2.5) >= .75
        say(f"  its rule written again, {least}-10 clicks, {count} shapes, every row scored: {int(c.sum())} inside; "
            f"{line(c, new.day)}; 2019 {y[0]:.4f}, 2020 {y[1]:.4f}; P1 {'pass' if ok else 'FAIL'}")

    say("")
    say("B. Recording files and places, 2019-2020")
    dswp = new.file.str.startswith("DSWP19_")
    dom = new.LocName == "DOM"
    for title, m in (("files DSWP19_...", dswp), ("all other files", ~dswp),
                     ("all other files, Dominica", ~dswp & dom), ("all other files, elsewhere", ~dswp & ~dom),
                     ("all files, Dominica", dom)):
        x = new[m]
        say(f"  {title}: {line(x.inside, x.day)}; {x.day.min()} to {x.day.max()}")
    names = Counter(new.file[~dswp].str.replace(r"\d", "9", regex=True))
    say("  name patterns of the other files: " + ", ".join(f"{p} {c}" for p, c in names.most_common()))
    say(f"  dates holding both kinds of file: {len(set(new.day[dswp]) & set(new.day[~dswp]))}")
    say(f"  other files without unit 16: {line(new.inside[~dswp & (new.unit != '16')], new.day[~dswp & (new.unit != '16')])}")

    say("")
    say("C. The same table by period, 3-10 clicks")
    t = f[f.NumClicks.between(3, 10) & (f.Year >= 2005)]
    span = {"2005-2012": (2005, 2012), "2014-2016": (2014, 2016), "2018": (2018, 2018),
            "2014-2018": (2014, 2018), "2019-2020": (2019, 2020)}
    part = {name: t[t.Year.between(*yy)] for name, yy in span.items()}
    for name, x in part.items():
        say(f"  {name}: {line(x.inside, x.day)}; rhythm alone {x.rhythm.mean():.4f}")
    x = part["2018"]
    say("  2018 file names: " + ", ".join(f"{p} {c}" for p, c in Counter(x.file.str[:7].str.replace(r"^ST_.*", "ST_", regex=True)).most_common()))
    for one, two in (("2018", "2005-2012"), ("2018", "2014-2016"), ("2019-2020", "2018"),
                     ("2019-2020", "2014-2018"), ("2019-2020", "2005-2012")):
        say(f"  {one} minus {two}: {contrast(part[one], part[two])}")
    say("  2018 by date: " + ", ".join(f"{d} {v.inside.mean():.3f} ({len(v)})" for d, v in x.groupby("day")))
    S, V = listed(old, "nClicks"), listed(part["2005-2012"], "NumClicks")
    in_s, in_v = matched(V, S), matched(S, V)
    c_old = cover(lib, old, "nClicks").inside.to_numpy()
    c_v = part["2005-2012"].inside.to_numpy()
    say(f"  2005-2012 rows of the table also in S01 (same date and count, gaps within 2 ms): {int(in_s.sum())} of {len(V)}; "
        f"S01 rows also in the table: {int(in_v.sum())} of {len(S)}")
    say(f"  coverage of the shared rows {c_v[in_s].mean():.4f} here, {c_old[in_v].mean():.4f} in S01; "
        f"only here {c_v[~in_s].mean():.4f} ({int((~in_s).sum())}), only in S01 {c_old[~in_v].mean():.4f} ({int((~in_v).sum())})")
    is_train = ~old.CodaType.str.contains("NOISE").to_numpy()
    say(f"  training rows inside that control: {int((in_v & is_train).sum())} of {int(is_train.sum())}")
    say(f"  2018 rows found in S01: {int(matched(listed(x, 'NumClicks'), listed(s, 'nClicks')).sum())} of {len(x)}")

    say("")
    say("D. Other radius percentiles (all click counts of 2019-2020; P1 needs 0.80 and a lower bound of 0.75)")
    for pct in (90, 95, 96, 97, 97.5, 99):
        L = build(train, pct=pct)
        c = cover(L, new, "NumClicks").inside
        b, _ = draws(c, new.day)
        lo = np.percentile(b, 2.5)
        y = [c[new.Year == yy].mean() for yy in (2019, 2020)]
        e = cover(L, part["2018"], "NumClicks").inside
        say(f"  {pct}th: {line(c, new.day)}; 2019 {y[0]:.4f}, 2020 {y[1]:.4f}; "
            f"P1 {'pass' if c.mean() >= .8 and lo >= .75 else 'FAIL'}; 2018 rows {e.mean():.4f}")

    say("")
    say("E. The misses of 2019-2020 in two parts")
    miss = new[~new.inside & (new.near != "")]
    r, w = miss[miss.rhythm], miss[~miss.rhythm]
    say(f"  misses with a same-count type and usable gaps {len(miss)}: {len(r)} fit on rhythm alone, {len(w)} do not")
    say("  nearest type, fit on rhythm / misses: " + ", ".join(
        f"{t} {int((r.near == t).sum())}/{c}" for t, c in Counter(miss.near).most_common(8)))
    say("  E1 fit on rhythm, fail on duration")
    q = np.exp(r.offset)
    say("    duration over nearest type, percentiles 10/25/50/75/90: " + ", ".join(f"{v:.2f}" for v in np.percentile(q, [10, 25, 50, 75, 90])))
    say(f"    more than 1.5 times longer {np.mean(q > 1.5):.3f}; within 10% {np.mean(np.abs(q - 1) < .1):.3f}; shorter {np.mean(q < 1):.3f}")
    say("    by nearest type, median duration ratio: " + ", ".join(
        f"{t} {c} x{np.exp(r.offset[r.near == t].median()):.2f}" for t, c in Counter(r.near).most_common(6)))
    say("    by unit label: " + ", ".join(f"{u} {c}" for u, c in Counter(r.unit).most_common(6)))
    for u in ("16", "21", "A"):
        x = new[new.unit == u]
        say(f"    unit label {u}: {len(x)} codas on {x.day.nunique()} dates, DSWP19_ files {int(x.file.str.startswith('DSWP19_').sum())}")
    x = r[r.near == "4R1"]
    say(f"    nearest 4R1: {int(x.unit.isin(['21', 'A']).sum())} of {len(x)} from unit labels 21 and A")
    say("  E2 fail on rhythm already")
    say("    by click count: " + ", ".join(f"{n} {c}" for n, c in Counter(int(n) for n in w.NumClicks).most_common()))
    say("    by unit label: " + ", ".join(f"{u} {c}" for u, c in Counter(w.unit).most_common(6)))
    g = w[w.near == "2+3"]
    G = feats(g[ICI[:4]].to_numpy(float), "rhythm")
    form = G.mean(axis=0)
    say(f"    largest group, nearest 2+3: {len(g)} codas on {g.day.nunique()} dates, unit labels " + ", ".join(
        f"{u} {c}" for u, c in Counter(g.unit).most_common(5)))
    say(f"    of the {int(((miss.near == '2+3') & (miss.unit == '16')).sum())} misses of unit label 16 nearest 2+3, "
        f"{int(((r.near == '2+3') & (r.unit == '16')).sum())} fit on rhythm")
    say("    its mean gaps over duration: " + " ".join(f"{v:.3f}" for v in form)
        + f"; every gap longer than the one before {np.mean((np.diff(G, axis=1) > 0).all(axis=1)):.3f}")
    say("    five-click types of the library: " + "; ".join(
        f"{name} " + " ".join(f"{v:.3f}" for v in mu[:4]) for name, mu, _, _ in lib[5]))
    for title, x, col in (("S01 2005-2012, all labels", old, "nClicks"), ("S01 2014-2016, all labels", s[s.Y >= 2014], "nClicks"),
                          ("table 2018", f[f.Year == 2018], "NumClicks"), ("table 2019-2020", new, "NumClicks")):
        x = x[x[col] == 5]
        z = x[(np.abs(feats(x[ICI[:4]].to_numpy(float), "rhythm") - form) < .03).all(axis=1)]
        names = "; labels " + ", ".join(f"{t} {c}" for t, c in Counter(z.CodaType).most_common()) if col == "nClicks" and len(z) else ""
        say(f"    five-click codas with every share within 0.03 of that mean, {title}: {len(z)} of {len(x)}{names}")
    say("  both parts")
    x = new[~new.unit.isin(["16", "21", "A"])]
    say(f"  without 16, 21 and A: {line(x.inside, x.day)}")

    say("")
    say("F. Numbers of posthoc.txt and posthoc2.txt, repeated")
    late = s[s.Y >= 2014]
    noise = old.CodaType.str.contains("NOISE")
    for title, x in (("S01 2005-2012, all labels", old), ("S01 2005-2012, NOISE only", old[noise]),
                     ("S01 2014-2016, all labels", late)):
        say(f"  {title}: {line(cover(lib, x, 'nClicks').inside, x.day)}")
    tempo = cover(build(train, "tempo"), new, "NumClicks", "tempo").inside
    say(f"  2019-2020, rhythm alone {new.rhythm.mean():.4f}, tempo alone {tempo.mean():.4f}")
    x = new[new.unit != "16"]
    say(f"  2019-2020 without unit 16: {line(x.inside, x.day)}")
    rest = [new.inside[new.unit != u].mean() for u in new.unit.unique()]
    say(f"  one unit left out at a time: {min(rest):.4f} to {max(rest):.4f}, {len(rest)} units")
    say("  misses by nearest type, median duration ratio: " + ", ".join(
        f"{t} {c} x{np.exp(miss.offset[miss.near == t].median()):.2f}" for t, c in Counter(miss.near).most_common(6)))

    say("")
    say("G. Units met more than once, 2019-2020")
    for u in ("15", "16"):
        x = new[new.unit == u]
        say(f"  unit {u}: {line(x.inside, x.day)}; rhythm alone {x.rhythm.mean():.4f}; " + ", ".join(
            f"{d} {'/'.join(sorted(set(v.LocName)))} {v.inside.mean():.3f} ({len(v)})" for d, v in x.groupby("day")))
    x = miss[miss.unit == "16"]
    say(f"  unit 16 misses: {len(x)}, fit on rhythm {int(x.rhythm.sum())}, do not {int((~x.rhythm).sum())}")
    for title, units in (("fast in T-2657: 5, 15, 16", ("5", "15", "16")), ("slow in T-2657: 4, K, X", ("4", "K", "X"))):
        x = new[new.unit.isin(units)]
        say(f"  {title}: {line(x.inside, x.day)}; rhythm alone {x.rhythm.mean():.4f}")
    Path(a.out).write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
