"""How loud must a whale be so that listen.py finds it, and is a slow one lost sooner than a fast one? The rules are in found-plan.md

    python3 found.py choose FILES.json CHOSEN.json       the whales and a quiet recording for each, by the tables and by lot. FILES.json as for listen.py
    python3 found.py fetch CHOSEN.json SOUND             gets them, 5 GB, and checks them against the MD5 of the archive
    python3 found.py run CHOSEN.json SOUND found.csv PROCESSES [MIXES]     MIXES: keep the clicks of each mix as well, for halved.py
    python3 found.py say found.csv                       the answer, found.txt

A loud whale that clicks fast is turned down step by step in the sound of a quiet recording. Once with all its clicks, and once with every second one silenced, so that the same whale clicks half as
fast. Then listen.py and tables.py run on it as on any other recording"""

import base64
import csv
import hashlib
import io
import json
import multiprocessing
import pathlib
import sys
import tempfile

import listen
import numpy as np
import pace
import tables
from listen import lander

LEVELS = (6, 8, 10, 12, 14, 16, 18, 20)  # dB over the noise, the middle click of the whale. listen.py takes clicks from 11.8 dB on
LOUD = 24  # dB, as the whale was heard
FAST, SLOW = (0.4, 0.62), (0.85, 1.4)  # s from click to click
STEADY = {"fast": 200, "slow": 90}  # steady intervals at least
ASIDE, PACE, SAME_CLICK = 20, 0.1, 0.008  # degrees to the next whale, share by which the pace may differ, s between a click found and a true one
LENGTH = 0.15  # ms: the spacing of the pulses is right if it is so near that of the whale as it was heard
MARK = (10, 12, 14, 16, 18)  # the levels of the planned question
off = lambda a, b: abs((a - b + 180) % 360 - 180)


def read(kind, recorder):
    import gzip

    with gzip.open(listen.HERE / kind / f"{recorder}.csv.gz", "rt") as f:
        return list(csv.DictReader(f))


def choose(files, out):
    parts = {(r, w.split(".")[1]): (w, p) for r, w, p in json.loads(pathlib.Path(files).read_text())["take"]}
    draw, donors, quiet = np.random.default_rng(2986), [], {}
    other = {(r["recorder"], r["day"]) for r in csv.DictReader((listen.HERE / "days.csv").open()) if r["kind"] == "other"}  # days on which other animals clicked
    names = [n for n, r in listen.recorders().items() if r["samples_per_s"] == "16000"]
    for n in names:
        rec = {r["recording"]: r for r in read("recordings", n)}
        quiet[n] = [k for k, r in rec.items() if r["whales"] == "0" and r["noise"] and float(r["noise"]) < -40]
        whales, by, best = read("whales", n), {}, {}
        for w in whales:
            by.setdefault(w["recording"], []).append(float(w["bearing"]))
        for w in whales:
            v = {k: float(w[k] or "nan") for k in ("bearing", "interval", "steady", "uneven", "loud", "first", "last")}
            kind = "fast" if FAST[0] <= v["interval"] <= FAST[1] else "slow" if SLOW[0] <= v["interval"] <= SLOW[1] else ""
            alone = sum(off(v["bearing"], b) < ASIDE for b in by[w["recording"]]) == 1
            if kind and alone and (n, w["recording"][:8]) not in other and v["loud"] >= LOUD and v["steady"] >= STEADY[kind] and v["uneven"] < 10 and float(rec[w["recording"]]["fit"] or 0) >= 70 and v["last"] - v["first"] >= 180:
                key = kind, w["recording"][:8]
                if key not in best or v["loud"] > best[key][1]:
                    best[key] = w["recording"], v["loud"], v["bearing"], v["interval"], w["pulses"]
        donors += [[n, kind, *v] for (kind, _), v in sorted(best.items())]
    chosen = []
    for n, kind, recording, loud, bearing, interval, pulses in donors:
        host = n, quiet[n][draw.integers(len(quiet[n]))]
        chosen.append(dict(recorder=n, kind=kind, recording=parts[n, recording][0], loud=loud, bearing=bearing, interval=interval, pulses=pulses, parts=parts[n, recording][1], quiet=parts[host][0], quiet_parts=parts[host][1]))
    pathlib.Path(out).write_text(json.dumps(chosen, indent=1))
    print({k: sum(c["kind"] == k for c in chosen) for k in ("fast", "slow")}, "whales,", len({c["quiet"] for c in chosen}), "quiet recordings,", round(sum(p[2] for c in chosen for k in ("parts", "quiet_parts") for p in c[k]) / 1e9, 1), "GB")


