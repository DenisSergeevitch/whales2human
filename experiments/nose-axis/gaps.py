#!/usr/bin/env python3
"""Between two stays of the nose axis: does the tag sit where it sat before or where it sits after? Rules 22 to 25 of plan.md.

  python3 gaps.py S06 [CODAS]     prints every gap and every stay, with the tilt of a calm whale at the surface. Writes gaps.csv
                                  CODAS is the table of S19A. With it, the number of its codas in each gap
Needs NumPy and SciPy. S06 is the folder with the 27 prh files. About half a minute.
"""
import collections
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from axis import between, table  # noqa: E402
from frame import THIRD, put_right, read, tilt, unit  # noqa: E402
from slide import record  # noqa: E402

deg = lambda s: np.degrees(np.arcsin(np.clip(s, -1, 1)))
show = lambda v, f="{:+.0f}": f.format(v) if np.isfinite(v) else "-"


def main(folder, codas=None):
    called = collections.defaultdict(list)
    if codas:
        with open(codas, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if r["TsTo"]:
                    called[r["Tag"]].append(float(r["TsTo"]))
    gaps, stays, same, steep = [], [], 0.0, 0.0
    for path in sorted(Path(folder).glob("sw*prh*.mat")):
        r = record(path)
        tag, s, t = r["tag"], read(r["tag"]), r["t"]
        if not s:
            continue
        on = next(x for x in table("deployments.csv") if x["tag"] == tag)
        depth = np.array([r["p"][i * r["s"]:(i + 1) * r["s"]].mean() for i in range(len(t))])
        calm = (depth < 3) & (np.abs(r["u"]) < 0.15) & np.isfinite(r["G"]).all(axis=1) & (t >= float(on["on_whale_s"])) & (t <= float(on["off_whale_s"]))
        d = loadmat(path, variable_names=["A", "M", "Aw", "Mw", "pitch", "roll", "head", "fs"])
        low, high = tilt(d, tag)
        whole = np.asarray(put_right(d, tag, every=True)["pitch"], float).ravel()
        at = np.arange(len(low)) / r["fs"]
        for a, b, C in s:
            k = (at >= a) & (at < b) & np.isfinite(low)
            miss = np.maximum(np.abs(low[k] - np.degrees(whole[k])), np.abs(low[k] - high[k]))
            same, steep = max(same, float(np.nanmax(miss[np.abs(low[k]) < 80]))), max(steep, float(np.nanmax(miss)))
            k = calm & (t >= a) & (t < b)
            x = deg(r["G"][k] @ C[0])
            stays.append(dict(tag=tag, start=a, end=b, calm=int(k.sum()), level=float(np.mean(np.abs(x) <= 10)) if len(x) else np.nan, middle=float(np.median(x)) if len(x) else np.nan))
        for (_, a, C), (b, _, D) in zip(s, s[1:]):
            k, z = calm & (t >= a) & (t < b), calm & (t >= max(a, b - 180)) & (t < b)
            x, y = deg(r["G"][k] @ C[0]), deg(r["G"][k] @ D[0])
            holds = (np.minimum(x, y) <= 10) & (np.maximum(x, y) >= -10)
            last = (at >= b - 3) & (at < b)
            up = unit(np.asarray(d["A"], float)[last])
            p = r["p"][(np.arange(len(r["p"])) / r["fs"] >= a) & (np.arange(len(r["p"])) / r["fs"] < b)]
            gaps.append(dict(tag=tag, from_s=round(a), to_s=round(b), minutes=round((b - a) / 60), deepest_m=round(float(p.max())), apart=round(between(C[0], D[0])),
                             calm_blocks=int(k.sum()), holds_level=round(float(holds.mean()), 2) if len(holds) else "",
                             before=round(float(np.median(x))) if len(x) else "", after=round(float(np.median(y))) if len(y) else "",
                             late_blocks=int(z.sum()), late_before=round(float(np.median(deg(r["G"][z] @ C[0])))) if z.any() else "", late_after=round(float(np.median(deg(r["G"][z] @ D[0])))) if z.any() else "",
                             dive_before=round(float(np.median(deg(up @ C[0])))), dive_after=round(float(np.median(deg(up @ D[0])))),
                             **({"codas": sum(a <= c < b for c in called["sw" + tag[5:]])} if codas else {})))
    print(f"within the stays both readings equal the pitch of put_right(every=True): largest difference {same:.3f} degrees, {steep:.2f} within 10 degrees of straight up or down")
    print(f"\n{len(gaps)} gaps on {len({g['tag'] for g in gaps})} tags, {sum(g['to_s'] - g['from_s'] for g in gaps) / 3600:.1f} hours")
    print("tag        from_s   to_s  min  deepest  noses  calm    holds   tilt when calm   the last 3 min   3 s before the dive" + ("   codas" if codas else ""))
    print("                                 m      apart  blocks  level   before after     before after     before after")
    for g in gaps:
        print(f"{g['tag']} {g['from_s']:7d} {g['to_s']:6d} {g['minutes']:4d} {g['deepest_m']:7d} {g['apart']:7d} {g['calm_blocks']:7d} {g['holds_level'] if g['holds_level'] == '' else format(g['holds_level'], '.0%'):>7}   "
              + "  ".join(f"{'-' if v == '' else format(v, '+d'):>5} {'-' if w == '' else format(w, '+d'):>5}     " for v, w in ((g["before"], g["after"]), (g["late_before"], g["late_after"]), (g["dive_before"], g["dive_after"]))) + (f"{g['codas']:4d}" if codas else ""))
    some = [g for g in gaps if g["calm_blocks"] >= 12]
    share = sorted(g["holds_level"] for g in some)
    third = [g for g in gaps if g["calm_blocks"] < 12 or g["holds_level"] < 0.5]
    print(f"\nrule 23: the two readings, 10 degrees wider on each side, hold the level in {np.median(share):.0%} of the calm blocks of the middle gap ({len(some)} gaps with 12 or more), and in {np.average([g['holds_level'] for g in some], weights=[g['calm_blocks'] for g in some]):.0%} of all")
    inside = [x for x in stays if x["calm"] >= 12]
    print(f"         inside the stays the one reading is within 10 degrees of level in {np.median([x['level'] for x in inside]):.0%} of the middle stay ({len(inside)} stays)")
    print("         no tilt, less than half or fewer than 12 calm blocks: " + (", ".join(f"{g['tag']} {g['from_s']} to {g['to_s']} s" for g in third) or "none")
          + ("" if {(g["tag"], float(g["from_s"])) for g in third} == {(a, float(round(b))) for a, b in THIRD} else "   THIS IS NOT THE LIST IN frame.py"))
    late = [g for g in gaps if g["late_blocks"]]
    print(f"rule 24: in the last three minutes the stay after is nearer to level in {sum(abs(g['late_after']) < abs(g['late_before']) for g in late)} of {len(late)} gaps, the stay before in {sum(abs(g['late_after']) > abs(g['late_before']) for g in late)}")
    down = [g for g in gaps if g not in third]
    print(f"         3 s before the dive both readings are 5 degrees or more down in {sum(max(g['dive_before'], g['dive_after']) <= -5 for g in down)} of {len(down)} gaps that keep a tilt")
    print("rule 25: a calm whale points 10 degrees or more off level with the nose of these stays: " + (", ".join(f"{x['tag']} from {x['start']:.0f} s ({x['middle']:+.0f}, {x['calm']} blocks)" for x in inside if abs(x["middle"]) >= 10) or "none"))
    if codas:
        print(f"codas in the gaps: {sum(g['codas'] for g in gaps)} of {sum(len(called['sw' + x[5:]]) for x in {y['tag'] for y in stays})} on the tags with a stay")
    print("\nevery stay: tag, from, to, calm blocks, within 10 degrees of level, middle tilt")
    for x in stays:
        print(f"  {x['tag']} {x['start']:7.0f} {x['end']:7.0f} {x['calm']:6d} {show(x['level'], '{:.0%}'):>6} {show(x['middle']):>5}")
    with open(HERE / "gaps.csv", "w", newline="") as f:
        w = csv.DictWriter(f, gaps[0], lineterminator="\n")
        w.writeheader()
        w.writerows(gaps)


if __name__ == "__main__":
    if len(sys.argv) < 2 or "--help" in sys.argv or "-h" in sys.argv:
        sys.exit(print(__doc__))
    main(*sys.argv[1:3])
