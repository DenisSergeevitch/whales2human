"""Where the rule comes from: tagged whales off Dominica. Does a hunt begin within 30 s after the wearer's own call, and after any of its codas? Counts only.

python3 tags.py CODAS.csv CLICKS.txt S06_FOLDER                codas of S19A, clicks of S429C, depths of S06
python3 tags.py CODAS.csv CLICKS.txt S06_FOLDER FOLDER WORLD [JOBS]   what the test at Blake Escarpment would say with these whales in the place of the callers there, in recordings of that sea without a call.
                                                               FOLDER as for callers.py. WORLD 1 to 9: if they did as off Dominica, and if calls and hunts had nothing to do with each other. 0: how many clicks get lost there.
                                                               JOBS: so many processes side by side, 1 if not given. The answers are the same. Not on Windows"""
import collections, csv, os, pathlib, pickle, sys
if "--help" in sys.argv or len(sys.argv) not in (4, 6, 7): print(__doc__); raise SystemExit
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[2] / "tools")]
import s06
from steady import APART, BOUT, SILENT, SPAN, asked, beside, moved, steady, taken

YEAR = {106: 14, 114: 14, 119: 14, 61: 15, 78: 15, 85: 15, 90: 15, 91: 15, 97: 15, 100: 15, 103: 16, 115: 16, 133: 16, 134: 16}    # S19A names tags without the year
LISTED = {"sw16_134a": "sw16_134ad"}                      # another name in S429C
FAR = 60, 600                                             # s: moved calls lie so far from the true ones
at_once = np.array([1.0, 0, 0])                           # a tag has no directions: every click of the list is the wearer's


def bouts(codas):
    out = []
    for a, z in codas:
        if out and a - out[-1][1] < BOUT: out[-1][1] = max(z, out[-1][1])
        else: out.append([a, z])
    return [tuple(x) for x in out]


codas = collections.defaultdict(list)                     # tag: first click, last click, is it the wearer's?
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    if r["Focal"]: codas[f"sw{YEAR[int(r['Tag'][2:5])]}_{r['Tag'][2:]}"].append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), float(r["Focal"]) == 1))
want, clicks = {LISTED.get(t, t): t for t in codas}, collections.defaultdict(list)
with open(sys.argv[2]) as f:
    next(f)
    for line in f:
        _, t, tag, _ = line.split()[:4]
        if (tag := tag.strip('"')) in want: clicks[want[tag]].append(float(t))
flag, depth, hunting = {}, {}, {}
for tag, rows in codas.items():
    t = np.sort(clicks[tag])
    if tag == "sw15_091a": t = np.concatenate([t[t < 6432], t[t > 6443.23] - 11.23])          # its codas and depths skip 11.23 s that the click list counts, T-429
    same = np.tile(at_once, (len(t), 1)); known = taken(t, same, [(a, z, at_once) for a, z, _ in rows], .05, .05); free = np.isinf(known[0]); hunting[tag] = t[free]      # a coda is no hunting
    flag[tag] = steady(t, same, at_once, max(t[free][-1], max(z for _, z, _ in rows)), *known)
    m = s06.loadmat(next(pathlib.Path(sys.argv[3]).glob(f"{tag}prh*.mat")), variable_names=["p", "fs"], repair=("faults", "end")); rate, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
    p = p[np.round(np.arange(int((len(p) - 1) / rate)) * rate).astype(int)]; depth[tag] = p[:16346] if tag == "sw15_078c" else p     # 078c: seconds are missing there
own, other = ({t: sorted((a, z) for a, z, o in r if o == who) for t, r in codas.items()} for who in (True, False))


def forecasts(them):
    """The codas that get a forecast, and those of the mirror image, as (tag, first click, last click)."""
    out = [], []
    for tag, some in sorted(them.items()):
        for k, on in enumerate(asked([(a, z, at_once) for a, z in some])): out[k].extend((tag, *some[i]) for i in np.flatnonzero(on))
    return out


def count(name, fore, back):
    """Usual: for every call out of silence, how often a hunt begins if it is moved by 60 to 600 s either way, at all whole seconds at which it still comes out of silence."""
    on, far = [], np.r_[-np.arange(FAR[0], FAR[1] + 1), np.arange(FAR[0], FAR[1] + 1)]; said = []
    for calls, k in ((fore, 1), (back, 3)):
        n = hunts = usual = nowhere = 0
        for tag, a, z in calls:
            x = beside(flag[tag], a, z - a)[0]; on.append(x)
            if x[k]: y = beside(flag[tag], a + far, z - a); y = y[y[:, k], k + 1]; n += 1; hunts += x[k + 1]; usual += y.mean() if len(y) else x[k + 1]; nowhere += not len(y)
        said.append(f"{hunts:4d} of {n:3d} = {hunts / n:5.1%}  usual {usual:4.1f} = {usual / n:4.1%}" + (f" ({nowhere} have no other place)" if nowhere else ""))
    print(f"{name:52s}{said[0]} | {said[1]}"); return np.array(on[:len(fore)])


