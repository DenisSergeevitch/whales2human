"""T-79 lead-lag. Does another whale's coda come before or after the tag wearer's next move?

Reads the S01 dialogue table, the S14 retagged table (one 2016 tag only) and the
S06 processed tag files from an external input folder. Checks every SHA-256.
Needs NumPy and SciPy. See lead-lag-plan.md for the frozen rules.

    python -I experiments/lead_lag.py "$D" --stage dev
    python -I experiments/lead_lag.py "$D" --stage later
"""
import argparse
import csv
import hashlib
import math
from collections import defaultdict
from itertools import product
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

S01 = ("S01/sperm-whale-dialogues.csv",
       "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
S14 = ("S14/dswp-2014-2016-retagged-maor-2025.csv",
       "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
TAGS = {  # tag: (stage, date, S06 file, SHA-256 from the Mendeley v2 listing, coda source)
    "sw106a": ("dev", "2014-04-16", "sw14_106aprh10.mat", "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c", "S01"),
    "sw106b": ("dev", "2014-04-16", "sw14_106bprh10.mat", "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae", "S01"),
    "sw114b": ("dev", "2014-04-24", "sw14_114bprh10.mat", "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6", "S01"),
    "sw119a": ("dev", "2014-04-29", "sw14_119aprh10.mat", "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48", "S01"),
    "sw119b": ("dev", "2014-04-29", "sw14_119bprh10.mat", "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e", "S01"),
    "sw061b": ("dev", "2015-03-02", "sw15_061bprh10.mat", "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861", "S01"),
    "sw078a": ("dev", "2015-03-19", "sw15_078aprh10.mat", "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c", "S01"),
    "sw078b": ("dev", "2015-03-19", "sw15_078bprh10.mat", "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef", "S01"),
    "sw078c": ("dev", "2015-03-19", "sw15_078cprh10.mat", "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704", "S01"),
    "sw085a": ("dev", "2015-03-26", "sw15_085aprh10.mat", "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc", "S01"),
    "sw090a": ("dev", "2015-03-31", "sw15_090aprh10.mat", "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371", "S01"),
    "sw090b": ("dev", "2015-03-31", "sw15_090bprh10.mat", "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8", "S01"),
    "sw091a": ("later", "2015-04-01", "sw15_091aprh10.mat", "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e", "S01"),
    "sw091b": ("later", "2015-04-01", "sw15_091bprh10.mat", "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853", "S01"),
    "sw097a": ("later", "2015-04-07", "sw15_097aprh10.mat", "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5", "S01"),
    "sw100a": ("later", "2015-04-10", "sw15_100aprh10.mat", "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792", "S01"),
    "sw100b": ("later", "2015-04-10", "sw15_100bprh10.mat", "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b", "S01"),
    "sw103a": ("later", "2016-04-12", "sw16_103aprh10.mat", "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d", "S14"),
    "sw115b": ("later", "2016-04-24", "sw16_115bprh10.mat", "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274", "S01"),
    "sw134a": ("later", "2016-05-13", "sw16_134aprh13.mat", "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6", "S01"),
    # Correction: the plan wrongly said sw133a had no S06 file. Adding it changes no number:
    # none of its heard codas has a fully submerged 10 s window either side.
    "sw133a": ("later", "2016-05-12", "sw16_133aprh10.mat", "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261", "S01"),
}

# Frozen settings. See the plan before changing anything.
SMOOTH_S = 2.0      # running median on heading, pitch and roll
MIN_DEPTH = 2.0     # m, tag treated as submerged
ONSET_DEG = 20.0    # deg/s, a move starts when reorientation speed reaches this
BELOW_S = 3.0       # s below ONSET_DEG required before an onset
W = 10.0            # s, horizon before and after
J = 60.0            # s, uniform jitter half-width for the null
JSTEP = 0.5         # s, jitter grid
BOUT_GAP = 30.0     # s, codas closer than this in one REC form a bout
FRESH = 5.0         # s, look-back for the fresh cue in the forecasts
RIDGE = 1.0         # L2 penalty on standardized Poisson coefficients
LAG_EDGES = np.arange(-10.0, 10.0 + 1e-9, 2.0)  # descriptive lag profile, 2 s bins


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def check(path, digest):
    got = sha256(path)
    if not got.startswith(digest):
        raise SystemExit(f"{path.name}: SHA-256 {got} does not match {digest}")


# ---------------------------------------------------------------- movement

def rotations(head, pitch, roll):
    ch, sh, cp, sp, cr, sr = (np.cos(head), np.sin(head), np.cos(pitch),
                              np.sin(pitch), np.cos(roll), np.sin(roll))
    R = np.empty(head.shape + (3, 3))
    R[:, 0, 0], R[:, 0, 1], R[:, 0, 2] = ch * cp, ch * sp * sr - sh * cr, ch * sp * cr + sh * sr
    R[:, 1, 0], R[:, 1, 1], R[:, 1, 2] = sh * cp, sh * sp * sr + ch * cr, sh * sp * cr - ch * sr
    R[:, 2, 0], R[:, 2, 1], R[:, 2, 2] = -sp, cp * sr, cp * cr
    return R


class Tag:
    """Depth, reorientation speed and move onsets for one tag, on its own clock."""

    def __init__(self, path):
        d = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "roll", "head", "fs"])
        self.fs = fs = float(d["fs"])
        p = np.asarray(d["p"], float)
        ang = [np.asarray(d[k], float) for k in ("head", "pitch", "roll")]
        ok = np.isfinite(p) & np.isfinite(ang[0]) & np.isfinite(ang[1]) & np.isfinite(ang[2])
        idx = np.where(ok, np.arange(len(p)), 0)
        np.maximum.accumulate(idx, out=idx)
        p, ang = p[idx], [a[idx] for a in ang]
        p[0] = p[1]  # filter transient in the first pressure sample
        k = int(round(SMOOTH_S * fs)) | 1
        head = median_filter(np.unwrap(ang[0]), k, mode="nearest")
        pitch = median_filter(ang[1], k, mode="nearest")
        roll = median_filter(np.unwrap(ang[2]), k, mode="nearest")
        self.depth = median_filter(p, 5, mode="nearest")
        lag = int(round(fs))
        R = rotations(head, pitch, roll)
        rel = np.einsum("nji,njk->nik", R[:-lag], R[lag:])
        c = np.clip((np.trace(rel, axis1=1, axis2=2) - 1) / 2, -1, 1)
        omega = np.full(len(p), np.nan)
        omega[:-lag] = np.degrees(np.arccos(c))  # degrees turned during the next second
        valid = ok.copy()
        valid[:-lag] &= ok[lag:]
        valid[-lag:] = False
        step = np.einsum("nji,njk->nik", R[:-1], R[1:])
        self.rate = np.full(len(p), np.nan)  # deg/s within each 1/fs step (pre_coda_second.py)
        self.rate[:-1] = np.degrees(np.arccos(np.clip((np.trace(step, axis1=1, axis2=2) - 1) / 2, -1, 1))) * fs
        self._finish(omega, valid)

    @classmethod
    def from_arrays(cls, fs, depth, omega):
        """For synthetic checks: a tag built from given depth and reorientation speed."""
        self = cls.__new__(cls)
        self.fs, self.depth = float(fs), np.asarray(depth, float)
        self.rate = None
        self._finish(np.asarray(omega, float), np.isfinite(omega))
        return self

    def _finish(self, omega, valid):
        self.omega = omega
        self.sub = valid & (self.depth >= MIN_DEPTH)   # submerged and sensors valid
        self.n = len(omega)
        self.onsets = self._onsets()
        # cumulative counts make window queries cheap
        self.cum_sub = np.concatenate([[0], np.cumsum(~self.sub)])
        self.cum_omega = np.concatenate([[0.0], np.cumsum(np.where(np.isfinite(omega), omega, 0.0))])

    def _onsets(self):
        """Times (s) where reorientation speed reaches ONSET_DEG after BELOW_S below it."""
        q = int(round(BELOW_S * self.fs))
        hi = np.where(np.isfinite(self.omega), self.omega >= ONSET_DEG, False)
        cs = np.concatenate([[0], np.cumsum(hi)])
        i = np.arange(q, self.n)
        idx = i[hi[q:] & (cs[q:-1] - cs[:-q - 1] == 0)]
        idx = idx[self.sub[idx]]
        return idx / self.fs

    def index(self, t):
        return int(math.floor(t * self.fs + 1e-9))

    def submerged(self, t0, t1):
        a, b = self.index(t0), self.index(t1) + 1
        if a < 0 or b > self.n:
            return False
        return self.cum_sub[b] - self.cum_sub[a] == 0

    def mean_omega(self, t0, t1):
        a, b = max(self.index(t0), 0), min(self.index(t1), self.n)
        return (self.cum_omega[b] - self.cum_omega[a]) / max(b - a, 1)

    def depth_at(self, t):
        return float(self.depth[min(max(self.index(t), 0), self.n - 1)])


