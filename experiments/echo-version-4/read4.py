#!/usr/bin/env python3
"""Reads the chosen recordings once, with the old and with the new version of the echo tools on the same sound, and keeps what the count needs.

    python3 read4.py atlantic atlantic.csv OUT [PROCESSES]
    python3 read4.py islands islands.csv OUT [PROCESSES]
    python3 read4.py tables OUT FOLDER                         the tables of both, as csv.gz in FOLDER

Needs the public recordings and nothing else. They are not kept. What is in OUT already is not read again.

Three sets of lines everywhere:  first: version 1 of the finder (T-2975).  old: version 3, which looks twice (T-4244, ../echo-steps/look_twice.py).  new: version 4 (finder4.py).
1 find      All three, and once more with every sound shaken by up to 20 ms (the same shaking for all three). No true echo is left then, so these lines are false.
            Atlantic: every line is put before the four microphones (../one-against-four/judge.py), at its delay and 100 ms later, with two questions: does the later sound stand above the click, and does it come from the same side? And every minute in which they know a whale with its echo: which finder has a line there (4 ms), and which has one 40 ms later, where none should be?
2 take out  In each recording with LINES lines or more, by the old or the new finder, one piece of at most 375 s is cleaned by version 3 (../one-against-four/remover3.py) and by version 4 (take_out4.py). Atlantic: the first 375 s. Islands: the piece with the most lines.
            For every click of the list (18 dB or more): is it still on the list (1.5 ms)? For every fainter sound of 8 dB or more: is it still 8 dB or more? In four steps of loudness: 8, 10, 14, 18 dB.
            Atlantic, by the four microphones: echo; straight click of a whale; 31 ms behind an echo (aside); the rest.
            Islands, by the lines of both finders together: a sound of 18 dB that stands behind another one at a line; at a line 40 ms later; neither. And all sounds of 10 to 18 dB.
            Then LAID clicks of strangers are laid into the places where a line of either finder expects an echo, and as many anywhere, half of them faint (10 to 18 dB), half loud (22 to 42 dB). Which are listed before, and after each version?
3 distance  Atlantic: the delay of the best line of each finder in each minute of a known whale.
4 waves     The tail of each echo of 80 ms or more (../echo-and-waves/smear.py), for all three sets of lines.
5 ground    Islands: the whales by the lines of version 1, as the two numbers were made (T-3821, T-3987, ../two-numbers/read_hours.py), and by the new lines. OUT/ground-first and OUT/ground-new, for the programs of those tests.
"""
import csv, datetime, gzip, hashlib, io, json, pathlib, pickle, sys, time, traceback
from multiprocessing import get_context
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; UP = HERE.parent
for q in ("echo-steps", "one-against-four"): sys.path.insert(1, str(UP / q))
import read_four as r4                                           # sets the paths of all the earlier programs
import read_steps as rs, look_twice as lt, fainter as fa, judge as J, remover as rm, remover3 as r3, smear, places
import leaving as l, read_hours as rh, region, whale as w
from read_islands import runs
from way import whale as follow
from whales import OWN, PURE, WRONG, Minute, chains, echo_of, lines as published
from pairs import axis
import finder4, take_out4

LINES, LAID, LEVELS, ASIDE = 5, 40, (10., 14., 18.), 31.          # lines; strange clicks; dB; ms
FAINT, LOUD = (10., 18.), (22., 42.)                             # dB of the strange clicks
SETS = "first", "old", "new"
r2 = r4.r2


def shaken(z, seed):
    n = len(z["L"]) / l.FB; t = z["t"] + np.random.default_rng(seed).uniform(-.02, .02, len(z["t"])); o = np.argsort(t); return dict(L=z["L"], t=np.clip(t[o], 0, n - .01), s=z["s"][o])


def early(F): return [tuple(map(float, u[:4])) for u in F if u[1] >= rm.EARLY]
def short(z): return len(z["t"]) < 8 or len(z["L"]) / l.FB < 65


