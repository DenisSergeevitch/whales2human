"""Retrospective decomposition of G, after the primary forecast failed. See diagnostic.md."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources
from directions import C3, C6, FS, MS, cones, load_clicks
from issues import GATE
from score import MODELS, blocks, bootstrap, fit, monday, write


def tag(r, raw, centre):
    due = r["b"] + r["p"] + r["shift"]*FS
    for name, shift in (("early_", -100), ("late_", 100), ("", 0)):
        at = due + shift*MS
        x = raw.window(at-GATE, at+GATE+1)
        dot = x.u @ centre
        close = dot > C6
        r[name+"near"] = int(close.any())
        r[name+"rest"] = int((~close).any())
    r["inside"] = int((dot > C3).any())
    r["thinned"] = int(((dot > C3) & x.quality & x.fit).any())
    if max(r["near"],r["rest"]) != r["G"] or r["C"] > r["rest"]:
        raise ValueError("Check partition")


def annotated(folder):
    tables, index = {}, defaultdict(lambda: defaultdict(list))
    for name in ("train","test","audit"):
        with (folder / (name+".csv")).open() as f:
            tables[name] = list(csv.DictReader(f))
        for r in tables[name]:
            for k in ("b","p","shift","C","G","y","B","seed","h"):
                r[k] = int(r[k])
            index[r["unit"]][r["stamp"],r["h"],r["shift"]].append(r)
    for unit, groups in index.items():
        marks = load_clicks(folder / (unit+".parquet"), {k[0] for k in groups})
        for (stamp,h,shift), rows in groups.items():
            raw = marks[stamp]
            frozen = cones(raw, (h+shift)*FS, Counter())
            for r in rows:
                B = frozen[r["B"]]
                if B.seed != r["seed"]:
                    raise ValueError("Seed mismatch")
                tag(r, raw, B.centre)
    for name, rows in tables.items():
        write(folder / (name+"-diagnostic.csv"), rows)
    return tables


def compare(train, test):
    days = np.array([r["stamp"][:8] for r in test])
    units = np.array([r["unit"][:3] for r in test])
    weeks = np.array([monday(k) for k in days])
    top = min(set(weeks), key=lambda k: (-sum(weeks==k), k))
    print("busiest week", top, "n", sum(weeks==top))
    y = np.array([r["y"] for r in test])
    loss = {}
    print("model Brier gain interval_lo interval_hi equal_date omit_week BLE SAV WIL last_slope")

    def report(label, base, key, slope):
        d = loss[base]-loss[key]
        lo,hi = bootstrap(blocks(weeks,d))
        daily = np.mean([x.mean() for x in blocks(days,d).values()])
        print(label, f"{loss[key].mean():.9f}", f"{d.mean():+.9f}", f"{lo:+.9f}", f"{hi:+.9f}",
              f"{daily:+.9f}", f"{d[weeks!=top].mean():+.9f}",
              *(f"{x.mean():+.9f}" for x in blocks(units,d).values()),
              "-" if slope is None else f"{slope:+.7f}")

    for fields in ("", "C", "G", "near", "rest", "near rest", "near rest C",
                   "early_near","late_near","early_rest","late_rest"):
        key = fields.replace(" ","+") or "H"
        p, slope = fit(train, test, MODELS["H"] + fields.split())
        loss[key] = (y-p)**2
        report(key,"H",key,slope)
        if key == "near+rest+C":
            report("add_C","near+rest",key,slope)
    report("replace_rest_with_G","rest","G",None)


def rates(parts):
    print("split near rest n y C inside thinned dates views")
    for name, rows in parts.items():
        for pair in ((0,0),(0,1),(1,0),(1,1)):
            a = [r for r in rows if (r["near"],r["rest"]) == pair]
            print(name,*pair,len(a),*(sum(r[k] for r in a) for k in ("y","C","inside","thinned")),
                  len({r["stamp"][:8] for r in a}),len({(r["unit"],r["stamp"]) for r in a}))
    print("linked B only, required_anchor near rest n first before after")
    for require in (0,1):
        for near in (0,1):
            for rest in (0,1,"all"):
                a = [r for r in parts["audit"] if int(r["linked"]) and
                     int(r["anchor_seen"]) >= require and r["near"]==near and rest in (r["rest"],"all")]
                print(require,near,rest,len(a),*(sum(int(r[k]) for r in a)
                                                 for k in ("first","before","after")))


if __name__ == "__main__":
    folder = sources.external(sys.argv[1])
    sources.verify(folder)
    parts = annotated(folder)
    compare(parts["train"],parts["test"])
    rates(parts)
