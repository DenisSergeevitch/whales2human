"""T-1894 adjacent-click sideways-step audit. Inputs stay outside the checkout."""
from __future__ import annotations
import csv, hashlib, math, os, sys
from pathlib import Path
import numpy as np
import scipy.io
import scipy.signal as signal

CLALL_SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
PINS = {
"sw14_106aprh10.mat":"22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
"sw14_114aprh10.mat":"f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51",
"sw14_119aprh10.mat":"1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
"sw15_061bprh10.mat":"3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
"sw15_078aprh10.mat":"d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
"sw15_078bprh10.mat":"d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
"sw15_078cprh10.mat":"88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
"sw15_085aprh10.mat":"4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
"sw15_090aprh10.mat":"3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
"sw15_090bprh10.mat":"277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
"sw15_091aprh10.mat":"f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
"sw15_091bprh10.mat":"b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
"sw15_097aprh10.mat":"10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5",
"sw15_100aprh10.mat":"7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
"sw15_100bprh10.mat":"4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
"sw16_103aprh10.mat":"5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
"sw16_115bprh10.mat":"e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
"sw16_133aprh10.mat":"06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_clicks(path):
    result = {}
    with open(path, encoding="utf-8-sig") as f:
        header = [x.strip('"') for x in f.readline().split()]
        ti, ki = header.index("sss"), header.index("tag")
        for line in f:
            cells = line.split()
            # clall.txt data rows carry a leading ordinal absent from its header.
            offset = len(cells) - len(header)
            if offset not in (0, 1) or len(cells) <= max(ti + offset, ki + offset):
                continue
            tag = cells[ki + offset].strip('"')
            result.setdefault(tag, []).append(float(cells[ti + offset].strip('"')))
    return {k: np.sort(np.asarray(v, float)) for k, v in result.items()}


def frame(path):
    m = scipy.io.loadmat(path, variable_names=["Aw", "Mw", "p", "fs"])
    fs = float(np.squeeze(m["fs"]))
    filt = signal.butter(2, .08, fs=fs, output="sos")
    a = signal.sosfiltfilt(filt, np.nan_to_num(m["Aw"].astype(float)), axis=0)
    b = signal.sosfiltfilt(filt, np.nan_to_num(m["Mw"].astype(float)), axis=0)
    up = a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    north = b - (b * up).sum(1, keepdims=True) * up
    north /= np.maximum(np.linalg.norm(north, axis=1, keepdims=True), 1e-9)
    east = np.cross(north, up)
    raw = np.stack([north[:, 0], east[:, 0], up[:, 0]], axis=1)
    raw /= np.maximum(np.linalg.norm(raw, axis=1, keepdims=True), 1e-9)
    sec_i = (np.arange(int(len(raw) / fs)) * fs).astype(int)
    return np.nan_to_num(m["p"].ravel())[sec_i], raw[sec_i], raw, fs


def wrap(x):
    return (x + np.pi) % (2 * np.pi) - np.pi


def side_steps(v):
    az = np.arctan2(v[:, 1], v[:, 0])
    tilt = np.arcsin(np.clip(v[:, 2], -1, 1))
    return np.degrees(np.abs(wrap(np.diff(az)))) * np.cos((tilt[1:] + tilt[:-1]) / 2)


def original_windows(p, one_hz, t):
    # Exact score.windows eligibility/window/endpoints, retaining its original log fields.
    gap = np.diff(t)
    odd = t[:-1][(gap < .25) | (gap > 4)]
    rows, starts = [], []
    d = np.diff(np.r_[0, (p > 200).astype(int), 0])
    allturn = np.degrees(np.arccos(np.clip((one_hz[1:] * one_hz[:-1]).sum(1) /
        np.maximum(np.linalg.norm(one_hz[1:], axis=1) * np.linalg.norm(one_hz[:-1], axis=1), 1e-9), -1, 1)))
    for dive, (x, y) in enumerate(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))):
        deep = np.flatnonzero(p[x:y] > .7 * p[x:y].max()) + x
        if len(deep) < 300:
            continue
        for s in range(int(deep[0]), int(deep[-1]) - 20, 20):
            lo, hi = np.searchsorted(t, [s, s + 20])
            if np.searchsorted(odd, s - 20) != np.searchsorted(odd, s + 40) or hi - lo < 8:
                continue
            gaps = np.diff(t[lo:hi])
            if not len(gaps) or np.any((gaps < .25) | (gaps > 4)):
                continue
            phase = (s - deep[0]) / (deep[-1] - deep[0])
            rows.append((dive, phase, float(np.mean(p[s:s+20])), float(np.log(np.median(gaps))),
                         float(np.log(np.mean(allturn[s:s+20])))))
            starts.append((s, lo, hi))
    return np.asarray(rows, float), starts


