"""The gate of gate.md. Run from the root of the repository, with the 32 click files of T-2986 in CLICKS and BEGIN.csv from begin.py

    python3 gate.py pick CLICKS BEGIN.csv odd|even HOSTS LIST.json    which minutes are needed
    python3 gate.py cut  LIST.json FOLDER JOBS                        fetch the public recordings and keep these minutes
    python3 gate.py run  CLICKS LIST.json FOLDER OUT JOBS             search: planted trains, real beginnings, other directions in the same sound
    python3 gate.py tell OUT BEGIN.csv                                the three conditions"""
import base64, collections, csv, datetime, glob, gzip, hashlib, io, json, multiprocessing, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).parent), "experiments/adeon", "experiments/start-stop"]
import lander
import train
from begin import steady
from tracks import angle, mean, recordings, unit

NAME, SOUND = train.RECORDER, "adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/"
LEVELS = (8.8, 5.8, 2.8)                              # dB that the tables would give to the middle click of a planted train
LIMIT, SPOT = 3.6, 5.0                                # a train is found with this score or more if it points within SPOT degrees of the direction asked for
LOUD, FREE, BUNCH, GUARD = 22.0, 20.0, 8, 8.0         # donors in dB; degrees kept free around planted trains; clicks that make a bunch; dB a clean beginner lies above the search
PRE, POST = int(.002 * train.FS), int(.008 * train.FS)
TAPER = np.r_[np.linspace(0, 1, 16), np.ones(PRE + POST - 48), np.linspace(1, 0, 32)].astype("f4")
week = lambda n: (datetime.date(int(n[:4]), int(n[4:6]), int(n[6:8])) - datetime.date(1970, 1, 1)).days // 7
cosine = lambda d: np.cos(np.radians(d))
rows = lambda p: list(csv.DictReader(gzip.open(p, "rt") if str(p).endswith("gz") else open(p)))