def look(z, seed):
    """-> lines of the three finders, how many each has when all sounds are shaken, and what their self-tests say.
    Version 4 tests itself with a lot of its own (finder4.find4). Where it gives none for this reason, it has no false lines either. "tested" is version 3 with the same self-test, for a fair look beside."""
    if short(z): return {k: [] for k in SETS}, {k: 0 for k in (*SETS, "tested")}, dict(tested=0, doubted=0)
    first = rs.find(z); N, sure = finder4.find4(z, first); L = dict(first=early(first), old=early(lt.look(z)[0]), new=early(N)); y = shaken(z, seed); S = dict(first=len(early(rs.find(y))), old=len(early(lt.look(y)[0])), new=len(early(finder4.lines4(z, shake=seed))) if sure else 0)
    n = len(early(lt.look(shaken(z, seed + 1))[0])); ok = n < finder4.FEW or n <= finder4.DOUBT * len(L["old"]); S["tested"] = S["old"] if ok else 0; return L, S, dict(tested=len(L["old"]) if ok else 0, doubted=int(not sure))


def tails(z, L):
    q = dict(z, s=z["s"].astype("f4")); E = 10 ** (z["L"].astype("f8") / 40); o = []
    for k in SETS:
        for mid, ms, way, score in L[k]:
            c = smear.course(q, E, mid, ms, way) if ms >= smear.EARLY else None
            if c is not None: f = smear.fit(c[0]); o.append([k, r2(mid, 1), r2(ms), r2(way, 1), r2(score), c[2], r2(f["T"], 3), r2(f["shift"]), r2(f["out"]), r2(smear.fit(c[1])["T"], 3)])
    return o


def union(a, b): return list(a) + [u for u in b if not any(abs(v[0] - u[0]) <= 20 and abs(v[1] + v[2] * (u[0] - v[0]) - u[1]) < 4 for v in a)]
def old_way(x): y, z, F, *_ = r3.out_of_hunting(x, w, published, echo_of, rs.find); return z, F
def new_way(x): y, z, F, *_ = take_out4.out_of_hunting4(x); return z, F


def listed(z):
    """The clicks of the list (18 dB or more), and the sounds of 8 to 18 dB: times and levels"""
    q = finder4.sounds(z, 8.); k = q["s"] < 18; t, s = np.r_[z["t"], q["t"][k]], np.r_[z["s"].astype(float), q["s"][k]]; o = np.argsort(t); return t[o], s[o]


def still(t, loud, z): return np.where(loud, r4.there(t, z["t"]), r4.there(t, finder4.sounds(z, 8.)["t"]))          # a click is still a click of 18 dB or more, a faint sound still one of 8 dB or more


