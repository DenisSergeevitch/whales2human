#!/usr/bin/env python3
"""A look made after the count, not in plan.md, no vote: how many lines are the beat of a passing ship?

An engine beats a few to many times a second, for minutes, but not as exactly as a recorder ticks, so no_ticks.py does not find it. no_beat.py and the judge ask only whether something stands at twice the delay. Here we ask the sound itself, for the 30 s of every half-minute in which version 3 or the mended version has a line: do the times between the sounds, up to .3 s apart, stand on a ROW of equal steps?

    strength   mean height at 1, 2, 3 ... steps less that half a step aside, over what chance would give. Heights are cut off at 3, so that one echo alone, which stands at one place only, cannot make a row. The best of all steps from 7.5 to 40 ms counts
    lot        the same after every sound was moved by up to 20 ms by lot. A row is called a row from the strength on that 1 of 100 such half-minutes reach
    on the row a line whose delay lies within 1.5 ms of a whole number of steps. As a comparison: within 1.5 ms of a whole number and a half

python3 ship_rows.py sound test.csv ship_rows.csv.gz [PROCESSES]      reads the 97 recordings with a line again (about 45 GB pass through, about ten minutes with four processes)
python3 ship_rows.py count test.csv new > ship_rows.txt               needs no sound
"""
import contextlib, csv, gzip, io, pathlib, sys
import numpy as np

HALF, SPAN, ROW, STEPS, CUT, MOVE, NEAR, FEW = 15., 600, 300, np.arange(7.5, 40, .05), 3., .02, 1.5, 30
HERE = pathlib.Path(__file__).resolve().parent


def row(u):
    """Strength and step (ms) of the best row among the times u (s, in order)."""
    h = np.zeros(SPAN)
    for q in range(1, len(u)):
        d = (u[q:] - u[:-q]) * 1e3; d = d[d < SPAN]
        if not len(d): break
        h += np.bincount(d.astype(int), minlength=SPAN)[:SPAN]
    a = np.convolve(h, np.ones(3) / 3, "same"); b = np.convolve(np.pad(h, 25, mode="reflect"), np.ones(51) / 51, "valid"); z = np.clip((a - b) / np.sqrt(np.maximum(b, .3) / 3), -CUT, CUT); best = 0., 0.
    for p in STEPS:
        k = np.arange(max(1, int(np.ceil(20 / p))), int(ROW / p) + 1); x = (z[np.round(k * p - .5).astype(int)].mean() - z[np.round((k - .5) * p - .5).astype(int)].mean()) * np.sqrt(len(k) / 2)
        if x > best[0]: best = float(x), float(p)
    return best


def moved(u, seed=1): return np.sort(u + np.random.default_rng(seed).uniform(-MOVE, MOVE, len(u)))


def one(job):
    q, mids, sha = job; w.HEAD.clear(); w.LINE.clear(); b.LAST.clear(); name = q["file"]; far = w.fetch
    try:
        data, _, got = b.FAR(name, int(q["bytes"])); assert got == sha, "another recording than in the test"; v = memoryview(data); w.fetch = lambda n, a, c: bytes(v[a:c]); n = w.length(name); T = []
        for a, c, late in runs(name):
            for s0 in np.arange(a, min(c, n) - 20, r.rs.PIECE):
                x, t0 = r.rh.cut(name, int(q["bytes"]), s0, min(s0 + r.rs.PIECE, c, n)); z = w.clicks(x)
                if not r.short(z): T.append(no_ticks.sounds(z)["t"] + t0 + late)
    finally: w.fetch = far
    T = np.sort(np.concatenate(T)); o = []
    for m in mids:
        u = T[(T >= m - HALF) & (T < m + HALF)]
        if len(u) >= FEW: s, p = row(u); o.append((f"p_{q['deployment']}_{w.stamp(name)}", m, len(u), round(s, 2), round(p, 2), round(row(moved(u))[0], 2)))
    return o


