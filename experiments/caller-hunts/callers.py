"""Do hunting clicks begin from the direction of a call within 30 s after it, and can that be foretold? Sea-floor recorders at Blake Escarpment, all rules in plan.md.

python3 callers.py make LIST          writes rows.csv from the public list of T-3198
python3 callers.py calls              the calls and the forecasts: how many, where, how much room beside them. Reads no clicks
python3 callers.py fetch FOLDER       gets the public click tables named in inputs.csv and checks them, 220 MB
python3 callers.py gate FOLDER        what the test can see. Reads only recordings in which nobody has found a call
python3 callers.py rehearse FOLDER N  the whole score with every recording exchanged for one without a call, N times
python3 callers.py hosts K            which recording stands in for which in rehearsal K, for second.py
python3 callers.py score FOLDER TABLE the score, once. TABLE is written: every recording, its hunts and how many there would be elsewhere. Refused before 29 December 2026, 12:00 UTC. Not to be run before the outputs of T-3198 are public
python3 callers.py again TABLE        both questions once more from that table alone"""
import collections, concurrent.futures, csv, datetime, gzip, hashlib, math, pathlib, sys, urllib.request
if "--help" in sys.argv or len(sys.argv) < 2: print(__doc__); raise SystemExit
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import steady as rule
from steady import BOUT, CONE, beside, cosd, elsewhere, moved, steady, taken, unit

KHZ = 4.6                                                 # a click is centred below, as in T-3198
MOVES, DRAWS, LEVEL = 9999, 2000, 0.05
FEW = 40, 10                                              # fewer calls out of silence, or encounters, decide nothing
DOMINICA = 0.05                                           # question 1: about so many more hunts than usual if the callers do as tagged whales and all of them are heard, laid.txt
OPENS = datetime.datetime(2026, 12, 29, 12, tzinfo=datetime.timezone.utc)
SEED, WAIT = 2152, ((3, 15), (3, 27))                     # planted hunts begin so many s after a call, or after a row: off Dominica 4 to 7 and 6 to 18 for the middle half
PLACES, WHALES, TRIES = 24, 2, 400                        # gate: recordings without a call for each with calls, whales of each for hunts, and made-up studies
FIELDS = ["recorder", "recording", "seconds", "first", "last", "gap", "bearing", "height", "asked", "caller", "closed", "out"]
ALONE = "no whale within 2 h"                             # why T-3198 does not ask 48 of the rows
QUESTIONS = "1. Does a hunt begin where a call ends?", "2. Can it be foretold after any row?"


# ------------------------------------------------------------------ calls and forecasts
def make(path):
    closed = {(r["path"].split("amar")[1][:3], r["path"].split("/")[-1].split(".")[1]) for r in csv.DictReader(open(HERE.parent / "adeon-coupling-files.csv")) if r["split"] == "held"}
    with open(HERE / "rows.csv", "w", newline="") as f:
        out = csv.DictWriter(f, FIELDS, lineterminator="\n"); out.writeheader()
        for r in csv.DictReader(open(path)):
            gap = (float(r["last"]) - float(r["first"])) / (int(r["clicks"]) - 1); asked = not r["out"]
            out.writerow({**{k: r[k] for k in FIELDS if k in r}, "gap": f"{gap:.3f}", "asked": int(asked), "caller": r["caller"] if asked or r["out"] == ALONE else "", "closed": int((r["recorder"][-3:], r["recording"]) in closed)})


def rows():
    return [dict(key=(r["recorder"], r["recording"]), a=float(r["first"]), z=float(r["last"]), u=unit(float(r["bearing"]), float(r["height"])), gap=float(r["gap"]), end=float(r["seconds"] or 0), asked=r["asked"] == "1", alone=r["out"] == ALONE,
                 caller=r["caller"], closed=r["closed"] == "1") for r in csv.DictReader(open(HERE / "rows.csv"))]


def numbered(out):
    """In order of time, with the number of the encounter: dates at most two days apart are one."""
    out.sort(key=lambda b: (b["key"][1], b["key"][0], b["a"])); day = [datetime.datetime.strptime(b["key"][1][:8], "%Y%m%d").toordinal() for b in out]
    for b, e in zip(out, np.cumsum([0] + [y - x > 2 for x, y in zip(day, day[1:])])): b["encounter"] = int(e)
    return out


