"""Independent readback of the Blake directions and competing bands.

Provide experiments/ from T-4535 and a separate directory with the four FLACs.
No imports from either PR. The second stage compares against a parent replay.
"""

import csv
import hashlib
import json
import math
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import soundfile
from scipy.interpolate import make_interp_spline
from scipy.signal import butter, sosfiltfilt

DAYS = {9: "20191031", 18: "20191101"}
DEV = {384: "BLE2018-384", 705: "BLE2019-705"}
# Leave the case date out. Rechecked against the training contrasts in compare().
AXES = {(9, 384): 2889, (9, 705): 1724, (18, 384): 2891, (18, 705): 1720}
BANDS = {"B": (2500, 7200), "L": (2500, 4850), "H": (4850, 7200), "P": (3200, 7200)}
PAIRS = tuple(combinations(range(4), 2))
FS = 16000
PINS = {
    "two-clocks/angles.csv": "848aba6e00eec2dc87b0f1e911ed71164042eb9235cbc21e84a4dc7b474f5c43",
    "whale-minutes/recorders.csv": "5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e",
    "whale-minutes/moved.csv": "a06a8b7f7a3c68ad45d6e4e6571713f4c48b87deb9bc4da5bab25f77f50bd308",
    "ble-missing-middle/cases.csv": "dfd878c3e373af23e338fe56591aa994475a7f765d92cd00d5b518657af93a6e",
    "ble-missing-middle/echo-cases.txt": "f36bc12fc8026e1b6f608c8e4328ec5863c25ef2a34f0e3b1e527c09ed6d1ecf",
    "ble-missing-middle/audio.sha256": "4df0ae3af9c768fe311ff57bdf5f966c067bd6a6730aed525d3e2d2d1bbcbfc9",
    "ble-missing-middle/echo.sha256": "5a105d725aca445d9e749d8a55dec68c2fe0ce2ee6193c05cd8230941cc9f0db",
}
# Direct summation of a real trigonometric interpolant, including Nyquist once.
LAGS = np.arange(-144, 145) / 16
FREQ = np.arange(97)
ANALYSIS = np.exp((-2j * np.pi / 192) * np.outer(FREQ, np.arange(96)))
SYNTH = np.exp((2j * np.pi / 192) * np.outer(LAGS, FREQ)) / 192
SYNTH[:, 1:-1] *= 2