def cleaning(x, L, groups, lay, seed):
    """groups(z) -> for all sounds of listed(z): their times, their levels, and the kinds they belong to"""
    z = w.clicks(x); t, s, G = groups(z); level = np.digitize(s, LEVELS); after = dict(old=old_way(x), new=new_way(x)); on = {k: still(t, s >= 18, v[0]) for k, v in after.items()}; q = dict(lines=len(L)); q.update({f"lines_{k}": sum(not rs.near(u, v[1]) for u in L) for k, v in after.items()})
    for k, m in G.items():
        for i, name in enumerate((8, 10, 14, 18)): j = m & (level == i); q[f"{k}_{name}"] = int(j.sum()); q.update({f"{k}_{name}_{v}": int((j & ~on[v]).sum()) for v in on})
    g = np.random.default_rng(seed); c = z["t"][z["s"] >= 18]; n = len(x) / w.FS; P = []
    for i in g.permutation(np.repeat(np.arange(len(L)), 1 + 2 * LAID // max(len(L), 1))):
        mid, ms, way, _ = L[i]; k = c[np.abs(c - mid) < 30]
        if len(k): u = g.choice(k); P.append((u + (ms + way * (u - mid) + g.uniform(-2, 8)) / 1e3, 1))
    keep = []
    for u in sorted(P[:LAID] + [(u, 0) for u in g.uniform(1, n - 1, LAID)]):
        if 1 < u[0] < n - 1 and (not keep or u[0] - keep[-1][0] > .03): keep.append(u)
    at, inside = (np.array(v) for v in zip(*keep)); loud = g.random(len(at)) < .5; y = lay(x, at, np.where(loud, g.uniform(*LOUD, len(at)), g.uniform(*FAINT, len(at))), g); has = lambda z: still(at, loud, z); before = has(w.clicks(y)); stay = dict(old=has(old_way(y)[0]), new=has(new_way(y)[0]))
    for a, m in (("in", inside == 1), ("any", inside == 0)):
        for b, h in (("faint", ~loud), ("loud", loud)): j = m & h & before; q[f"laid_{a}_{b}"] = int(j.sum()); q.update({f"laid_{a}_{b}_{v}": int((j & ~stay[v]).sum()) for v in stay})
    return q


# ---------------------------------------------------------------- Atlantic

def same_side(h):
    """A second question to the four microphones, weaker than that of judge.py: at the delay of a line, does the later sound come from the same side (8 degrees) as the click? It needs no height, which is hard to tell for faint or distant whales.
    1 yes, 0 no, -1 cannot be asked. Yes: 5 clicks or more, twice as many as at eight wrong delays and more than at any of them."""
    T, az = h["t"], h["az"]
    def clicks(mid, ms, way):
        k = np.flatnonzero((T > mid - 30) & (T < mid + 30)); lag = ms + way * (T[k] - mid) - 1; i, j = np.searchsorted(T, T[k] + (lag - J.NEAR) / 1e3), np.searchsorted(T, T[k] + (lag + J.NEAR) / 1e3); a = np.repeat(k, j - i); b = np.concatenate([np.arange(x, y) for x, y in zip(i, j)]) if len(k) else np.zeros(0, int)
        return (len(np.unique(a)), len(np.unique(a[np.abs((az[a] - az[b] + 180) % 360 - 180) < 8]))) if len(a) else (0, 0)
    def ask(mid, ms, way): n, y = clicks(mid, ms, way); c = [clicks(mid, ms + q, way)[1] for q in J.ASIDE if ms + q >= 20]; return -1 if n < 6 else int(y >= 5 and y >= 2 * np.mean(c) and y > max(c))
    return ask


def by_four(h):
    def groups(z):
        t, s = listed(z); E = (h["direct"] + h["lag"])[h["paired"]]; echo = r4.there(t, E, r4.HIT); straight = r4.there(t, h["direct"], r4.HIT) & ~echo; aside = r4.there(t, E + ASIDE / 1e3, r4.HIT) & ~echo & ~straight; return t, s, dict(echo=echo, straight=straight, aside=aside, rest=~echo & ~straight & ~aside)
    return groups


def one_atlantic(j):
    r, out = j; stem = f"{r['recorder']}_{r['stamp']}"; path = pathlib.Path(out) / f"a_{stem}.json"; t0 = time.time(); note = dict(region="atlantic", recording=stem, place=r["recorder"], file=r["file"])
    if path.exists(): return f"{stem} is there"
    try:
        import soundfile as sf
        data = r4.fetch(r["file"]); X, fs = sf.read(io.BytesIO(data), dtype="float32", always_2d=True); assert fs == r4.FS4 and X.shape[1] == 4, (fs, X.shape); X = X.T.copy(); seed = int(hashlib.sha256(stem.encode()).hexdigest()[:8], 16); h = J.hear(X, r["recorder"], r["stamp"]); ask, side = J.asker(h), same_side(h); z = w.clicks(r4.up(X[0])); L, S, V = look(z, seed); q = finder4.sounds(z); M = []
        rows = [[k, *map(r2, u), *ask(*u[:3]), ask(u[0], u[1] + 100., u[2])[0], side(*u[:3]), side(u[0], u[1] + 100., u[2])] for k in SETS for u in L[k]]
        for m in np.arange(30, X.shape[1] / fs - 29, 30):
            K = [(i, k) for i in np.unique(h["who"]) for k in [(h["who"] == i) & h["paired"] & (np.abs(h["direct"] - m) < 30)] if k.sum() >= J.LEAST]
            for i, k in K:
                ms = 1e3 * float(np.median(h["lag"][k])); d = h["direct"][k]; at = np.clip(np.searchsorted(q["t"], d), 1, max(len(q["t"]) - 1, 1)); near = np.where(np.abs(q["t"][at - 1] - d) < np.abs(q["t"][at] - d), at - 1, at); ok = np.abs(q["t"][near] - d) < r4.HIT; best = []
                for more in (0., 40.):
                    for v in SETS: f = [u for u in L[v] if abs(u[0] - m) <= 20 and abs(u[1] + u[2] * (m - u[0]) - 1 - ms - more) < 4]; u = max(f, key=lambda u: u[3]) if f else None; best.append(r2(u[1] + u[2] * (m - u[0])) if u else "")
                M.append([int(i), r2(m, 1), r2(ms, 1), int(k.sum()), len(K), r2(np.median(h["r"][k]), 0), r2(np.median(h["dep"][k]), 0), r2(np.median(q["s"][near[ok]]), 1) if ok.any() else "", *best])
        note.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), md5_right=int(rh_md5(data) == r["md5"]), seconds=r2(X.shape[1] / fs), depth=h["depth"], clicks=len(z["t"]), whales=len(np.unique(h["who"])), count=dict({k: len(v) for k, v in L.items()}, tested=V["tested"]), shaken=S, doubted=V["doubted"], lines=rows, minutes=M, tails=tails(z, L), when=datetime.datetime.strptime(r["stamp"], "%Y%m%dT%H%M%SZ").isoformat())
        if max(len(L["old"]), len(L["new"])) >= LINES:
            n = r4.PIECE; X = X[:, :int(n * fs)]; U = [u for u in union(L["old"], L["new"]) if u[0] < n]
            if U: note["clean"] = cleaning(r4.up(X[0]), U, by_four(h), r4.lay, seed)
    except Exception as e: note.update(error=repr(e)[:300]); traceback.print_exc()
    path.write_text(json.dumps(note, default=float)); return f"{stem} {note.get('error') or str(note['count']) + ' shaken ' + str(note['shaken'])} {time.time() - t0:.0f} s"