def by_recording(A):
    out = collections.defaultdict(list)
    for b in A: out[b["key"]].append(b)
    return out


def calls():
    """Question 1. Rows from one direction, each beginning less than 60 s after the last one ended and within 10 degrees of it, are one call. It counts if T-3198 asks one of its rows. Its end is known only a minute later."""
    out = []
    for key, some in sorted(by_recording(rows()).items()):
        here = []
        for r in sorted(some, key=lambda r: r["a"]):
            old = next((b for b in here if r["a"] - b["z"] < BOUT and b["way"][-1] @ r["u"] > cosd(CONE)), None)
            if old is None: here.append(old := dict(key=key, a=r["a"], z=r["z"], way=[], gap=0, end=r["end"], asked=False, pulses=False, closed=r["closed"], fore=True, back=True))
            old["z"] = max(r["z"], old["z"]); old["way"].append(r["u"]); old["gap"] = max(old["gap"], r["gap"]); old["asked"] |= r["asked"]; old["pulses"] |= r["caller"] in ("own pulses", "as its neighbour")
        out += [{**b, "u": sum(b["way"]) / np.linalg.norm(sum(b["way"]))} for b in here if b["asked"]]
    return numbered(out)


def forecasts(which=lambda r: r["asked"]):
    """Question 2. The rows T-3198 asks, with two marks. fore: a forecast is made 3 s after the row. back: the same with time running backwards, for the mirror image. Rows with neither are left out."""
    out = []
    for some in by_recording(numbered([{**r, "pulses": r["caller"] == "own pulses"} for r in rows() if which(r)])).values():
        out += [{**b, "fore": bool(x), "back": bool(y)} for b, x, y in zip(some, *rule.asked([(b["a"], b["z"], b["u"]) for b in some])) if x or y]
    return out


def near_or_not(r): return r["asked"] or r["alone"]                                     # also the rows T-3198 leaves out because no whale clicked within two hours of them
def own_pulses(r): return near_or_not(r) and r["caller"] == "own pulses"                # chosen by nothing that comes later than 3 s after the row


def has_room(b): return beside((np.zeros(max(int(b["end"] - rule.SPAN) + 1, 0), bool), [np.zeros(0)] * 5, None), b["a"], b["z"] - b["a"])[0, 0]


# ------------------------------------------------------------------ clicks
def fetch(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for r in csv.DictReader(open(HERE / "inputs.csv")):
        path = folder / r["file"]
        if not path.exists(): urllib.request.urlretrieve(r["from"], path)
        print(r["file"], "as in inputs.csv" if hashlib.sha256(path.read_bytes()).hexdigest() == r["sha256"] else "IS ANOTHER FILE")


def clicks(folder, recorder, names):
    """Second, direction and whale number of every click, without surface echoes. Recordings that the first table lacks come from the second one."""
    import duckdb
    con = duckdb.connect(); con.sql("set memory_limit='400MB'"); con.sql("set threads=1"); out = {}
    for file, only in ((f"{recorder}.parquet", ""), ("blake-codas-clicks.parquet", f"recorder = '{recorder}' and ")):
        left = [n for n in names if n not in out]
        for i in range(0, len(left), 40):
            part = left[i:i + 40]
            q = con.execute(f"""select recording, second::double t, bearing::double b, height::double h, coalesce(whale, -1)::int w, khz < {KHZ} and not echo as good from '{folder / file}'
                where {only}recording in ({','.join('?' * len(part))}) order by recording, second""", part).fetchnumpy(); at, good = np.asarray(q["recording"]), np.asarray(q["good"]).astype(bool)
            for n in np.unique(at): k = (at == n) & good; out[str(n)] = np.asarray(q["t"])[k], unit(np.asarray(q["b"])[k], np.asarray(q["h"])[k]), np.asarray(q["w"])[k]
    return out


# ------------------------------------------------------------------ the count
def most(k, n):
    """Upper end of the exact 95% interval of a share of k in n."""
    lo, hi = k / n, 1.0
    for _ in range(40): p = (lo + hi) / 2; lo, hi = (p, hi) if sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1)) > .025 else (lo, p)
    return hi


