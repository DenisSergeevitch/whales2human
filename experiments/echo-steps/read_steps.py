#!/usr/bin/env python3
"""Reads the chosen sound once and keeps what the five steps need.

    python3 read_steps.py hours hours.csv OUT [PROCESSES]          whole recordings with whales that hunt
    python3 read_steps.py calls stretches.csv OUT [PROCESSES]      four minutes around known calls
    python3 read_steps.py tables OUT FOLDER                        the tables of both, as csv.gz in FOLDER
    python3 read_steps.py bank known.csv bank.csv                  single loud clicks from recordings that we knew, for the strangers that are laid in

Needs the public recordings and nothing else. What is in OUT already is not read again. No sound is read across a rest of the recorder.

HOURS, in pieces of at most 375 s:
1 find      Lines of echoes off the sea surface (../gulf-fast-start/leaving.py, after.py: minutes with a score of 7 or more), and once more with time turned round, where none can be.
4 waves     The tail of each echo (../echo-and-waves/smear.py).
3 distance  The whales: chains of three minutes or more of one line (../seabed-copy/whales.py), their clicks in six bands of tones.
5 ground    For the same whales what comes back from the ground (../two-numbers/read_hours.py), kept as OUT/<recording>.pkl for the programs of T-3821 and T-3987.
2 take out  In one piece of each clean recording (5 lines or more, turned round at most a fifth as many), the one with the most lines: which lines are left when the echoes have been taken out (remover.py)?
            old: with the cut of T-2975, 13 ms behind every click, once. three: the same in three rounds, as the new one listens. beside: the new one with every cut BESIDE ms too late, so no echo is hit.
            Then up to 60 clicks of strangers are laid into the very echoes that are taken out, and up to 60 anywhere, 22 to 42 dB over the noise. Which of them does the click finder still list?
CALLS
2 take out  Every call that the finder of T-2871 lists. Which are echoes of the call before (who.py)? Which have a sure echo? Around each of these the sound is cleaned, in the same four ways, and the finder asked again.
            Then a call of a stranger is laid over the echo: the rhythm and the click of two other calls, somewhere between the echo and the call itself in loudness. Is it still listed?
            It must be listed before the cleaning. Up to six are tried until one is.
"""
import csv, datetime, gzip, json, pathlib, pickle, sys, time, traceback
from multiprocessing import get_context
import numpy as np
import places                                                    # sets the recorders, before all the others
import after as af, leaving as l, read_hours as rh, region, smear, whale as w
import remover as rm
from keep_clicks import CLICK, PIECE
from likeness import turn
from pairs import axis
from read_islands import runs
from way import whale as follow
from whales import OWN, PURE, WRONG, Minute, chains, echo_of, lines

BESIDE, LAID, LOUDNESS = 40., 60, (22., 42.)                    # ms; clicks; dB over the noise
TILE, BEFORE, AFTER, TOGETHER, SURE, DRAWS = 240., 3., 5., 8., 6., 6      # s: a stretch, sound around a call, calls closer than this are cleaned as one; dB over the clutter of a sure echo; strangers' calls that are tried
LINES, TURNED = 5, .2                                            # a clean recording: lines at least; lines with time turned round for each of them at most
WAYS = dict(new=(rm.ends, 0., rm.ROUNDS), old=(rm.fixed(), 0., 1), beside=(rm.ends, BESIDE, rm.ROUNDS), three=(rm.fixed(), 0., rm.ROUNDS))      # cut, ms too late, rounds
BANK = dict(hunt=[], call=[])
r2 = lambda v, n=2: round(float(v), n)


# ---------------------------------------------------------------- whales that hunt

def find(z, sense=1):
    """Minutes of echo lines: middle in s, delay in ms, drift in ms a second, score. sense -1: with time turned round."""
    if len(z["t"]) < 8: return []
    A, N = l.table(dict(L=z["L"], t=z["t"], s=z["s"]), len(z["L"]) / l.FB, sense); return sorted(lines(l, af, A, N))


