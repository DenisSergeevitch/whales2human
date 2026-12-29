"""Second program for plan.md: own reading of both tables, own weights, own shuffles.

Imports none of the three score.py files. Needs NumPy.
    python3 experiments/tempo-class/check.py S01.csv S19A.csv
"""
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

T975 = {11: 2.2010, 12: 2.1788, 13: 2.1604}  # t quantiles for 12, 13 and 14 days
CLASSES = ["mean_middle", "lower_middle", "upper_middle", "click_count", "listed_type", "listed_5R_as_one"]


def number(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if np.isfinite(v) else None


def read(path, s01):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            n, t, who = number(r["nClicks"]), number(r["TsTo"]), r["Whale"].strip()
            tag = re.match(r"sw\d+[a-z]?", (r["REC"] if s01 else r["Tag"]).strip().lower())
            if not n or n < 3 or t is None or not tag or who.lower() in ("", "na", "#n/a"):
                continue
            gaps = [number(r.get(f"ICI{k}")) for k in range(1, int(n))]
            if any(g is None or g < 0.015 for g in gaps):
                continue
            tag = tag.group()
            rows.append(dict(tag=tag, day=re.match(r"sw\d+", tag).group(), t=t, who=who, gaps=np.array(gaps),
                             ep=r["REC"].strip() if s01 else (tag, r["Bout"].strip()), rec=r["REC"].strip(),
                             type=r.get("guy_coda_type", "").strip()))
    return rows


def alike(a, b):
    return len(a["gaps"]) == len(b["gaps"]) and np.abs(a["gaps"] - b["gaps"]).max() <= 0.002


def keep_first(rows, key, other_tag=False):
    """Drop a row alike to an earlier kept row with the same `key`, if asked only one on another tag."""
    kept, seen = [], defaultdict(list)
    for r in rows:
        k = (r[key], len(r["gaps"]))
        if not any(alike(r, q) and (not other_tag or q["tag"] != r["tag"]) for q in seen[k]):
            seen[k].append(r)
            kept.append(r)
    return kept


def drop_both(rows):
    by = defaultdict(list)
    for r in rows:
        by[r["day"], len(r["gaps"])].append(r)
    return [r for r in rows if not any(q["tag"] != r["tag"] and alike(r, q) for q in by[r["day"], len(r["gaps"])])]


def classes(rows, name):
    out = []
    for r in rows:
        s, n = np.sort(r["gaps"]), len(r["gaps"])
        mid = {"mean_middle": (s[(n - 1) // 2] + s[n // 2]) / 2, "lower_middle": s[(n - 1) // 2],
               "upper_middle": s[n // 2]}.get(name)
        if mid is not None:
            out.append((n, *(r["gaps"] / mid > 1.5)))
        elif name == "click_count":
            out.append(n)
        else:
            out.append("5R" if name != "listed_type" and re.fullmatch("5R[123]", r["type"]) else r["type"] or f"none {n}")
    return out


def codes(values):
    return np.unique([str(v) for v in values], return_inverse=True)[1]


def pairs(rows, near, far, group, four_scales=False):
    """i, j and weight, so that the step is the weighted sum of |z_i - z_j|. Also the calls of each day.

    A call counts if it has a near and a far voice, and one over 15 s away. Only calls of one `group` are
    compared. With four_scales it also needs a call in another episode of the day and one on another day.
    """
    t, end = np.array([r["t"] for r in rows]), np.array([r["t"] + r["gaps"].sum() for r in rows])
    who, ep, day = (codes([r[k] for r in rows]) for k in ("who", "ep", "day"))
    I, J, Q, calls = [], [], [], Counter()
    for i, r in enumerate(rows):
        dt = t[i] - t
        other = (ep == ep[i]) & (who != who[i]) & (group == group[i])
        A, B = (np.flatnonzero(other & w(dt, t[i] >= end)) for w in (near, far))
        if not len(A) or not len(B) or not (other & (abs(dt) > 15)).any():
            continue
        if four_scales:
            same, today = group == group[i], day == day[i]
            if not (same & today & (ep != ep[i])).any() or not (same & ~today).any():
                continue
        calls[r["day"]] += 1
        I += [i] * (len(A) + len(B))
        J += [*A, *B]
        Q += [-1 / len(A)] * len(A) + [1 / len(B)] * len(B)
    return np.array(I), np.array(J), np.array(Q), calls


def wider(z, rows, P, group):
    """Step from the episode to the rest of the day, and share of the first step in the whole."""
    I, J, Q, calls = P
    ep, day = (codes([r[k] for r in rows]) for k in ("ep", "day"))
    far, dist, by = Q > 0, abs(Q) * abs(z[I] - z[J]), defaultdict(list)
    near5, far15 = np.bincount(I, dist * ~far, len(z)), np.bincount(I, dist * far, len(z))
    for i in np.unique(I):
        d, same, today = abs(z - z[i]), group == group[i], day == day[i]
        by[day[i]].append((near5[i], far15[i], d[same & today & (ep != ep[i])].mean(), d[same & ~today].mean()))
    m, e, d, o = np.mean([np.mean(v, 0) for v in by.values()], 0)
    return d - e, (e - m) / (o - m)


def day_steps(z, rows, P):
    I, J, Q, calls = P
    days = sorted(calls)
    code = {d: k for k, d in enumerate(days)}
    s = np.bincount([code[rows[i]["day"]] for i in I], Q * abs(z[I] - z[J]), len(days))
    return s / [calls[d] for d in days]


def shuffled(z, rows, P, group, rng, draws=999):
    I, J, Q, calls = P
    w = Q / np.array([calls[rows[i]["day"]] for i in I]) / len(calls)
    g = codes([(r["ep"], r["who"], k) for r, k in zip(rows, group)])
    home, out = np.argsort(g, kind="stable"), []
    for _ in range(draws):
        y = np.empty_like(z)
        y[home] = z[np.lexsort((rng.random(len(z)), g))]
        out.append(w @ abs(y[I] - y[J]))
    return np.array(out)


def saved(path):
    """(class, part, row) -> step, days above 0, days, calls, and for T-1866 step to the day and share."""
    out, name, part = {}, None, 0
    for line in path.read_text().splitlines():
        if re.match(r"[123]\. ", line):
            part = int(line[0])
        elif re.match(r"\w+: ", line):
            name = line.split(":")[0]
        elif part == 1 and line.count("|") == 4 and " of " in line:
            key, table = line.split("|")[0].split()
            out[key, 1, table] = [int(n) for n in re.findall(r"\d+", line.split("|", 1)[1])]
        elif part > 1 and (m := re.match(r"  (.+?) +([+-]\d\.\d+) \[.*? (\d+)/(\d+) .*calls (\d+)", line)):
            key = " ".join(m[1].split())
            more = re.search(r"episode ([+-][\d.]+) .* moment ([\d.-]+)", line)
            out[name, part, key] = [float(m[2]), int(m[3]), int(m[4]), int(m[5]), *map(float, more.groups() if more else ())]
    return out


def name_types(raw01, raw19):
    """Give a call of S01 the type of the closest call of S19A on its tag, all gaps within 2 ms."""
    look = defaultdict(list)
    for r in raw19:
        look[r["tag"], len(r["gaps"])].append(r)
    for r in raw01:
        near = [(np.abs(q["gaps"] - r["gaps"]).max(), k) for k, q in enumerate(look[r["tag"], len(r["gaps"])])]
        best = min(near, default=(1, 0))
        r["type"] = look[r["tag"], len(r["gaps"])][best[1]]["type"] if best[0] <= 0.002 else ""


def main():
    s01_path, s19a_path = map(Path, sys.argv[1:3])
    old = saved(Path(__file__).with_name("output.txt"))
    raw19, raw01 = read(s19a_path, False), read(s01_path, True)
    name_types(raw01, raw19)

    far, wide = (lambda d, over: abs(d) > 15), (lambda d, over: (d > 5) & (d <= 15))
    five, late = (lambda d, over: (d > 0) & (d <= 5)), (lambda d, over: (d > 1) & (d <= 5))
    ended = lambda d, over: (d > 0) & (d <= 5) & over  # the earlier call is over
    windows = {"W_0_5": (five, far), "W_5_10": (lambda d, over: (d > 5) & (d <= 10), far),
               "W_10_15": (lambda d, over: (d > 10) & (d <= 15), far), "W_5_15": (wide, far), "W_1_5": (late, far),
               "W_0_5_postend": (ended, far), "step_imm": (five, wide), "step_imm_1_5": (late, wide),
               "step_imm_postend": (ended, wide)}
    s01, s19a = keep_first(raw01, "rec"), keep_first(raw19, "tag")
    once = keep_first(s01, "day", other_tag=True)
    sets = [(2, "S01", once), (2, "S19A", keep_first(s19a, "day", other_tag=True)), (3, "S01", s01),
            (3, "S01 no tag copies", once), (3, "S19A", drop_both(raw19)), (3, "S01 pairs of one class", s01)]
    rng, bad = np.random.default_rng(1), 0
    print("class            study  table and contrast          step   t interval over days    own p  days  calls")
    for part, table, rows in sets:
        x, one = np.log([r["gaps"].mean() for r in rows]), table.endswith("one class")
        for key, (near, away) in windows.items() if part == 2 else [("5 s", (five, far))]:
            P = None
            for name in CLASSES:
                c = codes(classes(rows, name))
                group = c if one else np.zeros(len(rows), int)
                if one or P is None:
                    P = pairs(rows, near, away, group, four_scales=part == 3)
                z = x if one else x - (np.bincount(c, x) / np.bincount(c))[c]
                d = day_steps(z, rows, P)
                s, half = d.mean(), T975[len(d) - 1] * d.std(ddof=1) / len(d) ** 0.5
                null = shuffled(z, rows, P, group, rng)
                mid = null.mean() if part == 2 else 0
                p = (1 + (abs(null - mid) >= abs(s - mid) - 1e-12).sum()) / 1000
                label = f"{table} {key}" if part == 2 else table
                new, tail = [s, int((d > 0).sum()), len(d), sum(P[3].values())], ""
                if part == 3:
                    new += wider(z, rows, P, group)
                    tail = f"  episode {new[4]:+.5f} share {new[5]:.3f}"
                o = old[name, part, label]
                ok = len(o) == len(new) and new[1:4] == o[1:4] and all(
                    abs(a - b) <= tol for a, b, tol in zip(new[:1] + new[4:], o[:1] + o[4:], (2e-5, 2e-5, 6e-4)))
                bad += not ok
                print(f"{name:16s} {'T-2068' if part == 2 else 'T-1866'} {label:22s} {s:+.5f} [{s - half:+.5f}, {s + half:+.5f}]  "
                      f"{p:.3f}  {new[1]}/{len(d)}  {new[3]}{tail}  {'agrees' if ok else 'DIFFERS ' + str(o)}")
    print("\n1+1+3 and 5R rows in the class with most 5R rows, then in the class with most 1+1+3 rows")
    for part, table, rows in sets[:2]:
        for name in CLASSES:
            by = defaultdict(Counter)
            for r, k in zip(rows, classes(rows, name)):
                by[k]["5R" if re.fullmatch("5R[123]", r["type"]) else r["type"]] += 1
            every = sum(by.values(), Counter())
            new = [len(rows), every[""]]
            for t in ("5R", "1+1+3"):
                top = max(by.values(), key=lambda q: q[t])
                new += [top["1+1+3"], every["1+1+3"], top["5R"], every["5R"]]
            ok = new == old[name, 1, table]
            bad += not ok
            print(f"{name:16s} {table:5s} {new[2]} and {new[4]}, {new[6]} and {new[8]}  {'agrees' if ok else 'DIFFERS'}")
    print("\nALL AGREE" if not bad else f"\n{bad} DIFFER")
    return bad > 0


if __name__ == "__main__":
    sys.exit(main())