def count(times, t0, t1, left_closed):
    """Number of times in [t0, t1) if left_closed else in (t0, t1]."""
    side = ("left", "left") if left_closed else ("right", "right")
    return int(np.searchsorted(times, t1, side[1]) - np.searchsorted(times, t0, side[0]))


# ---------------------------------------------------------------- codas

def read_codas(root, stage, only=None, s14=()):
    """Codas and bouts per tag. `only` picks S01 tags by name instead of by stage.

    Tags named in `s14` are read from S14 instead of S01. Added after scoring: S01 times
    on sw133a run 7,446.34 s later than S14 and than its own REC names."""
    path = root / S01[0]
    check(path, S01[1])
    out = defaultdict(lambda: {"wearer": [], "other": [], "recs": defaultdict(list)})
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row_no, r in enumerate(csv.DictReader(f), start=2):
            tag = r["REC"][:6]
            if tag in s14:
                continue
            if only is not None:
                if tag not in only:
                    continue
            elif tag not in TAGS or TAGS[tag][0] != stage or TAGS[tag][4] != "S01":
                continue
            t, dur = float(r["TsTo"]), float(r["Duration"])
            out[tag]["wearer" if r["Whale"] == "1" else "other"].append((t, dur, row_no))
            out[tag]["recs"][r["REC"]].append((t, dur))
    want = set(s14)
    if stage == "later" and only is None:
        want |= {n for n, v in TAGS.items() if v[4] == "S14"}
    if want:
        path = root / S14[0]
        check(path, S14[1])
        with path.open(encoding="utf-8-sig", newline="") as f:
            for row_no, r in enumerate(csv.DictReader(f), start=2):
                tag = r["Tag"]
                if tag not in want:
                    continue
                t, dur = float(r["TsTo"]), float(r["Duration"])
                out[tag]["wearer" if r["Focal"] == "1.0" else "other"].append((t, dur, row_no))
                out[tag]["recs"][r["REC"]].append((t, dur))
    for d in out.values():
        d["wearer"].sort()
        d["other"].sort()
        bouts = []
        for rec in d["recs"].values():
            rec.sort()
            start, end, last = rec[0][0], rec[0][0] + rec[0][1], rec[0][0]
            for t, dur in rec[1:]:
                if t - last > BOUT_GAP:
                    bouts.append((start, end))
                    start, end = t, t + dur
                else:
                    end = max(end, t + dur)
                last = t
            bouts.append((start, end))
        merged = []
        for b0, b1 in sorted(bouts):
            if merged and b0 <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], b1))
            else:
                merged.append((b0, b1))
        d["bouts"] = merged
    return out


