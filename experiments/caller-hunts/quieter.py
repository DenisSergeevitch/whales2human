"""Question 1 with a stricter silence, without a vote. The count of callers.py takes a whale for silent before its call if its clicks are not steady.
Here the tables may also hold no more than LIMIT slow clicks from within 10 degrees of the call in the 45 s before it. The clicks of a coda are not slow.
The last line counts loud hunts alone, after no slow click at all: before beginnings like these T-3944 seldom found faint clicks in the sound.

python3 quieter.py score FOLDER                                          to be run once, after the score of callers.py. Refused before 29 December 2026, 12:00 UTC
python3 quieter.py usual FOLDER N                                        N rehearsals in recordings without a call: how many of the hunts that are usual are left?
python3 quieter.py laid FOLDER CODAS.csv CLICKS.txt S06 WORLD N JOBS     N of the made-up studies of tags.py, with tagged whales in the place of the callers, counted with either silence. Not on Windows"""
import collections, copy, datetime, os, pathlib, pickle, sys
import numpy as np

if "--help" in sys.argv or len(sys.argv) < 3 or sys.argv[1] not in ("score", "usual", "laid"): sys.exit(print(__doc__))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import callers, steady as rule

LIMITS = None, 0, 3, 10                                   # None: as in callers.py. 3 is the line the page names, as many clicks as T-3944 allows before a beginning
WORDS = ["as it is"] + [f"at most {n} slow clicks before" for n in LIMITS[1:]] + ["none, and hunts of 18 dB or more"]
LOUD = 18.0                                               # dB over the background: from the rule without sound of T-3944


def stricter(T, clicking, a, long, end, limit):
    """T: what `moved` says of a call at its place and at every other. Out of silence it now comes only with few slow clicks in the 45 s before it. For the mirror image they are counted in the 45 s after it."""
    if limit is None: return T
    T, x, n = T.copy(), clicking[1][0], np.searchsorted; x = x[np.diff(x, prepend=-9.0) > rule.REPEAT]; p = np.r_[a, (a + np.arange(1, int(end))) % end].round(3); q = (p + long).round(3)
    T[:, 1:3] &= (n(x, p) - n(x, p - 45) <= limit)[:, None]; T[:, 3:] &= (n(x, q + 45) - n(x, q) <= limit)[:, None]; return T


def reader(folder, recorder, names):
    """Second, direction and loudness of the clicks that `callers.clicks` reads."""
    import duckdb
    con = duckdb.connect(); con.sql("set memory_limit='400MB'"); con.sql("set threads=1"); out = {}
    for file, only in ((f"{recorder}.parquet", ""), ("blake-codas-clicks.parquet", f"recorder = '{recorder}' and ")):
        for n in [n for n in names if n not in out]:
            q = con.execute(f"select second::double t, bearing::double b, height::double h, loud::double l, khz < {callers.KHZ} and not echo as good from '{folder / file}' where {only}recording = ? order by second", [n]).fetchnumpy()
            if len(q["t"]): k = np.asarray(q["good"]).astype(bool); out[n] = np.asarray(q["t"])[k], rule.unit(np.asarray(q["b"])[k], np.asarray(q["h"])[k]), np.asarray(q["l"])[k]
    return out


def loud(t, v, l, u, s, back):
    """Is it a loud whale that makes the window from second s on steady? It is found by the steps of `window` of steady.py. Then as in begin.py of T-3944 the middle loudness of all clicks within 4 degrees of it is taken,
    in the minute from its first click in that window on, or with back in the minute up to its last one. t, v, l: clicks around u."""
    near = v @ u > rule.cosd(rule.CONE + rule.TIGHT); q, w = t[near], v[near]; i, j = np.searchsorted(q, (s, s + rule.SPAN)); q, w = q[i:j], w[i:j]; like = w @ w.T > rule.cosd(rule.TIGHT); count, left = like.sum(1), np.ones(j - i, bool)
    while (n := np.where(left, count, 0)).max() > rule.LEAST:
        k = int(n.argmax()); g = np.median(w[like[k]], 0); g /= np.linalg.norm(g)
        if g @ u > rule.cosd(rule.CONE):
            p = q[w @ g > rule.cosd(rule.TIGHT)]; p = p[np.diff(p, prepend=-9.0) > rule.REPEAT]
            if rule.regular(np.diff(p)).sum() >= rule.LEAST: return np.median(l[(v @ g > rule.cosd(4)) & ((t > p[-1] - 60) & (t <= p[-1]) if back else (t >= p[0]) & (t < p[0] + 60))]) >= LOUD
        left &= w @ g <= rule.cosd(2 * rule.TIGHT); left[k] = False
    raise ValueError("no steady window")


