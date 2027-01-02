#!/usr/bin/env python3
"""Do we get back the two numbers that were put in?

    KEEP_CLICKS=1 python3 read_hours.py known_hours.csv KNOWN        keeps the clicks of known hours, about 50 MB each
    python3 laid_in.py laid_in.csv WHALES KNOWN/*.npz                echoes of known size and stretch, laid into real clicks
    python3 laid_in.py table laid_in.csv > laid_in.txt

The echoes are laid where the ground of these places cannot answer, 14.6 to 19.2 ms after the click, and they move as the whale swims. Every one is made of copies of the click itself: a first return, and twelve faint ones with random phases, .35 to 2 ms behind it, new ones every minute. Only as many clicks get an echo as are the whale's own. Then the echoes are searched and measured as the real ones.
"""
import csv, pathlib, sys
from multiprocessing import get_context
import numpy as np
import gulf
import region
from pairs import axis, shares
from read_hours import itself
from two_numbers import GOOD, numbers
from way import follow, table
from whales import chains, minutes

SIZE, STRETCH, PARTS, NF = (-28., -22., -16.), (0., .3, .6, .8), 12, 4096         # dB; share that comes late; faint copies; length of the transform


def lay(x, c, rate, delays, heights, drift, rng):
    """Adds heights times the click's own likeness at the delays (ms), which move by drift ms a minute."""
    m = int(.45 * rate / 1e3); own = np.zeros((len(c), NF), "c16"); own[:, :m + 1] = c[:, :m + 1]; own[:, -m:] = np.conj(c[:, m:0:-1]); t = (delays[None] + drift * np.asarray(x["u"])[:, None]) / 1e3; f = np.fft.fftfreq(NF, 1 / rate)
    way = np.stack([heights @ np.exp(-2j * np.pi * a[:, None] * f[None]) for a in t]); y = np.fft.ifft(np.fft.fft(own, axis=1) * way, axis=1)[:, :c.shape[1]]; return c + np.where((rng.random(len(c)) < x["pure"])[:, None], y, 0).astype("c8")


def one(j):
    f, most = j; X, rate = minutes(pathlib.Path(f)); D = axis(rate)[2]; C = chains(X); stem = pathlib.Path(f).stem; rng = np.random.default_rng(int(stem[-6:])); rng.shuffle(C); out = []; U = np.array([[float(r["delay_ms"]), float(r["energy_per_ms"])] for r in csv.DictReader(open(gulf.HERE / "leftover.csv"))]).T
    for n, c in enumerate(C[:most]):
        for size in SIZE:
            for late in STRETCH:
                v = rng.uniform(.03, .2) * rng.choice([-1, 1]); T = np.array([X[q]["mid"] for q in c]); path = np.clip(rng.uniform(15.2, 16.4) + v * (T - T.mean()), 14.6, 17.); M = []
                for q, d in zip(c, path):
                    a = rng.exponential(size=PARTS); h = np.r_[np.sqrt(1 - late), np.sqrt(late * a / a.sum()) * np.exp(2j * np.pi * rng.random(PARTS))] * 10 ** (size / 20); y = X[q]["c"]; E, N = shares(X[q], lay(X[q], y, rate, d + np.r_[0, rng.uniform(.35, 2., PARTS)], h, v, rng), rate); M.append(dict(E=E, N=N, own=itself(X[q], y, rate), **{k: X[q][k] for k in ("mid", "ms", "way", "loud")}))
                w = follow(np.where(D >= 13.7, np.maximum(table(M, region.depth(stem + ".npz"), 99., D), -3.5), -60.), M, D); w.update(M=M, rate=rate, place=region.place(stem + ".npz"), file=stem, whale=n, tries=0); r = numbers(w, U) if w["score"] >= GOOD else None
                out.append(dict(recording=stem, whale=n, minutes=len(c), size=size, late=late, found=int(r is not None and np.mean(np.abs(w["D"] - path) < .2) >= .6), all_db=r[0]["all_db"] if r else np.nan, stretch=r[0]["stretch"] if r else np.nan, first_db=r[0]["first_db"] if r else np.nan, copy_stretch=r[0]["copy_stretch"] if r else np.nan))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "table":
        R = [{k: v if k == "recording" else float(v) for k, v in r.items()} for r in csv.DictReader(open(sys.argv[2]))]; print(f"{len({(r['recording'], r['whale']) for r in R})} whales in {len({r['recording'] for r in R})} recordings. Middle, and the middle half\n\nput in: size  stretch    found    measured: size            stretch")
        for a in SIZE:
            for b in STRETCH: Q = [r for r in R if r["size"] == a and r["late"] == b]; K = [r for r in Q if r["found"]]; q = [np.quantile([r[k] for r in K] or [np.nan], [.5, .25, .75]) for k in ("all_db", "stretch")]; print(f"{a:12.0f} {b:8.1f} {len(K):6d} of {len(Q):3d}   {q[0][0]:6.1f} ({q[0][1]:.1f} to {q[0][2]:.1f})   {q[1][0]:5.2f} ({q[1][1]:.2f} to {q[1][2]:.2f})")
        sys.exit()
    with get_context("fork").Pool(4) as pool: R = [r for o in pool.imap(one, [(f, int(sys.argv[2])) for f in sorted(sys.argv[3:])]) for r in o]
    with open(sys.argv[1], "w", newline="") as g: o = csv.DictWriter(g, list(R[0])); o.writeheader(); [o.writerow({k: f"{v:.4g}" if isinstance(v, float) else v for k, v in r.items()}) for r in R]
