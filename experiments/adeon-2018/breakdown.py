"""Written after the score. Sites, the heaviest day, ties, and the tables behind the result.

    python3 breakdown.py PARENT OUT_FOLDER tracks.pkl [tracks.pkl ...]     PARENT as in score.py"""
import csv, json, sys, urllib.parse, urllib.request, warnings
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import score as S

SKIP = ("20181105", "20181106"); API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o/"; FOLDER = dict(ble="ble/adeon_ble_amar508", wil="wil/adeon_wil_amar379")

def ab(F, wide=5.):
    d, z = S.rows(F, wide); g = np.isfinite(z[:, 4]); r = lambda x, y, q: (lambda n, m: n.sum() / m.sum())(*S.partial(x, y, q))
    return (r(z[:, 1:3], z[:, 0], z[:, 3]), r(z[g][:, [1, 2, 4]], z[g, 0], z[g, 3]) if g.sum() > 5 else np.nan, d, z) if len(d) > 5 else (np.nan, np.nan, d, z)

def md5(a):
    site, stamp, c = a; dep = FOLDER[site]; n = f"adeon/audio/{dep}.{c}/audio/{dep.split('_')[-1].upper()}.{c}.{stamp}.flac"
    with urllib.request.urlopen(API + urllib.parse.quote(n, safe="") + "?fields=name,size,md5Hash", timeout=60) as f: r = json.load(f)
    return [r["name"], r["size"], r["md5Hash"]]

def main():
    out = Path(sys.argv[2]); F = S.load(sys.argv[3:], SKIP); a, b, day, z = ab(F); far = {(int(q[6]), int(q[7]), q[1]) for q in ab(F, 15.)[3]}; heavy = Counter(day).most_common(1)[0][0]; ok = lambda f: np.isfinite(f["past"][..., 0])
    print("station-days with tracks", len({f["day"] for f in F}), "| a usable speed", len({f["day"] for f in F if ok(f).any()}), "| two whales at once", len({f["day"] for f in F if (ok(f).sum(0) > 1).any()}), "| a forecast", len(set(day)))
    for wide in (5., 15.):
        for n, G in (("all", F), ("BLE", [f for f in F if f["station"] == "ble"]), ("WIL", [f for f in F if f["station"] == "wil"]), (f"without {heavy}", [f for f in F if f["day"] != heavy])):
            r = ab(G, wide); print(f"{wide:2.0f} degrees, {n:20s} A {r[0]:+.4f} on {len(r[2])}, B {r[1]:+.4f} on {int(np.isfinite(r[3][:, 4]).sum())}")
        for n, e in (("ties at 20 and 90 min kept", 1e-6), ("dropped", -1e-6)): S.BACK = (1 / 3 - e, 1.5 + e); print(f"{wide:2.0f} degrees, {n:26s} B {ab(F, wide)[1]:+.4f}")
        S.BACK = (1 / 3, 1.5)
    with open(out / "forecasts.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("station_day,recording,whale,minute,next,last,older_minus_last,neighbours,earlier_course,also_at_15_degrees".split(","))
        for d, q in zip(day, z):
            r, j = int(q[6]), int(q[7]); k = [k for k in range(len(F[r]["hour"])) if np.clip(F[r]["past"][j, k, 0], -2.5, 2.5) == q[1] and np.clip(F[r]["nxt"][j, k], -2.5, 2.5) == q[0]][0]
            w.writerow([d, F[r]["name"].split(".")[-2], j, 2 * (k + 1), *[f"{v:.5f}" if np.isfinite(v) else "" for v in q[:5]], int((r, j, q[1]) in far)])
    with open(out / "days.csv", "w", newline="") as f:
        g = np.isfinite(z[:, 4]); pa, va = S.partial(z[:, 1:3], z[:, 0], z[:, 3]); pb, vb = S.partial(z[g][:, [1, 2, 4]], z[g, 0], z[g, 3]); w = csv.writer(f, lineterminator="\n"); w.writerow("station_day,forecasts,part_a,forecasts_with_earlier_course,part_b".split(","))
        for d in sorted(set(day)): m, n = day == d, day[g] == d; w.writerow([d, m.sum(), f"{pa[m].sum() / va[m].sum():.4f}", n.sum(), f"{pb[n].sum() / vb[n].sum():.4f}" if n.any() else ""])
    used = sorted({(d[:3], F[int(q[6])]["name"].split(".")[-2]) for d, q in zip(day, z)})
    with ThreadPoolExecutor(16) as p: r = list(p.map(md5, [(s, t, c) for s, t in used for c in "1234"]))
    with open(out / "scored-audio.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["object", "bytes", "md5_base64_from_archive"]); w.writerows(r)
    print(len(used), "recordings behind the forecasts,", len(r), "files with checksums")

if __name__ == "__main__":
    warnings.simplefilter("ignore", RuntimeWarning); main()