def csv_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def tables(root, data):
    for file, h in PINS.items():
        assert hashlib.sha256((root / file).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == h
    src = root / "ble-missing-middle"
    manifest = {}
    for name in ("audio.sha256", "echo.sha256"):
        for s in (src / name).read_text().splitlines():
            h, f = s.split()
            assert manifest.setdefault(f, h) == h
    poses = {r["recorder"]: r for r in csv_rows(root / "whale-minutes/recorders.csv")}
    moves = csv_rows(root / "whale-minutes/moved.csv")
    cases = [r for r in csv_rows(src / "cases.csv") if int(r["shift"]) == 0]
    assert len(cases) == 24
    matrix = {}
    for line in (src / "echo-cases.txt").read_text().splitlines():
        s = line.split()
        if s and s[0].isdigit() and int(s[0]) in DAYS:
            matrix.setdefault(int(s[0]), []).append(s[1:])
    for key, day in DAYS.items():
        info, ticks = matrix[key]
        case = cases[key - 1]
        assert case["day"].replace("-", "") == day
        assert len(ticks) == 4 and {int(info[0]), int(case["target"])} == set(DEV)
        for j in (0, 1):
            d = int((info[0], case["target"])[j])
            time = case[f"file{d}"]
            pair = list(map(int, ticks[2 * j : 2 * j + 2]))
            assert pair[1] - pair[0] == int(info[j + 1]) > 64
            file = data / f"AMAR{d}.{time}.flac"
            with file.open("rb") as f:
                digest = hashlib.file_digest(f, "sha256").hexdigest()
            assert digest == manifest[file.name]
            meta = soundfile.info(file)
            assert (meta.samplerate, meta.channels, meta.format) == (16000, 4, "FLAC")
            assert 4800 <= min(pair) < max(pair) <= meta.frames - 4800
            rec = dict(poses[DEV[d]])
            for move in sorted(moves, key=lambda m: m["from"]):
                if move["recorder"] == DEV[d] and move["from"] <= time:
                    rec.update(move)
            assert rec["corner"] == "3" and int(rec["samples_per_s"]) == FS
            arms = [round(float(rec[k]) * 10) for k in ("x_cm", "y_cm", "up_cm")]
            tilt = [round(float(rec[k]) * 10) for k in ("lean", "toward")]
            yield key, d, file, pair, digest, arms, tilt


def unit(vec):
    return vec / np.linalg.norm(vec)


def sep(a, b):
    return float(np.rad2deg(np.arctan2(np.linalg.norm(np.cross(a, b)), np.dot(a, b))))


def direction(vec, tilt, heading):
    # Flatten the unit ray by resolving it into an orthogonal frame.
    lean, toward = (math.radians(v / 10) for v in tilt)
    up = np.array(
        [math.sin(lean) * math.cos(toward), math.sin(lean) * math.sin(toward), math.cos(lean)]
    )
    side = unit([0.0, up[2], -up[1]])
    base = np.cross(side, up)
    bearing = math.degrees(math.atan2(side @ vec, base @ vec)) - heading / 10
    return (bearing % 360, math.degrees(math.asin(np.clip(up @ vec, -1, 1))))


def sites(mm):
    x, y, z = [i * FS / 1500000 for i in mm]
    return np.array([[0, 0, z], [x, 0, 0], [0, 0, 0], [0, y, 0]])


def approach(x, a, b, repick=False):
    part = x[a:b] * np.hanning(b - a)[:, None]
    part /= np.maximum(np.linalg.norm(part, axis=0), 1e-12)
    if repick:
        corr = np.array([np.convolve(part[:, i], part[::-1, j]) for i, j in PAIRS])
        return make_interp_spline(np.arange(-63, 64), corr, axis=1)(LAGS)
    projected = ANALYSIS @ part
    co = np.array([projected[:, i] * projected[:, j].conjugate() for i, j in PAIRS])
    return (co @ SYNTH.T).real


def fit(curves, site, raw, anchor=None):
    design = np.array([site[j] - site[i] for i, j in PAIRS])
    positions = []
    for row, q in enumerate(curves):
        if anchor is None:
            k = int(np.argmax(q))
        else:
            peaks = [i for i in range(1, len(q) - 1) if q[i] >= 0.4 and q[i - 1] < q[i] >= q[i + 1]]
            if not peaks:
                return None
            k = min(peaks, key=lambda i: abs(i - 144 - anchor[row]))
        positions.append(k)
    heights = curves[np.arange(6), positions]
    lags = np.array(positions) - 144
    orthogonal, upper = np.linalg.qr(design)
    v = np.linalg.solve(upper, orthogonal.T @ (lags / 16))
    length = np.linalg.norm(v)
    rms = np.linalg.norm(design @ v - lags / 16) / math.sqrt(6)
    clip = np.max(abs(raw)) >= 1 - 2**-23
    assert np.all(np.isfinite(heights))
    passed = min(heights) >= 0.4 and abs(length - 1) < 0.12 and rms <= 0.5 and not clip
    return dict(
        ok=bool(passed),
        lags16=lags.tolist(),
        cc=heights.tolist(),
        norm=float(length),
        rms=float(rms),
        clipped=bool(clip),
        vector=unit(v).tolist(),
    )


def filter_band(x, band):
    return sosfiltfilt(
        butter(4, np.array(BANDS[band]) / 8000, btype="band", output="sos"), x, axis=0
    )


def panel(x, geo, bands, save=False):
    readings, alternatives = {}, {}
    for tag in bands:
        y = filter_band(x, tag)
        for w in (24, 48):
            i = 3200 - w
            curves = approach(y, i, i + 96)
            r = fit(curves, geo, x[i : i + 96])
            readings[tag + str(w)] = r
            if save and tag != "B" and r["ok"]:
                alt = fit(curves, geo, x[i : i + 96], readings["B" + str(w)]["lags16"])
                assert alt and alt["ok"]
                alternatives[tag + str(w)] = alt
    return readings, alternatives


def repick(x, geo):
    # Original T-4535 uses the first maximizer of the eight-difference energy.
    change = np.diff(x[:, 2])
    energy = [np.sum(np.square(change[k - 5 : k + 3])) for k in range(3168, 3233)]
    start = 3168 + int(np.argmax(energy)) - 32
    curves = approach(filter_band(x, "P"), start, start + 64, repick=True)
    decision = fit(curves, geo, x[start : start + 64])
    assert decision["ok"]
    return decision, start + 32 - 3200


def cap(rows, windows=(24, 48)):
    # Pair lower bound vs attained radius. For a genuinely tripodal cap
    # solve the equivalent equal-dot equations, checking every point.
    v = {
        name: np.array(r["vector"])
        for name, r in rows.items()
        if name != "P" and int(name[1:]) in windows and r["ok"]
    }
    eligible = all("B" + str(w) in v for w in windows) and set(k[0] for k in v) == {"B", "H", "L"}
    points = list(v.values())
    if len(points) <= 1:
        return eligible, 0.0, 0.0
    pair, i, j = max((sep(v[i], v[j]), i, j) for i, j in combinations(v, 2))
    middle = unit(v[i] + v[j])
    radius = max(sep(x, middle) for x in points)
    if radius > pair / 2 + 1.0e-8:
        for tri in combinations(points, 3):
            try:
                axis = unit(np.linalg.solve(np.array(tri), np.ones(3)))
            except np.linalg.LinAlgError:
                continue
            radius = min(radius, max(sep(x, axis) for x in points))
    assert radius + 1.0e-7 >= pair / 2
    return eligible, radius, pair


def prepare(root, data):
    angles = {
        (int(r["case"]), int(r["station"]), r["view"]): r
        for r in csv_rows(root / "two-clocks/angles.csv")
    }
    collection = []
    for i, d, file, ticks, h, arms, tilt in tables(root, data):
        geom = sites(arms)
        for role, t in zip("AB", ticks, strict=True):

            def at(n):
                x, rate = soundfile.read(file, start=n - 3200, frames=6400)
                assert rate == FS and x.shape == (6400, 4)
                return x

            broad, _ = panel(at(t), geom, "B")
            assert all(r["ok"] for r in broad.values())
            collection.append(
                dict(
                    case=i,
                    station=d,
                    role=role,
                    digest=h,
                    arms=arms,
                    tilt=tilt,
                    yaw10=AXES[i, d],
                    tick=t,
                    readings=broad,
                    raw=at(t),
                    early=at(t - 1600),
                    late=at(t + 1600),
                )
            )
    assert len(collection) == 8
    errors = []
    for a, b in zip(collection[::2], collection[1::2], strict=True):
        i, d = a["case"], a["station"]
        assert (i, d) == (b["case"], b["station"])
        for view, tag in (("rays", "B24"), ("second", "B48")):
            ref = angles[i, d, view]
            assert int(ref["gap_ticks"]) == b["tick"] - a["tick"]
            v = [np.array(r["readings"][tag]["vector"]) for r in (a, b)]
            errors.append(abs(sep(*v) - int(ref["aperture_mdeg"]) / 1000))
            for role, y in zip("AB", v, strict=True):
                az, el = direction(y, a["tilt"], a["yaw10"])
                heading = math.degrees(
                    math.acos(
                        math.cos(math.radians(az))
                        * math.cos(math.radians(el))
                        * (1 if d == 384 else -1)
                    )
                )
                assert abs(heading - int(ref["to_" + role + "_mdeg"]) / 1000) < 0.002
    assert len(errors) == 8 and max(errors) < 0.002
    print("eight opening angles vs published, max error (deg)", f"{max(errors):.9f}")
    return collection


def review(collection):
    controls = {"early": [], "late": [], "ideal": []}
    sim = []
    admitted = 0
    all_changes = []
    for a in collection:
        key = (a["case"], a["station"], a["role"])
        geo = sites(a["arms"])
        x = a.pop("raw")
        for c in ("early", "late"):
            controls[c].append(panel(a.pop(c), geo, "BLH")[0])
        r, alts = panel(x, geo, "BLH", save=True)
        assert r["B24"] == a["readings"]["B24"] and r["B48"] == a["readings"]["B48"]
        ref = np.array(r["B24"]["vector"])
        time = (np.arange(6400)[:, None] - 3200 + geo @ ref) / FS
        ideal = 0.3 * np.cos(2 * np.pi * 4850 * time) * np.exp(-0.5 * (time / 0.00015) ** 2)
        readings = panel(ideal, geo, "BLH")[0]
        controls["ideal"].append(readings)
        sim.extend(sep(ref, np.array(v["vector"])) for v in readings.values() if v["ok"])
        ok, rad, pair = cap(r)
        print(
            *key,
            "".join("+" if s["ok"] else "-" for s in r.values()),
            int(ok),
            f"cap {rad:.7f} spread {pair:.7f}",
        )
        a.update(readings=r, alternatives=alts, cap=rad, spread=pair, eligible=ok)
        r["P"], a["shift"] = repick(x, geo)
        for tag, alt in alts.items():
            admitted += 1
            for k, (p, q) in enumerate(zip(r[tag]["lags16"], alt["lags16"], strict=True)):
                if p != q:
                    all_changes.append((key, tag, k, p, q))
                    print(
                        "change",
                        tag,
                        *(k + 1 for k in PAIRS[k]),
                        p / 16,
                        q / 16,
                        f"{r[tag]['cc'][k]:.8f}",
                        f"{alt['cc'][k]:.8f}",
                    )
        for b in (r, alts):
            for q in b.values():
                q["az"], q["el"] = direction(np.array(q["vector"]), a["tilt"], a["yaw10"])
    print("alias", admitted * 6, "lag choices", len(all_changes), "changes")
    # These replay checks are deliberately specific to the pinned data.
    # A change on any base pair must be visible even if the total stays at three.
    assert admitted == 26
    assert [(key, tag, PAIRS[k]) for key, tag, k, _, _ in all_changes] == [
        ((9, 384, "B"), "H48", (0, side)) for side in (1, 2, 3)
    ]
    assert len(sim) == 48 and max(sim) < 0.36
    for case, expected in [(9, (4, 3)), (18, (2, 2))]:
        tested = [r for r in collection if r["case"] == case and r["eligible"]]
        assert (len(tested), sum(r["cap"] <= 5 for r in tested)) == expected
    print("simulated angle error", f"{max(sim):.8f}")
    for group, ls in controls.items():
        results = [cap(s) for s in ls]
        counts = sum(k[0] for k in results), sum(k[0] and k[1] <= 5 for k in results)
        assert counts == {"early": (0, 0), "late": (1, 1), "ideal": (8, 8)}[group]
        print(group, *counts)
    for w in (24, 48):
        res = [cap(a["readings"], (w,)) for a in collection]
        print("window", w, sum(t for t, r, p in res), sum(t and r <= 5 for t, r, p in res))
    for a in collection:
        if a["spread"] > 10:
            q = a["readings"]
            print(
                "disputed",
                [(k, round(r["az"], 6), round(r["el"], 6)) for k, r in q.items() if r["ok"]],
            )
            alt_radius = cap({**q, **a["alternatives"]})[1]
            assert abs(alt_radius - 2.9996132) < 1e-6
            assert abs(a["spread"] - 31.386176) < 1e-6
            print("rival radius", alt_radius)
            base, high = q["B48"], q["H48"]
            az_gap = abs((base["az"] - high["az"] + 180) % 360 - 180)
            print(
                f"B48/H48 absolute difference in azimuth {az_gap:.6f} deg, elevation "
                f"{abs(base['el'] - high['el']):.6f} deg"
            )
    return collection


def axis10(training, d, excluded):
    # Equal day, then file-pair, then contrast weights. Limit memory per fit.
    rows = [r for r in training if r["day"] != excluded and (d == 705 or r["early"])]
    byday = {}
    angles = np.arange(3600) * np.pi / 1800
    cs, ss = np.cos(angles), np.sin(angles)
    for r in rows:
        x, y, _ = r["x" if d == 384 else "y"]
        byday.setdefault(r["day"], {}).setdefault(r["pair"], []).append(
            abs(281 * (x * cs + y * ss) - r["dist"])
        )
    cost = sum(sum(sum(v) / len(v) for v in m.values()) / len(m) for m in byday.values())
    ranking = np.argsort(cost)
    assert cost[ranking[1]] - cost[ranking[0]] > 1e-8
    return int(ranking[0])


def compare(collection, replay):
    def read(rel):
        return json.loads((replay / rel).read_text())

    def pick(rel):
        return {r["index"]: r for r in read(rel) if r["group"] == "close"}

    model = read("cal.json")
    assert len(model) == 285
    fits, chall, nom = map(pick, ["fits/main.json", "extra/readings.json", "corrected.json"])
    assert len(nom) == 24 and len(fits) == 8 and sum(int(r["same"]) for r in fits.values()) == 5
    counts = {}
    err = []
    for i, d in AXES:
        assert axis10(model, d, DAYS[i]) == AXES[i, d]
    pooled = {d: axis10(model, d, None) for d in DEV}
    for a in collection:
        i, d, role = a["case"], a["station"], a["role"]
        f, p = fits[i], chall[i]
        assert f["stable"] and f["same"] and f["hum"] and f["overlap"] == (i == 18)
        assert p["difference"] <= 5 and p["world"] and p["altpass"]
        j = 0 if d == 384 else 1
        k = 2 * j + "AB".index(role)
        assert AXES[i, d] == round(f["cal"][j]["angle"] * 10)
        assert abs(pooled[d] - AXES[i, d]) <= 100
        assert a["tick"] == nom[i]["ticks"][k]
        assert a["tick"] + a["shift"] == p["ticks"][k]
        for tag, champion in [("B24", f["rays"]), ("B48", f["second"]), ("P", p["alt"])]:
            q = a["readings"][tag]
            az, el = np.radians([q["az"], q["el"]])
            v = np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)])
            err.append(sep(v, np.array(champion[k])))
            counts[tag] = counts.get(tag, 0) + 1
    assert len(err) == 24 and max(err) < 1e-8
    print(
        "all-date fit", pooled, "parent readback", counts, "max difference", f"{max(err):.3g} deg"
    )