# ---------------------------------------------------------------- analysis 1

def lead_lag(tag, anchors, moves, bouts):
    """Observed and jitter-expected move onsets before and after each anchor.

    The jittered anchor stays inside the anchor's own coda bout, so the null keeps
    the exchange context and only breaks timing within it."""
    rows = []
    offsets = np.arange(-J, J + JSTEP / 2, JSTEP)
    starts = np.array([b[0] for b in bouts])
    for c in anchors:
        if not tag.submerged(c - W, c + W):
            continue
        k_b = int(np.searchsorted(starts, c, "right")) - 1
        b0, b1 = bouts[k_b]
        if not b0 <= c <= b1:
            raise ValueError(f"anchor {c} outside its bout")
        before = count(moves, c - W, c, True)
        after = count(moves, c, c + W, False)
        eb, ea, k = 0.0, 0.0, 0
        for u in offsets:
            x = c + u
            if b0 <= x <= b1 and tag.submerged(x - W, x + W):
                eb += count(moves, x - W, x, True)
                ea += count(moves, x, x + W, False)
                k += 1
        if k == 0:
            continue
        rows.append((c, before, after, eb / k, ea / k))
    return rows


def lag_profile(tag, anchors, moves, bouts, edges):
    """Observed and within-bout-jitter expected move onsets in lag bins (move time minus anchor)."""
    obs, exp = np.zeros(len(edges) - 1), np.zeros(len(edges) - 1)
    offsets = np.arange(-J, J + JSTEP / 2, JSTEP)
    starts = np.array([b[0] for b in bouts])
    lo, hi = edges[0], edges[-1]
    for c in anchors:
        if not tag.submerged(c + lo, c + hi):
            continue
        b0, b1 = bouts[int(np.searchsorted(starts, c, "right")) - 1]
        near = moves[(moves >= c + lo) & (moves < c + hi)] - c
        obs += np.histogram(near, edges)[0]
        acc, k = np.zeros(len(edges) - 1), 0
        for u in offsets:
            x = c + u
            if b0 <= x <= b1 and tag.submerged(x + lo, x + hi):
                acc += np.histogram(moves[(moves >= x + lo) & (moves < x + hi)] - x, edges)[0]
                k += 1
        exp += acc / k
    return obs, exp


