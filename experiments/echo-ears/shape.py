#!/usr/bin/env python3
"""What does the echo off the surface look like, and after how many clicks can it be seen? Done after the count, so it is exploratory.

    python3 shape.py FOLDER_30_MARCH FOLDER_25_MARCH > shape.txt        writes shape.csv and seen.csv, too

The places of the whales (from all microphones) say when each echo is due. The clicks that are looked at for one microphone are those that two or more ears of the others hear, so the choice knows nothing of it.
Levels are dB over the noise of the second, 3 to 20 kHz, every quarter of a ms (ear.levels).
"""
import pathlib, sys
import numpy as np
import after, count, ear, ears
from count import HERE, write

FIRST, LAST = -30, 60                                       # ms around the time that the echo is due
RISE, FALL, FROM, TO = 2., 12., -15, 40                     # ms: the hump, read off minutes 0 to 10 of 30 March: up by e in 2 ms, down by e in 12 ms, looked for from −15 to +40 ms
WRONG = np.array((-160, -140, -120, -100, -80, -60, 60, 80, 100, 120, 140, 160)) / 1e3      # s beside the echo, where nothing is due
FALSE = .05                                                 # share of the wrong times that may pass
MS = np.arange(FIRST * 4, LAST * 4) / 4
HUMP = np.where(MS < 0, np.exp(np.minimum(MS, 0) / RISE), np.exp(-np.maximum(MS, 0) / FALL)); USED = (MS >= FROM) & (MS <= TO)


def sound(day, folder):
    """Level at each microphone, and the s of its first step on the common clock."""
    import scipy.io.wavfile as wav
    read = lambda P: ear.levels(np.concatenate([wav.read(p)[1] for p in P]).astype("f4"))[1]; out = []
    if day == "25 March": return [(read([f"{folder}/{v[0]}_{p}.wav" for p in after.PARTS]), -v[1]) for v in after.SEVERAL.values()]
    a, b, use = count.DAYS["practice" if day == "minutes 0 to 10" else "test"]
    for m in use:
        name, late, *_ = count.MICROPHONES[m]; files = sorted((int(p.stem.split("_")[-1].split("-")[0]) * 60, p) for p in pathlib.Path(folder).glob(name + "_*.wav")); L = read([p for s, p in files if a <= s < b])
        if m == "H" and a:
            for at, lost in after.CUTS[::-1]: i = int(round((at - a) * ear.FB)); L = np.concatenate([L[:i], np.full(int(round(lost * ear.FB)), np.nan, "f4"), L[i:]])
        out.append((L, a - late))
    return out