def seen(some, T):
    """The calls of one recording and their answers at every place: number of the encounter, forward, mirror image."""
    fore, back, pulses = (np.array([b[k] for b in some], bool) for k in ("fore", "back", "pulses")); return some[0]["encounter"], elsewhere(T, fore, pulses, 1), elsewhere(T, back, pulses, 3)


def judge(S, rng, moves=MOVES):
    """S: what `seen` gives for every recording."""
    enc, F = np.array([e for e, x, _ in S if x]), [x for _, x, _ in S if x]; M = [x for _, _, x in S if x]
    if not F: return dict(silent=0, encounters=0)
    n, hunts, pn, ph = np.array([[x[i] for x in F] for i in (0, 1, 3, 4)]); usual, pu = np.array([[x[i].mean() for x in F] for i in (2, 5)]); more = lambda k: (hunts[k].sum() - usual[k].sum()) / max(n[k].sum(), 1); all_ = np.ones(len(n), bool)
    drawn = sum(rng.choice(x[2], moves) for x in F); after, ended = sum(x[0] for x in M), sum(x[1] for x in M); before = sum(x[2].mean() for x in M); N, X = np.bincount(enc, n), np.bincount(enc, hunts - usual); pick = rng.integers(0, len(use := np.flatnonzero(N)), (DRAWS, len(use)))
    r = dict(silent=n.sum(), hunts=hunts.sum(), share=hunts.sum() / n.sum(), usual=usual.sum() / n.sum(), expected=usual.sum(), more=more(all_), p=(1 + (drawn >= hunts.sum()).sum()) / (1 + moves), alone=min(more(enc != e) for e in set(enc)), pulses=(ph.sum() - pu.sum()) / max(pn.sum(), 1),
             after=after, ended=ended, expected_ended=before, usual_ended=before / max(after, 1), mirror=(ended - before) / max(after, 1), encounters=len(use), hunted=(np.bincount(enc, hunts) > 0).sum(), fixed=sum(x[0] for x in F if len(x[2]) == 1))
    d = np.zeros(1 + max(e for e, _, _ in S)); [d.__setitem__(e, d[e] + sum(k * (x[1] - x[2].mean()) for k, x in ((1, f), (-1, m)) if x)) for e, f, m in S]; d = d[d != 0]
    r["turned"] = (1 + (rng.choice((-1, 1), (moves, len(d))) @ d >= d.sum() - 1e-9).sum()) / (1 + moves)      # time turned round in some of the encounters
    r["low"], r["high"] = np.percentile(X[use][pick].sum(1) / N[use][pick].sum(1), [2.5, 97.5]); r["high"] = max(r["high"], most(int(r["hunts"]), int(r["silent"])) - r["usual"])      # encounters drawn anew know nothing of hunts nobody saw
    return r


def reading(r, question):
    """The first that applies."""
    if r["silent"] < FEW[0] or r["encounters"] < FEW[1]: return "too few"
    if r["p"] > LEVEL: return "less than off Dominica if all are heard" if question == 0 and r["high"] < DOMINICA else "cannot tell"
    if r["alone"] < r["more"] / 2: return "it hangs on one encounter"
    if r["pulses"] < r["more"] / 2: return "not shown for callers with pulses alone"
    if r["turned"] > LEVEL: return "calls stand beside hunts, before or after we cannot tell"
    return "holds"


# ------------------------------------------------------------------ gate
def free():
    """Recordings of the tables in which a whale was followed and nobody has found a row like a coda: seconds of each."""
    known = {(r["recorder"], r["recording"]) for f in (HERE / "rows.csv", HERE.parent / "blake-calls" / "test.csv", HERE.parent / "blake-calls" / "open.csv") for r in csv.DictReader(open(f))}
    return {name: {r["recording"]: float(r["seconds"]) for r in csv.DictReader(gzip.open(HERE.parent / "whale-minutes" / "recordings" / f"{name}.csv.gz", "rt")) if r["whales"] != "0" and (name, r["recording"]) not in known}
            for name in sorted({b["key"][0] for b in calls()})}


