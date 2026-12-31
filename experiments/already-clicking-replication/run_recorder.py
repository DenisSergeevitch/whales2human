"""Replicate T-3944 on an independent 16 kHz ADEON recorder and run the paired angular masking test.

Usage (from repository root):
    python3 experiments/already-clicking-replication/run_recorder.py pick  RECORDER CLICKS OUT_LIST.json
    python3 experiments/already-clicking-replication/run_recorder.py cut   RECORDER LIST.json AUDIO_DIR JOBS
    python3 experiments/already-clicking-replication/run_recorder.py run   RECORDER CLICKS LIST.json AUDIO_DIR OUT_DIR JOBS
"""
import base64
import csv
import datetime
import gzip
import hashlib
import io
import json
import multiprocessing
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from numba import njit
from scipy.signal import sosfiltfilt

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [
    str(ROOT / "experiments" / "turn-to-starter"),
    str(ROOT / "experiments" / "adeon"),
    str(ROOT / "experiments" / "whale-minutes"),
    str(ROOT / "experiments" / "start-stop"),
]
import lander
import listen
from begin import steady
from tracks import angle, mean, recordings, unit

# Exact frozen constants of T-3944 (experiments/turn-to-starter/method.md)
FS, WIDE = 16000, 20
SLOPE, COST, WIDTH, SKIP, GAP, LEAST = 2.2, 4.0, 0.2, 0.7, 3.0, 2.5
OTHER = 2.5
LIMIT, SPOT = 3.6, 5.0
LEVELS = (8.8, 5.8, 2.8)
LOUD, FREE, BUNCH = 22.0, 20.0, 8
PRE, POST = int(0.002 * FS), int(0.008 * FS)
TAPER = np.r_[np.linspace(0, 1, 16), np.ones(PRE + POST - 48), np.linspace(1, 0, 32)].astype("f4")
LOUDER, LONG = 6.0, 10
STEPS, NEAR, LATER = 4, 0.15, 20.0
QUIET, LEAD, LONGEST = 0.06, 0.03, 1.4
COUNT_NEAR, TOLD_NEAR = (12, 16), (20, 30)
MASK_DELTAS = (15, 20, 30, 60, 90)
MASK_LEVELS = (None, 5.8, 2.8)

SEED = 20261228
BEGIN_CSV = ROOT / "experiments" / "turn-to-starter" / "begin.csv.gz"
INPUTS_CSV = ROOT / "experiments" / "start-stop" / "inputs.csv"

cosine = lambda d: np.cos(np.radians(d))
rows = lambda p: list(csv.DictReader(gzip.open(p, "rt") if str(p).endswith(".gz") else open(p)))


def week(n):
    return (datetime.date(int(n[:4]), int(n[4:6]), int(n[6:8])) - datetime.date(1970, 1, 1)).days // 7


def write_gz(path, table):
    if not table:
        path.write_bytes(gzip.compress(b"", 9, mtime=0))
        return
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(table[0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(table)
    path.write_bytes(gzip.compress(buf.getvalue().encode(), 9, mtime=0))


def frame(up):
    e = np.array([1.0, 0.0, 0.0])
    x = e - (e @ up) * up
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(up, x), up])


def axes(g, stamp, recorder):
    return frame(listen.array(recorder, stamp)["up"]).T @ g


def table_dir(v, stamp, recorder):
    return frame(listen.array(recorder, stamp)["up"]) @ v


def delays(v, recorder):
    return -lander.VERT @ np.linalg.solve(listen.ARRAYS[recorder]["T"], v) / lander.C


def band(x):
    return sosfiltfilt(lander.SOS, x, axis=1).astype("f4")


def shifted(y, t, spec=None):
    n = y.shape[1]
    f = np.fft.rfftfreq(n, 1 / FS)
    s = np.fft.rfft(y, axis=1) if spec is None else spec
    return np.fft.irfft(s * np.exp(2j * np.pi * f[None] * np.asarray(t)[:, None]), n, axis=1).astype("f4")