def center_by_dive(w, y):
    y = np.asarray(y, float)
    centered = y.copy()
    for dive in np.unique(w[:, 0]):
        k = w[:, 0] == dive
        centered[k] -= y[k].mean()
    return centered


def rest(w, y):
    c = lambda v: center_by_dive(w, v)
    x = np.column_stack([c(w[:, 2]), c(w[:, 1]), c(w[:, 1] ** 2)])
    v = c(y)
    return v - x @ np.linalg.lstsq(x, v, rcond=None)[0]


def old_side_slope(w, logside, tilt, abstilt):
    x = rest(w, w[:, 3])
    y = rest(w, logside)
    mat = np.column_stack([x, rest(w, tilt), rest(w, abstilt)])
    return float(np.linalg.lstsq(mat, y, rcond=None)[0][0])


def residual(y, w, tilt, abstilt):
    # Same within-dive controls as sideways.fit, with tag/dive fixed effects.
    c = lambda v: center_by_dive(w, v)
    base = np.column_stack([c(w[:, 2]), c(w[:, 1]), c(w[:, 1] ** 2), c(tilt), c(abstilt)])
    yc = c(y)
    return yc - base @ np.linalg.lstsq(base, yc, rcond=None)[0]


def load_one(tag, path, clicks):
    p, one, raw, fs = frame(path)
    w, starts = original_windows(p, one, clicks)
    if len(w) < 40:
        return {"tag":tag,"all_windows":len(w),"ineligible":True}
    secstep = side_steps(one)
    raw_time = np.arange(len(raw), dtype=float) / fs
    direct, product, side_rate, tilt, abstilt, interval_n, used_w = [], [], [], [], [], [], []
    for wi, (s, lo, hi) in enumerate(starts):
        # Linear component interpolation at exact source times, then renormalize vectors.
        ts = clicks[lo:hi]
        if ts[0] < raw_time[0] or ts[-1] > raw_time[-1]:
            continue
        interp = np.stack([np.interp(ts, raw_time, raw[:, j]) for j in range(3)], axis=1)
        interp /= np.maximum(np.linalg.norm(interp, axis=1, keepdims=True), 1e-9)
        inc = side_steps(interp)
        if len(inc) == 0:
            continue
        a = float(np.median(inc))
        sr = float(np.mean(secstep[s:s+20]))
        pprod = float(sr * np.median(np.diff(ts)))
        tilt_all = np.arcsin(np.clip(one[:, 2], -1, 1))[s:s+20]
        direct.append(a); product.append(pprod); side_rate.append(sr); used_w.append(w[wi])
        tilt.append(float(np.mean(tilt_all))); abstilt.append(float(np.mean(np.abs(tilt_all))))
        interval_n.append(len(inc))
    direct = np.asarray(direct); product = np.asarray(product)
    ok = np.isfinite(direct) & np.isfinite(product) & (direct > 0) & (product > 0)
    # All windows have the same T-1894 eligibility. Paired-positive requirement is reported.
    ww = np.asarray(used_w, float)[ok]
    return {"tag":tag,"w":ww,"A":direct[ok],"P":product[ok],"tilt":np.asarray(tilt)[ok],
            "abstilt":np.asarray(abstilt)[ok],"interval_n":np.asarray(interval_n)[ok],
            "all_windows":len(w),"paired":int(ok.sum()),"excluded":int(len(direct)-ok.sum()),
            "zeroA":int(np.sum(direct <= 0)),"original_slope":old_side_slope(ww, np.log(np.asarray(side_rate)[ok]), np.asarray(tilt)[ok], np.asarray(abstilt)[ok])}