def get(job):
    (name, md5, _), folder = job
    target = pathlib.Path(folder) / name.replace("/", "_")
    if not target.exists():
        b = lander.fetch(name)
        if base64.b64encode(hashlib.md5(b).digest()).decode() != md5:
            return f"{name}: not the file of the list"
        target.with_suffix(".part").write_bytes(b)
        target.with_suffix(".part").rename(target)
    return ""


def sound(parts, folder):
    import soundfile

    x = []
    for name, *_ in parts:
        with soundfile.SoundFile(io.BytesIO((pathlib.Path(folder) / name.replace("/", "_")).read_bytes())) as f:
            assert f.samplerate == lander.FS
            x.append(f.read(-1, dtype="float32", always_2d=True).T)
    n = min(y.shape[1] for y in x)
    x = np.concatenate([y[:, :n] for y in x])
    assert len(x) == 4
    return x


def every(t):
    """Times of all clicks of the whale, also of those that nobody heard: where a gap is two to five times the usual one around it, the missing ones are put in. And which were heard"""
    gap, out, heard = np.diff(t), [t[0]], [True]
    for i, g in enumerate(gap):
        usual = np.median(gap[max(i - 10, 0): i + 11])
        n = int(np.clip(round(g / usual), 1, 6))
        if 2 <= n <= 5:
            out += [t[i] + g * k / n for k in range(1, n)]
            heard += [False] * (n - 1)
        out.append(t[i + 1])
        heard.append(True)
    return np.array(out), np.array(heard)


def half(x, t, first):
    """The same with every second click silenced, heard or not, from just before it to just before the next one. `first`: 1 silences the second, fourth ..., 0 the first, third ...
    Returns the sound and the heard clicks that are left"""
    t, heard = every(t)
    usual, loud = np.median(np.diff(t)), np.ones(x.shape[1], "f4")
    begin, fade = np.maximum(t - np.where(heard, 0.01, 0.2 * usual), 0), (1 + np.cos(np.linspace(0, np.pi, 33))).astype("f4") / 2
    for a, b in zip(begin[first::2], np.r_[begin[first + 1::2], t[-1] + usual]):
        i, j = int(a * lander.FS), int(min(b, a + 3 * usual) * lander.FS)
        loud[i:j] = 0
        for k, f in ((i, fade), (j - 33, fade[::-1])):  # 2 ms, inside the silence, so that no edge clicks
            loud[k: k + 33] = np.maximum(loud[k: k + 33], f[: len(loud[k: k + 33])])
    kept = np.arange(len(t)) % 2 != first
    return x * loud, t[kept & heard]


def energies(y, sea):
    """What lander.detect measures, for any gain g of the whale's recording: g * g * a + g * c + b, all four hydrophones"""
    band = [np.stack([lander._band(h, lander.SOS) for h in v]) for v in (y, sea)]
    a, b, both = lander._energy(band[0], 8), lander._energy(band[1], 8), lander._energy(band[0] + band[1], 8)
    return a, b, both - a - b


