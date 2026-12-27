import csv, hashlib, sys, importlib.util
from pathlib import Path
from statistics import median
import numpy as np

root = Path(sys.argv[1])


def module(name, pin):
    code = root / (name + ".py")
    if hashlib.sha256(code.read_bytes()).hexdigest() != pin:
        raise ValueError(name)
    spec = importlib.util.spec_from_file_location(name, code)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


g = module(
    "regroup", "1900bd3bd457ba1c9a5522509f9c8f971c9cb1163f115478780929bc6644dd49"
)
mod = g.original(root)


def index(name, pin):
    g.checked(root / name, pin)
    with (root / name).open() as h:
        return {r["utc"]: r for r in csv.DictReader(h)}


short = index(
    "shortlist.csv", "bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4"
)
assert len(short) == 17
A, B = [mod.load(root, k)[2] for k in [mod.A, mod.B]]


def original(r):
    a, b = [mod.active(src[r[k]], g.offset(r, k)) for k, src in [("A", A), ("B", B)]]
    q = g.pairs(mod, a, b)
    assert str(min(q, default="")) == r["group"]
    return a, b, q


def ray(values):
    az, el = np.radians(np.array(values)).T
    vec = np.array(
        [
            (np.cos(el) * np.cos(az)).sum(),
            (np.cos(el) * np.sin(az)).sum(),
            np.sin(el).sum(),
        ]
    )
    return vec / np.linalg.norm(vec)


def track(r):
    a, b, q = original(r)
    key = min(q)
    for j, (u, v) in enumerate(zip(*map(mod.split_bins, q[key]))):
        if min(len(u), len(v)) < 2:
            continue
        vec = []
        delays = []
        for h, i, k in zip([u, v], key[::2], key[1::2]):
            vec.append(
                [ray([a[0][i][x] for x, y in h]), ray([b[0][k][y] for x, y in h])]
            )
            delays.append(median(x - y for x, y in h) / 1000)
        yield j, np.array(vec), np.array(delays)


import soundfile as sf
from scipy.optimize import least_squares
from scipy.signal import butter, sosfiltfilt

chord = 2 * np.sin(np.radians(2.5))


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1.0e-12)


def vectors(phi):
    return np.array([np.cos(phi), np.sin(phi), 0.0])


def rotate(v, angle):
    c, s = np.cos(angle), np.sin(angle)
    return v @ np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])


def paths(x, image):
    p = x[:6].reshape(2, 3)
    v = x[6:-3].reshape(-1, 3)
    if image:
        n = unit(p[1] - p[0])
        v = np.vstack([v, v[0] - 2 * n * np.dot(n, v[0])])
    return p, v


def forecast(x, t, L, image):
    p, v = paths(x, image)
    xyz = p[None, :, :] + (t[:, None, None] - 15) * v
    B = L * vectors(x[-3])
    rays = np.stack([xyz, xyz - B], axis=2)
    length = np.linalg.norm(rays, axis=-1)
    d = unit(rays)
    d[:, :, 1] = rotate(d[:, :, 1], -x[-2])
    lag = (length[:, :, 0] - length[:, :, 1]) / 1.5 + x[-1]
    return d, lag, length


def physical(x, L, image):
    p, v = paths(x, image)
    paths0 = p - 15 * v
    ends = p + 45 * v
    ok = np.linalg.norm(v, axis=-1) <= 10
    for z in [paths0, ends]:
        ok &= (z[:, 2] <= 868) & (np.linalg.norm(z[:, :2], axis=1) <= 4000)
    if not image:
        return bool(ok.all())
    n = unit(p[1] - p[0])
    m = p.mean(0)
    side = np.array([-m @ n, (L * vectors(x[-3]) - m) @ n])
    return any(
        ok[j] and np.all(np.r_[side, (paths0[j] - m) @ n, (ends[j] - m) @ n] * sign > 0)
        for j, sign in enumerate([-1, 1])
    )


