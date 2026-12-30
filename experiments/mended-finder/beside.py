"""python3 beside.py VERSION4 MENDED: version 3, version 4 and the mended version 4 side by side, every step, both regions, every place.

VERSION4 is ../echo-version-4/new, MENDED the tables of read41.py. Nothing here is a verdict: the mends were made after a look at this sound.
Ranges hold 95 of 100 in 10,000 draws of days, as in count4.py, whose functions do the sums.
"""
import contextlib, io, sys
sys.path.insert(0, "../echo-version-4"); import count4 as c
import numpy as np

A, B = sys.argv[1:3]; n = c.num; key = lambda r: tuple(r[k] for k in ("recording", "whale", "mid", "piece") if k in r)


def pair(name):
    """Rows of both readings side by side: old as in the first, new = version 4, mended"""
    a, b = c.table(A, name), {key(r): r for r in c.table(B, name)}; o = []
    for r in a:
        q = b.pop(key(r), None)
        if q is None: print("  only in the first reading:", key(r)); continue
        o.append(dict(r, **{"m:" + k: v for k, v in q.items()}))
    for k in b: print("  only in the second reading:", k)
    return o


def row(name, R, old, v4, new, a, b=None):
    """a: cases in the first reading, b: cases in the second (the same, if None)"""
    U = c.Units(R, old, v4, new, a, b or a); f = [c.ratio(0, 3), c.ratio(1, 3), c.ratio(2, 4)]; s = [U.get(q) for q in f]
    print(f"  {name:52s} of {U.all[3]:6.0f}" + (f" / {U.all[4]:6.0f}" if b else "") + ": " + ", ".join(f"{k} {U.all[i]:.0f} = {s[i][0]:.1f}" for i, k in enumerate(("version 3", "version 4", "mended"))) + f" | mended less version 4 {c.say(U.get(c.less(f[2], f[1])), True)}, less version 3 {c.say(U.get(c.less(f[2], f[0])), True)}")


one = lambda r: 1.; hit = lambda k: lambda r: float(bool(r[k])); get = lambda k: lambda r: n(r, k)
M = [r for r in pair("atlantic-minutes.csv.gz") if float(r["ms"]) >= c.EARLY]; V = [r for r in M if c.place(r) in c.VOTE]
moved = sum(bool(r["old"]) != bool(r["m:old"]) for r in M); print(f"1 FIND, US Atlantic: minutes of a known whale with a line. Version 3 differs between the two readings in {moved} minutes")
for t, R in (("places that voted", V), ("  faint, middle under 21 dB", [r for r in V if r["level"] and float(r["level"]) < c.FAINT]), ("  several whales at once", [r for r in V if int(r["whales"]) > 1]), ("Gulf of Maine", [r for r in M if c.place(r) not in c.VOTE]), *((p, [r for r in M if c.place(r) == p]) for p in sorted({c.place(r) for r in M}))): row(t, R, hit("old"), hit("new"), hit("m:new"), one)
row("a line 40 ms later (chance), places that voted", V, hit("old_aside"), hit("new_aside"), hit("m:new_aside"), one)
print("\n  lines that four microphones back, of those that can be asked"); L = {"version 3": [r for r in c.table(A, "atlantic-lines.csv.gz") if r["finder"] == "old"], "version 4": [r for r in c.table(A, "atlantic-lines.csv.gz") if r["finder"] == "new"], "mended": [r for r in c.table(B, "atlantic-lines.csv.gz") if r["finder"] == "new"]}
for t, keep in (("places that voted", lambda p: p in c.VOTE), ("Gulf of Maine", lambda p: p not in c.VOTE)):
    for k, R in L.items(): R = [r for r in R if keep(c.place(r))]; U = c.Units([r for r in R if c.backed(r) != "-1"], lambda r: float(c.backed(r) == "1"), one); print(f"  {t}, {k}: {U.all[0]:.0f} of {U.all[1]:.0f} = {c.say(U.get(c.ratio(0, 1)))}; {len(R) - U.all[1]:.0f} cannot be asked")
print("\n  made as reliable as version 3 (count4.py)")
for k, F in (("version 4", A), ("mended", B)): m = [r for r in c.table(F, "atlantic-minutes.csv.gz") if float(r["ms"]) >= c.EARLY and c.place(r) in c.VOTE]; print("  " + k + ":", end=""); c.equal(m, [r for r in c.table(F, "atlantic-lines.csv.gz") if c.place(r) in c.VOTE])

print("\n1 FIND, both regions: lines, and lines in shaken sound, all false. The first reading shook by 20 ms, the second by 40 ms, also for version 3")
for region in ("atlantic", "islands"):
    R = [r for r in pair(region + "-recordings.csv.gz") if not r["error"]]; G = c.group(R, lambda r: r["place"])
    for p, q in ((region, R), *(sorted(G.items()) if region == "islands" else ())): s = [sum(n(r, k) for r in q) for k in ("lines_old", "shaken_old", "m:shaken_old", "lines_new", "shaken_new", "m:lines_new", "m:shaken_new", "doubted", "m:doubted")]; print(f"  {p:12s} {len(q):3d} recordings: version 3 {s[0]:.0f} lines, false {s[1]:.0f} by 20 ms, {s[2]:.0f} by 40; version 4 {s[3]:.0f}, false {s[4]:.0f} by 20 ms; mended {s[5]:.0f}, false {s[6]:.0f} by 40 ms; pieces switched off {s[7]:.0f}, {s[8]:.0f}")