def loudly(T, flag, t, v, l, over, u, a, long, end):
    """T: the answers with no slow click before the call. Of the hunts that begin after it only the loud ones count, of those that had ended before it too."""
    k = np.isinf(over) & (v @ u > rule.cosd(rule.CONE + rule.KIN)); t, v, l = t[k], v[k], l[k]; a = np.r_[a, (a + np.arange(1, int(end))) % end].round(3); z, at, known = (a + long).round(3), np.flatnonzero(flag), {}; T = T.copy()
    def ask(s, back):
        if (s, back) not in known: known[s, back] = loud(t, v, l, u, s, back)
        return known[s, back]
    for i in np.flatnonzero(T[:, 2]): T[i, 2] = ask(at[np.searchsorted(at, np.ceil(z[i] + rule.APART))], False)                              # the first steady window after the call
    for i in np.flatnonzero(T[:, 4]): T[i, 4] = ask(at[np.searchsorted(at, np.floor(a[i] - rule.APART - rule.SPAN), "right") - 1], True)      # the last one before it
    return T


def answers(some, t, v, over, begun, heard=None):
    """The calls of one recording with every silence. heard: its clicks with their loudness, if the loud hunts are asked too."""
    F = [rule.steady(t, v, b["u"], b["end"], over, begun) for b in some]; T = [rule.moved(f, b["a"], b["z"] - b["a"], b["end"]) for f, b in zip(F, some)]
    out = [[stricter(x, f, b["a"], b["z"] - b["a"], b["end"], n) for x, f, b in zip(T, F, some)] for n in LIMITS]
    if heard: out.append([loudly(x, f[0], *heard, b["u"], b["a"], b["z"] - b["a"], b["end"]) for x, f, b in zip(out[1], F, some)])
    return [callers.seen(some, np.stack(x)) for x in out]


def count(folder, A, names, laid):
    """For every silence what `seen` says of every recording. A and names as in `callers.report`."""
    C, L, R, S = {}, {}, collections.defaultdict(list), {}; [R[r["key"]].append(r) for r in callers.rows()]
    for name in sorted({k[0] for k in names}):
        for read, into in (callers.clicks, C), (reader, L): heard = read(folder, name, sorted({n for k, n in names.items() if k[0] == name})); into.update({k: heard[n] for k, n in names.items() if k[0] == name and n in heard})
    for key, some in callers.by_recording({**b, "end": A[b["key"]]} for b in callers.calls() if b["key"] in C).items():
        t, v, l = L[key]; S[key] = answers(some, *(callers.put if laid else callers.apart)(*C[key][:2], R[key]), (t, v, l, callers.apart(t, v, R[key])[2]))
    return [{k: x[i] for k, x in S.items()} for i in range(len(WORDS))]


def score(folder):
    if datetime.datetime.now(datetime.timezone.utc) < callers.OPENS: raise SystemExit("Not before 29 December 2026, 12:00 UTC, and only after the score of callers.py.")
    A = callers.lengths(); print(callers.QUESTIONS[0], "No vote")
    for words, S in zip(WORDS, count(folder, A, {k: k[1] for k in A}, False)): print(callers.told(words, callers.judge(list(S.values()), callers.generators()[0])))