def loudness(e, t):
    """The middle one of the whale's clicks over the noise of its second, dB, as lander.detect has it, whether the click is found or not"""
    noise = np.array([np.median(e[k * lander.FS: (k + 1) * lander.FS][::8]) for k in range(int(np.ceil(len(e) / lander.FS)))])
    k = np.clip((t * lander.FS).round().astype(int), 0, len(e) - 1)
    return 10 * np.log10(np.median(e[k] / noise[k // lander.FS]))


def one(job):
    c, folder, keep = job
    cal, stamp = listen.array(c["recorder"], c["recording"].split(".")[1]), c["recording"].split(".")[1]
    try:
        x, q = sound(c["parts"], folder), sound(c["quiet_parts"], folder)
        d = lander.usable(lander.detect(x)[0]).astype("f4")
        found = tables.alone(listen.whales(d, cal, x.shape[1] // lander.FS))
        compass = [tables.compass(np.unwrap(lander.azel(g, cal["up"])[0], period=360).mean()) for _, g, _ in found]
        k = int(np.argmin([off(v, c["bearing"]) for v in compass]))
        assert off(compass[k], c["bearing"]) < 3, "the whale of the table is not there"
        t = found[k][2]
        sea = np.tile(q, -(-x.shape[1] // q.shape[1]))[:, : x.shape[1]]
    except Exception as e:
        return f"{c['recorder']} {c['recording']} {e!r}"
    rows, versions = [], {"all": (x, t)} | ({"half": half(x, t, 1), "other half": half(x, t, 0)} if c["kind"] == "fast" else {})
    from_archive, mixes = listen.sound, {}
    for version, (y, true) in versions.items():
        a, b, cross = energies(y, sea)
        for level in LEVELS:
            gain = np.sqrt(10 ** (level / 10) * np.median(b[::8]) / np.median(a[(true * lander.FS).round().astype(int)]))
            for _ in range(6):  # until the middle click lies so many dB over the noise of both
                gain *= 10 ** ((level - loudness(gain * gain * a + gain * cross + b, true)) / 20)
            at = loudness(gain * gain * a + gain * cross + b, true)
            with tempfile.TemporaryDirectory() as folder_:
                (pathlib.Path(folder_) / c["recorder"]).mkdir()
                listen.sound = lambda parts: ((gain * y + sea).astype("f4"), lander.FS)
                wrong = listen.one((c["recorder"], c["recording"], None, folder_))
                if wrong:
                    return wrong
                path = pathlib.Path(folder_) / c["recorder"] / f"{c['recording']}.npz"
                out = tables.one((c["recorder"], c["recording"], path))[0]
                fit, out = dict(zip(tables.COLUMNS["recordings"], out["recordings"][0].split(",")))["fit"], out["whales"]
                with np.load(path) as z:
                    mixes |= {f"d {version} {level}": z["d"], f"true {version}": true, "seconds": len(z["noise"])}
                    tracks = [w[2] for w in tables.alone(listen.whales(z["d"], cal, len(z["noise"])))]  # the same, in the same order
            own = [np.mean(np.abs(true[np.clip(np.searchsorted(true, v), 1, len(true) - 1)[:, None] - [1, 0]] - v[:, None]).min(1) < SAME_CLICK) for v in tracks]
            k = max(range(len(own)), key=lambda i: (own[i] >= 0.5, len(tracks[i])), default=None)
            row = [c["recorder"], stamp, c["kind"], version, level, f"{at:.1f}", c["loud"], c["pulses"], len(true), fit]
            if k is None or own[k] < 0.5:
                rows.append(row + ["no"] + [""] * 9 + [c["quiet"].split(".")[1]])
                continue
            w, v = dict(zip(tables.COLUMNS["whales"], out[k].split(","))), tracks[k]
            gaps = pace.pace(true[(true >= v[0] - 1) & (true <= v[-1] + 1)])[0]
            rows.append(row + ["yes", f"{own[k]:.2f}", int(w["last"]) - int(w["first"]), f"{np.median(gaps):.3f}" if len(gaps) else ""] + [w[n] for n in ("interval", "loud", "clicks", "steady", "uneven", "pulses")] + [c["quiet"].split(".")[1]])
    listen.sound = from_archive
    if keep:
        np.savez_compressed(pathlib.Path(keep) / f"{c['recorder']}_{stamp}.npz", **mixes)
    return rows


HEAD = "recorder recording kind version level level_reached heard_at pulses_before true_clicks fit found own_share seconds true_interval interval loud clicks steady uneven pulses quiet_recording".split()


def run(chosen, folder, out, processes, keep=None):
    if keep:
        pathlib.Path(keep).mkdir(parents=True, exist_ok=True)
    jobs = [(c, folder, keep) for c in json.loads(pathlib.Path(chosen).read_text())]
    with multiprocessing.Pool(int(processes)) as pool, open(out, "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow(HEAD)
        for n, rows in enumerate(pool.imap(one, jobs), 1):
            if isinstance(rows, str):
                sys.exit("STOPPED, a whale of the list cannot be used: " + rows)
            o.writerows(rows)
            f.flush()
            print(n, "of", len(jobs), flush=True)


def say(path):
    rows, draw = list(csv.DictReader(open(path))), np.random.default_rng(1)
    found = lambda r: r["found"] == "yes"
    good = lambda r: found(r) and int(r["steady"]) >= 60 and 0.5 <= float(r["uneven"] or 99) < 10 and float(r["fit"] or 0) >= 70  # as the lines on top of the page ask
    right = lambda r: good(r) and r["true_interval"] and abs(float(r["interval"]) / float(r["true_interval"]) - 1) <= PACE
    sized = lambda r: right(r) and r["pulses"] and r["pulses_before"] and abs(float(r["pulses"]) - float(r["pulses_before"])) <= LENGTH
    by = {}
    for r in rows:
        by.setdefault((r["recorder"], r["recording"]), []).append(r)
    fast, slow = ([v for v in by.values() if v[0]["kind"] == k] for k in ("fast", "slow"))

    def share(some, versions, what, keep=lambda v: True):
        """Whales by levels. The two halves of a whale count half each"""
        return np.array([[np.mean([bool(what(r)) for r in v if r["version"] in versions and int(r["level"]) == level]) for level in LEVELS] for v in some if keep(v)])
    halves, times = ("half", "other half"), 10000
    ends = lambda v: np.percentile(v[draw.integers(len(v), size=(times, len(v)))].mean(1), [2.5, 97.5], axis=0)
    print(f"{len(fast)} fast whales, each with all and with half of its clicks, and {len(slow)} slow ones as they are. The middle click lay within {max(abs(float(r['level_reached']) - int(r['level'])) for r in rows):.1f} dB of the level\n")
    for name, what, keep in (("found", found, lambda v: True), ("found, and good for questions of pace", good, lambda v: True), ("the same with the right pace", right, lambda v: True), ("the same with the right spacing of the pulses, of those that had one", sized, lambda v: v[0]["pulses_before"])):
        a, h, s = share(fast, ("all",), what, keep), share(fast, halves, what, keep), share(slow, ("all",), what, keep)
        low, high = ends(a - h)
        print(f"{name}: {len(a)} fast, {len(s)} slow\n   dB | fast | the same whale half as fast | difference (95%) | slow by nature")
        for i, level in enumerate(LEVELS):
            print(f"   {level:2d} | {a[:, i].mean():4.0%} | {h[:, i].mean():4.0%} | {(a - h)[:, i].mean():+.0%} ({low[i]:+.0%} to {high[i]:+.0%}) | {s[:, i].mean():4.0%}")
        m = [LEVELS.index(x) for x in MARK]
        lost = (a - h)[:, m]
        l, u = ends(lost.mean(1))
        each = ends(lost)
        read = "a slow whale is lost clearly more often" if l > 0.1 else "the pace hardly matters" if (each[0] > -0.1).all() and (each[1] < 0.1).all() else "cannot be told"
        print(f"   {', '.join(map(str, MARK))} dB together: {lost.mean():+.0%} ({l:+.0%} to {u:+.0%})" + (f". By the plan: {read}" if what is found else ""))

        def at_half(v):  # where the share passes one half, read between two levels
            over = np.flatnonzero(v >= 0.5)
            if not len(over) or over[0] == 0:
                return np.nan
            i = over[0]
            return LEVELS[i - 1] + (LEVELS[i] - LEVELS[i - 1]) * (0.5 - v[i - 1]) / (v[i] - v[i - 1])
        shift = [at_half(h[k].mean(0)) - at_half(a[k].mean(0)) for k in draw.integers(len(a), size=(4000, len(a)))]
        print(f"   half of them at {at_half(a.mean(0)):.1f} dB if fast, at {at_half(h.mean(0)):.1f} if half as fast, {at_half(h.mean(0)) - at_half(a.mean(0)):+.1f} dB ({np.nanpercentile(shift, 2.5):+.1f} to {np.nanpercentile(shift, 97.5):+.1f}), slow by nature at {at_half(s.mean(0)):.1f}\n")
    print("What the column `loud` says of a whale that is found, middle one (half of them):")
    for i, level in enumerate(LEVELS):
        v = [[float(r["loud"]) for r in rows if r["kind"] == k and r["version"] in ver and int(r["level"]) == level and found(r)] for k, ver in (("fast", ("all",)), ("fast", halves), ("slow", ("all",)))]
        print(f"   {level:2d} dB | " + " | ".join(f"{np.median(x):.1f} ({np.percentile(x, 25):.1f} to {np.percentile(x, 75):.1f})" if len(x) >= 5 else "-" for x in v))
    wrong = [r for r in rows if good(r) and not right(r)]
    print(f"Good for questions of pace, but the pace is wrong by more than {PACE:.0%}: {len(wrong)} of {sum(map(good, rows))}" + "".join(f"\n   {r['interval']} for {r['true_interval']} at {r['level']} dB, {r['kind']}, {r['version']}" for r in wrong[:8]))


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "choose" and len(rest) == 2:
        choose(*rest)
    elif step == "fetch" and len(rest) == 2:
        pathlib.Path(rest[1]).mkdir(parents=True, exist_ok=True)
        want = sorted({tuple(p) for c in json.loads(pathlib.Path(rest[0]).read_text()) for k in ("parts", "quiet_parts") for p in c[k]})
        with multiprocessing.Pool(4) as pool:
            bad = [b for b in pool.imap_unordered(get, [(p, rest[1]) for p in want]) if b]
        print(len(want), "files", bad)
    elif step == "run" and len(rest) in (4, 5):
        run(*rest)
    elif step == "say" and len(rest) == 1:
        say(*rest)
    else:
        sys.exit(__doc__)