# ------------------------------------------------------------------ is it only the depth?
def way(tag, s):
    s, p = int(s), depth[tag]; return (p[s], (p[s] - p[s - 10]) / 10) if 10 <= s < len(p) else (np.nan, np.nan)


quiet = []                                                # every fifth second without steady clicks for 45 s and without an own coda for a minute, between the first and the last listed one: tag, second, depth, sinking, does a hunt begin?
for tag in sorted(own):
    s = np.arange(np.ceil(min(a for a, _, _ in codas[tag])), max(a for a, _, _ in codas[tag]), 5.0); x = beside(flag[tag], s, 0)
    quiet += [(tag, q, *way(tag, q), b) for q, (_, silent, b, _, _) in zip(s, x) if silent and not any(a - 5 < q < z + BOUT for a, z in own[tag])]
D = np.array([r[2:] for r in quiet]); alike = lambda d, v: np.flatnonzero((abs(D[:, 0] - d) < 15) & (abs(D[:, 1] - v) < .3))


def depths(name, calls, on, table):
    mine = np.array([(*way(t, z), x[2]) for (t, a, z), x in zip(calls, on) if x[1]]); mine = mine[np.isfinite(mine[:, 0])]; print(f"\n{len(mine)} {name} out of silence with a depth, {len(quiet)} silent moments")
    for words, a, b in (("above 100 m", -9, 100), ("100 to 200 m", 100, 200), ("200 m and deeper", 200, 9999)) if table else ():
        for how, lo, hi in (("sinking faster than 0.5 m/s", .5, 99), ("not", -99, .5)):
            i, j = ((x[:, 0] >= a) & (x[:, 0] < b) & (x[:, 1] >= lo) & (x[:, 1] < hi) for x in (mine, D)); print(f"  {words:18s}{how:30s}a hunt begins after {mine[i, 2].sum():3.0f} of {i.sum():3d}, at silent moments {D[j, 2].mean():6.1%}")
    like = [(b, D[j, 2].mean()) for d, v, b in mine if len(j := alike(d, v)) >= 20]
    print(f"beside silent moments of the same depth within 15 m and the same sinking within 0.3 m/s: {len(like)} {name}, a hunt begins after {sum(a for a, _ in like):.0f}, expected {sum(b for _, b in like):.1f}")


if len(sys.argv) == 4:
    calls = [(t, a, z) for t in sorted(own) for a, z in bouts(own[t])]; others = [(t, a, z) for t in sorted(other) for a, z in bouts(other[t])]; (fore, back), (fore2, back2) = forecasts(own), forecasts(other)
    apart = lambda some, them, before=BOUT, after=BOUT: [(t, a, z) for t, a, z in some if not any(x < z + after and y > a - before for x, y in them[t])]
    print(f"{sum(map(len, own.values()))} codas of the wearers of {len(own)} tags: {len(calls)} calls, {len(fore)} codas with a forecast and {len(back)} of the mirror image\n{'':52s}a hunt begins within 30 s after          | a hunt had ended within 30 s before")
    on = count("1. calls of the wearer, their end known afterwards", calls, calls); count("   no coda of another whale within a minute", *[apart(calls, other)] * 2); count("   calls of other whales", others, others); count("   no coda of the wearer within a minute", *[apart(others, own)] * 2)
    on2 = count("2. codas of the wearer with a forecast", fore, back); count("   no coda of another whale in the minute before", apart(fore, other, BOUT, APART), apart(back, other, APART, BOUT)); count("   codas of other whales with a forecast", fore2, back2); count("   no coda of the wearer in the minute before", apart(fore2, own, BOUT, APART), apart(back2, own, APART, BOUT))
    for name, some, x in (("a call", calls, on), ("a coda with a forecast", fore, on2)):
        day = collections.defaultdict(int); [day.__setitem__(t[:8], day[t[:8]] + int(b)) for (t, _, _), (_, _, b, _, _) in zip(some, x)]; wait = [np.flatnonzero(flag[t][0][int(np.ceil(z + APART)):])[0] + np.ceil(z + APART) - z for (t, a, z), y in zip(some, x) if y[2]]
        print(f"\ndates with a hunt right after {name}: {sum(b > 0 for b in day.values())} of {len(day)}, at most {max(day.values())} on one. Seconds from its end to the first steady 15 s, quartiles: {np.percentile(wait, [25, 50, 75]).round()}")
    depths("calls", calls, on, True); depths("codas with a forecast", fore, on2, False); raise SystemExit