def sign_flip(values):
    """One-sided exact p for mean > 0 under whole-date sign flips."""
    v = np.asarray(values, float)
    obs = v.mean()
    hits = sum(np.mean(v * np.asarray(s)) >= obs - 1e-12 for s in product([-1, 1], repeat=len(v)))
    return hits / 2 ** len(v)


# ---------------------------------------------------------------- analysis 2

def grid_rows(tag, d, moves):
    other = np.asarray([c[0] for c in d["other"]])
    wearer = np.asarray([c[0] for c in d["wearer"]])
    rows = []
    for b0, b1 in d["bouts"]:
        for t in np.arange(math.ceil(b0 + FRESH), b1 - W + 1e-9, 1.0):
            if not tag.submerged(t - 30, t + W):
                continue
            last_move = moves[moves <= t]
            last_other = other[other <= t]
            since_move = t - last_move[-1] if len(last_move) else 120.0
            since_other = t - last_other[-1] if len(last_other) else 30.0
            dz = (tag.depth_at(t) - tag.depth_at(t - 5)) / 5
            rows.append({
                "t": t,
                # forward
                "f_om5": tag.mean_omega(t - 5, t),
                "f_om30": tag.mean_omega(t - 30, t - 5),
                "f_since": math.log1p(min(since_move, 120.0)),
                "depth": math.log1p(tag.depth_at(t)),
                "dz": dz,
                "own30": count(wearer, t - 30, t, False),
                "oth30": count(other, t - 30, t, False),
                "cue": count(other, t - FRESH, t, False),
                "y_move": count(moves, t, t + W, False),
                # reverse
                "r_since": math.log1p(min(since_other, 30.0)),
                "own5": count(wearer, t - FRESH, t, False),
                "om30": tag.mean_omega(t - 30, t),
                "move": count(moves, t - FRESH, t, False),
                "y_coda": count(other, t, t + W, False),
            })
    return rows


