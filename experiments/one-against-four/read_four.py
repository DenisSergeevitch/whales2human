#!/usr/bin/env python3
"""Reads the chosen recordings once, one microphone for our echo tools and four for the judge, and keeps what the count needs.

    python3 read_four.py read hours.csv OUT [PROCESSES]        OUT/<recorder>_<stamp>.json for each recording. What is there already is not read again
    python3 read_four.py tables hours.csv OUT FOLDER           the tables of them all, as csv in FOLDER
    python3 read_four.py bank KNOWN.csv strangers.csv          single loud clicks of the first season, for the strangers that are laid in

Needs the public recordings (about 38 MB each, taken from the archive and not kept; or from the folder in the environment variable SOUND) and nothing else.
The archive holds these recordings with 16,000 samples a second. Our tools were made for 200,000. So the first microphone is brought to 200,000 and nothing in the tools is changed. No sound above 8,000 Hz can be in it.

1 find       The finder of T-4xxx looks twice (../echo-steps/look_twice.py). Every line is put before the judge (judge.py), once at its delay and once 100 ms later. The same search with time turned round.
             And every minute in which four microphones know a whale with its echo: did one microphone find it?
2 take out   In each clean recording (LINES lines or more, turned round at most a fifth as many) the first PIECE s are cleaned in four ways:
             locked: version 1, as in the test at the islands. faint: version 2. new: version 3 (remover3.py). late: version 3 with every cut 40 ms too late, so no echo is hit.
             Which lines are left? And for every click on the list the judge knows whether it came straight, was an echo, or neither: which of them are still on the list?
             Then up to LAID strange clicks are laid into the very echoes that version 3 cuts, and as many anywhere, loud ones and faint ones. Which of them are still on the list after version 3?
             all four: in some recordings the same cuts are made at each of the four microphones, and the judge listens again. Do the clicks come from where they came from before?
3 distance   For those minutes: the distance that the delay alone gives if the whale is taken to be 430 m deep (or .8 of the depth of the recorder, if that is less), beside the distance by four microphones.
4 waves      The tail of each echo (../echo-and-waves/smear.py), as at the islands.
"""
import csv, datetime, hashlib, io, json, os, pathlib, sys, time, traceback, urllib.request
from multiprocessing import get_context
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; STEPS = HERE.parent / "echo-steps"
sys.path.insert(1, str(STEPS))
import judge as J
import read_steps as rs                                          # sets the paths of all the earlier programs
import fainter as fa, look_twice as lt, remover as rm, remover3 as r3, smear, whale as w
from whales import echo_of, lines

ARCHIVE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
FS4, PIECE, LINES, TURNED, LAID = 16000, 375., 5, .2, 40         # samples a second; s; a clean recording; strange clicks at a time
WAYS = "locked", "faint", "new", "late"
LOUDNESS = dict(loud=(22., 42.), faint=(18., 22.))               # dB over the noise
DEEP, SHARE, C = 430., .8, 1.5                                   # m; of the depth of the recorder; m a ms
SAME, HIT = .0015, .0025                                         # s: the same click on two lists; a click of our list and one of the judge's
r2 = lambda v, n=2: round(float(v), n)
BANK = []


def up(x):
    from scipy.signal import resample_poly
    return resample_poly(x, 25, 2).astype("f4")


def fetch(name):
    here = os.environ.get("SOUND")
    if here and (pathlib.Path(here) / name.split("/")[-1]).exists(): return (pathlib.Path(here) / name.split("/")[-1]).read_bytes()
    for go in range(5):
        try: return urllib.request.urlopen(ARCHIVE + name, timeout=120).read()
        except OSError:
            if go == 4: raise
            time.sleep(2 ** go)


def there(t, T, near=SAME): T = np.sort(T); i = np.clip(np.searchsorted(T, t), 1, max(len(T) - 1, 1)) if len(T) else 0; return np.minimum(np.abs(t - T[i - 1]), np.abs(t - T[min(1, len(T) - 1) if len(T) == 1 else i])) < near if len(T) else np.zeros(len(t), bool)
def alone(ms, H): z = min(DEEP, SHARE * H); t = C * ms; return (4 * H * z - t * t) / (2 * t)


def clean(x, way):
    """-> sound, its clicks, its lines, the cuts, the clicks that the neighbour rule took"""
    if way in ("new", "late"): return r3.out_of_hunting(x, w, lines, echo_of, rs.find, 40. if way == "late" else 0.)
    return (*fa.tools()[3](x, way), None)