# ------------------------------------------------------------------ and what would the test at Blake Escarpment say?
import callers
HEARD, DETECTED, COMPANY = 0.22, 0.7, 5                   # share of the codas that become rows: then 1.8 of them stand behind a forecast, as rows do there. Share of the clicks that the recorder hears (see world 0). Degrees between companions, at most
TRIES, HOSTS = 200, 5                                     # made-up studies, and recordings to choose from for each recording with a call
world = int(sys.argv[5]); F = callers.free(); quick = np.array([r["gap"] for r in callers.rows() if r["asked"]])
steep = lambda f, a, b: f[int(a):int(min(b - SPAN, len(f) - 1)) + 1].mean()          # share of the time from second a to second b that is steady

if world == 0:
    rng = np.random.default_rng(callers.SEED); print("How much of the time between its first and its last click is a whale steady, and how often does the next steady window begin within 10 s?")
    soon = lambda f, a, b: [(k := np.searchsorted(on, x)) < len(on) and on[k] - x <= 10 for x in np.arange(a, b - SPAN, 10)] if len(on := np.flatnonzero(f)) else [False]
    for name in F:
        got, next_ = [], []
        for rec, (t, v, w) in callers.clicks(pathlib.Path(sys.argv[4]), name, [str(x) for x in rng.choice(sorted(F[name]), min(200, len(F[name])), replace=False)]).items():
            for k in np.unique(w[w >= 0]):
                x = t[w == k]
                if len(x) >= 60 and x[-1] - x[0] >= 90: g = v[w == k].mean(0); f = steady(t, v, g / np.linalg.norm(g), F[name][rec])[0]; got.append(steep(f, x[0], x[-1])); next_ += soon(f, x[0], x[-1])
        print(f"  whales followed on {name}: {len(got):4d}, {np.mean(got):.0%} and {np.mean(next_):.0%}")
    for q in (1, .9, .8, .7, .6, .5):
        got, next_ = [], []
        for tag, x in hunting.items():
            for _ in range(20):
                s = int(rng.uniform(0, x[-1] - 300)); y = x[(x >= s) & (x < s + 300)] - s; y = y[rng.random(len(y)) < q]
                if len(y) >= 60 and y[-1] - y[0] >= 90: f = steady(y, np.tile(at_once, (len(y), 1)), at_once, 300)[0]; got.append(steep(f, y[0], y[-1])); next_ += soon(f, y[0], y[-1])
        print(f"  tagged whales, {q:.0%} of their clicks kept at random: {len(got):4d} pieces of 300 s, {np.mean(got):.0%} and {np.mean(next_):.0%}")
    raise SystemExit

mine = [(t, a, z) for t in sorted(own) for a, z in own[t]]; near = {}
for t, a, z in mine:
    if np.isfinite((w := way(t, z))[0]) and beside(flag[t], a, z - a)[0, 1] and len(j := alike(*w)) >= 20: near[t, a, z] = j
H = callers.hosts([b for b in callers.forecasts() if callers.has_room(b)], F, np.random.default_rng(callers.SEED), HOSTS); there = {}
for name in F: there.update({(name, n): x[:2] for n, x in callers.clicks(pathlib.Path(sys.argv[4]), name, sorted({str(n) for key, _, some in H if key[0] == name for n in some})).items()})


def piece(rng, end, how, them, company, share):
    """One piece of a tag's record: codas that become rows, codas of the wearer that do not, those of companions, and hunting clicks.
    how: as it was; or the codas of this piece with the clicks around another silent moment, of the same depth and sinking or any. There a hunt puts an end to the calls."""
    n = end - SPAN + 1; some = list(near) if how == "depth" else mine
    while True:
        tag, a, z = some[rng.integers(len(some))]; start = int(np.floor(a - rng.uniform(SILENT, end - SILENT - (z - a))))
        if start >= 0 and start + n <= len(flag[tag][0]): break
    inside = lambda codas: [(x - start, y - start) for x, y in codas[tag] if x >= start and y <= start + end]; rows = inside(them); at, s = tag, start
    if how != "own":
        while True:
            m = quiet[near[tag, a, z][rng.integers(len(near[tag, a, z]))] if how == "depth" else rng.integers(len(quiet))]; at, s = m[0], int(np.floor(m[1] - (z - start)))
            if s >= 0 and s + n <= len(flag[at][0]): break
        on = np.flatnonzero(flag[at][0][s:s + n]); rows = [(x, y) for x, y in rows if not ((on < y) & (on + SPAN > x)).any()]
    found = [rng.random() < share or abs(x + start - a) < .001 for x, _ in rows]; t = hunting[at]
    return [r for r, f in zip(rows, found) if f], [r for r, f in zip(rows, found) if not f], inside(company), t[(t >= s) & (t < s + end)] - s


