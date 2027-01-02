"""Cross-check using the parent FFT and a second pressure and turn calculation."""

import math
import statistics
import sys
import wave
from pathlib import Path

import numpy as np
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EXP), str(EXP / "contact-direction")]
import signal_side as audio
import signed_bearing_overlap as original


def check_pairs(root, rows):
    others, cal = original.load_sw061b_data(root)
    panel = [
        r for r in others if r["post_elig"] and r["unambig_h"] and (r["w2o_2src"] or r["o2w_2src"])
    ]
    assert len(panel) == 31
    print("original slope and offset", cal["b_y"], cal["tau0"])
    print("original panel", sorted(r["line"] for r in panel))
    print("outside", [r["line"] for r in panel if abs(r["dtau"]) > abs(cal["b_y"]) + 1.5])
    missing = []
    for a in panel:
        cutoff = a["t0"] + 1

        def cropped(r, cutoff=cutoff):
            path = root / "S07" / f"{r['clip']}.wav"
            with wave.open(str(path)) as f:
                data = f.readframes(math.floor((0.5 + cutoff - r["t0"]) * 120000))
            x, y = np.frombuffer(data, "<i2").reshape(-1, 2).T.tolist()
            values = []
            for rel in r["rel_t"]:
                mark = r["t0"] + rel
                if mark > cutoff or any(
                    abs(u - mark) <= 0.003 and u <= cutoff
                    for b in rows
                    if b.rec == r["rec"] and b.line != r["line"]
                    for u in b.times
                ):
                    continue
                found = original.estimate_click_delay_us(x, y, round((0.5 + rel) * 120000))
                if found:
                    values.append(found[0])
            return statistics.median(values) if len(values) >= 3 else None

        first = cropped(a)
        partners = [a[name] for name in ("w2o_partner", "o2w_partner") if a[name]]
        second = [cropped(p) for p in partners]
        if first is None or not any(v is not None and abs(v - first) > 4 for v in second):
            missing.append(a["line"])
            for p in partners:
                print(
                    "failed A B, third mark minus issue (ms)",
                    a["line"],
                    p["line"],
                    round(1000 * (p["t0"] + p["rel_t"][2] - cutoff), 3),
                )
    assert sorted(missing) == [16, 25, 27, 29, 97, 99, 110]


def check_turns(root, rows):
    mat = loadmat(root / "S06/sw15_061bprh10.mat", variable_names=["A", "M", "p"])
    a, m, p = (mat[k].astype(float) for k in ("A", "M", "p"))

    def normalize(v):
        return v / math.sqrt(v @ v)

    g = [normalize(a[i : i + 50].mean(axis=0)) for i in range(5050, 32950, 50)]
    y = np.array(
        [(p[i - 50 : i].mean() - p[i + 50 : i + 100].mean()) / 10 for i in range(5050, 32950, 50)]
    )
    x = np.column_stack((np.ones(len(g)), g))
    ok = np.ones(len(y), bool)
    for _ in range(20):
        z = x[ok]
        beta = np.linalg.solve(z.T @ z, z.T @ y[ok])
        errors = abs(y - x @ beta)
        ok = errors <= max(0.15, 4.4478 * statistics.median(errors[ok]))
    n = normalize(beta[1:])

    def frame(t):
        up = normalize(a[t])
        right = normalize(np.cross(up, n))
        front = np.cross(right, up)
        return right[1], math.atan2(-m[t] @ right, m[t] @ front)

    def bearing(t):
        values = [frame(k)[1] for k in range(t - 4, t + 1)]
        z = sum(complex(math.cos(v), math.sin(v)) for v in values) / 5
        return math.atan2(z.imag, z.real) if abs(z) >= 0.9 else math.nan

    def angle(t, ticks):
        return math.degrees(math.remainder(bearing(t) - bearing(t - ticks), math.tau))

    # Share #2480's acoustic measurement, rebuild history, side and outcome.
    read = audio.prefix_reader(root, rows)
    anchors = []
    found = {20: [], -20: []}
    for r in sorted(rows, key=lambda r: (r.tick, r.line)):
        j = r.tick + 10
        d = read(r, j)[1]
        if d is None:
            continue
        if r.wearer:
            anchors.append((j / 10, d))
            continue
        if r.line in (52, 129) or not 3310 < r.time < 26730:
            continue
        i = j - 11
        if max(abs(normalize(a[t]) @ n) for t in (i, j)) >= math.sqrt(0.75):
            continue
        history = [v for time, v in anchors if time < r.time]
        if len(history) < 5:
            continue
        delta = d - statistics.median(history[-5:])
        prior, current = angle(i, 10), angle(j, 10)
        if abs(delta) <= 4 or abs(prior) < 1 or not math.isfinite(prior + current):
            continue
        k = frame(i)[0]
        for b, cases in found.items():
            projection = delta / b + n[1]
            if abs(projection) > 1.075 or abs(projection) <= math.sqrt(1 - k * k) + 0.075:
                continue
            outcome = angle(j + 50, 50)
            cases.append(
                (
                    r.line,
                    int(outcome * projection * k > 0),
                    int(outcome * prior > 0),
                    int(outcome * current > 0),
                )
            )
    for b, cases in found.items():
        scores = [sum(col) for col in list(zip(*cases))[1:]]
        print("baseline, rows, side/prior/recent", b, [c[0] for c in cases], scores)
        assert scores == ([2, 5, 6] if b == 20 else [4, 3, 3])


if __name__ == "__main__":
    root = Path(sys.argv[1])
    rows = audio.marks(root, {"sw061b"})["sw061b"]
    check_pairs(root, rows)
    check_turns(root, rows)