def quiet(x):
    """The noise from which the click finder counts its dB."""
    y = w._thin(x, w.THIN, w.Q); w._high(y, w.HIGH); e = w._energy(y, 10)[2000:]; return float(np.median(e[:len(e) // w.BIN * w.BIN].reshape(-1, w.BIN).max(1)))


def shapes(z, x):
    """The loud clicks with the 20 ms after each, as T-2959 keeps them."""
    k = z["s"] >= CLICK; p = np.rint(z["t"][k] * w.FS).astype(int); ok = (p > 800) & (p < len(x) - 9000); p = p[ok]; q, C = turn(x, p, w.FS) if len(p) else (np.zeros(0, int), np.zeros((0, int(.02 * w.FS + 1) // 2), "c8"))
    small = lambda v: np.clip(np.rint(v * 125), -127, 127).astype("i1"); return q / w.FS, z["s"][k][ok].astype("f4"), z["k"][k][ok], small(C.real), small(C.imag)


def piece(x, t0):
    """Lines, lines with time turned round, tails, minutes of single whales, and the times of all loud clicks."""
    z = w.clicks(x); t, s, k, re, im = shapes(z, x); F, B, X, T = [], [], [], []
    if len(z["t"]) >= 8 and len(z["L"]) / l.FB >= 65: F, B = find(z), find(z, -1)
    E = 10 ** (z["L"].astype("f8") / 40); o = np.argsort(t); t = t[o]; q = dict(z, s=z["s"].astype("f4"))
    for mid, ms, way, score in F:
        c = smear.course(q, E, mid, ms, way) if ms >= 45 else None
        if c is not None: f = smear.fit(c[0]); T.append([r2(mid + t0, 1), r2(ms), r2(way, 1), r2(score), c[2], r2(f["T"], 3), r2(f["shift"]), r2(f["out"]), r2(smear.fit(c[1])["T"], 3)])
        a, b = np.searchsorted(t, [mid - 30, mid + 30])
        if ms < 25 or b - a < OWN: continue
        y = np.nonzero(echo_of(E, l.FB, t[a:b], mid, ms, way) >= 2.)[0] + a
        if len(y) < OWN: continue
        chance = np.mean([np.mean(echo_of(E, l.FB, t[a:b], mid, ms + d, way) >= 2.) for d in WRONG if ms + d >= 14]); pure = max((len(y) - chance * (b - a)) / max(1 - chance, .1), 0) / len(y)
        if pure >= PURE and len(y) * pure >= OWN: X.append(Minute(mid=(mid + t0) / 60, ms=ms, way=way, score=score, n=len(y), pure=pure, u=(t[y] - mid) / 60, at=t[y] + t0, raw=(re, im, o[y]), loud=float(np.median(s[o[y]])), k=np.median(k[o[y]], 0)))
    return z, F, B, T, X, (t + t0, rh.tops(x, dict(t=t)))


def near(f, G): return any(abs(f[0] - g[0]) <= 15 and abs(f[1] + f[2] * (g[0] - f[0]) - g[1]) <= 6 for g in G)


def lay(x, T, level, g):
    """x with clicks of the bank at the times T, level dB over the noise. One level: a call, all its clicks alike. Many levels: single clicks of whales that hunt."""
    y = x.copy(); n = quiet(x); one = isinstance(level, float); B = BANK["call" if one else "hunt"]; q = B[g.integers(len(B))]
    for t, v in zip(T, np.broadcast_to(level, len(T))):
        q = q if one else B[g.integers(len(B))]; i = int((t - .001) * w.FS)
        if 0 <= i < len(y) - len(q): y[i:i + len(q)] += q * np.float32(np.sqrt(n * 10 ** (v / 10)))
    return y


def cleaned(x, seed):
    """One piece without its echoes: every line of 25 ms or more and whether it is gone in each of the WAYS, the number of clicks, and the strangers."""
    o, own = {}, None
    for key, (cut, beside, rounds) in WAYS.items():
        y, z, G, done = rm.out_of_hunting(x, w, lines, echo_of, find, cut, rounds, beside); o[key] = z, G, done; del y
    z = w.clicks(x); F = [f for f in find(z) if f[1] >= rm.EARLY]; L = [[*map(r2, f), *(int(not near(f, o[k][1])) for k in WAYS)] for f in F]; n = [len(z["t"])] + [len(o[k][0]["t"]) for k in WAYS]; W = []; g = np.random.default_rng(seed)
    for d in o["new"][2]:
        if d["round"]: continue
        at = lambda c: c + (d["ms"] + d["way"] * (c - d["mid"])) / 1e3; W += [(at(c) + d["begins"] / 1e3, at(c) + d["ends"] / 1e3) for c in z["t"][(z["t"] >= d["mid"] - 30) & (z["t"] < d["mid"] + 30) & (z["s"] >= rm.SELF)]]
    if not W: return L, n, [], o["new"][2]
    T = sorted([(g.uniform(*W[i]), 1) for i in g.choice(len(W), min(LAID, len(W)), replace=False)] + [(u, 0) for u in g.uniform(1, len(x) / w.FS - 1, LAID)]); keep = []
    for q in T:
        if 1 < q[0] < len(x) / w.FS - 1 and (not keep or q[0] - keep[-1][0] > .03): keep.append(q)
    T, inside = (np.array(v) for v in zip(*keep)); level = g.uniform(*LOUDNESS, len(T)); x2 = lay(x, T, level, g); a = w.clicks(x2); b = rm.out_of_hunting(x2, w, lines, echo_of, find)[1]; there = lambda q, t: int(len(q["t"]) and np.abs(q["t"] - t).min() < .0015)
    return L, n, [[r2(t, 3), int(i), r2(v, 1), there(a, t), there(b, t)] for t, i, v in zip(T, inside, level)], o["new"][2]


def one_hour(j):
    r, out = j; name, size, dep = r["file"], int(r["bytes"]), r["deployment"]; t = time.time(); stem = f"p_{dep}_{w.stamp(name)}"; note = dict(kind="hours", recording=stem, place=r["place"], deployment=dep, file=name, bytes=size)
    try:
        data, got, sha = rh.fetch(name, size); view = memoryview(data); far = w.fetch; w.fetch = lambda n, a, b: bytes(view[a:b]); w.HEAD.clear(); P, F, B, T, X, H = [], [], [], [], [], []
        try:
            n = w.length(name); S = runs(name)
            for a, b, late in S:
                for s in np.arange(a, min(b, n) - 20, PIECE):
                    e = min(s + PIECE, b, n); x, t0 = rh.cut(name, size, s, e); z, f, g, tails, m, h = piece(x, t0 + late); i = len(P); P.append([i, r2(t0 + late, 1), r2(e - s, 1), len(z["t"]), len(h[0]), r2(10 * np.log10(quiet(x[:6 * w.FS]))), s, e, sum(q[1] >= rm.EARLY for q in f)])
                    F += [[i, 1, r2(q[0] + t0 + late, 1), *map(r2, q[1:])] for q in f]; B += [[i, -1, r2(q[0] + t0 + late, 1), *map(r2, q[1:])] for q in g]; T += [[i, *q] for q in tails]; X += m; H.append(h)
            best = max(P, key=lambda p: p[-1]); clean = None
            if best[-1] and len(F) >= LINES and len(B) <= TURNED * len(F): x, _ = rh.cut(name, size, best[6], best[7]); L, clicks, laid, done = cleaned(x, int(w.clock(name))); clean = dict(piece=best[0], lines=L, clicks=clicks, laid=laid, done=[[d["round"], r2(d["mid"], 1), r2(d["ms"]), d["clicks"], r2(d["begins"]), r2(d["ends"]), r2(d["top"])] for d in done])
        finally: w.fetch = far; view.release()
        at, top = (np.concatenate(v) for v in zip(*H)); o = np.argsort(at); at, top = at[o], top[o]; rate = w.FS / 2; D = axis(rate)[2]; place, depth = region.place(stem + ".npz"), region.depth(stem + ".npz"); W = []
        for q, c in enumerate(chains(X, least=3) if X else []): M = [dict(rh.one_minute(X[v], rate, at, top), k=X[v]["k"]) for v in c]; W.append(dict(follow(M, depth, region.mic(place), D), place=place, file=stem, whale=q, rate=rate, M=M))
        pickle.dump(W, open(pathlib.Path(out) / (stem + ".pkl"), "wb")); note.update(md5_right=got == r["md5"], sha256=sha, seconds=r2(n), rests=len(S) - 1, pieces=[p[:6] for p in P], lines=F + B, tails=T, clean=clean, whales=len(W))
    except Exception as e: note.update(error=repr(e)[:300]); traceback.print_exc()
    (pathlib.Path(out) / (stem + ".json")).write_text(json.dumps(note, default=float)); return f"{stem} {note.get('error') or str(len(F)) + ' lines, turned round ' + str(len(B)) + ', ' + str(len(W)) + ' whales, cleaned ' + (str([sum(q[k] for q in clean['lines']) for k in (4, 5, 6)]) + ' of ' + str(len(clean['lines'])) if clean else '-')} {time.time() - t:.0f} s"


# ---------------------------------------------------------------- calls

def text(g): return " ".join(f"{1e3 * v:.1f}" for v in np.diff(g["T"]))


def one_stretch(j):
    r, out = j; name, size, dep, tile = r["file"], int(r["bytes"]), r["deployment"], int(r["tile"]); t = time.time(); stem = f"c_{dep}_{w.stamp(name)}_{tile}"; note = dict(kind="calls", stretch=stem, place=r["place"], deployment=dep, encounter=r["encounter"], file=name, tile=tile)
    try:
        last = w.window(region.depth(f"p_{dep}_{w.stamp(name)}.npz") - region.mic(region.place(f"p_{dep}_{w.stamp(name)}.npz"))); C, laid, sound = [], [], 0.
        for ra, rb, late in runs(name):
            a, b = max(tile * TILE, ra), min((tile + 1) * TILE, rb)
            if b - a < 10: continue
            x, t0 = rh.cut(name, size, max(ra, a - BEFORE), min(rb, b + AFTER)); sound += b - a; z = w.clicks(x); G = [g for g in w.groups(z) if w.kind(g)]; echo = rm.copies(G); hosts = []
            for i, g in enumerate(G):
                if not a <= g["T"][0] + t0 < b: continue
                n = len(g["T"]); e = rm.measure(w, z, g, last); C.append(dict(start=r2(g["T"][0] + t0 + late, 4), gaps=text(g), level=r2(g["s"], 1), kind=w.kind(g), echo=int(i in echo), heard=int(rm.heard(e, n)), sure=int(rm.heard(e, n, SURE)), strong=int(rm.strong(e, n)), ms=e["loud_ms"] if rm.strong(e, n) else e["ms"], back=int(rm.heard(e, n, back=True)), sure_back=int(rm.heard(e, n, SURE, True)), at=g["T"][0] + t0))
                if C[-1]["sure"] and i not in echo: hosts.append(C[-1])
            groups = []
            for c in hosts: groups[-1].append(c) if groups and c["at"] - groups[-1][-1]["at"] < TOGETHER else groups.append([c])
            for q in groups:
                y, u0 = rh.cut(name, size, max(ra, q[0]["at"] - BEFORE), min(rb, q[-1]["at"] + 1.5 + AFTER)); now = {}
                for key, (cut, beside, rounds) in WAYS.items(): _, z2, first, G2, done = rm.out_of_calls(y, w, last, cut, rounds, beside); now[key] = z2, G2, done
                L = [g for g in first if w.kind(g)]; echo = rm.copies(L)
                for i, g in enumerate(L):                                  # every call that the finder lists in this piece of sound
                    c = next((c for c in C if abs(c["at"] - g["T"][0] - u0) < .02 and c["gaps"].count(" ") == len(g["T"]) - 2), None)
                    if c is None or "new_same" in c: continue
                    for key, (z2, G2, done) in now.items():
                        k = next((h for h in G2 if rm.same(g, h)), None); c[key + "_same"] = int(k is not None and w.kind(k) == w.kind(g))
                        if c in q: c[key + "_gone"] = int(k is None or not rm.heard(rm.measure(w, z2, k, last), len(k["T"]))); mine = [d for d in done if abs(d["start"] - g["T"][0]) < .01]; key == "new" and mine and c.update(rounds=len(mine), begins=r2(mine[0]["begins"]), ends=r2(mine[0]["ends"]), top=r2(mine[0]["top"]))
                g = np.random.default_rng(int(1e3 * (q[0]["start"] + w.clock(name))) % 2 ** 32); h = next((h for h in first if abs(h["T"][0] + u0 - q[0]["at"]) < .01), None); mine = [d for d in now["new"][2] if h is not None and not d["round"] and abs(d["start"] - h["T"][0]) < .01]
                for _ in range(DRAWS if mine else 0):                       # a stranger's call over the echo of the first of them
                    top = mine[0]["top"]; T = h["T"][0] + mine[0]["ms"] / 1e3 + g.uniform(-.1, .1) + np.r_[0, np.cumsum(GAPS[g.integers(len(GAPS))])] / 1e3; over = g.uniform(0, max(-top, 1.)); level = float(h["s"] + top + over); y2 = lay(y, T, level, g); s = dict(T=T)
                    if not any(rm.same(s, k) and w.kind(k) for k in w.groups(w.clicks(y2))): continue
                    laid.append(dict(start=r2(T[0] + u0 + late, 3), gaps=text(s), level=r2(level, 1), over=r2(over, 1), after=int(any(rm.same(s, k) and w.kind(k) for k in rm.out_of_calls(y2, w, last)[3])))); break
        note.update(sound=r2(sound, 1), calls=C, laid=laid)
    except Exception as e: note.update(error=repr(e)[:300]); traceback.print_exc()
    (pathlib.Path(out) / (stem + ".json")).write_text(json.dumps(note, default=float)); H = [c for c in note.get("calls", []) if "new_gone" in c]; return f"{stem} {note.get('error') or str(len(C)) + ' calls, ' + str(sum(c['echo'] for c in C)) + ' of them echoes, ' + str(len(H)) + ' with a sure echo, gone new ' + str(sum(c['new_gone'] for c in H)) + ', old ' + str(sum(c['old_gone'] for c in H)) + ', beside ' + str(sum(c['beside_gone'] for c in H)) + ', three ' + str(sum(c['three_gone'] for c in H)) + '; strangers ' + str(sum(q['after'] for q in laid)) + ' of ' + str(len(laid))} {time.time() - t:.0f} s"


# ---------------------------------------------------------------- the clicks and rhythms that are laid in

def wave(x, z, i):
    """1 ms before to 6 ms after the peak of a click, brought softly to nothing at both ends, with energy 1 in the measure of the click finder."""
    a = int((z["t"][i] - .001) * w.FS); q = x[a:a + int(.007 * w.FS)].astype("f4").copy(); r = int(.0005 * w.FS); q[:r] *= np.linspace(0, 1, r); q[-2 * r:] *= np.linspace(1, 0, 2 * r); y = w._thin(np.r_[np.zeros(4000, "f4"), q, np.zeros(4000, "f4")], w.THIN, w.Q); w._high(y, w.HIGH); return q / np.sqrt(float(w._energy(y, 10).max()))


def loud_clicks(r, each=3, top=38.):
    a, b, _ = runs(r["file"])[0]; x, t0 = rh.cut(r["file"], int(r["bytes"]), a, min(b, a + 75)); z = w.clicks(x); t = z["t"]; k = [i for i in np.flatnonzero(z["s"] >= top) if (i == 0 or t[i] - t[i - 1] > .02) and (i + 1 == len(t) or t[i + 1] - t[i] > .03) and .01 < t[i] < len(x) / w.FS - .01][:each]
    return [dict(kind="hunt", file=r["file"], bytes=r["bytes"], second=f"{t[i] + t0:.5f}", level=f"{z['s'][i]:.1f}") for i in k]


def second_click(j):
    r, n, s = j; t = float(r["start"]) + float(r["gaps"].split()[0]) / 1e3; x, t0 = rh.cut(n, s, max(0, t - .5), t + .5); z = w.clicks(x); i = int(np.argmin(np.abs(z["t"] + t0 - t))) if len(z["t"]) else -1
    return [dict(kind="call", file=n, bytes=s, second=f"{z['t'][i] + t0:.5f}", level=f"{z['s'][i]:.1f}")] if i >= 0 and abs(z["t"][i] + t0 - t) < .001 and .01 < z["t"][i] < .98 else []


def bank(known, out, many=60):
    """hunt: single clicks of 38 dB or more over the noise with 20 ms before and 30 ms after without another click, at most three in the first 75 s of each known recording, in the order of the list. Not from Kauai, Howland and Samoa, where much that clicks is no sperm whale (T-3987).
    call: the second click of the loudest calls of T-2994. 60 of each."""
    K = [r for r in csv.DictReader(open(known)) if r["place"] not in ("Kauai", "Howland", "Samoa")]; C = sorted(OLD_CALLS(), key=lambda r: -float(r["level"]))[:2 * many]; names = {d: {w.stamp(n): (n, s) for n, s, _ in w.recordings(d)} for d in sorted({r["deployment"] for r in C})}
    with get_context("fork").Pool(8) as pool: A = [q for v in pool.map(loud_clicks, K[:2 * many], 1) for q in v][:many]; B = [q for v in pool.map(second_click, [(r, *names[r["deployment"]][r["file"]]) for r in C], 1) for q in v][:many]
    with open(out, "w", newline="") as f: q = csv.DictWriter(f, list(A[0]), lineterminator="\n"); q.writeheader(); q.writerows(A + B)
    print(len(A), "clicks of whales that hunt,", len(B), "clicks of calls, from", len({r["file"] for r in A + B}), "recordings")


def OLD_CALLS(): return [r for r in csv.DictReader(open(places.HERE.parent / "deep-callers" / "mended" / "whole.csv")) if r["kind"]]


def one_wave(r): s = float(r["second"]); x, t0 = rh.cut(r["file"], int(r["bytes"]), max(0, s - .5), s + .5); z = w.clicks(x); return r["kind"], wave(x, z, int(np.argmin(np.abs(z["t"] + t0 - s))))


def load():
    """Fills the bank. Gives the rhythms of all calls that T-2994 lists, ms."""
    with get_context("fork").Pool(8) as pool:
        for kind, q in pool.map(one_wave, list(csv.DictReader(open(places.HERE / "bank.csv")))): BANK[kind].append(q)
    return [[float(v) for v in r["gaps"].split()] for r in OLD_CALLS()]


# ---------------------------------------------------------------- tables

def tables(out, folder):
    pathlib.Path(folder).mkdir(exist_ok=True); J = [json.loads(f.read_text()) for f in sorted(pathlib.Path(out).glob("*.json"))]; H, S = [j for j in J if j["kind"] == "hours"], [j for j in J if j["kind"] == "calls"]; folder = pathlib.Path(folder); T = {}
    T["recordings"] = [dict({k: j.get(k, "") for k in "recording place deployment file bytes sha256 md5_right seconds rests whales".split()}, lines=sum(q[1] > 0 for q in j.get("lines", [])), turned=sum(q[1] < 0 for q in j.get("lines", [])), error=j.get("error", "")) for j in H]; ok = [j for j in H if "error" not in j]
    T["pieces"] = [dict(zip("recording piece start_s sound_s clicks loud noise_db".split(), [j["recording"], *p])) for j in ok for p in j["pieces"]]
    T["lines"] = [dict(zip("recording piece sense mid_s ms way score".split(), [j["recording"], *p])) for j in ok for p in j["lines"]]
    T["tails"] = [dict(zip("recording piece mid_s ms way score clicks tail_ms shift_ms out click_ms".split(), [j["recording"], *p])) for j in ok for p in j["tails"]]
    T["cleaned"] = [dict(zip(["recording", "piece", "mid_s", "ms", "way", "score", *WAYS], [j["recording"], j["clean"]["piece"], *p])) for j in ok if j["clean"] for p in j["clean"]["lines"]]
    T["cleaned_clicks"] = [dict(zip(["recording", "piece", "before", *WAYS], [j["recording"], j["clean"]["piece"], *j["clean"]["clicks"]])) for j in ok if j["clean"]]
    T["cuts"] = [dict(zip("recording round mid_s ms clicks begins_ms ends_ms top_db".split(), [j["recording"], *p])) for j in ok if j["clean"] for p in j["clean"]["done"]]
    T["laid"] = [dict(zip("recording second in_echo level before after".split(), [j["recording"], *p])) for j in ok if j["clean"] for p in j["clean"]["laid"]]; M = []
    for j in ok:
        for q in pickle.load(open(pathlib.Path(out) / (j["recording"] + ".pkl"), "rb")): M += [dict(recording=j["recording"], whale=q["whale"], mid_min=r2(m["mid"], 3), ms=r2(m["ms"]), way=r2(m["way"], 1), clicks=m["n"], pure=r2(m["pure"], 3), loud=r2(m["loud"], 1), **{f"band{i}": r2(v) for i, v in enumerate(m["k"])}) for m in q["M"]]
    T["minutes"] = M; T["stretches"] = [dict({k: j.get(k, "") for k in "stretch place deployment encounter file tile sound error".split()}, calls=len(j.get("calls", [])), laid=len(j.get("laid", []))) for j in S]; ok = [j for j in S if "error" not in j]
    T["calls"] = [dict({k: j[k] for k in ("stretch", "place", "encounter")}, **{k: c.get(k, "") for k in ["start", "gaps", "level", "kind", "echo", "heard", "sure", "strong", "ms", "back", "sure_back", *(f"{q}_{v}" for q in WAYS for v in ("gone", "same")), "rounds", "begins", "ends", "top"]}) for j in ok for c in j["calls"]]; T["laid_calls"] = [dict({k: j[k] for k in ("stretch", "place", "encounter")}, **c) for j in ok for c in j["laid"]]
    for k, R in T.items():
        if not R: print(k, "empty"); continue
        with gzip.GzipFile(folder / f"{k}.csv.gz", "wb", mtime=0) as f: f.write((",".join(R[0]) + "\n" + "".join(",".join("" if v is None else str(v) for v in r.values()) + "\n" for r in R)).encode())
        print(k, len(R), "rows", (folder / f"{k}.csv.gz").stat().st_size, "bytes")
    with open(folder / "weather_in.csv", "w", newline="") as f:                       # for ../echo-and-waves/weather.py: where and when, the middle of each recording
        o = csv.writer(f, lineterminator="\n"); o.writerow("call time lat lon".split())
        for j in H:
            if "error" not in j: q = places.islands.RECORDERS[j["deployment"]]; o.writerow([j["recording"], datetime.datetime.fromtimestamp(w.clock(j["file"]) + (j["pieces"][-1][1] + j["pieces"][-1][2]) / 2, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"), q["lat"], q["lon"]])


if __name__ == "__main__":
    what, table, out = sys.argv[1:4]
    if what in ("tables", "bank"): (tables if what == "tables" else bank)(table, out); sys.exit()
    pathlib.Path(out).mkdir(parents=True, exist_ok=True); GAPS = load(); w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3); t = time.time(); R = list(csv.DictReader(open(table)))
    name = (lambda r: f"p_{r['deployment']}_{w.stamp(r['file'])}") if what == "hours" else (lambda r: f"c_{r['deployment']}_{w.stamp(r['file'])}_{r['tile']}"); todo = [(r, out) for r in R if not (pathlib.Path(out) / (name(r) + ".json")).exists()]
    with get_context("fork").Pool(int(sys.argv[4]) if sys.argv[4:] else 4, maxtasksperchild=8) as pool:
        for i, s in enumerate(pool.imap_unordered(one_hour if what == "hours" else one_stretch, todo, 1), 1): print(i, "of", len(todo), s, "|", round(time.time() - t), "s in all", flush=True)