def fit(t, d, lag, L, image):
    def errors(x):
        pred, delay, _ = forecast(x, t, L, image)
        p, v = paths(x, image)
        return np.concatenate(
            [
                ((pred - d) / chord).ravel(),
                ((delay - lag) / 5).ravel(),
                (v / 5).ravel(),
                (p / 4000).ravel(),
            ]
        )

    def start(phi):
        p = unit(d[:, :, 0].mean(axis=0)) * 1000
        x = np.r_[p.ravel(), np.zeros(3 if image else 6), phi, 0.0, 0.0]
        a, b, _ = forecast(x, t, L, image)
        az = lambda v: np.arctan2(v[:, :, 1, 1], v[:, :, 1, 0])
        x[-2] = np.angle(np.exp(1j * (az(a) - az(d))).mean())
        x[-1] = np.median(lag - b)
        return least_squares(errors, x, method="trf", x_scale="jac", max_nfev=100)

    fits = [start(angle) for angle in np.arange(4) * np.pi / 2]
    best = min(fits, key=lambda a: a.cost)
    return best.x, int(best.status == 0), sum(f.status == 0 for f in fits)


def loss(d, lag, a, b):
    return np.sqrt(
        np.mean((((d - a) / chord) ** 2).sum(axis=(2, 3)) + ((lag - b) / 5) ** 2)
    )


def models(t, d, lag, L):
    early = t < 30
    late = ~early
    a = unit(d[early].mean(axis=0))
    b = np.median(lag[early], axis=0)
    result = dict(constant=loss(d[late], lag[late], a, b))
    levels = {}
    for image, key in [(True, "image"), (False, "two")]:
        x, capped, total = fit(t[early], d[early], lag[early], L, image)
        u, v, r = forecast(x, t, L, image)
        result[key] = loss(d[late], lag[late], u[late], v[late])
        result[key + "_physical"] = int(physical(x, L, image))
        result[key + "_cap"] = capped
        result[key + "_caps"] = total
        levels[key] = 20 * np.log10(r[:, :, 1] / r[:, :, 0])
    return result, levels


def control():
    t = np.arange(5.0, 60.0, 10.0)
    for image in [True, False]:
        x = np.array(
            [500.0, 800.0, 350.0, -1300.0, 800.0, 350.0, 2.0, -1.0, 0.5]
            + ([] if image else [1.0, 3.0, -1.0])
            + [0.0, 0.0, 100.0]
        )
        assert physical(x, 280, image)
        if image:
            p, v = paths(x, image)
            assert np.allclose(v[1], [-2, -1, 0.5])
            assert np.allclose((p[0] + p[1])[0] / 2, -400.0)
        d, lag, _ = forecast(x, t, 280, image)
        z, _ = models(t, d, lag, 280)
        print(
            "control",
            ("image" if image else "two"),
            *["%s=%.6f" % (k, z[k]) for k in ["image", "two", "constant"]],
        )


control()

pins = {
    name: sha
    for sha, name in (
        l.split() for l in (root / "noaa.sha256").read_text().splitlines()
    )
}


def audio(r, k):
    name = ("AMAR384." if k == "A" else "AMAR705.") + r[k] + ".flac"
    path = root / "audio" / name
    g.checked(path, pins[name])
    x, fs = sf.read(path)
    assert fs == 16000 and x.shape[1] == 4
    y = sosfiltfilt(
        butter(4, [2000, 7500], btype="bandpass", fs=fs, output="sos"), x, axis=0
    )
    return np.max(abs(x), axis=1), np.einsum("ij,ij->i", y, y), g.offset(r, k)


def energy(x, power, offset, t):
    j = round((offset + t) * 16000 / 1e6)
    if j < 144 or j + 32 > len(x) or x[j - 144 : j + 32].max() >= 0.999:
        return None
    e = power[j - 32 : j + 32].mean() - power[j - 144 : j - 48].mean()
    return e if e > 0 else None