def tag_rms(d):
    return float(np.sqrt(np.mean(residual(np.log(d["A"]), d["w"], d["tilt"], d["abstilt"]) ** 2))), \
           float(np.sqrt(np.mean(residual(np.log(d["P"]), d["w"], d["tilt"], d["abstilt"]) ** 2)))


def phase_controls(rows, pres, obs):
    # Apply the same draw to log(A) (planned) and to its fitted residuals (original).
    phases = []
    for d, ar, pr, ra, rp in rows:
        dives = [np.flatnonzero(d["w"][:, 0] == dive) for dive in np.unique(d["w"][:, 0])]
        phases.append((d, np.log(d["A"]), ra, [k for k in dives if len(k) >= 5]))
    rng = np.random.default_rng(9)
    planned, deviation = [], []
    for _ in range(999):
        refitted, rotated_residuals = [], []
        for d, loga, ra, dives in phases:
            shifted_loga = loga.copy()
            shifted_ra = ra.copy()
            for k in dives:
                offset = int(rng.integers(2, len(k) - 1))
                shifted_loga[k] = np.roll(loga[k], offset)
                shifted_ra[k] = np.roll(ra[k], offset)
            refitted.append(residual(shifted_loga, d["w"], d["tilt"], d["abstilt"]))
            rotated_residuals.append(shifted_ra)
        planned.append(float(np.corrcoef(np.concatenate(refitted), pres)[0, 1]))
        deviation.append(float(np.corrcoef(np.concatenate(rotated_residuals), pres)[0, 1]))
    lines = []
    for label, values in [("Planned log(A) rotation before refitting", planned),
                          ("Original residual rotation (plan deviation)", deviation)]:
        p = (1 + np.sum(np.asarray(values) >= obs)) / 1000
        lo, hi = np.quantile(values, [.025, .975])
        lines.append(f"{label}: p={p:.4f}; full null range {min(values):+.6f} to {max(values):+.6f}; "
                     f"central 95% {lo:+.6f} to {hi:+.6f} (999 shifts).")
    return lines