def rh_md5(data): import base64; return base64.b64encode(hashlib.md5(data).digest()).decode()


# ---------------------------------------------------------------- islands

def by_lines(L):
    def groups(z):
        t, s = listed(z); loud = s >= 18; on = lambda d: r4.there(t, z["t"][fa.behind(z, L, d)]) & loud; line = on(0.); later = on(40.) & ~line; return t, s, dict(line=line, later=later, neither=loud & ~line & ~later, faint=~loud)
    return groups


def minutes_of(F, z, t0, shapes, E):
    """The minutes of single whales, as in read_steps.piece()."""
    t, s, k, re, im = shapes; o = np.argsort(t); t = t[o]; X = []
    for mid, ms, way, score in sorted(F):
        a, b = np.searchsorted(t, [mid - 30, mid + 30])
        if b - a < OWN: continue
        y = np.nonzero(echo_of(E, l.FB, t[a:b], mid, ms, way) >= 2.)[0] + a
        if len(y) < OWN: continue
        chance = np.mean([np.mean(echo_of(E, l.FB, t[a:b], mid, ms + d, way) >= 2.) for d in WRONG if ms + d >= 14]); pure = max((len(y) - chance * (b - a)) / max(1 - chance, .1), 0) / len(y)
        if pure >= PURE and len(y) * pure >= OWN: X.append(Minute(mid=(mid + t0) / 60, ms=ms, way=way, score=score, n=len(y), pure=pure, u=(t[y] - mid) / 60, at=t[y] + t0, raw=(re, im, o[y]), loud=float(np.median(s[o[y]])), k=np.median(k[o[y]], 0)))
    return X