def read(lst, out, many=4):
    global b, r, w, runs, no_ticks
    import read_both as b, places_here, no_ticks
    from read_islands import runs
    from multiprocessing import get_context
    r = b.r; w = r.w; F = HERE / "new" / "mended"; table = lambda p: list(csv.DictReader(gzip.open(p, "rt"))); mids = {}
    w.PREFIX, w.BUCKET = places_here.ISLANDS; r.r4.load(); w.PREFIX, w.BUCKET = places_here.HERE_
    for a in table(F / "islands-said.csv.gz"):
        if a["finder"] in ("old", "new"): mids.setdefault(a["recording"], set()).add(float(a["mid"]))
    sha = {a["recording"]: a["sha256"] for a in table(F / "islands-recordings.csv.gz")}; name = lambda q: f"p_{q['deployment']}_{w.stamp(q['file'])}"
    J = [(q, sorted(mids[name(q)]), sha[name(q)]) for q in csv.DictReader(open(lst)) if q["kind"] == "whales" and name(q) in mids]
    with get_context("fork").Pool(int(many), maxtasksperchild=6) as p: R = [u for i, v in enumerate(p.imap_unordered(one, J, 1), 1) if not print(i, len(J), v[0][0] if v else "", file=sys.stderr, flush=True) for u in v]
    s = io.StringIO(); q = csv.writer(s, lineterminator="\n"); q.writerow("recording mid sounds strength step lot".split()); q.writerows(sorted(R))
    with open(out, "wb") as f, gzip.GzipFile("", "wb", mtime=0, fileobj=f) as g: g.write(s.getvalue().encode())


def made():
    """Sounds made up with known steps: the program must say them, and must not call echoes a row."""
    g = np.random.default_rng(7); noise = g.uniform(0, 30, 1500); click = np.cumsum(g.normal(.8, .05, 36)); print("0 MADE UP, 30 s with 1,500 sounds by lot, strength and step:")
    for p, d in ((16.9, 0), (16.9, .01), (13.7, .01), (30., .01)):
        k = np.arange(int(30e3 / p)); t = np.cumsum(p / 1e3 * (1 + d * np.sin(k * p / 5e3))); t = t[g.random(len(t)) < .5]; x = row(np.sort(np.r_[noise, t + g.normal(0, .0008, len(t))])); print(f"  an engine every {p} ms, its beat wanders by {100 * d:.0f} of 100: {x[0]:.1f}, {x[1]:.2f} ms")
    print(f"  nothing but lot: {row(np.sort(noise))[0]:.1f}"); e = np.concatenate([click + k for k in (0, .0061, .12, .1261, .31)]); print(f"  a whale, every click with a second pulse and two echoes: {row(np.sort(np.r_[noise, e]))[0]:.1f}")


