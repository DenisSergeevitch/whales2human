#!/usr/bin/env python3
"""Small tables for a replay without sound.   python3 export.py DATA A.csv B.csv OUT"""
import gzip, io, pathlib, sys
exec(open(pathlib.Path(__file__).parent / "attack.py").read().split('sets("as counted")')[0])
out = pathlib.Path(sys.argv[4]); END = "" if MEND == "none" else "-mended"; names = "way15 way15to36 lines6 lines6to12 low_rising loud3 clicks3to15 noise3".split()
def save(name, head, rows):
    b = io.BytesIO()
    with gzip.GzipFile(fileobj=b, mode="wb", mtime=0) as g: g.write(("\n".join([",".join(head)] + [",".join(map(str, r)) for r in rows]) + "\n").encode())
    (out / name).write_bytes(b.getvalue()); print(name, len(rows), len(b.getvalue()))
r5 = lambda v: [round(float(x), 5) for x in v]
save(f"pool-moments{END}.csv.gz", "block place clock marked ascent after lines".split() + names, [[P["block"][i], P["place"][i], round(float(P["clock"][i]), 1), int(P["marked"][i]), int(P["up"][i]), round(float(P["y"][i]), 5), P["n"][i], *r5(P["x"][i])] for i in range(len(P["y"]))])
save(f"call-moments{END}.csv.gz", "kind number place clock ascent after lines".split() + names, [[q["kind"], q["i"], q["place"], round(q["clock"], 1), int(q["up"]), round(q["y"], 5), q["n"], *r5(q["x"])] for q in ALL])