def hosts(B, F, rng, n):
    """For every recording with calls, n others of the same recorder without a call and long enough. Its calls stay together."""
    out = []
    for key, some in sorted(by_recording(B).items()): ok = sorted(k for k, s in F[key[0]].items() if s >= max(b["z"] for b in some) + rule.SILENT + 1); out.append((key, some, list(rng.choice(ok, min(n, len(ok)), replace=False))))
    return out


def put(t, v, rows):
    """The clicks of a recording and what `taken` says of them, with the rows of another one laid into it: their clicks, evenly spaced. A row that is not over is heard like anything else."""
    for r in rows: n = round((r["z"] - r["a"]) / r["gap"]) + 1; t, v = np.concatenate([t, (r["a"] + np.arange(n) * (r["z"] - r["a"]) / (n - 1)).round(6)]), np.concatenate([v, np.tile(r["u"], (n, 1))])
    o = np.argsort(t, kind="stable"); return apart(t[o], v[o], rows)


def apart(t, v, rows): return t, v, *taken(t, v, [(r["a"], r["z"], r["u"]) for r in rows])


def turn(u, degrees, rng):
    s = np.cross(u, rng.normal(size=3)); return np.cos(np.radians(degrees)) * u + np.sin(np.radians(degrees)) * s / np.linalg.norm(s)


def work(job):
    """One lot of recordings without calls, for one question. The calls of a recording are laid into them as they are, and calls of their lengths just before a hunt that begins there or just after one that ends.
    Two more for a whale that is simply there: at any moment at which it does not hunt, and at any moment before its first hunt."""
    folder, name, long, todo, lengths, wait, seed = job; rng, other = np.random.default_rng(seed), np.random.default_rng([*seed, 1]); C = clicks(folder, name, sorted(long)); out = []
    for rec, (t, v, w) in C.items():
        end = long[rec]; near = {g: put(t, v, there) for g, _, there in todo.get(rec, ())}; out += [("none", g, np.stack([moved(steady(near[g][0], near[g][1], b["u"], end, *near[g][2:]), b["a"], b["z"] - b["a"], end) for b in some])) for g, some, _ in todo.get(rec, ())]; whales = [k for k in np.unique(w[w >= 0]) if (w == k).sum() >= 60]
        lay = lambda kind, u, a, x: out.append((kind, None, moved(steady(t, v, u, end), a, x, end)[None]))
        for kind in ("begins", "ends"):
            for k in rng.permutation(whales)[:WHALES]:
                g = v[w == k][:20] if kind == "begins" else v[w == k][-20:]; g = g.mean(0) / np.linalg.norm(g.mean(0)); f = np.flatnonzero(steady(t, v, g, end)[0])
                for x in rng.choice(lengths, 4) if len(f) else ():
                    a = f[0] - rng.uniform(*wait) - x if kind == "begins" else f[-1] + rule.SPAN + rng.uniform(*wait)
                    if has_room(dict(a=a, z=a + x, end=end)): lay(kind, turn(g, rng.uniform(0, 4), rng), a, x)
                if len(f) and (f[0] >= rule.SILENT + rule.APART or f[-1] + rule.SPAN + rule.SILENT + rule.APART <= end):
                    for x in other.choice(lengths, 4):
                        a = other.uniform(rule.SILENT, max(end - rule.SILENT - x, rule.SILENT + 1))
                        if has_room(dict(a=a, z=a + x, end=end)) and not ((f + rule.SPAN > a - rule.APART) & (f < a + x + rule.APART)).any():
                            lay("there", turn(g, other.uniform(0, 4), other), a, x); out += [("before", None, out[-1][2])] if a < f[0] else []
    return out