def lay(x, T, level, g):
    """x with clicks of the bank at the times T, level dB over the noise"""
    y = x.copy(); n = rs.quiet(x)
    for t, v in zip(T, level):
        q = BANK[g.integers(len(BANK))]; i = int((t - .001) * w.FS)
        if 0 <= i < len(y) - len(q): y[i:i + len(q)] += q * np.float32(np.sqrt(n * 10 ** (v / 10)))
    return y


def strangers(x, z, cuts, loudness, seed):
    """-> in the echoes: listed, still listed after version 3; anywhere: the same"""
    g = np.random.default_rng(seed); W = []; T = [(u, 0) for u in g.uniform(1, len(x) / w.FS - 1, LAID)]
    for d in cuts:
        if not d["round"]: c = z["t"][(z["t"] >= d["mid"] - 30) & (z["t"] < d["mid"] + 30) & (z["s"] >= r3.LOUD)]; lag = d["ms"] + d["way"] * (c - d["mid"]); W += list(zip(c + (lag + d["begins"]) / 1e3, c + (lag + d["ends"]) / 1e3))
    if W: T += [(g.uniform(*W[i]), 1) for i in g.choice(len(W), min(LAID, len(W)), replace=False)]
    keep = []
    for u in sorted(T):
        if 1 < u[0] < len(x) / w.FS - 1 and (not keep or u[0] - keep[-1][0] > .03): keep.append(u)
    T, inside = (np.array(v) for v in zip(*keep)); y = lay(x, T, g.uniform(*loudness, len(T)), g); h = there(T, w.clicks(y)["t"]); s = there(T, clean(y, "new")[1]["t"]); return [int(v[inside == i].sum()) for i in (1, 0) for v in (h, h & s)]


def everywhere(X, recorder, stamp, h, x):
    """The cuts that version 3 makes at the first microphone, made at all four. -> what the judge says before and after"""
    cuts, press = [], rm.press
    def keep(y, fs, T, a, b, others=(), around=rm.AROUND): cuts.append(tuple(np.array(v) for v in (T, a, b, others))); return press(y, fs, T, a, b, others, around)
    rm.press = keep
    try: clean(x, "new")
    finally: rm.press = press
    Y = X.astype("f8").copy()
    for c in range(4):
        v = Y[c].copy()
        for T, a, b, o in cuts: press(v, FS4, T, a, b, o)
        Y[c] = v
    k = J.hear(Y.astype("f4"), recorder, stamp); U = lambda q: np.c_[np.cos(np.radians(q["el"])) * np.cos(np.radians(q["az"])), np.cos(np.radians(q["el"])) * np.sin(np.radians(q["az"])), np.sin(np.radians(q["el"]))]; A, B = U(h), U(k); echo = (h["direct"] + h["lag"])[h["paired"]]; i = np.flatnonzero(there(h["t"], h["direct"])); turned = []
    for q in i:
        m = int(np.abs(k["t"] - h["t"][q]).argmin()) if len(k["t"]) else -1
        if m >= 0 and abs(k["t"][m] - h["t"][q]) < SAME: turned.append(np.degrees(np.arccos(np.clip(A[q] @ B[m], -1, 1))))
    e = echo[there(echo, h["t"])]; return dict(cuts=len(cuts), sounds=len(h["t"]), sounds_after=len(k["t"]), straight=len(i), straight_after=len(turned), within_1=int((np.array(turned) <= 1).sum()), within_3=int((np.array(turned) <= 3).sum()), echoes=len(e), echoes_after=int(there(e, k["t"]).sum()), whales=len(np.unique(h["who"])), whales_after=len(np.unique(k["who"])))


def cleaning(x, h, seed):
    z = w.clicks(x); L = [f for f in rs.find(z) if f[1] >= rm.EARLY]; t = z["t"]; echo = there(t, (h["direct"] + h["lag"])[h["paired"]], HIT); straight = there(t, h["direct"], HIT) & ~echo; on = fa.behind(z, L); q = dict(lines=len(L), clicks=len(t), echoes=int(echo.sum()), echoes_on=int((echo & on).sum()), straight=int(straight.sum()), others=int((~echo & ~straight).sum())); cuts = []
    for k in WAYS:
        _, a, F, done, _ = clean(x, k); s = there(t, a["t"]); q.update({f"lines_{k}": sum(not rs.near(f, F) for f in L), f"clicks_{k}": len(a["t"]), f"echoes_{k}": int((echo & ~s).sum()), f"echoes_on_{k}": int((echo & on & ~s).sum()), f"straight_{k}": int((straight & ~s).sum()), f"others_{k}": int((~echo & ~straight & ~s).sum())}); cuts = done if k == "new" else cuts
    for i, (k, v) in enumerate(LOUDNESS.items()): q.update(zip((f"{k}_in", f"{k}_in_stay", f"{k}_any", f"{k}_any_stay"), strangers(x, z, cuts, v, seed + i)))
    return q