def shared(said, got, jobs=int(sys.argv[6]) if len(sys.argv) > 6 else 1):
    """The numbers of the made-up studies. With JOBS above 1 every process gets its share, and at the end the first one has the answers of all, in order. Each study draws from a seed of its own."""
    parts = []
    for j in range(jobs if jobs > 1 else 0):
        r, w = os.pipe()
        if not os.fork():
            yield from range(j, TRIES, jobs)
            with open(w, "wb") as f: pickle.dump(list(zip(said, got)), f)
            os._exit(0)
        os.close(w); parts.append(open(r, "rb"))
    if jobs == 1: yield from range(TRIES)
    parts = [pickle.load(f) for f in parts]
    for k in range(TRIES if parts else 0): x, y = parts[k % jobs][k // jobs]; said.append(x); got.append(y)


def laid(words, how, heard, them=own, company=other, share=HEARD, detected=DETECTED):
    """heard: the share of the callers whose hunting reaches the recorder at all."""
    said, got = [], []
    for k in shared(said, got):
        rng = np.random.default_rng([callers.SEED, world, k]); S = [], []
        for some, (key, _, hosts) in zip([x[1] for x in H], H):
            end = int(some[0]["end"]); t0, v0 = there[key[0], str(hosts[rng.integers(len(hosts))])]; k0 = t0 < end; t0, v0 = t0[k0], v0[k0]; u = some[0]["u"]; rows, lost, beside_, hunt = piece(rng, end, how, them, company, share)
            if not rows: continue
            hunt = hunt[rng.random(len(hunt)) < detected] if rng.random() < heard else hunt[:0]; coda = lambda some: np.concatenate([np.zeros(0)] + [a + quick[rng.integers(len(quick))] * np.arange(6) for a, _ in some])
            own_ = np.concatenate([hunt, coda(lost)]); g = callers.turn(u, rng.uniform(0, COMPANY), rng); theirs = coda(beside_); w = u + np.radians(.7) * rng.normal(size=(len(own_), 3)); w /= np.linalg.norm(w, axis=1)[:, None]
            called = np.concatenate([np.linspace(a, z, 6) for a, z in rows]); t = np.concatenate([t0, own_, theirs, called]); v = np.concatenate([v0, w, np.tile(g, (len(theirs), 1)), np.tile(u, (len(called), 1))])
            o = np.argsort(t, kind="stable"); t, v = t[o], v[o]; f = steady(t, v, u, end, *taken(t, v, [(a, z, u) for a, z in rows]))
            for q, kind in enumerate((bouts(rows), rows)):
                marks = np.ones((2, len(kind)), bool) if q == 0 else asked([(a, z, at_once) for a, z in kind])
                S[q].append(callers.seen([dict(encounter=some[0]["encounter"], fore=x, back=y, pulses=some[rng.integers(len(some))]["pulses"]) for x, y in marks.T], np.stack([moved(f, a, z - a, end) for a, z in kind])))
        r = [callers.judge(s, rng, 999) for s in S]; said.append([callers.reading(x, q) for q, x in enumerate(r)]); got.append([(x["silent"], x["hunts"], x["share"], x["usual"], x["more"]) for x in r])
    got = np.array(got); print(words)
    for q in (0, 1):
        n, h, s, u, m = got[:, q].T; print(f"  question {q + 1}: {h.mean():4.1f} hunts of {n.mean():3.0f} = {s.mean():5.1%}, usual {u.mean():4.1%}, more by {100 * m.mean():+4.1f} points, in 9 of 10 studies {100 * np.percentile(m, 5):+4.1f} to {100 * np.percentile(m, 95):+4.1f} | "
              + ", ".join(f"{w} {c / TRIES:.0%}" for w, c in collections.Counter(x[q] for x in said).most_common()), flush=True)
    print(f"  both hold {np.mean([x == ['holds', 'holds'] for x in said]):.0%}")


WORLDS = {1: ("1. as they did, every caller's hunting is heard", "own", 1), 2: ("2. as they did, half of the callers are heard hunting", "own", .5), 3: ("3. as they did, a quarter of the callers are heard hunting", "own", .25),
          4: ("4. as they did, every caller is heard and no click lost", "own", 1, own, other, HEARD, 1), 5: ("5. as they did, but the calls are those of companions", "own", 1, other, own),
          6: ("6. nothing but the depth: the hunts of other silent moments of the same depth and sinking, and a hunt ends the calls", "depth", 1), 7: ("7. nothing at all: the hunts of any other silent moments, and a hunt ends the calls", "any", 1),
          8: ("8. as 6, and every coda becomes a row", "depth", 1, own, other, 1), 9: ("9. as 7, and every coda becomes a row", "any", 1, own, other, 1)}
if world in WORLDS: laid(*WORLDS[world])