FORWARD = (["f_om5", "f_om30", "f_since", "depth", "dz", "own30", "oth30"], "cue", "y_move")
REVERSE = (["r_since", "oth30", "own30", "own5", "om30", "depth", "dz"], "move", "y_coda")


def fit_poisson(X, y):
    """Ridge-penalized Poisson regression with log link, standardized features."""
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    beta = np.zeros(Z.shape[1])
    beta[0] = math.log(max(y.mean(), 1e-6))
    pen = np.full(Z.shape[1], RIDGE)
    pen[0] = 0
    for _ in range(100):
        lam = np.exp(np.clip(Z @ beta, -30, 30))
        g = Z.T @ (lam - y) + pen * beta
        H = (Z * lam[:, None]).T @ Z + np.diag(pen)
        step = np.linalg.solve(H, g)
        beta -= step
        if np.abs(step).max() < 1e-10:
            break
    return mu, sd, beta


def loss_bits(model, X, y):
    """Negative Poisson log-likelihood per grid second, in bits (log y! dropped, it cancels)."""
    mu, sd, beta = model
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    lam = np.exp(np.clip(Z @ beta, -30, 30))
    return (lam - y * np.log(np.maximum(lam, 1e-12))) / math.log(2)


def forecast(by_date, spec, fit_dates=None):
    """Leave-one-date-out Poisson loss gain (bits per grid second) from adding the test variable.

    With fit_dates given, fit once on those dates and score every date in by_date."""
    base, test, outcome = spec
    out = {}
    for date in sorted(by_date):
        train = [r for dt, rs in by_date.items() if dt != date for r in rs] if fit_dates is None \
            else [r for rs in fit_dates.values() for r in rs]
        held = by_date[date]
        if not held or not train:
            continue
        y_tr = np.array([r[outcome] for r in train], float)
        y_te = np.array([r[outcome] for r in held], float)
        Xb_tr = np.array([[r[k] for k in base] for r in train], float)
        Xb_te = np.array([[r[k] for k in base] for r in held], float)
        Xf_tr = np.column_stack([Xb_tr, [r[test] for r in train]])
        Xf_te = np.column_stack([Xb_te, [r[test] for r in held]])
        lb = loss_bits(fit_poisson(Xb_tr, y_tr), Xb_te, y_te)
        lf = loss_bits(fit_poisson(Xf_tr, y_tr), Xf_te, y_te)
        out[date] = (len(held), int(y_te.sum()), int(sum(r[test] > 0 for r in held)), lb.mean(), lf.mean())
    return out


# ---------------------------------------------------------------- report