def count(lst, folder):
    import after_here as h, count_here as c
    made(); T = c.table(lst); L = c.table(pathlib.Path(folder) / "mended" / "islands-said.csv.gz"); W = {"p_" + r["deployment"] + "_20" + "_".join(r["file"].split("/")[-1].split(".")[0].split("_")[-2:]) for r in T if r["kind"] == "whales"} - h.TWO
    R = {(r["recording"], float(r["mid"])): r for r in c.table(HERE / "ship_rows.csv.gz") if r["recording"] in W}; lim = float(np.quantile([float(r["lot"]) for r in R.values()], .99)); L = [r for r in L if r["recording"] in W and r["finder"] in ("old", "new")]
    for r in L:
        k = R.get((r["recording"], float(r["mid"]))); r["row"] = bool(k) and float(k["strength"]) >= lim; r["on"] = r["aside"] = False
        if r["row"]: x = float(r["ms"]) / float(k["step"]); r["on"] = abs(x - round(x)) * float(k["step"]) <= NEAR; r["aside"] = abs(x - np.floor(x) - .5) * float(k["step"]) <= NEAR
    n = sum(float(r["strength"]) >= lim for r in R.values()); print(f"1 HALF-MINUTES with a line, without the two ticking recordings: {len(R)}; a row from strength {lim:.2f} on: {n} = {100 * n / len(R):.0f} of 100, by lot 1; in {len({k[0] for k, r in R.items() if float(r['strength']) >= lim})} of {len({k[0] for k in R})} recordings")
    q = {(r["recording"], float(r["mid"])) for r in L}; u = q - set(R); print(f"  {len(q)} half-minutes have a line. {len(u)} of them have under {FEW} sounds in 30 s, so they could not be asked and count as without a row; {len({(r['recording'], float(r['mid'])) for r in L if (r['recording'], float(r['mid'])) in u and r['finder'] == 'old'})} have a line of version 3, {len({(r['recording'], float(r['mid'])) for r in L if (r['recording'], float(r['mid'])) in u and r['finder'] == 'new' and c.sure(r)})} a confirmed one of the mended version")
    g = [r for r in R.values() if float(r["strength"]) >= lim]; m = [r for r in g if min(abs(float(r["step"]) - v) for v in (10, 20)) <= .11]; J = "p_socal29_a2_20081025_025730"; print(f"  the step is 10 or 20 ms (within .1) in {len(m)} of the {n} with a row = {100 * len(m) / n:.0f} of 100, by the 50 ticks a second of a recorder; in {J}: {sum(r['recording'] == J for r in m)} of {sum(r['recording'] == J for r in g)}")
    print("2 LINES in half-minutes with a row: on the row, and half a step aside")
    for f, t in (("old", "version 3"), ("new", "mended")):
        for y, s in ((1, "confirmed"), (0, "not confirmed")):
            q = [r for r in L if r["finder"] == f and bool(c.sure(r)) == bool(y)]; v = [r for r in q if r["row"]]; a, z = sum(r["on"] for r in v), sum(r["aside"] for r in v); print(f"  {t}, {s}: {len(q)} lines, {len(v)} with a row, on it {a}, aside {z}; more on it than aside {a - z} = {100 * (a - z) / len(q):.0f} of 100 of all")
    print("3 THE FIND STEP, old and mended, drawn by weeks as in the plan")
    for t, q in (("as counted", L), ("without lines on a row", [r for r in L if not r["on"]]), ("without every half-minute with a row", [r for r in L if not r["row"]])): s = h.step(q, W, 10000); print(f"  {t}:", h.text(s), f"({s[5][1]:+.1f} to {s[5][2]:+.1f})")
    s = h.step([r for r in L if not r["row"] and (r["recording"], float(r["mid"])) in R], W, 10000); print("  the same without those that could not be asked, too:", h.text(s), f"({s[5][1]:+.1f} to {s[5][2]:+.1f})")
    print("4 RECORDINGS with the most confirmed lines of the mended version on a row")
    G = c.group([r for r in L if r["finder"] == "new" and c.sure(r)], lambda r: r["recording"])
    for k, v in sorted(G.items(), key=lambda a: (-sum(r["on"] for r in a[1]), a[0]))[:10]: print(f"  {k}: {len(v)} confirmed, {sum(r['row'] for r in v)} with a row, on it {sum(r['on'] for r in v)}, aside {sum(r['aside'] for r in v)}; step in the middle {np.median([float(R[k, float(r['mid'])]['step']) for r in v]):.1f} ms")
    A = c.group([r for r in L if c.sure(r)], lambda r: r["recording"]); n = lambda k, f: sum(bool(r[f]) for r in A[k])
    print("5 THE STEP OF TAKING OUT, confirmed lines of both versions, one piece of each recording")
    for t, out in (("as counted, without the two ticking ones", set()), ("without recordings with three confirmed lines or more on a row and at most half as many aside", {k for k in A if n(k, "on") >= 3 and n(k, "on") >= 2 * n(k, "aside")}), ("without recordings in which more than half of the confirmed lines have a row in their half-minute", {k for k in A if n(k, "row") > len(A[k]) / 2}), ("without every recording with even one confirmed line on a row, by chance or not", {k for k in A if n(k, "on")})):
        e = io.StringIO()
        with contextlib.redirect_stdout(e): c.take_out(pathlib.Path(folder) / "mended", W - out)
        print(f"  {t}: {len(out)} out"); [print("  " + x) for x in e.getvalue().splitlines() if "with three lines" in x or "at a confirmed line" in x or "at no line" in x]


if __name__ == "__main__": read(*sys.argv[2:]) if sys.argv[1] == "sound" else count(*sys.argv[2:4])