def run(clpath, directory):
    if sha(clpath) != CLALL_SHA:
        raise SystemExit("S429C clall.txt hash mismatch")
    clicks = read_clicks(clpath)
    files = {p.name:p for p in Path(directory).glob("*.mat")}
    excluded = {"sw14_106bprh10.mat", "sw14_114bprh10.mat", "sw14_119bprh10.mat", "sw16_134aprh13.mat"}
    if set(files) != set(PINS) | excluded:
        raise SystemExit(f"S06 roster mismatch: expected 18 retained plus 4 excluded files, found {len(files)}")
    for name, expected in PINS.items():
        if sha(files[name]) != expected:
            raise SystemExit(f"S06 hash mismatch: {name}")
    data = []; ineligible = []
    for name in sorted(PINS):
        tag = name.split("prh")[0]
        if tag not in clicks:
            raise SystemExit(f"click tag missing: {tag}")
        d = load_one(tag, files[name], clicks[tag])
        if d["all_windows"] < 40:
            ineligible.append((tag, d["all_windows"]))
        elif d is not None:
            data.append(d)
    if not data:
        raise SystemExit("no tag met the frozen 40-window eligibility")
    rows = []
    for d in data:
        ar, pr = tag_rms(d)
        # pooled, same-tag OLS residuals for shifted phase control
        ra = residual(np.log(d["A"]), d["w"], d["tilt"], d["abstilt"])
        rp = residual(np.log(d["P"]), d["w"], d["tilt"], d["abstilt"])
        rows.append((d, ar, pr, ra, rp))
    dates = sorted({r[0]["tag"][:-1] for r in rows})
    short_dive_count = sum(sum(np.sum(d["w"][:, 0] == dive) < 5 for dive in np.unique(d["w"][:, 0])) for d in data)
    bydate = {date:[r for r in rows if r[0]["tag"][:-1] == date] for date in dates}
    D = np.mean([r[1]-r[2] for r in rows])
    rng = np.random.default_rng(8)
    boot=[]
    for _ in range(10000):
        sampled = rng.choice(dates, size=len(dates), replace=True)
        vals=[]
        for date in sampled:
            vals.extend([r[1]-r[2] for r in bydate[date]])
        boot.append(np.mean(vals))
    lo, hi = np.quantile(boot, [.025,.975])
    ares = np.concatenate([r[3] for r in rows]); pres = np.concatenate([r[4] for r in rows])
    obs = float(np.corrcoef(ares,pres)[0,1])
    slopes=np.asarray([r[0]["original_slope"] for r in rows])
    out=[]
    out.append("T-1894 adjacent-click sideways-step audit — same-recording exploratory result")
    out.append(f"Inputs: S429C SHA-256 {CLALL_SHA}; 18 exact S06 v2 roster files, all hash-verified; Python {sys.version.split()[0]}, NumPy {np.__version__}, SciPy {scipy.__version__}.")
    out.append(f"Eligible: {len(data)} tags, {len(dates)} deployment/date groups, {sum(d['all_windows'] for d in data)} original-eligible windows, {sum(d['paired'] for d in data)} paired-positive windows, {sum(d['excluded'] for d in data)} paired exclusions, {sum(int(d['interval_n'].sum()) for d in data)} direct adjacent-click intervals.")
    out.append(f"Retained-roster tags below the frozen 40-window gate: {', '.join(f'{t} ({n})' for t,n in ineligible) if ineligible else 'none'}; zero direct estimates: {sum(d['zeroA'] for d in data)}; nonfinite/zero paired exclusions: {sum(d['excluded'] for d in data)}.")
    out.append(f"Primary D = mean tag RMS(log A) − RMS(log P): {D:+.6f} (whole-deployment bootstrap 95% {lo:+.6f} to {hi:+.6f}; 10,000 draws).")
    out.append(f"Residual correlation A/P observed {obs:+.6f}.")
    out.extend(phase_controls(rows, pres, obs))
    out.append(f"Eligible dives with fewer than 5 paired windows left unshifted: {short_dive_count}.")
    out.append(f"Exact T-1894 sideways.fit comparator on the same eligible paired windows: mean slope {slopes.mean():+.6f}, negative on {(slopes<0).sum()}/{len(slopes)} tags.")
    out.append("Per tag: tag, date/deployment, windows, paired, excluded, RMS_A, RMS_P, original_slope")
    for d,ar,pr,ra,rp in rows:
        out.append(f"{d['tag']} {d['tag'][:-1]} {d['all_windows']} {d['paired']} {d['excluded']} {ar:.6f} {pr:.6f} {d['original_slope']:+.6f}")
    out.append("Leave-one-deployment influence on D:")
    for date in dates:
        keep=[r[1]-r[2] for r in rows if r[0]["tag"][:-1] != date]
        out.append(f"{date} {np.mean(keep):+.6f}")
    out.append("Interpretation: this is a same-data audit of the smoothed tag-frame nose, not a held test or an unsmoothed per-click movement claim.")
    return "\n".join(out)+"\n"

if __name__ == "__main__":
    if len(sys.argv)!=3: raise SystemExit("usage: adjacent_step.py clall.txt S06_DIR")
    sys.stdout.reconfigure(encoding="utf-8")
    print(run(sys.argv[1],sys.argv[2]),end="")