def one_island(j):
    r, out = j; name, size, dep = r["file"], int(r["bytes"]), r["deployment"]; stem = f"p_{dep}_{w.stamp(name)}"; path = pathlib.Path(out) / f"i_{stem}.json"; t9 = time.time(); note = dict(region="islands", recording=stem, place=r["place"], file=name)
    if path.exists(): return f"{stem} is there"
    try:
        data, got, sha = rh.fetch(name, size); view = memoryview(data); far = w.fetch; w.fetch = lambda n, a, b: bytes(view[a:b]); w.HEAD.clear(); X, H, P, R, T = dict(first=[], new=[]), [], [], [], []; count, wrong = ({k: 0 for k in (*SETS, "tested")} for _ in range(2)); doubted, best = 0, None
        try:
            n = w.length(name)
            for a, b, late in runs(name):
                for s in np.arange(a, min(b, n) - 20, rs.PIECE):
                    e = min(s + rs.PIECE, b, n); x, t0 = rh.cut(name, size, s, e); t0 = t0 + late; z = w.clicks(x); seed = int(w.clock(name)) + len(P); L, S, V = look(z, seed); E = 10 ** (z["L"].astype("f8") / 40); sh = rs.shapes(z, x); H.append((sh[0] + t0, rh.tops(x, dict(t=sh[0])))); i = len(P); P.append([i, r2(t0, 1), r2(e - s, 1), len(z["t"]), r2(10 * np.log10(rs.quiet(x[:6 * w.FS])))])
                    doubted += V["doubted"]; count["tested"] += V["tested"]; wrong["tested"] += S["tested"]
                    for k in SETS: count[k] += len(L[k]); wrong[k] += S[k]; R += [[k, i, r2(u[0] + t0, 1), *map(r2, u[1:])] for u in L[k]]
                    T += [[q[0], r2(q[1] + t0, 1), *q[2:]] for q in tails(z, L)]
                    for k in X: X[k] += minutes_of(L[k], z, t0, sh, E)
                    U = union(L["old"], L["new"])
                    if U and (best is None or len(U) > len(best[0])): best = U, s, e, i, seed
            if best and max(count["old"], count["new"]) >= LINES: x, _ = rh.cut(name, size, best[1], best[2]); note["clean"] = dict(piece=best[3], **cleaning(x, best[0], by_lines(best[0]), rs.lay, best[4]))
        finally: w.fetch = far; view.release()
        at, top = (np.concatenate(v) for v in zip(*H)); o = np.argsort(at); at, top = at[o], top[o]; rate = w.FS / 2; D = axis(rate)[2]; place, depth = region.place(stem + ".npz"), region.depth(stem + ".npz"); whales = {}
        for k in X:
            W = []
            for q, c in enumerate(chains(X[k], least=3) if X[k] else []): M = [dict(rh.one_minute(X[k][v], rate, at, top), k=X[k][v]["k"]) for v in c]; W.append(dict(follow(M, depth, region.mic(place), D), place=place, file=stem, whale=q, rate=rate, M=M))
            f = pathlib.Path(out) / f"ground-{k}"; f.mkdir(exist_ok=True); pickle.dump(W, open(f / (stem + ".pkl"), "wb")); whales[k] = len(W)
        note.update(bytes=size, sha256=sha, md5_right=int(got == r["md5"]), seconds=r2(n), depth=depth, clicks=sum(p[3] for p in P), whales=whales["first"], whales_new=whales["new"], count=count, shaken=wrong, doubted=doubted, lines=R, tails=T, pieces=P, when=datetime.datetime.fromtimestamp(w.clock(name) + (P[-1][1] + P[-1][2]) / 2, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"))
    except Exception as e: note.update(error=repr(e)[:300]); traceback.print_exc()
    path.write_text(json.dumps(note, default=float)); return f"{stem} {note.get('error') or str(note['count']) + ' shaken ' + str(note['shaken']) + ' whales ' + str(whales)} {time.time() - t9:.0f} s"


# ---------------------------------------------------------------- tables

def write(f, H, R):
    with gzip.GzipFile(f, "wb", mtime=0) as o: o.write((",".join(H) + "\n" + "".join(",".join("" if v is None else str(v) for v in r) + "\n" for r in R)).encode())


def tables(out, folder):
    folder = pathlib.Path(folder); folder.mkdir(exist_ok=True); W = []
    for region_, letter in (("atlantic", "a"), ("islands", "i")):
        N = [json.loads(f.read_text()) for f in sorted(pathlib.Path(out).glob(f"{letter}_*.json"))]; G = [n for n in N if "error" not in n]; head = "recording place file bytes sha256 md5_right seconds depth clicks whales".split()
        if not N: continue
        write(folder / f"{region_}-recordings.csv.gz", [*head, *(f"{a}_{k}" for a in ("lines", "shaken") for k in (*SETS, "tested")), "doubted", "error"], [[*(n.get(k, "") for k in head), *(n.get(a, {}).get(k, "") for a in ("count", "shaken") for k in (*SETS, "tested")), n.get("doubted", ""), n.get("error", "").replace(",", ";")] for n in N])
        write(folder / f"{region_}-lines.csv.gz", ["recording", *("finder mid ms way score answer pairs above aside aside_most answer_late side side_late" if letter == "a" else "finder piece mid ms way score").split()], [[n["recording"], *v] for n in G for v in n["lines"]])
        write(folder / f"{region_}-tails.csv.gz", "recording finder mid ms way score clicks tail_ms shift out click_ms".split(), [[n["recording"], *v] for n in G for v in n["tails"]])
        C = [n for n in G if "clean" in n]; C and write(folder / f"{region_}-cleaned.csv.gz", ["recording", *C[0]["clean"]], [[n["recording"], *n["clean"].values()] for n in C])
        if letter == "a": write(folder / "atlantic-minutes.csv.gz", "recording whale mid ms pairs whales range depth level first old new first_aside old_aside new_aside".split(), [[n["recording"], *v] for n in G for v in n["minutes"]])
        else: write(folder / "islands-pieces.csv.gz", "recording piece start_s sound_s clicks noise_db".split(), [[n["recording"], *v] for n in G for v in n["pieces"]])
        for n in G: q = J.RECORDERS[n["place"]] if letter == "a" else places.islands.RECORDERS[n["recording"][2:].rsplit("_", 2)[0]]; W.append([n["recording"], n["when"], q["latitude" if letter == "a" else "lat"], q["longitude" if letter == "a" else "lon"]])
        print(region_, len(N), "recordings,", len(N) - len(G), "with an error,", len(C), "cleaned")
    with open(folder / "weather_in.csv", "w", newline="") as f: c = csv.writer(f, lineterminator="\n"); c.writerow("call time lat lon".split()); c.writerows(W)


def main(what, table, out, processes=4):
    if what == "tables": return tables(table, out)
    pathlib.Path(out).mkdir(parents=True, exist_ok=True); K = [(r, out) for r in csv.DictReader(open(table))]; r4.load(); t0 = time.time()
    with get_context("fork").Pool(int(processes), maxtasksperchild=4) as pool:
        for i, s in enumerate(pool.imap_unordered(one_atlantic if what == "atlantic" else one_island, K, 1), 1): print(i, "of", len(K), s, "|", round(time.time() - t0), "s in all", flush=True)


if __name__ == "__main__": main(*sys.argv[1:])