def clicks(T, X, q, m, w):
    """When the whale clicked, by the ears of the other microphones: their arrivals moved back to it, two or more ears within 8 ms."""
    n, U = len(X), []
    for k in range(2 * n):
        if k % n == m: continue
        t = T[k % n][q["kind"][k % n] == 1 + k // n]; u = t.copy()
        for _ in range(3): u = t - ears.slope(ears.at(q["way"], u), X, k, w)[0]
        U += [(v, k) for v in u]
    U = np.array(sorted(U)); return np.array([np.median(g[:, 0]) for g in np.split(U, np.flatnonzero(np.diff(U[:, 0]) > .008) + 1) if len(set(g[:, 1])) >= 2])


def cut(L, start, t):
    b = np.rint((t - start) * ear.FB).astype(int); ok = (b + FIRST * 4 >= 0) & (b + len(MS) + FIRST * 4 < len(L)); o = np.full((len(t), len(MS)), np.nan, "f4"); o[ok] = L[b[ok][:, None] + FIRST * 4 + np.arange(len(MS))]; return o


def signs(z):
    """Three signs of an echo, one number for every cut: the test of ear.py (energy from −1 to +4 ms over that from −13 to −3), the loudest step within 3 ms, how well the hump fits (levels up to 20 dB). Nothing where too much is hidden."""
    E = 10 ** (z / 10); c = np.minimum(z, 20); ok = np.isfinite(z) & USED; n = np.maximum(ok.sum(1), 1); a = np.where(ok, c, 0).sum(1) / n; h = (ok * HUMP).sum(1) / n; fit = np.where(ok, (c - a[:, None]) * (HUMP - h[:, None]), 0).sum(1) / np.sqrt(np.maximum(np.where(ok, (HUMP - h[:, None]) ** 2, 0).sum(1), 1e-9)); i, j, k = (MS >= -1) & (MS <= 4), (MS >= -13) & (MS <= -3), np.abs(MS) <= 3
    bad = (ok.sum(1) < .6 * USED.sum()) | (np.isfinite(z[:, i]).mean(1) < .6); part = lambda x, s: np.nansum(x[:, s], 1) / np.maximum(np.isfinite(x[:, s]).sum(1), 1); return [np.where(bad, np.nan, v) for v in (part(E, i) / np.maximum(part(E, j), 1e-9), np.where(np.isfinite(z[:, k]), z[:, k], -99).max(1), fit)]


def share(true, wrong):
    """Of 100 echoes seen when 5 of 100 wrong times pass, less those that would pass by chance."""
    a, b = true[np.isfinite(true)], wrong[np.isfinite(wrong)]; return 100 * max(0., (np.mean(a > np.quantile(b, 1 - FALSE)) - FALSE) / (1 - FALSE))


def width(s):
    """Of a mean curve: ms of its top, and how long before and after it the half of its height is reached."""
    s = np.convolve(s, np.ones(5) / 5, "same"); r = (MS > -15) & (MS < 30); i = int(np.flatnonzero(r)[s[r].argmax()]); a, b = np.flatnonzero(s[:i] < s[i] / 2), np.flatnonzero(s[i:] < s[i] / 2); return MS[i], MS[i] - MS[a[-1]] if len(a) else np.nan, MS[i + b[0]] - MS[i] if len(b) else np.nan, s[i]


def spread(d): d = d[np.isfinite(d)]; return 1.4826 * float(np.median(np.abs(d - np.median(d))))


def run(day, folder):
    w = ears.Water(); T, X, L = after.load() if day == "25 March" else after.LOAD("practice") if day == "minutes 0 to 10" else after.filled(); use = "".join(after.SEVERAL) if day == "25 March" else "GHIJ"[:len(X)]; W = ears.whales(T, X, L, w, many=10 if day == "25 March" else 1); S = sound(day, folder); shape, seen = [], []
    for m, name in enumerate(use):
        V, start = S[m]; U = [clicks(T, X, q, m, w) for q in W]; P = [ears.at(q["way"], u) for q, u in zip(W, U)]; A = [u + ears.slope(p, X, m, w)[0] for u, p in zip(U, P)]; E = [u + ears.slope(p, X, m + len(X), w)[0] for u, p in zip(U, P)]; near = [np.nan_to_num(np.nanmax(cut(V, start, a)[:, np.abs(MS) <= 3], 1), nan=-9) for a in A]
        for j in range(len(W)):
            H = V.copy()                                    # hide what other known clicks bring: every straight click over 6 dB from −2 to +14 ms, echoes of other whales whose click has 14 dB from −8 to +25 ms
            for i in range(len(W)):
                for t in A[i][near[i] > 6]: b = int((t - start) * ear.FB); H[max(0, b - 8):max(0, b + 56)] = np.nan
                if i != j:
                    for t in E[i][near[i] > 14]: b = int((t - start) * ear.FB); H[max(0, b - 32):max(0, b + 100)] = np.nan
            late = E[j] - A[j]; wrong = [z for z in WRONG if np.median(late) + z > .05]; echo, beside = cut(H, start, E[j]), [cut(H, start, E[j] + z) for z in wrong]; mean = np.nanmean(np.minimum(echo, 30), 0) - np.nanmean([np.nanmean(np.minimum(b, 30)) for b in beside]); top, up, down, high = width(mean); r = np.hypot(P[j][:, 0] - X[m, 0], P[j][:, 1] - X[m, 1]); angle = np.degrees(np.arctan2(X[m, 2] + P[j][:, 2], r)); a, B = signs(echo), [np.concatenate(v) for v in zip(*(signs(b) for b in beside))]
            row = dict(sound=day, whale=j + 1, microphone=name, clicks=len(U[j]), free=int(np.isfinite(a[0]).sum()), km=round(float(np.median(r)) / 1e3, 1), angle=round(float(np.median(angle))), delay=round(1e3 * float(np.median(late))), height=round(float(high), 1), top=round(float(top), 1), half_before=round(float(up), 1), half_after=round(float(down), 1), usual_test=round(share(a[0], B[0])), loudest_step=round(share(a[1], B[1])), hump=round(share(a[2], B[2])))
            click = cut(V, start, A[j]); quiet = np.nanmedian(click[:, MS < -10]); seen.append(row); shape += [dict(sound=day, whale=j + 1, microphone=name, ms=int(x), echo=round(float(np.mean(mean[(MS >= x) & (MS < x + 1)])), 2), click=round(float(np.nanmean(np.minimum(click[:, (MS >= x) & (MS < x + 1)], 30)) - quiet), 2)) for x in range(-20, LAST)]
            print(f"  whale {j + 1} at {name}: {len(U[j])} clicks, {row['km']} km, {row['angle']} degrees, echo after {row['delay']} ms | {row['height']} dB high, half of it {row['half_before']} ms before and {row['half_after']} ms after its top | seen after {row['usual_test']}, {row['loudest_step']}, {row['hump']} of 100 clicks", flush=True)
            if day != "25 March": energy(name, 10 ** (np.minimum(echo, 45) / 10), 10 ** (np.minimum(click, 45) / 10)); timing(name, V, start, A[j], late)
    return shape, seen


def energy(name, *both):
    """When has a click brought 10, 50 and 90 of 100 of its energy, straight and over the surface? And how fast does the echo fade? Only clicks with nothing hidden, the louder 70 of 100."""
    o = []
    for Z in both:
        Z = Z[np.isfinite(Z).all(1)]; Z = Z - np.median(Z[:, MS < -10], 1, keepdims=True); s = Z[:, MS >= -10]; total = s.sum(1); k = total > np.quantile(total, .3); s = np.convolve(np.mean(s[k] / total[k][:, None], 0), np.ones(4) / 4, "same"); c = np.cumsum(np.maximum(s, 0)); x = MS[MS >= -10]; o.append(([float(np.interp(p, c / c[-1], x)) for p in (.1, .5, .9)], s, x))
    (q, s, x), (g, *_) = o; r = (x > 5) & (x < 30); print(f"      {name}: 10, 50 and 90 of 100 of the energy: echo by {q[0]:.1f}, {q[1]:.1f}, {q[2]:.1f} ms, straight click by {g[0]:.1f}, {g[1]:.1f}, {g[2]:.1f} ms; the echo falls by e in {-1 / np.polyfit(x[r], np.log(np.maximum(s[r], 1e-9)), 1)[0]:.0f} ms")


def timing(name, V, start, A, late):
    """How far do single echoes scatter around the time that is due, by their loudest step and by the hump? Only clicks of 12 dB or more, timed from the click itself."""
    near = cut(V, start, A)[:, np.abs(MS) <= 3]; ok = np.isfinite(near).all(1); near, a, l = near[ok], A[ok], late[ok]; k = near.max(1) > 12; k &= np.isfinite(cut(V, start, a + l)).mean(1) > .9; own = a[k] + (near[k].argmax(1) / 4 - 3) / 1e3; Z = np.minimum(np.nan_to_num(cut(V, start, own + l[k]), nan=0), 25); r = np.flatnonzero(np.abs(MS) <= 12); loud = MS[r][Z[:, r].argmax(1)]; h = HUMP[USED] - HUMP[USED].mean(); i0 = int(np.flatnonzero(USED)[0]); move = np.arange(-48, 49); C = np.stack([(Z[:, i0 + v:i0 + v + len(h)] * h).sum(1) for v in move], 1); fit = move[C.argmax(1)] / 4
    print(f"      {name}: {k.sum()} loud clicks, one echo against the time due: loudest step {np.median(loud):+.1f} ms, scatter {spread(loud):.1f}; hump {np.median(fit):+.1f} ms, scatter {spread(fit):.1f}")


if __name__ == "__main__":
    A, B = [], []
    for day, folder in (("minutes 0 to 10", sys.argv[1]), ("minutes 10 to 25", sys.argv[1]), ("25 March", sys.argv[2])):
        print(day if "March" in day else f"30 March, {day}"); a, b = run(day, folder); A += a; B += b; f = lambda k: round(float(np.mean([r[k] for r in b]))); print(f"  in the middle of {len(b)} pairs of whale and microphone: seen after {f('usual_test')} (test of ear.py), {f('loudest_step')} (loudest step), {f('hump')} (hump) of 100 clicks; the hump sees more than the test of ear.py in {sum(r['hump'] > r['usual_test'] for r in b)} pairs", flush=True)
    write(HERE / "shape.csv", A); write(HERE / "seen.csv", B)
