"""Numerical cross-check of the primary score plus post-score diagnostics."""
from decimal import Decimal, ROUND_CEILING
from pathlib import Path
import runpy
import sys

t = runpy.run_path(str(Path(__file__).with_name("turn.py")))
np = t["np"]


def synthetic():
    # Static tilted mounting and pure yaw. Sensor coordinates rotate together.
    angles = np.radians([-170, -90, -15, 0, 5, 65, 90, 160, 180])
    rng = np.random.default_rng(42)
    for _ in range(10):
        mount, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        assert np.linalg.det(mount) > 0
        def pose(a):
            rot = np.array([[np.cos(a), np.sin(a), 0],
                            [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
            return t["axes"](np.r_[mount @ rot @ [0, 0, 1], mount @ rot @ [1, 0, .45]])
        for a in angles:
            assert abs(t["signed"](pose(0), pose(a))-np.sin(a)) < 1e-12
    print("90 synthetic rotations checked")


def recompute(folder, data):
    # Reuse selected line numbers only. Recover axes by removing magnetic dip first.
    rows = t["read"](folder/"retag.csv")
    tested = 0
    for pair in t["PAIRS"]:
        for tag in pair:
            m = t["loadmat"](folder/"S06"/(t["tag"](tag)+"prh10.mat"), variable_names=["A", "M", "p"])
            for row in data:
                if tag not in (row["A"], row["B"]):
                    continue
                raw = rows[row["ids"][pair.index(tag)]-2]
                assert raw["Tag"] == "sw"+tag
                s = Decimal(raw["TsTo"])
                basis, depth = {}, {}
                for offset in (-10, -5, 0, 3, 8):
                    end = int(((s+offset)*10).to_integral_value(rounding=ROUND_CEILING))
                    a, b = [m[name][end-10:end].sum(axis=0) for name in ("A", "M")]
                    if tag == "119b":
                        a[0] *= -1
                    a /= np.linalg.norm(a)
                    north = b - a*(a @ b)
                    north /= np.linalg.norm(north)
                    basis[offset] = np.column_stack((north, np.cross(a, north), a))
                    depth[offset] = m["p"][end-10:end].mean()
                def change(i, j):
                    r = basis[i].T @ basis[j]
                    return (r[0, 1]-r[1, 0])*.5
                v, u, w, y = [change(i, j) for i, j in [(-10, -5), (-5, 0), (0, 3), (3, 8)]]
                x, z, actual = row["views"][0, 0][int(row["B"] == tag)]
                np.testing.assert_allclose([u, v, w, abs(u), abs(w), depth[3]/100,
                                            (depth[3]-depth[-5])/8, basis[0][:, 2] @ basis[3][:, 2], y],
                                           [*x, z, actual], rtol=0, atol=1e-10)
                tested += 1
    print("raw window sets checked", tested)


def nested(data):
    # Distribute mass down the hierarchy without using the scoring program's counters.
    w = np.zeros(len(data))
    def split(idx, mass, level):
        if level == 4:
            w[idx] = mass/len(idx)
            return
        buckets = {}
        last, episode = -1e20, 0
        for i in idx:
            row = data[i]
            if row["time"] > last+60:
                episode += 1
            last = row["time"]
            key = (row["group"], row["day"], episode, row["ids"])[level]
            buckets.setdefault(key, []).append(i)
        for group in buckets.values():
            split(group, mass/len(buckets), level+1)
    split(list(range(len(data))), 1., 0)
    return w


def audit(rows, mode):
    data = t["subset"](rows, mode)
    x, y = t["design"](data, mode)
    w = nested(data)
    np.testing.assert_allclose(w, t["weights"](data)[0], rtol=0, atol=1e-12)
    g = np.array([r["group"] for r in data])
    print("\n"+mode)
    losses = {}
    for model, p in (("H", 8), ("no_sound", 19), ("C", 21), ("R", 22), ("F", 23)):
        X = x[:, :p]
        base = np.zeros(len(y))
        modified = np.zeros((2, len(y)))
        for fold in sorted(set(g)):
            tr, te = g != fold, g == fold
            a = w[tr]/w[tr].sum()
            b = np.vstack((X[tr]*np.sqrt(a[:, None]), .1*np.eye(p)[1:]))
            c = np.r_[y[tr]*np.sqrt(a), np.zeros(p-1)]
            beta = np.linalg.lstsq(b, c, rcond=None)[0]
            f = np.clip(X @ beta, -1, 1)
            base[te] = f[te]
            for j, z in enumerate((x[:, -1], x[:, 8])):
                # Post-score check. Keep all existing coefficients fixed.
                slope = (a*z[tr]) @ (y[tr]-f[tr]) / (.01+a @ z[tr]**2)
                modified[j, te] = np.clip(f[te]+slope*z[te], -1, 1)
        np.testing.assert_allclose(base, t["predict"](X, y, w, g)[0], rtol=0, atol=1e-10)
        losses[model] = (base-y)**2
        print(model, "checked %.9f" % (w @ losses[model]), end="")
        if model in ("H", "C", "R"):
            gains = (losses[model]-(modified-y)**2) @ w
            print(" frozen gain credited %.9f any %.9f" % tuple(gains))
        else:
            print()
    # Contribution to the secondary acoustic score, keeping the same cases and fits.
    sound = losses["no_sound"]-losses["C"]
    for day in sorted({r["day"] for r in data}):
        k = np.array([r["day"] == day for r in data])
        print(day, "sound gain %.9f contribution %.9f" % (np.average(sound[k], weights=w[k]), w[k] @ sound[k]))
    i = np.argmax(abs(w*sound))
    print("largest absolute sound contribution", data[i]["ids"], data[i]["B"], "%.9f" % (w[i]*sound[i]))


if __name__ == "__main__":
    synthetic()
    path = Path(sys.argv[1])
    sample = t["extract"](path)
    recompute(path, sample)
    for mode in ("main", "spaced", "usual"):
        audit(sample, mode)


def cross(sample, training, testing):
    train = t["subset"](sample, training)
    test = t["subset"](sample, testing)
    X, y = t["design"](train, "main")
    F, z = t["design"](test, "main")
    w, q = nested(train), nested(test)
    loss = np.zeros((2, len(z)))
    clipped = [0, 0]
    for fold in (1, 2, 3):
        fit = np.array([r["group"] != fold for r in train])
        out = np.array([r["group"] == fold for r in test])
        a = w[fit]/w[fit].sum()
        for j, p in enumerate((19, 21)):
            A = X[fit, :p]
            penalty = np.eye(p)*.01
            penalty[0, 0] = 0
            b = np.linalg.solve((A.T*a) @ A+penalty, (A.T*a) @ y[fit])
            pred = F[out, :p] @ b
            clipped[j] += int((abs(pred) > 1).sum())
            loss[j, out] = (np.clip(pred, -1, 1)-z[out])**2
    print(training, testing, "loss %.9f %.9f gain %.9f" %
          (*list(loss @ q), (loss[0]-loss[1]) @ q), "clipped", *clipped)


if __name__ == "__main__":
    print("\ntraining test errors before/after sound and numbers clipped")
    cross(sample, "main", "main")
    for mode in ("usual", "spaced"):
        cross(sample, "main", mode)
        cross(sample, mode, "main")
        cross(sample, mode, mode)


def pressure_check(rows, folder):
    """What if a pressure feature touched a known bad sample or the one-second margin?"""
    lib = runpy.run_path(str(t["ROOT"]/"tools/s06.py"))
    table = t["read"](folder/"retag.csv")
    raw = {}
    for pair in t["PAIRS"]:
        for suffix in pair:
            sensor = t["record"](folder, suffix)
            intervals = lib["FAULTS"].get(t["tag"](suffix), [])
            depth = lib["mend"](sensor[:, 6], 10, intervals)
            raw[suffix] = depth, intervals
    for mode, delay in (("main", 0), ("earlier", -15), ("minus", -.5), ("plus", .5)):
        bad, margin, late = set(), set(), set()
        fixed = []
        for row in rows:
            new = []
            for suffix in (row["A"], row["B"]):
                record = next(table[i-2] for i in row["ids"] if table[i-2]["Tag"] == "sw"+suffix)
                s = float(record["TsTo"])+delay
                depth, intervals = raw[suffix]
                values = []
                for off in (-5, 3):
                    k = t["tick"](s+off)
                    values.append(np.mean(depth[k-10:k]))
                    for a, b in intervals:
                        i, j = round(a*10), round(b*10)
                        if k-10 <= j and k > i:
                            bad.add(row["ids"])
                        if k-10 <= j+10 and k > i-10:
                            margin.add(row["ids"])
                            if j+11 >= t["tick"](s+3):
                                late.add(row["ids"])
                f, z, y = row["views"][delay, 0][len(new)]
                new.append((np.r_[f[:5], values[1]/100, (values[1]-values[0])/8], z, y))
            fixed.append(dict(row, views={(delay, 0): tuple(new)}))
        print(mode, "calls hitting fault", len(bad), "with pad", len(margin), "late", len(late))
        for label, d in (("raw", rows), ("bridged", fixed), ("drop_pad", [r for r in rows if r["ids"] not in margin])):
            x, y = t["design"](d, mode)
            w = nested(d)
            g = np.array([r["group"] for r in d])
            loss = [w @ (t["predict"](x[:, :k], y, w, g)[0]-y)**2 for k in (8, 19, 21, 22, 23)]
            print(label, len(d), "R-F %.9f H-F %.9f no_sound-C %.9f" %
                  (loss[3]-loss[4], loss[0]-loss[4], loss[1]-loss[2]))


if __name__ == "__main__":
    print("\nPressure audit by displacement")
    pressure_check(sample, path)
