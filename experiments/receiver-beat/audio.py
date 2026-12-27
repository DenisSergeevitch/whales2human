"""Paired Blake interval. Change only peak spacing, leaving each history cone fixed."""
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources
from directions import C3, FS, MS, cones, load_clicks, thin
from recordings import recording, selected
from score import write


def peaks(x, unit, width):
    # Reconstruct listen.one and tables.every_click at the released precisions.
    import lander
    with (sources.TABLES / "recorders.csv").open() as f:
        dev, = (r for r in csv.DictReader(f) if r["recorder"] == unit)
    if dev["corner"] != "3" or dev.get("swapped") == "yes":
        raise ValueError("Check geometry")
    arms = np.array([float(dev[k])/100 for k in ("x_cm", "y_cm", "up_cm")])
    mat = (lander.VERT[[1,3,0]] - lander.VERT[2]) / arms[:,None]
    raw, _ = lander.detect(x, mind=width*MS)
    d = lander.usable(raw).astype("f4")
    t = np.rint(d[:,0].astype(float)*FS).astype(int)
    v = (d[:,2:5].astype(float) @ mat.T).round(3)
    norm = np.linalg.norm(v, axis=1)
    good = ((d[:,1].round(1) > 11.8) & (d[:,7].round(2) > .40) &
            (d[:,8].round(2) < 4.60) & (.88 < norm) & (norm < 1.12))
    return t, t[good], v[good]/norm[good,None]


def track(detection, shift, h, cone):
    _, t, v = detection
    t = t - shift
    times = t[(t >= h-30*FS) & (t < h+13*FS) & (v @ cone.centre > C3)]
    return times[thin(times)]


def compare(r, table, x, original, changed):
    h, shift = int(r["h"])*FS, int(r["shift"])*FS
    a, b, p = (int(r[k]) for k in ("a","b","p"))
    raw = table.window(shift+h-30*FS, shift+h+13*FS)
    group = cones(raw._replace(t=raw.t-shift), h, Counter())
    A, B = (group[int(r[k])] for k in ("A","B"))
    if (A.seed != int(r["aseed"]) or B.seed != int(r["seed"]) or
            a not in A.marks.t or b not in B.marks.t):
        raise ValueError("Wrong histories")
    out = {k:r[k] for k in ("unit","stamp","shift","h","anchor","b","p","arow","a","y",
                             "linked","first","residual","both","wa","projected_close","reverse")}
    baseline = [track(original, shift, h, c) for c in (A,B)]
    same = all(np.array_equal(s,c.marks.t) for s,c in zip(baseline,(A,B)))
    out.update(same=int(same), anchor2=0, A2=0, gained=0, close=0, early=0, late=0,
               new_times="", full_scale=int(np.max(np.abs(x[:,shift+a-160:shift+a+161])) >= .999))
    if same:
        u, t = (track(changed, shift, h, c) for c in (A,B))
        new = t[(t > b) & (5*(t-b) < 8*p)]
        out.update(anchor2=int(b in t), A2=int(np.any(abs(u-a) <= 2*MS)))
        if b in t:
            out.update(gained=int(len(new)>0), new_times=" ".join(map(str,new)))
            for key, off in (("close",0),("early",-100),("late",100)):
                out[key] = int(np.any(abs(new-a-off*MS) <= 8*MS))
    return out


def summarize(rows):
    print("group n reproduced anchor2 A2 gained close early late first gained+first "
          "close+first close+A2 close+y full_scale")
    for key in ["all"] + sorted({r["unit"] for r in rows}) + sorted({r["stamp"][:8] for r in rows}):
        g = [r for r in rows if key in ("all",r["unit"],r["stamp"][:8])]
        def count(*fields):
            return sum(all(int(r[f]) for f in fields) for r in g)
        print(key, len(g), *(count(k) for k in
              ("same","anchor2","A2","gained","close","early","late","first")),
              count("gained","first"),count("close","first"),count("close","A2"),
              count("close","y"),count("full_scale"))
    print("unit stamp anchor B_new_minus_A_samples A2 first both wa projected_close y full_scale")
    for r in rows:
        if r["close"]:
            delta = min((int(t)-int(r["a"]) for t in r["new_times"].split()), key=abs)
            print(r["unit"],r["stamp"],r["anchor"],delta,r["A2"],r["first"],r["both"],
                  r["wa"],r["projected_close"],r["y"],r["full_scale"])


def main(folder):
    sources.verify(folder)
    sys.path.insert(0, str(sources.HERE.parent / "adeon"))
    cases = selected(folder)
    rows, exact, total = [], 0, 0
    for unit in sources.UNITS[:2]:
        stamps = [g[0]["stamp"] for _,g in cases.values() if g[0]["unit"] == unit]
        table = load_clicks(folder / (unit + ".parquet"), stamps)
        for i, (name, (digest, group)) in enumerate(cases.items(), 1):
            if group[0]["unit"] != unit:
                continue
            path = recording(folder, name, digest)
            sound, fs = sf.read(path, dtype="float32", always_2d=True)
            if fs != FS or sound.shape[1] != 4:
                raise ValueError("Wrong channels or rate")
            x = sound.T
            original = peaks(x, unit, 8)
            published = table[group[0]["stamp"]]
            exact += int(np.array_equal(original[0], published.t))
            total += len(original[0])
            changed = peaks(x, unit, 2)
            rows.extend(compare(r, published, x, original, changed) for r in group)
            if i%10 == 0 or i == len(cases):
                print("processed", i, "of", len(cases), "recordings", file=sys.stderr)
    print("all usable times identical", exact, "of", len(cases), "views, original peaks", total)
    write(folder / "audio.csv", rows)
    summarize(rows)


if __name__ == "__main__":
    main(sources.external(sys.argv[1]))