def one(j):
    r, out = j; stem = f"{r['recorder']}_{r['stamp']}"; path = pathlib.Path(out) / f"{stem}.json"; t0 = time.time(); note = dict(recorder=r["recorder"], stamp=r["stamp"], file=r["file"])
    if path.exists(): return f"{stem} is there"
    try:
        import soundfile as sf
        data = fetch(r["file"]); X, fs = sf.read(io.BytesIO(data), dtype="float32", always_2d=True); assert fs == FS4 and X.shape[1] == 4, (fs, X.shape); X = X.T.copy(); h = J.hear(X, r["recorder"], r["stamp"]); ask = J.asker(h); H = h["depth"]; z = w.clicks(up(X[0])); T = []; seed = int(hashlib.sha256(stem.encode()).hexdigest()[:8], 16)
        first, turned = rs.find(z), rs.find(z, -1); F, B = lt.look(z); q = dict(z, s=z["s"].astype("f4")); E = 10 ** (z["L"].astype("f8") / 40); early = lambda V: [v for v in V if v[1] >= rm.EARLY]
        for mid, ms, way, score in F:
            c = smear.course(q, E, mid, ms, way) if ms >= 45 else None
            if c is not None: f = smear.fit(c[0]); T.append([r2(mid, 1), r2(ms), r2(way, 1), r2(score), c[2], r2(f["T"], 3), r2(f["shift"]), r2(f["out"]), r2(smear.fit(c[1])["T"], 3)])
        rows = [[1, *map(r2, v), *ask(*v[:3]), ask(v[0], v[1] + 100., v[2])[0]] for v in early(first)] + [[2, *map(r2, v), *ask(*v[:3]), ask(v[0], v[1] + 100., v[2])[0]] for v in early(F)]; M = []
        for m in np.arange(30, X.shape[1] / FS4 - 29, 30):
            K = [(i, k) for i in np.unique(h["who"]) for k in [(h["who"] == i) & h["paired"] & (np.abs(h["direct"] - m) < 30)] if k.sum() >= J.LEAST]
            for i, k in K:
                ms = 1e3 * float(np.median(h["lag"][k])); fit = lambda V: [u for u in V if abs(u[0] - m) <= 20 and abs(u[1] + u[2] * (m - u[0]) - 1 - ms) < 4]; a, b = fit(early(first)), fit(early(F)); best = max(b, key=lambda u: u[3]) if b else None
                M.append([int(i), r2(m, 1), r2(ms, 1), int(k.sum()), len(K), r2(np.median(h["r"][k]), 0), r2(np.median(h["dep"][k]), 0), int(bool(a)), int(bool(b)), r2(alone(best[1] + best[2] * (m - best[0]), H), 0) if best else ""])
        note.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), seconds=r2(X.shape[1] / fs), depth=H, clicks=len(z["t"]), sounds=len(h["t"]), whales=len(np.unique(h["who"])), lines=len(early(first)), turned=len(turned), lines_twice=len(early(F)), turned_twice=len(B), rows=rows, back=[[1, *map(r2, v)] for v in turned] + [[2, *map(r2, v)] for v in B], minutes=M, tails=T)
        if len(early(F)) >= LINES and len(B) <= TURNED * len(early(F)):
            X = X[:, :int(PIECE * FS4)]; x = up(X[0]); note["clean"] = cleaning(x, h, seed)
            if r.get("all_four") == "1": note["four"] = everywhere(X, r["recorder"], r["stamp"], J.hear(X.copy(), r["recorder"], r["stamp"]), x)
    except Exception as e: note.update(error=repr(e)[:300]); traceback.print_exc()
    path.write_text(json.dumps(note)); c = note.get("clean"); return f"{stem} {note.get('error') or str(note['lines_twice']) + ' lines, turned round ' + str(note['turned_twice']) + ', ' + str(note['whales']) + ' whales'}" + (f" | {c['lines']} lines, gone " + " ".join(str(c['lines_' + k]) for k in WAYS) + f" | {c['echoes']} echoes, gone " + " ".join(str(c['echoes_' + k]) for k in WAYS) + f" | {c['straight']} straight, lost " + " ".join(str(c['straight_' + k]) for k in WAYS) if c else "") + f" | {time.time() - t0:.0f} s"