def run(items, exclude_own=None, fresh_anchors=None, details=False, quiet=False, own_anchors=False):
    """items: (name, date, Tag, codas). Prints the report and returns the decisive numbers."""
    say = (lambda *a: None) if quiet else print
    say("tag     date        sub_h  moves  wearer other anchors  bouts")
    per_date = defaultdict(list)
    grids = defaultdict(list)
    profile = [np.zeros(len(LAG_EDGES) - 1), np.zeros(len(LAG_EDGES) - 1)]
    for name, date, tag, d in items:
        moves = tag.onsets
        if exclude_own:
            keep = np.ones(len(moves), bool)
            for t, dur, _ in d["wearer"]:
                keep &= ~((moves >= t - exclude_own) & (moves <= t + dur + exclude_own))
            moves = moves[keep]
        anchors = [c[0] for c in d["wearer" if own_anchors else "other"]]
        if fresh_anchors:
            anchors = [a for k, a in enumerate(anchors) if k == 0 or a - anchors[k - 1] > fresh_anchors]
        rows = lead_lag(tag, anchors, moves, d["bouts"])
        if details:
            o, e = lag_profile(tag, anchors, moves, d["bouts"], LAG_EDGES)
            profile[0] += o
            profile[1] += e
        per_date[date].extend(rows)
        grids[date].extend(grid_rows(tag, d, moves))
        say(f"{name}  {date}  {tag.sub.sum() / tag.fs / 3600:5.2f}  {len(moves):5d}  "
            f"{len(d['wearer']):6d} {len(d['other']):5d} {len(rows):7d}  {len(d['bouts']):5d}")

    say(f"\nAnalysis 1. Move onsets within {W:g} s of another whale's coda onset, "
        f"against uniform jitter of ±{J:g} s")
    say("date        anchors  before  exp_b   after  exp_a   excess_b  excess_a  per-anchor b/a")
    eb_d, ea_d, ll_d = [], [], []
    tot = np.zeros(5)
    for date in sorted(per_date):
        rows = per_date[date]
        if not rows:
            continue
        s = np.array([r[1:] for r in rows]).sum(0)
        tot[:4] += s
        tot[4] += len(rows)
        xb, xa = s[0] - s[2], s[1] - s[3]
        eb_d.append(xb / len(rows))
        ea_d.append(xa / len(rows))
        ll_d.append((xa - xb) / len(rows))
        say(f"{date}  {len(rows):7d}  {s[0]:6.0f}  {s[2]:6.2f}  {s[1]:6.0f}  {s[3]:6.2f}  "
            f"{xb:+8.2f}  {xa:+8.2f}  {xb / len(rows):+.3f}/{xa / len(rows):+.3f}")
    say(f"all         {tot[4]:7.0f}  {tot[0]:6.0f}  {tot[2]:6.2f}  {tot[1]:6.0f}  {tot[3]:6.2f}  "
        f"{tot[0] - tot[2]:+8.2f}  {tot[1] - tot[3]:+8.2f}")
    out = {"anchors": int(tot[4])}
    if eb_d:
        out.update(before=np.mean(eb_d), p_before=sign_flip(eb_d), after=np.mean(ea_d),
                   p_after=sign_flip(ea_d), dates_before=sum(x > 0 for x in eb_d),
                   dates_after=sum(x > 0 for x in ea_d), n_dates=len(eb_d))
        say(f"Equal-date mean excess per anchor: before {out['before']:+.4f} (p={out['p_before']:.4f}, "
            f"{out['dates_before']}/{len(eb_d)} dates > 0), after {out['after']:+.4f} "
            f"(p={out['p_after']:.4f}, {out['dates_after']}/{len(ea_d)} dates > 0)")
        out.update(index=np.mean(ll_d), p_index_pos=sign_flip(ll_d), p_index_neg=sign_flip([-x for x in ll_d]),
                   dates_index_pos=sum(x > 0 for x in ll_d))
        say(f"Lead-lag index (excess after minus excess before): {out['index']:+.4f}, "
            f"{out['dates_index_pos']}/{len(ll_d)} dates > 0, sign-flip p for > 0 {out['p_index_pos']:.4f}, "
            f"for < 0 {out['p_index_neg']:.4f}")

    for key, label, spec in (
            ("forward", "Forward: other coda in last 5 s -> wearer move onset in next 10 s", FORWARD),
            ("reverse", "Reverse: wearer move onset in last 5 s -> other coda in next 10 s", REVERSE)):
        res = forecast(grids, spec)
        say(f"\nAnalysis 2. {label}")
        say("date        seconds  events  cue_on  base_bits  full_bits  gain_mbits")
        gains = []
        for date, (n, ev, cue, lb, lf) in res.items():
            gains.append(1000 * (lb - lf))
            say(f"{date}  {n:7d}  {ev:6d}  {cue:6d}  {lb:9.5f}  {lf:9.5f}  {1000 * (lb - lf):+9.3f}")
        if gains:
            g = np.array(gains)
            drop = np.delete(g, np.argmax(g)).mean() if len(g) > 1 else float("nan")
            out[key] = (g.mean(), int((g > 0).sum()), len(g), drop, sign_flip(g))
            say(f"Equal-date gain {g.mean():+.3f} mbit/s, positive on {int((g > 0).sum())}/{len(g)} dates, "
                f"without the best date {drop:+.3f}, sign-flip p {sign_flip(g):.4f}")

    if "index" in out and "forward" in out and "reverse" in out:
        hc, hr = decide(out)
        say(f"\nDecision (plan v2): H_C cue {'SUPPORTED' if hc else 'not supported'}; "
            f"H_R reaction {'SUPPORTED' if hr else 'not supported'}")
    if details:
        say("\nLag profile, all dates pooled: move onset minus coda onset (s), observed vs within-bout jitter")
        for k in range(len(LAG_EDGES) - 1):
            say(f"  [{LAG_EDGES[k]:+5.1f}, {LAG_EDGES[k + 1]:+5.1f})  {profile[0][k]:5.0f}  {profile[1][k]:7.2f}"
                f"  {profile[0][k] - profile[1][k]:+7.2f}")
        say("\nPer-anchor rows (tag-clock seconds): date, onset, before, after")
        for date in sorted(per_date):
            for r in per_date[date]:
                say(date, f"{r[0]:.3f}", r[1], r[2])
    return out


