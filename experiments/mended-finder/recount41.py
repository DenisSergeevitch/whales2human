"""python3 recount41.py MENDED: the main numbers of the mended reading once more, without a line of count4.py or beside.py"""
import gzip, sys
F = sys.argv[1] + "/"


def rows(name):
    with gzip.open(F + name + ".csv.gz", "rt") as f: head = f.readline().rstrip("\n").split(","); return [dict(zip(head, l.rstrip("\n").split(","))) for l in f]


vote = "BLE SAV WIL HAT VAC".split(); q = [r for r in rows("atlantic-minutes") if float(r["ms"]) >= 26]; v = [r for r in q if r["recording"][:3] in vote]; m = [r for r in q if r["recording"][:3] not in vote]
for t, R in (("places that voted", v), ("Gulf of Maine", m), ("Savannah", [r for r in v if r["recording"].startswith("SAV")])): print(f"found, {t}: version 3 {sum(r['old'] != '' for r in R)}, mended {sum(r['new'] != '' for r in R)} of {len(R)}")
L = [r for r in rows("atlantic-lines") if r["finder"] == "new" and r["recording"][:3] in vote]; asked = [r for r in L if r["answer"] != "-1" or r["side"] != "-1"]; print(f"lines backed: {sum('1' in (r['answer'], r['side']) for r in asked)} of {len(asked)}, not asked {len(L) - len(asked)}")
add = lambda R, k: sum(float(r[k] or 0) for r in R); C = [r for r in rows("atlantic-cleaned") if r["recording"][:3] in vote]; I = rows("islands-cleaned")
for t, R, k in (("loud echoes gone", C, "echo_18"), ("loud straight clicks lost", C, "straight_18"), ("islands, at a line", I, "line_18"), ("islands, 40 ms later", I, "later_18"), ("islands, at neither", I, "neither_18")): print(f"{t}: version 3 {add(R, k + '_old'):.0f}, mended {add(R, k + '_new'):.0f} of {add(R, k):.0f}")
for t in ("atlantic", "islands"): R = [r for r in rows(t + "-recordings") if not r["error"]]; print(f"{t}: {len(R)} recordings, mended {add(R, 'lines_new'):.0f} lines, shaken {add(R, 'shaken_new'):.0f}; version 3 {add(R, 'lines_old'):.0f}, shaken {add(R, 'shaken_old'):.0f}")