def pick(clicks, table, half, count, out):
    half, B, donors, busy = ("even", "odd").index(half), {}, [], {}; g = np.random.default_rng(20261227 + half)
    for r in rows(table):
        if r["recorder"] == NAME and week(r["recording"]) % 2 == half: B.setdefault(r["recording"], []).append(r)
    for n, t, u, w, l, slow, kind in recordings(pathlib.Path(clicks), NAME):
        if week(n) % 2 != half: continue
        for i in np.unique(w[w >= 0]):
            k = w == i
            if i in slow or k.sum() < 60 or np.median(l[k]) < LOUD: continue
            for a in np.arange(np.ceil(t[k][0]), t[k][-1] - 120, 20):
                one, two = k & (t >= a) & (t < a + 60), k & (t >= a + 60) & (t < a + 120)
                if one.sum() >= 20 and two.sum() >= 20 and np.median(l[one]) >= LOUD: donors.append((n, int(i), float(a), mean(u[two]), t[one].tolist(), steady(t[two])[1])); break
        if n in B:
            X = [mean(u[(w == i) & (t // 60 == m)]) for i in np.unique(w[w >= 0]) for m in np.unique(t[w == i] // 60)]
            for a in np.arange(0, t[-1], 60):
                v = u[(t >= a) & (t < a + 60)]
                if len(v): X += list(v[(v @ v.T > cosine(4)).sum(1) >= BUNCH])
            busy[n] = np.array(X).reshape(-1, 3)
    used, hosts = np.zeros(len(donors), int), []
    for n in g.permutation(sorted(busy)):
        if len(hosts) == count: break
        r = B[n][g.integers(len(B[n]))]
        ok = [j for j, d in enumerate(donors) if d[0][:8] != n[:8] and np.isfinite(d[5]) and (not len(busy[n]) or (busy[n] @ train.table(train.axes(d[3], d[0]), n)).max() < cosine(FREE))]
        if not ok: continue
        least = used[ok].min(); j = int(g.choice([j for j in ok if used[j] == least])); used[j] += 1; hosts.append(dict(recording=str(n), begin=float(r["begin"]), donor=j))
    keep = sorted({h["donor"] for h in hosts}); hosts = [h | {"donor": keep.index(h["donor"])} for h in hosts]
    real = [{"recording": r["recording"], **{k: float(r[k]) for k in ("begin", "bearing", "height", "pace", "loud")}, "listeners": int(r["listeners"])} for v in B.values() for r in v]
    json.dump(dict(hosts=hosts, donors=[dict(zip(("recording", "whale", "start", "direction", "clicks", "pace"), (*donors[j][:3], donors[j][3].tolist(), *donors[j][4:]))) for j in keep], beginnings=real), open(out, "w"))
    print(len(B), "recordings with", len(real), "beginnings,", len(hosts), "hosts,", len(donors), "whales to plant,", len(keep), "used, at most", used.max(), "times")


def fetch(a):
    import soundfile
    name, (path, md5, _), cuts, out = a; todo = [c for c in cuts if not (out / f"{c[0]}.npy").exists()]
    if not todo: return ""
    try:
        b = lander.fetch(path)
        if base64.b64encode(hashlib.md5(b).digest()).decode() != md5: raise ValueError("not the file of the list")
        with soundfile.SoundFile(io.BytesIO(b)) as f:
            assert f.samplerate == train.FS and f.channels == 4; x = f.read(-1, dtype="float32").T
        for k, s, e in todo:
            i, j = round(s * train.FS), round(e * train.FS); y = np.zeros((4, j - i), "f4"); c = x[:, max(i, 0):j]; y[:, max(0, -i):max(0, -i) + c.shape[1]] = c; np.save(out / f"{k}.npy", y)
        return ""
    except Exception as e: return f"{name} {e!r}"


def cut(list_, out, jobs):
    import inputs
    L, out, need = json.load(open(list_)), pathlib.Path(out), {}; out.mkdir(parents=True, exist_ok=True)
    for r in L["beginnings"]: need.setdefault(r["recording"], []).append((f"b-{r['recording']}-{r['begin']:.2f}", r["begin"] - 62, r["begin"] + 1))
    for r in L["donors"]: need.setdefault(r["recording"], []).append((f"d-{r['recording']}-{r['whale']}", r["start"] - 1, r["start"] + 61))
    F = {k.split(".")[1]: v for k, v in inputs.listing(SOUND).items() if "." in k}; todo = [(n, sorted(F[n], key=lambda f: not f[0].endswith(".flac"))[0], c, out) for n, c in sorted(need.items())]
    print(len(todo), "recordings", round(sum(j[1][2] for j in todo) / 1e9, 2), "GB", flush=True)
    with multiprocessing.Pool(int(jobs)) as p: bad = [x for x in p.imap_unordered(fetch, todo) if x]
    print("problems", len(bad), bad[:5])


def power(y): return train.smooth_n((y.astype("f8") ** 2).sum(0), 8)


def before(folder, r):
    """sound from 61 s before the first click to that click. The search takes seconds 1 to 51 of it: what lies in the last 10 s counts as the same beginning"""
    return train.band(np.load(folder / f"b-{r['recording']}-{r['begin']:.2f}.npy"))[:, train.FS:]


def pieces(folder, d):
    y, out = train.band(np.load(folder / f"d-{d['recording']}-{d['whale']}.npy")), []
    for c in d["clicks"]:
        t = c - d["start"]; k = int(round((t + 1) * train.FS))
        if 0 <= t < 60 and k - PRE >= 0 and k + POST < y.shape[1]: out.append((t, y[:, k - PRE:k + POST] * TAPER))
    return out


def planted(y, P, level):
    e = power(y); floor = np.median([np.median(e[k * train.FS:(k + 1) * train.FS][::8]) for k in range(len(e) // train.FS)]); own = np.median([power(p).max() for _, p in P])
    a, z = np.sqrt((10 ** (level / 10) * floor - 1.12 * np.median(e[::8])) / own), y.copy()          # the tables measure a click together with the noise under it
    for t, p in P:
        k = int(round((t + 1) * train.FS)) - PRE
        if k + p.shape[1] <= z.shape[1]: z[:, k:k + p.shape[1]] += (a * p).astype("f4")
    return z


def answer(y, v, pace):
    s, t, off = train.find(y, v, pace); return dict(score=round(s, 2), off=round(off, 1), first=round(float(t[0]) - 1, 2) if len(t) else None, last=round(float(t[-1]) - 1, 2) if len(t) else None, clicks=len(t))


def host(a):
    i, h, d, folder, loudest = a; y, P, v = before(folder, h), pieces(folder, d), train.axes(np.array(d["direction"]), d["recording"])
    return [dict(host=i, recording=h["recording"], donor=f"{d['recording']}-{d['whale']}", loudest=loudest, level=level, **answer(y if level is None else planted(y, P, level), v, d["pace"])) for level in (None, *LEVELS)]


def real(a):
    b, folder, others, near = a; y, g, n, out = before(folder, b), unit(b["bearing"], b["height"]), b["recording"], []
    side = lambda u: round(float(min([angle(np.array(o), u) for o in others] or [180])), 1)
    out.append(dict(recording=n, begin=b["begin"], loud=b["loud"], listeners=b["listeners"], turned=0, nearest=side(g), **answer(y, train.axes(g, n), b["pace"])))
    for turned in range(45, 360, 45):
        u = unit(b["bearing"] + turned, b["height"])
        if angle(u, g) >= 15 and (angle(near, u) < 6).sum() <= 3: out.append(dict(recording=n, begin=b["begin"], loud=b["loud"], listeners=b["listeners"], turned=turned, nearest=side(u), **answer(y, train.axes(u, n), b["pace"])))
    return out


def write(path, table):
    f = io.StringIO(); w = csv.DictWriter(f, table[0], lineterminator="\n"); w.writeheader(); w.writerows(table); path.write_bytes(gzip.compress(f.getvalue().encode(), 9, mtime=0))


def run(clicks, list_, folder, out, jobs):
    L, folder, out, T = json.load(open(list_)), pathlib.Path(folder), pathlib.Path(out), {}; out.mkdir(parents=True, exist_ok=True); want = {b["recording"] for b in L["beginnings"]}
    for n, t, u, w, l, slow, kind in recordings(pathlib.Path(clicks), NAME):
        if n in want: T[n] = t, u, w, l
    def minute(n, c):
        t, u, w, l = T[n]; q = (t >= c - 60) & (t < c); ids = [i for i in np.unique(w[q]) if i >= 0 and ((w == i) & q).sum() >= 15]
        return [mean(u[(w == i) & q]).tolist() for i in ids], u[q], max([float(np.median(l[(w == i) & q])) for i in ids], default=0.0)
    H = [(i, h, L["donors"][h["donor"]], folder, round(minute(h["recording"], h["begin"])[2], 1)) for i, h in enumerate(L["hosts"])]; R = [(b, folder, *minute(b["recording"], b["begin"])[:2]) for b in L["beginnings"]]
    with multiprocessing.Pool(int(jobs)) as pool:
        write(out / "planted.csv.gz", [r for x in pool.map(host, H, chunksize=2) for r in x]); print("planted done", flush=True); write(out / "beginnings.csv.gz", [r for x in pool.map(real, R, chunksize=4) for r in x])


def falls():
    """by how much a followed whale of 24 dB or more is fainter in a neighbouring minute. 99: hardly heard there"""
    E, T = "experiments/whale-minutes/", []; kind = {(r["recorder"], r["day"]): r["kind"] for r in rows(E + "days.csv")}
    for p in sorted(glob.glob(E + "minutes/*.csv.gz")):
        n, m = p.split("/")[-1][:-7], collections.defaultdict(dict)
        for x in rows(p):
            if kind.get((n, x["recording"][:8])) != "other": m[x["recording"], x["whale"]][int(x["minute"])] = float(x["loud"] or "nan"), int(x["clicks"])
        for v in m.values():
            k = sorted(v)
            for a in k[1:-1]:
                if a + 1 in v and a + 1 != k[-1]: T += [v[b][0] - v[c][0] if v[c][1] >= 8 else 99.0 for b, c in ((a, a + 1), (a + 1, a)) if v[b][1] >= 20 and v[b][0] >= 24]
    return np.array(T)


def tell(out, table):
    got = lambda r: float(r["score"]) >= LIMIT and float(r["off"]) <= SPOT; pc = lambda x: f"{100 * np.mean(x):.0f}%"
    P, R = (rows(pathlib.Path(out) / f"{n}.csv.gz") for n in ("planted", "beginnings")); A = {v: [got(r) for r in P if r["level"] == (str(v) if v else "")] for v in (None, *LEVELS)}; B = np.mean(A[None])
    print(f"{len(A[None])} hosts\nA. planted trains found:", ", ".join(f"{v} dB {pc(A[v])}" for v in LEVELS), f"\nB. found with nothing planted: {pc(A[None])}")
    l = np.array([float(r["loudest"]) for r in P if r["level"] == "5.8"]); a = np.array(A[5.8]); print("   at 5.8 dB by the loudest whale of that minute:", "; ".join(f"{n} {pc(a[k])} of {k.sum()}" for n, k in (("none followed", l == 0), ("under 20 dB", (l > 0) & (l < 20)), ("20 dB or more", l >= 20)) if k.any()))
    real, other = [r for r in R if r["turned"] == "0"], [r for r in R if r["turned"] != "0"]; g, loud = np.array([got(r) for r in real]), np.array([float(r["loud"]) for r in real]); li = np.array([int(r["listeners"]) for r in real]); rec = np.array([r["recording"] for r in real]); weeks = np.array([week(r) for r in rec])
    d, s = np.random.default_rng(0), np.array([(g[weeks == x].sum(), (weeks == x).sum()) for x in np.unique(weeks)]); q = s[d.integers(len(s), size=(4000, len(s)))].sum(1); lo, hi = np.percentile(q[:, 0] / q[:, 1], (2.5, 97.5))
    print(f"\n{len(real)} beginnings in {len(set(rec))} recordings and {len(s)} weeks. A faint train before: {pc(g)} (95% over weeks {100 * lo:.0f} to {100 * hi:.0f}). With a listener, each listener one vote: {np.average(g, weights=li):.0%} of {li.sum()}")
    bins = ((6, 12), (12, 20), (20, 181)); near = np.array([float(r["nearest"]) for r in real]); on = np.array([float(r["nearest"]) for r in other]); og = np.array([got(r) for r in other])
    print("   by the nearest followed whale, and the same in turned directions:", "; ".join(f"{a} to {z} degrees {pc(g[(near >= a) & (near < z)])} of {((near >= a) & (near < z)).sum()}, turned {pc(og[(on >= a) & (on < z)])} of {((on >= a) & (on < z)).sum()}" for a, z in bins if ((near >= a) & (near < z)).any() and ((on >= a) & (on < z)).any()))
    f, c = np.array([float(r["first"] or 0) for r in real])[g], np.array([int(r["clicks"]) for r in real])[g]; print(f"   the trains found begin in the first 10 s of the minute in {pc(f < 10)}, in its first half in {pc(f < 30)}, middle one {np.median(c):.0f} clicks")
    passed = [v for v in LEVELS if np.mean(A[v]) >= .8]
    if not passed or B > .1: return print("A or B fails")
    deep, F = min(passed), falls(); every = [r for r in rows(table) if r["recorder"] != NAME]; ol, ln = np.array([float(r["loud"]) for r in every]), np.array([int(r["listeners"]) for r in every]); N = still = 0; a5 = np.mean(A[deep])
    print(f"\nC. search down to {deep} dB, clean beginners need {deep + GUARD:.1f} dB")
    for a, z in ((deep + GUARD, 16), (16, 18), (18, 22), (22, 99)):
        k, m = (loud >= a) & (loud < z), ln[(ol >= a) & (ol < z)].sum(); f = g[k].mean(); mid = np.median(ol[(ol >= a) & (ol < z)]); p = np.clip((f - B) / (a5 - B), 0, 1); r = np.mean(F >= mid - deep) / np.mean(F >= mid - 11.8); bad = min(1 - f, p * (1 - a5) + p * r / (1 - r)); N += m * (1 - f); still += m * bad
        print(f"   {a:.1f} to {z} dB: {k.sum()} beginnings, train before {f:.0%}, so {p:.0%} had clicked. {m} listeners elsewhere, {m * (1 - f):.0f} clean, {bad / (1 - f) if f < 1 else 0:.0%} of these still none")
    d = still / N; print(f"   N = {N:.0f} (1,000 needed), d = {d:.2f}, N (1 - d)2 = {N * (1 - d) ** 2:.0f} (910 needed), true ones left N (1 - d) = {N * (1 - d):.0f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["pick"]: pick(a[1], a[2], a[3], int(a[4]), a[5])
    elif a[:1] == ["cut"]: cut(*a[1:])
    elif a[:1] == ["run"]: run(*a[1:])
    elif a[:1] == ["tell"]: tell(*a[1:])
    else: sys.exit(__doc__)