def amplitude(r, t, levels):
    q = original(r)[-1]
    signals = [audio(r, k) for k in "AB"]
    values = []
    for bins in map(mod.split_bins, q[min(q)]):
        record = []
        for j in t:
            pairs = bins[int(j // 10)]
            valid = []
            for pair in pairs:
                a, b = [energy(*sig, pt) for sig, pt in zip(signals, pair)]
                if a and b:
                    valid.append(10 * np.log10(a / b))
            record.append(median(valid) if len(valid) >= 2 else np.nan)
        values.append(record)
    v = np.array(values).T
    ok = np.isfinite(v)

    def change(m):
        return np.nanmedian(np.where(ok, m, np.nan)[t > 30], axis=0) - np.nanmedian(
            np.where(ok, m, np.nan)[t < 30], axis=0
        )

    if min(ok[t < 30].sum(0).min(), ok[t > 30].sum(0).min()) < 2:
        return {}
    observed = change(v)
    return {
        "db_" + k: abs(observed - change(z)).mean()
        for k, z in dict(levels, constant=np.zeros_like(v)).items()
    }


def evaluate(r):
    data = list(track(r))
    t = np.array([10 * j + 5 for j, _, _ in data])
    rec = dict(utc=r["start_utc"], early=int((t < 30).sum()), late=int((t > 30).sum()))
    if min(rec["early"], rec["late"]) < 2:
        return [rec]
    d, lag = map(np.array, zip(*[(u, v) for j, u, v in data]))
    rows = []
    for L in [280, 250, 89.037]:
        metrics, levels = models(t, d, lag, L)
        if L == 280:
            metrics.update(amplitude(r, t, levels))
        rows.append(dict(**rec, L=L, **metrics))
    return rows


def summarize(z, prefix):
    z = [r for r in z if prefix + "two" in r]
    keys = ["image", "two", "constant"]
    dates = sorted({r["utc"][:10] for r in z})
    if not dates:
        print("no eligible cases")
        return
    daily = []
    for day in dates:
        v = np.array(
            [[r[prefix + k] for k in keys] for r in z if r["utc"].startswith(day)]
        )
        daily.append(v.mean(axis=0))
        print(day, len(v), *["%.5f" % x for x in daily[-1]])
    daily = np.array(daily)
    print("equal dates", len(z), *["%.5f" % x for x in daily.mean(axis=0)])
    if len(dates) > 1:
        partial = (daily.sum(0) - daily) / (len(dates) - 1)
        print(
            "omission wins image two constant",
            *np.bincount(partial.argmin(axis=1), minlength=3),
        )
    if not prefix:
        for k in keys[:2]:
            print(
                k,
                "physical, physical wins, best capped, starts capped",
                sum(r[k + "_physical"] for r in z),
                sum(
                    r[k + "_physical"] and all(r[k] < r[p] for p in keys if p != k)
                    for r in z
                ),
                sum(r[k + "_cap"] for r in z),
                sum(r[k + "_caps"] for r in z),
            )


def main():
    import multiprocessing

    rest = len(sys.argv) > 3 and sys.argv[3] == "comparison"
    name = "comparison.csv" if rest else "forecasts.csv"

    cases = [
        r for r in g.cases(root) if r["group"] and (r["start_utc"] in short) != rest
    ]
    assert len(cases) == (126 if rest else 17)
    records = []
    jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    with multiprocessing.get_context("fork").Pool(jobs) as pool:
        for r, batch in zip(cases, pool.imap(evaluate, cases)):
            records.extend(batch)
            print(
                "evaluated",
                r["start_utc"],
                records[-1]["early"],
                records[-1]["late"],
                flush=True,
            )
    with (Path(sys.argv[2]) / name).open("w") as f:
        w = csv.DictWriter(
            f,
            fieldnames=list(dict.fromkeys(k for r in records for k in r)),
            lineterminator="\n",
        )
        w.writeheader()
        w.writerows(
            [
                {k: round(v, 7) if isinstance(v, float) else v for k, v in r.items()}
                for r in records
            ]
        )
    for L in (280, 250, 89.037):
        print("L", L, "date n loss_image two constant")
        summarize([r for r in records if r.get("L") == L], "")
    print("280 m dB date n MAE_image two constant")
    summarize(records, "db_")


if __name__ == "__main__":
    main()