def decide(out):
    """Plan v2 rules. Each direction needs Analysis 1 and Analysis 2."""
    def gain_ok(fc):
        g, pos, n, drop, p = fc
        return g > 0 and p <= 0.05 and drop > 0
    hc = out["index"] > 0 and out["p_index_pos"] <= 0.05 and out["after"] > 0 and gain_ok(out["forward"])
    hr = out["index"] < 0 and out["p_index_neg"] <= 0.05 and out["before"] > 0 and gain_ok(out["reverse"])
    return hc, hr


def main():
    global W, J, ONSET_DEG
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", type=Path)
    ap.add_argument("--stage", choices=["dev", "later"], required=True)
    ap.add_argument("--details", action="store_true")
    sens = ap.add_argument_group("pre-registered sensitivity runs (secondary, cannot rescue the primary)")
    sens.add_argument("--window", type=float, help="horizon W in s (primary 10)")
    sens.add_argument("--jitter", type=float, help="jitter half-width J in s (primary 60)")
    sens.add_argument("--onset-deg", type=float, help="onset threshold in deg/s (primary 20)")
    sens.add_argument("--exclude-own", type=float, metavar="S",
                      help="drop move onsets from S s before to S s after each wearer coda")
    sens.add_argument("--fresh-anchors", type=float, metavar="S",
                      help="keep anchors with no other-whale coda onset in the previous S s")
    sens.add_argument("--drop-date", help="leave out one date, YYYY-MM-DD")
    ap.add_argument("--sw133a-s14", action="store_true",
                    help="exploratory, added after scoring: take sw133a coda times from S14, whose clock matches its REC names")
    ap.add_argument("--own-anchors", action="store_true",
                    help="exploratory, added after scoring: anchor on the wearer's own codas instead")
    args = ap.parse_args()
    W = args.window or W
    J = args.jitter or J
    ONSET_DEG = args.onset_deg or ONSET_DEG
    codas = read_codas(args.inputs, args.stage, s14={"sw133a"} if args.sw133a_s14 else ())
    items = []
    for name, (stage, date, fname, digest, src) in TAGS.items():
        if stage != args.stage or date == args.drop_date:
            continue
        path = args.inputs / "S06" / fname
        check(path, digest)
        d = codas.get(name, {"wearer": [], "other": [], "bouts": []})
        items.append((name, date, Tag(path), d))
    print(f"Stage {args.stage}: {len(items)} tags on {len({i[1] for i in items})} dates. "
          f"W={W:g} s, J={J:g} s, onset {ONSET_DEG:g} deg/s")
    run(items, args.exclude_own, args.fresh_anchors, args.details, own_anchors=args.own_anchors)


if __name__ == "__main__":
    main()