def missed(job):
    """Seconds at which a followed whale clicks steadily all the time, from 14 s before to 15 s after. At how many does no slow click come within 3 s? By rule 6, and by the two versions before it."""
    folder, name, long = job; out = np.zeros(4, int)
    for rec, (t, v, w) in clicks(folder, name, sorted(long)).items():
        for k in [k for k in np.unique(w[w >= 0]) if (w == k).sum() >= 60]:
            g = v[w == k].mean(0); g /= np.linalg.norm(g); f = steady(t, v, g, long[rec])[0]; z = np.arange(14, len(f)); z = z[f[z - 14] & f[z - 7] & f[z]]; out[0] += len(z)
            for i, rule.EARLIER in enumerate((2, 1, 0)): out[3 - i] += rule.quiet(rule.slow(t, v, g), z).sum()
    return out


def gate(folder):
    F = free(); rng = np.random.default_rng([SEED, 2]); print("How often does a whale that hunts all the time pass as silent, because no slow click comes from there in 3 s?")
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        for name, (n, now, first, second) in zip(F, pool.map(missed, [(folder, name, {k: F[name][k] for k in rng.choice(sorted(F[name]), min(PLACES * 5, len(F[name])), replace=False)}) for name in F])): print(f"  {name}: {now / n:.1%} of {n} seconds, by the version of 28 December, 02:53 UTC, {second / n:.1%}, by the one of 00:12 UTC {first / n:.1%}")
    print(flush=True); R = by_recording(rows())
    for question, B in enumerate((calls(), forecasts())):
        B = [b for b in B if has_room(b)]; rng = np.random.default_rng([SEED, question]); H = hosts(B, F, rng, PLACES); lengths = np.array([b["z"] - b["a"] for b in B]); jobs = []
        for name in F:
            todo = collections.defaultdict(list)
            for g, (key, some, there) in enumerate(H):
                if key[0] == name: [todo[n].append((g, some, R[key])) for n in there]
            for part in (sorted(F[name])[k:k + 25] for k in range(0, len(F[name]), 25)): jobs.append((folder, name, {n: F[name][n] for n in part}, {n: todo[n] for n in part if n in todo}, lengths, WAIT[question], [SEED, question, len(jobs)]))
        with concurrent.futures.ProcessPoolExecutor(4) as pool: got = [x for part in pool.map(work, jobs) for x in part]
        none, laid, kept = collections.defaultdict(list), collections.defaultdict(list), {}
        for kind, g, T in got: none[g].append(T) if kind == "none" else laid[kind].append(T)
        print(f"{QUESTIONS[question]}\n{len(B)} {('rows, %d with a forecast and %d of the mirror image,' % tuple(sum(b[k] for b in B) for k in ('fore', 'back'))) if question else 'calls'} from {len(H)} recordings, laid into recordings without a call ({sum(map(len, F.values()))} there are), each up to {PLACES} times:")
        x = sum(T[i, 0] * np.array([1, b["fore"], b["fore"], b["back"], b["back"]]) for g, (_, some, _) in enumerate(H) for T in none[g] for i, b in enumerate(some))
        print(f"  a hunt begins within 30 s after {x[2]} of {x[1]} out of silence ({x[2] / x[1]:.1%}), had ended within 30 s before {x[4]} of {x[3]} ({x[4] / x[3]:.1%})")
        for kind, j in (("begins", 1), ("ends", 3)): n = np.array([T[0, 0] for T in laid[kind]], float); print(f"  laid beside a hunt that {kind}: {len(n)}, silent on the other side {n[:, j].mean():.0%}, and then the hunt is found {n[:, j + 1].sum() / n[:, j].sum():.0%}")
        def once(some, T, name):
            """The same recording comes up in many studies."""
            k = (*name, *((b["fore"], b["back"], b["pulses"]) for b in some))
            if k not in kept: kept[k] = seen(some, T)[1:]
            return some[0]["encounter"], *kept[k]
        def studies(words, seed, kinds, half=False):
            """kinds: the share of the calls that are taken from each kind of the laid ones. half: only half of the recordings."""
            said, mean, top = collections.Counter(), [], np.cumsum(list(kinds.values()))
            for k in range(TRIES):
                r = np.random.default_rng([SEED, question, k, *seed]); S = []; use = set(r.permutation(len(H))[:len(H) // 2] if half else range(len(H)))
                for g, (key, some, _) in enumerate(H):
                    if g not in use: continue
                    j, stay = r.integers(len(none[g])), []
                    for i, b in enumerate(some):
                        d = r.random(); kind = next((q for q, x in zip(kinds, top) if d < x), "")
                        if kind: m = r.integers(len(laid[kind])); S.append(once([b], laid[kind][m], (kind, m)))
                        else: stay.append(i)
                    if stay: S.append(once([some[i] for i in stay], none[g][j][stay], (g, j, *stay)))
                x = judge(S, r, 999); said[reading(x, question)] += 1; mean.append((x["silent"], x["share"], x["usual"]))
            s = np.mean(mean, 0); print(f"  {words}: {s[0]:.0f} out of silence, seen {s[1]:.1%}, usual {s[2]:.1%} | " + ", ".join(f"{w} {c / TRIES:.1%}" for w, c in said.most_common()), flush=True)

        print(f"{TRIES} made-up studies each. Begins, ends: share that is laid just before a hunt that begins, or just after one that ends")
        for half, begins, ends in (((0, 0, 0), (0, .05, 0), (0, .10, 0), (0, .15, 0), (0, .19, .02), (0, .10, .10), (0, .19, .19), (1, 0, 0), (1, .10, 0), (1, .19, 0)) if question == 0 else ((0, 0, 0), (0, .04, 0), (0, .08, .01), (0, .12, 0), (0, .08, .08), (0, .12, .12), (1, 0, 0), (1, .08, 0), (1, .12, 0))):
            studies(f"{'half of the recordings, ' if half else ''}begins {begins:.0%} ends {ends:.0%}", (half, int(1000 * begins), int(1000 * ends)), {"begins": begins, "ends": ends}, half)
        print("The caller is simply there: a whale that hunts at another time of the recording, and its call says nothing")
        for kind, words in (("there", "it calls at any moment at which it does not hunt"), ("before", "it calls at any moment before its first hunt of the recording")):
            n = np.sum([T[0, 0] for T in laid[kind]], 0); print(f" {words}. {n[0]} such calls: a hunt begins within 30 s after {n[2] / n[1]:.1%} of those out of silence, had ended within 30 s before {n[4] / max(n[3], 1):.1%}")
            for q, share in enumerate((.25, .5, 1)): studies(f"{share:.0%} of the calls", (0, 0, 0, q, len(kind)), {kind: share})
        print(flush=True)


# ------------------------------------------------------------------ score
def told(words, r):
    if not r["silent"]: return f"{words:40s}none"
    return (f"{words:40s}{r['hunts']:3d} of {r['silent']:3d} = {r['share']:5.1%}, usual {r['expected']:5.2f} = {r['usual']:4.1%}, more by {100 * r['more']:+5.1f} ({100 * r['low']:+5.1f} to {100 * r['high']:+5.1f}), p {r['p']:.4f} | without one encounter {100 * r['alone']:+5.1f} at least, with pulses {100 * r['pulses']:+5.1f}"
            f" | {r['ended']:2d} of {r['after']:3d} ended before, usual {r['expected_ended']:5.2f} = {r['usual_ended']:4.1%}, turned round p {r['turned']:.4f} | {r['hunted']} of {r['encounters']} encounters | {r['fixed']} have no other place")


def verdict(words, said, q, before): return f"{words} {said if q == 0 or before == 'holds' else f'none, because question 1 does not hold (it would be: {said})'}"


def generators(): return [np.random.default_rng([SEED, q]) for q in (0, 1)]


def write(path, got):
    """got: for both questions, what `seen` says of every recording. places: at how many places (the true one is among them) so many hunts would begin beside its calls, or would have ended, as hunts:places."""
    packed = lambda x: " ".join(f"{h}:{n}" for h, n in sorted(collections.Counter(x.tolist()).items()))
    with open(path, "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n"); out.writerow(["question", "side", "recorder", "recording", "encounter", "silent", "hunts", "places", "pulses_silent", "pulses_hunts", "pulses_places"])
        for q, S in enumerate(got):
            for key, (e, *sides) in S.items():
                for side, x in zip(("begins after", "ended before"), sides):
                    if x: out.writerow([q + 1, side, *key, e, x[0], x[1], packed(x[2]), x[3], x[4], packed(x[5])])


def again(path):
    S = [collections.defaultdict(lambda: [0, None, None]) for _ in QUESTIONS]; said = []; wide = lambda s: np.repeat(*np.array([[int(k) for k in x.split(":")] for x in s.split()]).T)
    for r in csv.DictReader(open(path)): x = S[int(r["question"]) - 1][r["recorder"], r["recording"]]; x[0] = int(r["encounter"]); x[1 + (r["side"] == "ended before")] = (int(r["silent"]), int(r["hunts"]), wide(r["places"]), int(r["pulses_silent"]), int(r["pulses_hunts"]), wide(r["pulses_places"]))
    for q, (title, rng) in enumerate(zip(QUESTIONS, generators())): r = judge([tuple(x) for x in S[q].values()], rng); said.append(reading(r, q)); print(title, told("all", r), verdict("READING:", said[q], q, said[0]), sep="\n")


def report(folder, A, names, rngs, brief=False, laid=False, table=None):
    """A: the length of every recording. names: for the recording of a call, the one whose clicks are read. laid: that is another one, and the rows are laid into it. table: where to write what `again` needs."""
    C, R, kept, got = {}, collections.defaultdict(list), {}, []
    for name in sorted({k[0] for k in names}): heard = clicks(folder, name, sorted({n for k, n in names.items() if k[0] == name})); C.update({k: heard[n] for k, n in names.items() if k[0] == name and n in heard})
    for r in rows(): R[r["key"]].append(r)
    for k, (t, v, _) in C.items(): C[k] = (put if laid else apart)(t, v, R[k])
    def flag(b):
        k = b["key"], *b["u"], b["end"], rule.CONE, rule.LEAST, rule.PACE, rule.EARLIER
        if k not in kept: t, v, *known = C[b["key"]]; kept[k] = steady(t, v, b["u"], b["end"], *known)
        return kept[k]
    def found(B): return {key: seen(some, np.stack([moved(flag(b), b["a"], b["z"] - b["a"], b["end"]) for b in some])) for key, some in by_recording(b for b in B if b["key"] in C).items()}
    main = calls, forecasts; mine = lambda q: [{**b, "end": A[b["key"]]} for b in main[q]() if b["key"] in A]
    if brief: return tuple(reading(judge(list(found(mine(q)).values()), rngs[q]), q) for q in (0, 1))
    def line(words, B, q, **other):
        keep = {k: getattr(rule, k) for k in other}; [setattr(rule, k, x) for k, x in other.items()]; S = found(B()); r = judge(list(S.values()), rngs[q]); [setattr(rule, k, x) for k, x in keep.items()]; print(told(words, r)); return S, r
    print(len({b["key"] for q in (0, 1) for b in mine(q)} - set(C)), "recordings are in none of the tables and are left out"); said = []
    for q, title in enumerate(QUESTIONS):
        print("\n" + title); S, r = line("all", lambda: mine(q), q); got.append(S); said.append(reading(r, q)); print(verdict("READING:", said[q], q, said[0]), "\nNo vote:")
        part = lambda k: lambda: [b for b in mine(q) if k(b)]
        for words, k in (("not in recordings T-1545 closed", lambda b: not b["closed"]), ("no row slower than 250 ms", lambda b: b["gap"] <= .25), *((("of one row", lambda b: len(b["way"]) == 1), ("of several rows", lambda b: len(b["way"]) > 1)) if q == 0 else ()),
                         *((name, lambda b, name=name: b["key"][0] == name) for name in sorted({k[0] for k in names}))): line(words, part(k), q)
        for words, which in (("also rows with no whale within 2 h", near_or_not), ("rows with own pulses, whale near or not", own_pulses)) if q else (): line(words, lambda: [{**b, "end": A[b["key"]]} for b in forecasts(which) if b["key"] in A], q)
        for words, other in (("within 15 s, out of 30 s", dict(SOON=15, SILENT=30)), ("within 60 s, out of 75 s", dict(SOON=60, SILENT=75)), ("within 120 s, out of 135 s", dict(SOON=120, SILENT=135)), ("within 6 degrees", dict(CONE=6.0)), ("within 15 degrees", dict(CONE=15.0)),
                             ("8 regular intervals", dict(LEAST=8)), ("10 regular intervals", dict(LEAST=10)), ("intervals of 0.3 s and more", dict(PACE=(0.3, 2.0), SLOW=0.3)), ("silence as on 28 December, 02:53 UTC", dict(EARLIER=2)), ("silence as on 28 December, 00:12 UTC", dict(EARLIER=1))): line(words, part(lambda b: True), q, **other)
        print("Every one after which a hunt begins: seconds from its end to the first steady 15 s, and seconds of silence before it")
        for b in mine(q):
            if b["key"] in C and b["fore"] and beside(f := flag(b), b["a"], b["z"] - b["a"])[0, 2]:
                s = np.flatnonzero(f[0]); old = s[s + rule.SPAN <= b["a"]]; print(f"  {' '.join(b['key'])} {s[s >= b['z'] + rule.APART][0] - b['z']:5.1f} {b['a'] - (old[-1] + rule.SPAN if len(old) else 0):6.0f}{'' if len(old) else ' or more'}  encounter {b['encounter']}{'  pulses' if b['pulses'] else ''}")
    if table: write(table, got)
    return tuple(said)


def lengths(): return {b["key"]: b["end"] for b in rows() if b["asked"] or b["alone"]}


def stand_ins(F, k):
    """Another recording for each one that has calls or forecasts with room."""
    rng = np.random.default_rng([SEED, int(str(k))]); return {key: there[0] for key, _, there in hosts([b for b in calls() + forecasts(near_or_not) if has_room(b)], F, rng, 1) if there}, rng


def write_hosts(k):
    F = free(); print("recorder,recording,host,seconds"); [print(*key, n, F[key[0]][n], sep=",") for key, n in stand_ins(F, k)[0].items()]


def rehearse(folder, n):
    F = free(); said = collections.Counter()
    for k in range(int(str(n))): H, rng = stand_ins(F, k); said[report(folder, {key: F[key[0]][h] for key, h in H.items()}, H, [rng, rng], brief=int(str(n)) > 1, laid=True)] += 1
    print(f"{n} times the whole score with every recording of a call exchanged for one without a call. Question 1, question 2:"); [print(f"  {c:3d}  {x}, {y}") for (x, y), c in said.most_common()]


def score(folder, table):
    if datetime.datetime.now(datetime.timezone.utc) < OPENS: raise SystemExit("Not before 29 December 2026, 12:00 UTC, and only after the outputs of T-3198 are public.")
    A = lengths(); report(folder, A, {k: k[1] for k in A}, generators(), table=table)


if __name__ == "__main__":
    what, rest = sys.argv[1], [pathlib.Path(x) for x in sys.argv[2:]]
    if what == "calls":
        for B, words, k in ((calls(), "calls", "fore"), (forecasts(), "rows with a forecast", "fore"), (forecasts(), "rows of the mirror image", "back"), (forecasts(near_or_not), "rows with a forecast, also where no whale clicked within 2 h", "fore"),
                            (forecasts(own_pulses), "rows with a forecast, those with own pulses, whale near or not", "fore")):
            B = [b for b in B if b[k]]; R = [b for b in B if has_room(b)]; n = np.bincount([b["encounter"] for b in R]); n = n[n > 0]; at = lambda B: len({b["key"] for b in B})
            print(f"{len(B)} {words} in {at(B)} recordings. {len(R)} have {rule.SILENT} s on both sides, in {at(R)} recordings and {len(n)} encounters, the largest with {n.max()}\n  by recorder", dict(sorted(collections.Counter(b["key"][0] for b in R).items())), "| with pulses", sum(b["pulses"] for b in R),
                  "| in recordings T-1545 closed", sum(b["closed"] for b in R), "| longer than a minute", sum(b["z"] - b["a"] > 60 for b in R), "| longest", f"{max(b['z'] - b['a'] for b in R):.1f} s", *(["| of one row", sum(len(b["way"]) == 1 for b in R)] if words == "calls" else []))
    else: {"make": make, "fetch": fetch, "gate": gate, "rehearse": rehearse, "hosts": write_hosts, "score": score, "again": again}[what](*rest)