seen = {r["recording"] for r in c.table(".", "practised_islands.csv")}; print("\n  islands: recordings on which the mends were chosen, and the others. More lines less false ones, mended against version 4 would mix two ways of shaking, so against version 3 by 40 ms")
for t, R in (("chosen on these", [r for r in pair("islands-recordings.csv.gz") if not r["error"] and r["recording"] in seen]), ("never looked at", [r for r in pair("islands-recordings.csv.gz") if not r["error"] and r["recording"] not in seen])):
    U = c.Units(R, get("lines_new"), get("m:lines_new"), get("m:shaken_new"), get("lines_old"), get("m:shaken_old")); print(f"  {t}, {len(R)} recordings: version 3 {U.all[3]:.0f} lines, version 4 {U.all[0]:.0f}, mended {U.all[1]:.0f}, false {U.all[2]:.0f} = {c.say(U.get(c.ratio(2, 1)))} of 100, of version 3 {c.say(U.get(c.ratio(4, 3)))}; mended against version 4, of 100 lines: {c.say(U.get(lambda x: 100 * (x[1] - x[0]) / np.maximum(x[0], 1e-9)), True)}")

for region, T, votes in (("US Atlantic", pair("atlantic-cleaned.csv.gz"), True), ("islands", pair("islands-cleaned.csv.gz"), False)):
    print(f"\n2 TAKE OUT, {region}, {len({r['recording'] for r in T})} recordings"); W = [r for r in T if c.place(r) in c.VOTE] if votes else T; names = {r["recording"]: r["place"] for r in c.table(A, "islands-recordings.csv.gz")}
    kinds = (("echo", "echoes gone"), ("straight", "straight clicks lost"), ("aside", "sounds 31 ms behind an echo lost"), ("rest", "sounds the judge does not know lost")) if votes else (("line", "at a line of version 3 or the new one, gone"), ("later", "at a line 40 ms later (chance)"), ("neither", "at neither, lost"), ("faint", "all sounds, gone"))
    for k, t in kinds:
        for x, b in ((18, "18 dB up"), (14, "14 to 18 dB"), (10, "10 to 14 dB")):
            if votes or (k == "faint") == (x < 18): row(f"{t}, {b}", W, *(get(f"{k}_{x}{v}") for v in ("_old", "_new")), get(f"m:{k}_{x}_new"), get(f"{k}_{x}"), get(f"m:{k}_{x}"))
    for a in ("in", "any"):
        for b in ("loud", "faint"): k = f"laid_{a}_{b}"; row(f"strange {b} clicks laid {'at echoes' if a == 'in' else 'anywhere'}, lost", W, get(k + "_old"), get(k + "_new"), get(f"m:{k}_new"), get(k), get("m:" + k))
    g = c.group(T, c.place if votes else lambda r: names[r["recording"]]); k = "echo_18" if votes else "line_18"
    for p, R in sorted(g.items()): row(f"{p}: {'echoes' if votes else 'at a line'}, 18 dB up, gone", R, get(k + "_old"), get(k + "_new"), get(f"m:{k}_new"), get(k), get("m:" + k))
    if not votes: row("(version 3 in the second reading)", T, get(k + "_old"), get(k + "_new"), get(f"m:{k}_old"), get(k), get("m:" + k))

print("\n3 DISTANCE, 4 WAVES, 5 GROUND: count4.py on each reading. 'old lines' are version 3, 'lines of version 1' the same in both")
for k, F in (("VERSION 4", A), ("MENDED (its program writes 'new' and 'version 4' for it)", B)): print("\n" + k); c.distance(F, {}); c.waves(F, {}); c.ground(F)

print("\nWAVES, asked afterwards: the tail against the steepness of the waves (height over period squared), days of a recorder against each other; Atlantic without lines at 540 to 556 ms, where the sounder beats")
w = {r["call"]: dict(r, height=float(r["height"]) / float(r["period"]) ** 2) for r in c.table(A, "weather.csv")}; plain = c.table
c.table = lambda F, name: [r for r in plain(F, name) if not (name.startswith("atlantic-tails") and r["recording"][:3] in ("HAT", "VAC", "JAX") and 540 <= float(r["ms"]) <= 556)]
for region in ("atlantic", "islands"):
    for t, F, k in (("version 3", A, "old"), ("version 4", A, "new"), ("mended", B, "new")):
        for what, W in (("height", {r["call"]: r for r in plain(A, "weather.csv")}), ("steepness", w)):
            d = c.sea(F, region, k, {}, W); a, g = np.array(list(d.values())), np.array([q[0] for q in d]); print(f"  {region}, {t}, {what}: {c.tie(a[:, 0], a[:, 1], g):+.2f}, chance {c.lot(a[:, 0], a[:, 1], g):.5f}, {len(a)} days")