def main():
    if not __debug__:
        raise RuntimeError("assertions required")
    root, data, out = (Path(name).resolve() for name in sys.argv[1:4])
    if (
        not out.is_dir()
        or any(out.iterdir())
        or out.is_relative_to(root.parent)
        or out.is_relative_to(data)
    ):
        raise ValueError("Provide an empty output folder outside the checkout and audio archive")
    q = review(prepare(root, data))
    if len(sys.argv) == 5:
        compare(q, Path(sys.argv[4]))
    # Compact index sufficient to recheck the geometry without audio.
    heads = [
        "case",
        "station",
        "role",
        "yaw10",
        "armx_mm",
        "army_mm",
        "armz_mm",
        "lean10",
        "toward10",
        "tag",
        "tick_delta",
        "d12",
        "d13",
        "d14",
        "d23",
        "d24",
        "d34",
    ]
    with (out / "lags.csv").open("x", newline="") as fd:
        w = csv.writer(fd, lineterminator="\n")
        w.writerow(heads)
        for a in sorted(q, key=lambda a: (a["case"], a["station"], a["role"])):
            for label, rows in (("", a["readings"]), ("alt-", a["alternatives"])):
                for k, r in rows.items():
                    if not r["ok"] or (label and r["lags16"] == a["readings"][k]["lags16"]):
                        continue
                    w.writerow(
                        [
                            a["case"],
                            a["station"],
                            a["role"],
                            a["yaw10"],
                            *a["arms"],
                            *a["tilt"],
                            label + k,
                            a["shift"] if k == "P" else 0,
                            *r["lags16"],
                        ]
                    )
    with (out / "measured.json").open("x") as fd:
        json.dump(q, fd, allow_nan=False, indent=1)


if __name__ == "__main__":
    main()