def smooth_n(p, n):
    c = np.cumsum(np.r_[0.0, p])
    e = (c[n:] - c[:-n]) / n
    return np.r_[np.zeros(n // 2), e, np.zeros(len(p) - len(e) - n // 2)]


def ratio(y, v, recorder, spec=None):
    z = shifted(y, delays(v, recorder), spec=spec)
    total = smooth_n((z.astype("f8") ** 2).sum(0), WIDE)
    beam = smooth_n(z.astype("f8").sum(0) ** 2, WIDE) / 4.0
    rest = np.maximum(total - beam, 0.0) / 3.0
    m = len(rest) // FS
    floor = np.repeat([np.median(rest[k * FS:(k + 1) * FS][::8]) for k in range(m)], FS)
    floor = np.r_[floor, np.full(len(rest) - len(floor), floor[-1])]
    with np.errstate(divide="ignore", invalid="ignore"):
        return beam / np.maximum(rest, floor), rest / floor


@njit(cache=True)
def peaks(F, least, apart):
    out = []
    last = -10**9
    for i in range(1, len(F) - 1):
        if F[i] > least and F[i] >= F[i - 1] and F[i] > F[i + 1]:
            if i - last < apart:
                if F[i] > F[out[-1]]:
                    out[-1] = i
                    last = i
            else:
                out.append(i)
                last = i
    return np.array(out, dtype=np.int64)


@njit(cache=True)
def link(t, w, pace, width, skip, gap):
    n = len(t)
    best = np.zeros(n)
    back = np.full(n, -1)
    for i in range(n):
        b = 0.0
        k = -1
        j = i - 1
        while j >= 0:
            d = t[i] - t[j]
            if d > 3.6 * pace:
                break
            for m in (1, 2, 3):
                e = np.log(d / (m * pace)) / width if d > 0.3 * pace else 9.0
                v = best[j] - 0.5 * e * e - skip * (m - 1)
                if v > b:
                    b, k = v, j
            if d > 0.3 * pace and best[j] - gap > b:
                b, k = best[j] - gap, j
            j -= 1
        while j >= 0:
            if best[j] - gap > b:
                b, k = best[j] - gap, j
            j -= 1
        best[i] = b + w[i]
        back[i] = k
    return best, back


def around(v, wide=16, step=1.0):
    e = np.cross(v, [0.0, 0.0, 1.0] if abs(v[2]) < 0.9 else [1.0, 0.0, 0.0])
    e /= np.linalg.norm(e)
    n = np.cross(v, e)
    k = np.arange(-wide, wide + 0.1, step)
    a, b = (np.tan(np.radians(q.ravel())) for q in np.meshgrid(k, k))
    u = v + a[:, None] * e + b[:, None] * n
    r = np.hypot(np.degrees(np.arctan(a)), np.degrees(np.arctan(b)))
    return (u / np.linalg.norm(u, axis=1)[:, None])[r <= wide], r[r <= wide]


def points(y, times, v, recorder):
    k = np.round(np.asarray(times) * FS).astype(int)
    chunks = [y[:, j - 24:j + 40] for j in k if j >= 24 and j + 40 <= y.shape[1]]
    if not chunks:
        return 99.9
    c = np.stack(chunks, 1).astype("f8")
    f = np.fft.rfftfreq(128, 1 / FS)
    keep = (f >= 1900) & (f <= 7700)
    f = f[keep]
    Z = np.fft.rfft(c * np.hanning(64), 128, axis=2)[:, :, keep]
    w = 1.0 / np.maximum((np.abs(Z) ** 2).sum((0, 2)), 1e-30)
    U, r = around(v)
    C = np.einsum("aif,bif,i->abf", Z, Z.conj(), w)
    D = -(np.linalg.solve(listen.ARRAYS[recorder]["T"], U.T).T @ lander.VERT.T) / lander.C
    P = np.exp(2j * np.pi * f[None, None] * D[:, :, None])
    return float(r[int(np.einsum("uaf,ubf,abf->u", P, P.conj(), C, optimize=True).real.argmax())])


def find_train(y, v, pace, recorder, seconds=50.0, diag_times=None, spec=None):
    F, rest = ratio(y, v, recorder, spec=spec)
    n = int((1 + seconds) * FS)
    F_sub = F[:n].copy()
    F_sub[:FS] = 0.0
    diag = None
    if diag_times is not None:
        n_dc = 0
        n_f_pass = 0
        n_rest_veto = 0
        for ct in diag_times:
            if 1.0 <= ct < 1.0 + seconds:
                n_dc += 1
                idx = int(round(ct * FS))
                lo = max(FS, idx - 16)
                hi = min(n, idx + 17)
                if hi > lo:
                    local_i = lo + int(np.argmax(F_sub[lo:hi]))
                    if F_sub[local_i] > LEAST:
                        n_f_pass += 1
                        if rest[local_i] >= OTHER:
                            n_rest_veto += 1
        diag = (n_dc, n_f_pass, n_rest_veto, n_f_pass - n_rest_veto)
    k = peaks(F_sub, LEAST, int(0.02 * FS))
    k = k[rest[k] < OTHER]
    if len(k) < 3:
        return (0.0, np.zeros(0), 0.0, diag) if diag_times is not None else (0.0, np.zeros(0), 0.0)
    t = k / FS
    best, back = link(t, np.minimum(SLOPE * np.log(F_sub[k]) - COST, 4.0), pace, WIDTH, SKIP, GAP)
    i = int(best.argmax())
    score = float(best[i])
    on = []
    while i >= 0:
        on.append(i)
        i = back[i]
    on = t[on[::-1]]
    off = points(y, on, v, recorder)
    return (score, on, off, diag) if diag_times is not None else (score, on, off)


def chain(y, v, pace, recorder, first, last, open_=None, spec=None, F_rest=None):
    F, rest = ratio(y, v, recorder, spec=spec) if F_rest is None else F_rest
    F = F[:int(last * FS)].copy()
    F[:int(first * FS)] = 0.0
    k = peaks(F, LEAST, int(0.02 * FS))
    k = k[rest[k] < OTHER]
    t = k / FS
    none = np.zeros(0)
    if open_ is not None:
        k = k[np.any([(t > a) & (t < b) for a, b in open_], 0)] if open_ else k[:0]
    if len(k) < 3:
        return none, none
    t = k / FS
    best, back = link(t, np.minimum(SLOPE * np.log(F[k]) - COST, 4.0), pace, WIDTH, SKIP, GAP)
    i = int(best.argmax())
    s = float(best[i])
    on = []
    while i >= 0:
        on.append(i)
        i = back[i]
    t = t[on[::-1]]
    return (t if round(s, 2) >= LIMIT and round(points(y, t, v, recorder), 1) <= SPOT else none), t


def step_fn(t, pace):
    d = np.diff(t)
    d = d[d > 0.2]
    if not len(d):
        return np.nan
    m = np.maximum(1, np.round(d / pace))
    d = (d / m)[m <= 3]
    return float(np.median(d)) if len(d) >= 3 else np.nan


def rhythm_score(a, b, pace):
    s = np.sqrt(step_fn(a[-7:], pace) * step_fn(b[:7], pace))
    d = (b[0] - a[-1]) / s if np.isfinite(s) else 0.0
    return None if not 0 < d < STEPS + 0.5 else -1 if d <= 0.5 else int(abs(d - max(1, round(d))) < NEAR)


def swapped_score(a, b, pace, g):
    s = step_fn(b[:7], pace)
    r = []
    for u in g.uniform(0, 5 * s, 40) if np.isfinite(s) else ():
        c = a[a < b[0] - u - 0.05]
        x = rhythm_score(c, b - u, pace) if len(c) > 6 else None
        if x is not None:
            r.append(x)
    return round(float(np.mean(r)), 3) if r else ""


def between_gaps(loud, pace):
    d = np.diff(loud)
    out = []
    for i in range(len(d)):
        w = d[max(0, i - 3):i + 4]
        w = w[abs(np.log(w / pace)) < 0.4]
        s = float(np.median(w)) if len(w) >= 3 else pace
        if 0.35 < d[i] < LONGEST * min(s, pace * 1.2):
            out.append((loud[i] + QUIET, loud[i + 1] - LEAD))
    return out


def power(y):
    return smooth_n((y.astype("f8") ** 2).sum(0), 8)


def load_before(folder, r):
    return band(np.load(folder / f"b-{r['recording']}-{r['begin']:.2f}.npy"))[:, FS:]


def donor_pieces(folder, d):
    y = band(np.load(folder / f"d-{d['recording']}-{d['whale']}.npy"))
    out = []
    for c in d["clicks"]:
        t = c - d["start"]
        k = int(round((t + 1) * FS))
        if 0 <= t < 60 and k - PRE >= 0 and k + POST < y.shape[1]:
            out.append((t, y[:, k - PRE:k + POST] * TAPER))
    return out


def plant_clicks(y, P, level):
    e = power(y)
    floor = np.median([np.median(e[k * FS:(k + 1) * FS][::8]) for k in range(len(e) // FS)])
    own = np.median([power(p).max() for _, p in P])
    scale_num = max(10 ** (level / 10.0) * floor - 1.12 * np.median(e[::8]), 1e-30)
    a = np.sqrt(scale_num / own)
    z = y.copy()
    for t, p in P:
        k = int(round((t + 1) * FS)) - PRE
        if 0 <= k and k + p.shape[1] <= z.shape[1]:
            z[:, k:k + p.shape[1]] += (a * p).astype("f4")
    return z


def find_probe_direction(c_vec, delta_deg, u_prev60, g_vec, other_vecs):
    """Find a clean probe direction at exact angular offset delta_deg from companion c_vec."""
    c_az = np.degrees(np.arctan2(c_vec[1], c_vec[0]))
    c_el = np.degrees(np.arcsin(np.clip(c_vec[2], -1.0, 1.0)))
    cands = []
    # First try constant-height arc (left and right)
    q = np.sin(np.radians(delta_deg / 2.0)) / max(np.cos(np.radians(c_el)), 1e-6)
    if q < 1.0:
        turn = np.degrees(2.0 * np.arcsin(q))
        for side in (-1, 1):
            cands.append((0.0, unit(c_az + side * turn, c_el)))
    # Next sweep the cone of half-angle delta_deg around c_vec
    e1 = np.cross(c_vec, [0.0, 0.0, 1.0] if abs(c_vec[2]) < 0.9 else [1.0, 0.0, 0.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(c_vec, e1)
    cd, sd = np.cos(np.radians(delta_deg)), np.sin(np.radians(delta_deg))
    cone_cands = []
    for phi in range(0, 360, 5):
        pr = np.radians(phi)
        u = cd * c_vec + sd * (np.cos(pr) * e1 + np.sin(pr) * e2)
        u /= np.linalg.norm(u)
        el = np.degrees(np.arcsin(np.clip(u[2], -1.0, 1.0)))
        if el >= -5.0 and abs(el - c_el) <= 15.0:
            cone_cands.append((abs(el - c_el), u))
    cone_cands.sort(key=lambda x: x[0])
    cands.extend(cone_cands)

    for _, u in cands:
        if len(u_prev60) and (angle(u_prev60, u) < 6.0).sum() > 3:
            continue
        if angle(u, g_vec) < 15.0:
            continue
        if any(angle(u, ov) < 20.0 for ov in other_vecs):
            continue
        return u
    return None


def pick(recorder, clicks_dir, out_json):
    g = np.random.default_rng(SEED)
    B = {}
    for r in rows(BEGIN_CSV):
        if r["recorder"] == recorder:
            B.setdefault(r["recording"], []).append(r)

    donors = []
    busy = {}
    rec_cache = {}
    for n, t, u, w, l, slow, kind in recordings(pathlib.Path(clicks_dir), recorder):
        for i in np.unique(w[w >= 0]):
            k = w == i
            if i in slow or k.sum() < 60 or np.median(l[k]) < LOUD:
                continue
            for a in np.arange(np.ceil(t[k][0]), t[k][-1] - 120, 20):
                one = k & (t >= a) & (t < a + 60)
                two = k & (t >= a + 60) & (t < a + 120)
                if one.sum() >= 20 and two.sum() >= 20 and np.median(l[one]) >= LOUD:
                    donors.append((n, int(i), float(a), mean(u[two]), t[one].tolist(), steady(t[two])[1]))
                    break
        if n in B:
            rec_cache[n] = (t, u, w, l)
            X = [mean(u[(w == i) & (t // 60 == m)]) for i in np.unique(w[w >= 0]) for m in np.unique(t[w == i] // 60)]
            for a in np.arange(0, t[-1], 60):
                v = u[(t >= a) & (t < a + 60)]
                if len(v):
                    X += list(v[(v @ v.T > cosine(4)).sum(1) >= BUNCH])
            busy[n] = np.array(X).reshape(-1, 3)

    # 1. Standard clean-host calibration (gate.py)
    host_target = 150 if len(busy) >= 200 else min(120, len(busy))
    used = np.zeros(len(donors), int)
    hosts = []
    for n in g.permutation(sorted(busy)):
        if len(hosts) == host_target:
            break
        r = B[n][g.integers(len(B[n]))]
        ok = [
            j for j, d in enumerate(donors)
            if d[0][:8] != n[:8]
            and np.isfinite(d[5])
            and (not len(busy[n]) or (busy[n] @ table_dir(axes(d[3], d[0], recorder), n, recorder)).max() < cosine(FREE))
        ]
        if not ok:
            continue
        least = used[ok].min()
        j = int(g.choice([j for j in ok if used[j] == least]))
        used[j] += 1
        hosts.append(dict(recording=str(n), begin=float(r["begin"]), donor=j))

    # 2. Paired angular masking hosts (all unique recordings with listeners >= 1)
    used_mask = np.zeros(len(donors), int)
    mask_hosts = []
    skipped_no_comp = 0
    for n in sorted(B):
        comp_bs = [r for r in B[n] if int(r["listeners"]) >= 1]
        if not comp_bs:
            continue
        r = comp_bs[0]
        b_t = float(r["begin"])
        g_vec = unit(float(r["bearing"]), float(r["height"]))
        t, u, w, l = rec_cache[n]
        q = (t >= b_t - 60) & (t < b_t)
        ids = [int(i) for i in np.unique(w[q]) if i >= 0 and ((w == i) & q).sum() >= 15]
        if not ids:
            skipped_no_comp += 1
            continue
        w_vecs = {i: mean(u[(w == i) & q]) for i in ids}
        w_louds = {i: float(np.median(l[(w == i) & q])) for i in ids}
        nearest_id = min(ids, key=lambda i: angle(w_vecs[i], g_vec))
        c_vec = w_vecs[nearest_id]
        other_vecs = [w_vecs[i] for i in ids if i != nearest_id]
        u_prev60 = u[q]

        probes = {}
        for delta in MASK_DELTAS:
            pu = find_probe_direction(c_vec, delta, u_prev60, g_vec, other_vecs)
            if pu is not None:
                probes[str(delta)] = [round(float(x), 6) for x in pu]
        if not probes:
            continue

        ok = [j for j, d in enumerate(donors) if d[0][:8] != n[:8] and np.isfinite(d[5])]
        if not ok:
            continue
        least = used_mask[ok].min()
        j = int(g.choice([j for j in ok if used_mask[j] == least]))
        used_mask[j] += 1
        mask_hosts.append(
            dict(
                recording=str(n),
                begin=b_t,
                donor=j,
                comp_whale=nearest_id,
                comp_loud=round(w_louds[nearest_id], 1),
                comp_angle_to_beg=round(float(angle(c_vec, g_vec)), 1),
                n_active_whales=len(ids),
                clicks_all_sides=int(((t >= b_t - 60) & (t < b_t - 10)).sum()),
                probes=probes,
            )
        )

    keep = sorted({h["donor"] for h in hosts} | {h["donor"] for h in mask_hosts})
    hosts = [h | {"donor": keep.index(h["donor"])} for h in hosts]
    mask_hosts = [h | {"donor": keep.index(h["donor"])} for h in mask_hosts]
    real = [
        {
            "recording": r["recording"],
            **{k: float(r[k]) for k in ("begin", "bearing", "height", "pace", "loud")},
            "before60": int(r["before60"]),
            "before120": int(r["before120"]),
            "listeners": int(r["listeners"]),
        }
        for v in B.values()
        for r in v
    ]
    donor_objs = [
        dict(
            zip(
                ("recording", "whale", "start", "direction", "clicks", "pace"),
                (*donors[j][:3], donors[j][3].tolist(), *donors[j][4:]),
            )
        )
        for j in keep
    ]
    out_obj = dict(
        recorder=recorder,
        seed=SEED,
        hosts=hosts,
        mask_hosts=mask_hosts,
        skipped_no_comp=skipped_no_comp,
        donors=donor_objs,
        beginnings=real,
    )
    pathlib.Path(out_json).parent.mkdir(parents=True, exist_ok=True)
    json.dump(out_obj, open(out_json, "w"))
    delta_counts = {d: sum(str(d) in h["probes"] for h in mask_hosts) for d in MASK_DELTAS}
    print(
        f"[{recorder}] {len(B)} recs, {len(real)} beginnings, {len(hosts)} clean hosts, "
        f"{len(mask_hosts)} angular-mask hosts (skipped_no_comp={skipped_no_comp}, probes={delta_counts}), "
        f"{len(donors)} donors ({len(keep)} used)",
        flush=True,
    )


def _fetch_one(args):
    import soundfile

    name, (path, md5, _), cuts, out = args
    todo = [c for c in cuts if not (out / f"{c[0]}.npy").exists()]
    if not todo:
        return ""
    try:
        b = lander.fetch(path)
        if base64.b64encode(hashlib.md5(b).digest()).decode() != md5:
            raise ValueError("MD5 mismatch against GCS listing")
        with soundfile.SoundFile(io.BytesIO(b)) as f:
            assert f.samplerate == FS and f.channels == 4
            x = f.read(-1, dtype="float32").T
        for k, s, e in todo:
            i, j = round(s * FS), round(e * FS)
            y = np.zeros((4, j - i), "f4")
            c = x[:, max(i, 0):j]
            y[:, max(0, -i):max(0, -i) + c.shape[1]] = c
            np.save(out / f"{k}.npy", y)
        return ""
    except Exception as e:
        return f"{name}: {e!r}"


def cut(recorder, list_json, audio_dir, jobs):
    import inputs

    folder_map = {r["recorder"]: r["folder"] for r in rows(INPUTS_CSV)}
    sound_prefix = folder_map[recorder]
    L = json.load(open(list_json))
    out = pathlib.Path(audio_dir)
    out.mkdir(parents=True, exist_ok=True)

    need = {}
    for r in L["beginnings"]:
        need.setdefault(r["recording"], []).append((f"b-{r['recording']}-{r['begin']:.2f}", r["begin"] - 62, r["begin"] + 1))
        need.setdefault(r["recording"], []).append((f"a-{r['recording']}-{r['begin']:.2f}", r["begin"] - 2, r["begin"] + 61))
    for r in L["donors"]:
        need.setdefault(r["recording"], []).append((f"d-{r['recording']}-{r['whale']}", r["start"] - 1, r["start"] + 61))

    F = {k.split(".")[1]: v for k, v in inputs.listing(sound_prefix).items() if "." in k}
    todo = []
    for n, cuts in sorted(need.items()):
        # Deduplicate cuts per recording
        uniq = list({c[0]: c for c in cuts}.values())
        chosen = sorted(F[n], key=lambda f: not f[0].endswith(".flac"))[0]
        todo.append((n, chosen, uniq, out))

    gb = sum(j[1][2] for j in todo) / 1e9
    print(f"[{recorder}] Downloading & slicing {len(todo)} recordings ({gb:.2f} GB) with {jobs} threads...", flush=True)
    bad = []
    done = 0
    with ThreadPoolExecutor(max_workers=int(jobs)) as ex:
        for res in ex.map(_fetch_one, todo):
            done += 1
            if res:
                bad.append(res)
            if done % 50 == 0 or done == len(todo):
                print(f"[{recorder}] cut progress: {done}/{len(todo)} (errors={len(bad)})", flush=True)
    if bad:
        print("ERRORS:", bad[:10], flush=True)
        sys.exit(1)


def _answer(y, v, pace, recorder, spec=None):
    s, t, off = find_train(y, v, pace, recorder, spec=spec)
    return dict(
        score=round(s, 2),
        off=round(off, 1),
        first=round(float(t[0]) - 1, 2) if len(t) else None,
        last=round(float(t[-1]) - 1, 2) if len(t) else None,
        clicks=len(t),
    )


def _worker_clean_host(args):
    i, h, d, folder, loudest, recorder = args
    y = load_before(folder, h)
    P = donor_pieces(folder, d)
    v = axes(np.array(d["direction"]), d["recording"], recorder)
    out = []
    for level in (None, *LEVELS):
        res = _answer(y if level is None else plant_clicks(y, P, level), v, d["pace"], recorder)
        out.append(dict(host=i, recording=h["recording"], donor=f"{d['recording']}-{d['whale']}", loudest=loudest, level="" if level is None else level, **res))
    return out


def _worker_beginning(args):
    b, folder, others, u_prev60, loud_times, donor_b, clicks_all, recorder = args
    n = b["recording"]
    g_vec = unit(b["bearing"], b["height"])
    v_b = axes(g_vec, n, recorder)
    pace = b["pace"]

    # Load full 63 s before slice once (used by beginnings, near, beside, rhythm)
    y_full = band(np.load(folder / f"b-{n}-{b['begin']:.2f}.npy"))
    y = y_full[:, FS:]
    z = band(np.load(folder / f"a-{n}-{b['begin']:.2f}.npy"))[:, FS:]
    spec_y = np.fft.rfft(y, axis=1)
    spec_z = np.fft.rfft(z, axis=1)

    # 1. Real + far turned directions (gate.py)
    side_dist = lambda u: round(float(min([angle(np.array(o), u) for o in others] or [180.0])), 1)
    beg_rows = [
        dict(
            recording=n,
            begin=b["begin"],
            loud=b["loud"],
            before60=b["before60"],
            listeners=b["listeners"],
            turned=0,
            nearest=side_dist(g_vec),
            **_answer(y, v_b, pace, recorder, spec=spec_y),
        )
    ]
    for turned in range(45, 360, 45):
        u = unit(b["bearing"] + turned, b["height"])
        if angle(u, g_vec) >= 15.0 and (angle(u_prev60, u) < 6.0).sum() <= 3:
            beg_rows.append(
                dict(
                    recording=n,
                    begin=b["begin"],
                    loud=b["loud"],
                    before60=b["before60"],
                    listeners=b["listeners"],
                    turned=turned,
                    nearest=side_dist(u),
                    **_answer(y, axes(u, n, recorder), pace, recorder, spec=spec_y),
                )
            )

    # 2. Near arc directions (near.py)
    near_rows = []
    for far in COUNT_NEAR + TOLD_NEAR:
        q_sin = np.sin(np.radians(far / 2.0)) / max(np.cos(np.radians(b["height"])), 1e-6)
        turn = np.degrees(2.0 * np.arcsin(q_sin)) if q_sin < 1.0 else np.nan
        for sgn in (-1, 1):
            if not np.isfinite(turn):
                continue
            v_u = unit(b["bearing"] + sgn * turn, b["height"])
            if (angle(u_prev60, v_u) < 6.0).sum() <= 3:
                s_n, _, off_n = find_train(y, axes(v_u, n, recorder), pace, recorder, spec=spec_y)
                near_rows.append(dict(recording=n, begin=b["begin"], degrees=sgn * far, score=round(s_n, 2), off=round(off_n, 1)))

    # 3. Noise drop + in-direction 5.8 dB planted check (beside.py)
    q_pow = 10.0 * np.log10(np.median((y_full[:, :63 * FS].reshape(4, 63, FS)[:, :, ::8].astype("f8") ** 2).mean(0), 1) + 1e-20)
    noisy_s = int((q_pow[2:61] > q_pow[-1] + LOUDER).sum())
    w_d = axes(np.array(donor_b["direction"]), donor_b["recording"], recorder)
    P_rot = [(t_p, shifted(p, delays(w_d, recorder) - delays(v_b, recorder))) for t_p, p in donor_pieces(folder, donor_b)]
    ps, _, poff = find_train(plant_clicks(y, P_rot, 5.8), v_b, donor_b["pace"], recorder)
    beside_row = dict(
        recording=n,
        begin=b["begin"],
        noisy_s=noisy_s,
        clicks_all_sides=clicks_all,
        donor=f"{donor_b['recording']}-{donor_b['whale']}",
        planted_score=round(ps, 2),
        planted_off=round(poff, 1),
    )

    # 4. Rhythm continuity (other.py) — reuse exact same-direction F/rest arrays
    rng_r = np.random.default_rng(int(b["begin"] * 100))
    fr_y = ratio(y, v_b, recorder, spec=spec_y)
    fr_z = ratio(z, v_b, recorder, spec=spec_z)
    had = chain(y, v_b, pace, recorder, 1, 51, F_rest=fr_y)[0]
    rhy_row = dict(
        recording=n,
        begin=b["begin"],
        loud=b["loud"],
        before="yes" if len(had) else "no",
        rhythm="",
        swapped="",
        later="",
        open_s="",
        between="",
        between_added="",
    )
    faint_all = chain(y, v_b, pace, recorder, 1, 60.95, F_rest=fr_y)[0]
    on_all = chain(z, v_b, pace, recorder, 0.99, 51, F_rest=fr_z)[1]
    if len(faint_all) > 6 and len(on_all) > 6 and on_all[0] < 1.5:
        rx = rhythm_score(faint_all - 60.0, on_all, pace)
        if rx is not None:
            rhy_row.update(rhythm=rx, swapped=swapped_score(faint_all - 60.0, on_all, pace, rng_r))
    cut_c = [x for x in loud_times if x >= 1.0 + LATER][:1]
    if cut_c:
        f_lat = chain(z, v_b, pace, recorder, 0.99, cut_c[0] - 0.05, F_rest=fr_z)[0]
        o_lat = chain(z, v_b, pace, recorder, cut_c[0] - 0.01, 51, F_rest=fr_z)[1]
        if len(f_lat) > 6 and len(o_lat) > 6 and o_lat[0] < cut_c[0] + 0.5:
            lx = rhythm_score(f_lat, o_lat, pace)
            rhy_row["later"] = "" if lx is None else lx
    w_gaps = between_gaps(loud_times, pace)
    rhy_row["open_s"] = round(sum(max(0.0, qg - pg) for pg, qg in w_gaps), 1)
    rhy_row["between"] = "yes" if len(chain(z, v_b, pace, recorder, 1, 51, w_gaps, F_rest=fr_z)[0]) else "no"
    if len(had):
        z_more = z.copy()
        for t_h in had:
            kh = int(round(t_h * FS)) - PRE
            if 0 < kh and kh + len(TAPER) <= z_more.shape[1]:
                z_more[:, kh:kh + len(TAPER)] += y[:, kh:kh + len(TAPER)] * TAPER
        rhy_row["between_added"] = "yes" if len(chain(z_more, v_b, pace, recorder, 1, 51, w_gaps)[0]) else "no"
    else:
        rhy_row["between_added"] = rhy_row["between"]

    return beg_rows, near_rows, beside_row, rhy_row


def _worker_mask_host(args):
    idx, mh, d, folder, recorder = args
    n = mh["recording"]
    y_full = band(np.load(folder / f"b-{n}-{mh['begin']:.2f}.npy"))
    y = y_full[:, FS:]
    spec_y = np.fft.rfft(y, axis=1)
    q_pow = 10.0 * np.log10(np.median((y_full[:, :63 * FS].reshape(4, 63, FS)[:, :, ::8].astype("f8") ** 2).mean(0), 1) + 1e-20)
    noisy_s = int((q_pow[2:61] > q_pow[-1] + LOUDER).sum())

    w_d = axes(np.array(d["direction"]), d["recording"], recorder)
    P_raw = donor_pieces(folder, d)
    diag_t = [t_p + 1.0 for t_p, _ in P_raw]
    out = []
    for delta_s, u_list in mh["probes"].items():
        v_p = axes(np.array(u_list), n, recorder)
        P_rot = [(t_p, shifted(p, delays(w_d, recorder) - delays(v_p, recorder))) for t_p, p in P_raw]
        for lvl in MASK_LEVELS:
            if lvl is None:
                s, t_arr, off = find_train(y, v_p, d["pace"], recorder, spec=spec_y)
                dc, fp, rv, kp = 0, 0, 0, 0
            else:
                z_p = plant_clicks(y, P_rot, lvl)
                s, t_arr, off, (dc, fp, rv, kp) = find_train(z_p, v_p, d["pace"], recorder, diag_times=diag_t)
            s_r, off_r = round(s, 2), round(off, 1)
            is_found = int(s_r >= LIMIT and off_r <= SPOT)
            fail_reason = "found" if is_found else ("off_pulled" if s_r >= LIMIT else "score_low")
            out.append(
                dict(
                    host=idx,
                    recording=n,
                    begin=mh["begin"],
                    noisy_s=noisy_s,
                    comp_whale=mh["comp_whale"],
                    comp_loud=mh["comp_loud"],
                    comp_angle_to_beg=mh["comp_angle_to_beg"],
                    n_active_whales=mh["n_active_whales"],
                    clicks_all_sides=mh["clicks_all_sides"],
                    donor=f"{d['recording']}-{d['whale']}",
                    delta=int(delta_s),
                    level="" if lvl is None else lvl,
                    score=s_r,
                    off=off_r,
                    clicks=len(t_arr),
                    found=is_found,
                    fail_reason=fail_reason,
                    n_donor_clicks=dc,
                    n_F_pass=fp,
                    n_rest_veto=rv,
                    n_kept_peaks=kp,
                )
            )
    return out


def run(recorder, clicks_dir, list_json, audio_dir, out_dir, jobs, stage="all"):
    L = json.load(open(list_json))
    folder = pathlib.Path(audio_dir)
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    import os
    import tempfile
    ckpt_dir = pathlib.Path(
        os.environ.get("WHALES_CKPT_DIR", str(pathlib.Path(tempfile.gettempdir()) / "already_clicking_ckpt"))
    )
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    # Warm up numba JIT before fork
    _ = peaks(np.array([0.0, 3.0, 0.0]), 2.5, 10)
    _ = link(np.array([1.0, 2.0]), np.array([1.0, 1.0]), 1.0, 0.2, 0.7, 3.0)

    want = {b["recording"] for b in L["beginnings"]}
    T = {}
    for n, t, u, w, l, slow, kind in recordings(pathlib.Path(clicks_dir), recorder):
        if n in want:
            T[n] = (t, u, w, l)

    def minute_info(n, c):
        t, u, w, l = T[n]
        q = (t >= c - 60) & (t < c)
        ids = [i for i in np.unique(w[q]) if i >= 0 and ((w == i) & q).sum() >= 15]
        others = [mean(u[(w == i) & q]).tolist() for i in ids]
        loudest = max([float(np.median(l[(w == i) & q])) for i in ids], default=0.0)
        return others, u[q], loudest, int(((t >= c - 60) & (t < c - 10)).sum())

    def loud_clicks(b):
        t, u, _, _ = T[b["recording"]]
        k = (t >= b["begin"] - 0.001) & (t < b["begin"] + 52.0)
        return (t[k][angle(u[k], unit(b["bearing"], b["height"])) < 6.0] - b["begin"] + 1.0).tolist()

    H_tasks = [
        (i, h, L["donors"][h["donor"]], folder, round(minute_info(h["recording"], h["begin"])[2], 1), recorder)
        for i, h in enumerate(L["hosts"])
    ]
    g_beside = np.random.default_rng(3830)
    B_tasks = []
    for b in L["beginnings"]:
        others, u_prev60, _, clicks_all = minute_info(b["recording"], b["begin"])
        ok_d = [d for d in L["donors"] if d["recording"][:8] != b["recording"][:8]]
        donor_b = ok_d[g_beside.integers(len(ok_d))]
        B_tasks.append((b, folder, others, u_prev60, loud_clicks(b), donor_b, clicks_all, recorder))

    M_tasks = [
        (i, mh, L["donors"][mh["donor"]], folder, recorder)
        for i, mh in enumerate(L["mask_hosts"])
    ]

    with multiprocessing.Pool(int(jobs)) as pool:
        if stage in ("all", "planted"):
            if (out / "planted.csv.gz").exists() and len(rows(out / "planted.csv.gz")) == 4 * len(H_tasks):
                print(f"[{recorder}] planted.csv.gz already complete ({4 * len(H_tasks)} rows), skipping", flush=True)
            else:
                print(f"[{recorder}] Running {len(H_tasks)} clean calibration hosts...", flush=True)
                planted_rows = [r for sub in pool.map(_worker_clean_host, H_tasks, chunksize=2) for r in sub]
                write_gz(out / "planted.csv.gz", planted_rows)
                print(f"[{recorder}] planted.csv.gz done ({len(planted_rows)} rows)", flush=True)

        if stage in ("all", "beginnings"):
            if (out / "beginnings.csv.gz").exists() and (out / "near.csv.gz").exists() and (out / "beside.csv.gz").exists() and (out / "rhythm.csv.gz").exists():
                print(f"[{recorder}] beginnings/near/beside/rhythm already complete, skipping", flush=True)
            else:
                ckpt_b = ckpt_dir / f"{recorder}_beg.jsonl"
                done_map = {}
                if ckpt_b.exists():
                    for line in ckpt_b.open():
                        item = json.loads(line)
                        done_map[item["idx"]] = item
                rem = [(idx, B_tasks[idx]) for idx in range(len(B_tasks)) if idx not in done_map]
                print(f"[{recorder}] Running beginnings: {len(done_map)} cached, {len(rem)} remaining...", flush=True)
                if rem:
                    with ckpt_b.open("a") as cf:
                        for idx, res in zip([r[0] for r in rem], pool.imap(_worker_beginning, [r[1] for r in rem], chunksize=2)):
                            b_rows, n_rows, bs_row, r_row = res
                            item = dict(idx=idx, b=b_rows, n=n_rows, bs=bs_row, r=r_row)
                            cf.write(json.dumps(item) + "\n")
                            cf.flush()
                            done_map[idx] = item
                            if len(done_map) % 50 == 0 or len(done_map) == len(B_tasks):
                                print(f"[{recorder}] beginnings progress: {len(done_map)}/{len(B_tasks)}", flush=True)
                beg_all, near_all, beside_all, rhy_all = [], [], [], []
                for idx in range(len(B_tasks)):
                    it = done_map[idx]
                    beg_all.extend(it["b"])
                    near_all.extend(it["n"])
                    beside_all.append(it["bs"])
                    rhy_all.append(it["r"])
                write_gz(out / "beginnings.csv.gz", beg_all)
                write_gz(out / "near.csv.gz", near_all)
                write_gz(out / "beside.csv.gz", beside_all)
                write_gz(out / "rhythm.csv.gz", rhy_all)
                print(f"[{recorder}] beginnings/near/beside/rhythm done", flush=True)

        if stage in ("all", "masking"):
            if (out / "angular_masking.csv.gz").exists() and len(rows(out / "angular_masking.csv.gz")) > 0:
                print(f"[{recorder}] angular_masking.csv.gz already complete, skipping", flush=True)
            else:
                ckpt_m = ckpt_dir / f"{recorder}_mask.jsonl"
                done_m = {}
                if ckpt_m.exists():
                    for line in ckpt_m.open():
                        item = json.loads(line)
                        done_m[item["idx"]] = item["rows"]
                rem_m = [(idx, M_tasks[idx]) for idx in range(len(M_tasks)) if idx not in done_m]
                print(f"[{recorder}] Running masking: {len(done_m)} cached, {len(rem_m)} remaining...", flush=True)
                if rem_m:
                    with ckpt_m.open("a") as cf:
                        for idx, sub in zip([r[0] for r in rem_m], pool.imap(_worker_mask_host, [r[1] for r in rem_m], chunksize=2)):
                            cf.write(json.dumps(dict(idx=idx, rows=sub)) + "\n")
                            cf.flush()
                            done_m[idx] = sub
                            if len(done_m) % 25 == 0 or len(done_m) == len(M_tasks):
                                print(f"[{recorder}] masking progress: {len(done_m)}/{len(M_tasks)}", flush=True)
                mask_rows = [r for idx in range(len(M_tasks)) for r in done_m[idx]]
                write_gz(out / "angular_masking.csv.gz", mask_rows)
                print(f"[{recorder}] angular_masking.csv.gz done ({len(mask_rows)} rows)", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "pick":
        pick(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "cut":
        cut(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    elif cmd == "run":
        stage = sys.argv[8] if len(sys.argv) > 8 else "all"
        run(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[7], stage)
    else:
        sys.exit(__doc__)