def usual(folder, n):
    F, n = callers.free(), int(n); got = collections.defaultdict(list)
    for k in range(n):
        H, _ = callers.stand_ins(F, k)
        for i, S in enumerate(count(folder, {key: F[key[0]][h] for key, h in H.items()}, H, True)):
            for name in ("", *F): x = [f for key, (_, f, _) in S.items() if f and key[0].startswith(name)]; got[name, i].append((sum(f[0] for f in x), sum(f[2].mean() for f in x)))
    print(f"{n} rehearsals in recordings without a call. Calls out of silence, and hunts that would begin after them by chance, on average:")
    for name in ("", *F): print(f"  {name or 'all':12s}" + " | ".join(f"{words}: {np.mean([a for a, _ in got[name, i]]):5.1f}, {np.mean([b for _, b in got[name, i]]):4.2f}" for i, words in enumerate(WORDS)))


def laid(folder, codas, clicks, depths, world, n, jobs):
    """Question 1 in the very studies that `laid` of tags.py makes, with every silence. So the first line is the one of laid.txt. How loud those hunts would be nobody knows."""
    world, n, jobs = int(world), int(n), int(jobs); sys.argv = ["tags.py", codas, clicks, depths, folder, "10"]; import tags      # there is no world 10: everything is made ready and nothing counted
    words, how, heard, *more = tags.WORLDS[world]; them, company, share, detected = more + [tags.own, tags.other, tags.HEARD, tags.DETECTED][len(more):]
    def study(k):
        rng, S = np.random.default_rng([callers.SEED, world, k]), []
        for some, (key, _, hosts) in zip([x[1] for x in tags.H], tags.H):
            end = int(some[0]["end"]); t0, v0 = tags.there[key[0], str(hosts[rng.integers(len(hosts))])]; near = t0 < end; t0, v0 = t0[near], v0[near]; u = some[0]["u"]; rows, lost, beside, hunt = tags.piece(rng, end, how, them, company, share)
            if not rows: continue
            hunt = hunt[rng.random(len(hunt)) < detected] if rng.random() < heard else hunt[:0]; coda = lambda some: np.concatenate([np.zeros(0)] + [a + tags.quick[rng.integers(len(tags.quick))] * np.arange(6) for a, _ in some])
            mine = np.concatenate([hunt, coda(lost)]); g = callers.turn(u, rng.uniform(0, tags.COMPANY), rng); theirs = coda(beside); w = u + np.radians(.7) * rng.normal(size=(len(mine), 3)); w /= np.linalg.norm(w, axis=1)[:, None]
            called = np.concatenate([np.linspace(a, z, 6) for a, z in rows]); t = np.concatenate([t0, mine, theirs, called]); v = np.concatenate([v0, w, np.tile(g, (len(theirs), 1)), np.tile(u, (len(called), 1))]); o = np.argsort(t, kind="stable"); t, v = t[o], v[o]
            S.append(answers([dict(encounter=some[0]["encounter"], fore=True, back=True, pulses=some[rng.integers(len(some))]["pulses"], u=u, a=a, z=z, end=end) for a, z in tags.bouts(rows)], t, v, *rule.taken(t, v, [(a, z, u) for a, z in rows])))
            [rng.integers(len(some)) for _ in rows]                             # what tags.py draws for question 2
        r = [callers.judge([x[i] for x in S], copy.deepcopy(rng), 999) for i in range(len(LIMITS))]; return [(callers.reading(x, 0), x["silent"], x.get("hunts", 0), x.get("expected", 0)) for x in r]
    pipes = []
    for j in range(jobs):
        r, w = os.pipe()
        if not os.fork():
            with open(w, "wb") as f: pickle.dump([study(k) for k in range(j, n, jobs)], f)
            os._exit(0)
        os.close(w); pipes.append(open(r, "rb"))
    got = [x for p in pipes for x in pickle.load(p)]; print(f"{words}. {len(got)} studies")
    for i, silence in enumerate(WORDS[:len(LIMITS)]): x = [r[i] for r in got]; print(f"  {silence:32s}holds in {np.mean([a[0] == 'holds' for a in x]):4.0%} | {np.mean([a[2] for a in x]):5.2f} hunts of {np.mean([a[1] for a in x]):5.1f}, usual {np.mean([a[3] for a in x]):5.2f}")


if __name__ == "__main__": {"score": lambda f: score(pathlib.Path(f)), "usual": lambda f, n: usual(pathlib.Path(f), n), "laid": laid}[sys.argv[1]](*sys.argv[2:])