def read(hours, out, processes=3):
    pathlib.Path(out).mkdir(parents=True, exist_ok=True); J_ = [(r, out) for r in csv.DictReader(open(hours))]; load(); t0 = time.time()
    with get_context("fork").Pool(processes, maxtasksperchild=4) as pool:
        for i, s in enumerate(pool.imap_unordered(one, J_), 1): print(i, "of", len(J_), s, f"| {time.time() - t0:.0f} s", flush=True)


TABLES = dict(lines="look mid ms way score answer pairs above aside aside_most answer_late".split(), back="look mid ms way score".split(), minutes="whale mid ms pairs whales range depth found found_twice alone".split(), tails="mid ms way score clicks tail_ms shift out click_ms".split())
def tables(hours, out, folder):
    folder = pathlib.Path(folder); folder.mkdir(exist_ok=True); N = [json.loads((pathlib.Path(out) / f"{r['recorder']}_{r['stamp']}.json").read_text()) for r in csv.DictReader(open(hours))]; head = "recorder stamp file bytes sha256 seconds depth clicks sounds whales lines turned lines_twice turned_twice error".split()
    def write(name, H, R):
        with open(folder / f"{name}.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow(H); c.writerows(R)
    write("recordings", head, [[n.get(k, "") for k in head] for n in N])
    for k, H in TABLES.items(): write(k, ["recorder", "stamp", *H], [[n["recorder"], n["stamp"], *v] for n in N for v in n.get("rows" if k == "lines" else k, [])])
    where = {k: J.RECORDERS[k if J.RECORDERS[k]["latitude"] else "WIL2019-532"] for k in {n["recorder"] for n in N}}            # no position is published for WIL2020-371, so that of the season before at the same place
    write("weather_in", "call time lat lon".split(), [[f"{n['recorder']}_{n['stamp']}", datetime.datetime.strptime(n["stamp"], "%Y%m%dT%H%M%SZ").isoformat(), where[n["recorder"]]["latitude"], where[n["recorder"]]["longitude"]] for n in N if "error" not in n])
    for k in ("clean", "four"): V = [n for n in N if k in n]; V and write({"clean": "cleaned", "four": "all_four"}[k], ["recorder", "stamp", *V[0][k]], [[n["recorder"], n["stamp"], *n[k].values()] for n in V])


def load():
    rs.load(); BANK[:] = []
    for r in csv.DictReader(open(HERE / "strangers.csv")): q = up(np.array(r["sound"].split(), "f4")); y = w._thin(np.r_[np.zeros(4000, "f4"), q, np.zeros(4000, "f4")], w.THIN, w.Q); w._high(y, w.HIGH); BANK.append(q / np.sqrt(float(w._energy(y, 10).max())))


def bank(known, out, many=60, each=3, top=38.):
    """Straight clicks of 38 dB or more over the noise with 20 ms before and 30 ms after without another click, at most three from a recording, 1 ms before to 6 ms after the peak, as whole numbers. From the known recordings only."""
    import soundfile as sf
    R = []
    for r in csv.DictReader(open(known)):
        if len(R) >= many: break
        X, fs = sf.read(io.BytesIO(fetch(r["file"])), dtype="float32", always_2d=True); X = X.T.copy(); h = J.hear(X, r["recorder"], r["stamp"]); z = w.clicks(up(X[0])); t = z["t"]; good = there(t, h["direct"], HIT); n = 0
        for i in np.flatnonzero((z["s"] >= top) & good):
            if n < each and len(R) < many and (i == 0 or t[i] - t[i - 1] > .02) and (i + 1 == len(t) or t[i + 1] - t[i] > .03) and .01 < t[i] < len(X[0]) / fs - .01:
                a = int(round((t[i] - .001) * fs)); q = X[0][a:a + int(.007 * fs)].copy(); k = 8; q[:k] *= np.linspace(0, 1, k); q[-2 * k:] *= np.linspace(1, 0, 2 * k); q = np.rint(q / np.abs(q).max() * 30000).astype(int); R.append([r["recorder"], r["stamp"], f"{t[i]:.5f}", f"{z['s'][i]:.1f}", " ".join(map(str, q))]); n += 1
    with open(out, "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow("recorder stamp second level sound".split()); c.writerows(R)
    print(len(R), "clicks from", len({(r[0], r[1]) for r in R}), "recordings")


if __name__ == "__main__": f = dict(read=lambda h, o, p=3: read(h, o, int(p)), tables=tables, bank=bank)[sys.argv[1]]; f(*sys.argv[2:])
