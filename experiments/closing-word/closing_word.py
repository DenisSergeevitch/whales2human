"""Does the kind of coda a tag wearer hears tell that the wearer will now fall silent?

closing_word.py retag.csv --plan   counts and power, heard types and silences never compared
closing_word.py retag.csv          the planned score
Rules: plan.md. Input: S19A.
"""
import csv
import hashlib
import sys

import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
WAIT, QUIET, PAST, NEXT = 30.0, 60.0, 60.0, 600.0
KINDS = "1+1+3", "5R", "other, up to 5 clicks", "6 clicks or more"
DRAWS = 9999


def kind(name, n):
    return 0 if name == "1+1+3" else 1 if name.startswith("5R") else 2 if n <= 5 else 3


def load(path):
    """tag -> (date, rows), a row is start, end, wearer (1, 0), kind, bout, credited to two wearers"""
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA, "another version of the table"
    tags, marks = {}, {}
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        if r["Tag"] == "sw133b":                        # no wearer flags
            continue
        n = int(r["nClicks"])
        a, date = float(r["TsTo"]), r["Tag"][2:5]
        row = [a, a + float(r["Duration"]), int(float(r["Focal"])), kind(r["guy_coda_type"], n), int(r["Bout"]), 0]
        tags.setdefault(r["Tag"], []).append(row)
        if row[2]:
            marks.setdefault((date, n), []).append((r["Tag"], np.array([float(r[f"ICI{i}"]) for i in range(1, min(n, 41))]), row))
    for group in marks.values():
        for i, (t, x, p) in enumerate(group):
            for u, y, q in group[:i]:
                if t != u and np.abs(x - y).max() <= .002:
                    p[5] = q[5] = 1
    return {t: np.array(sorted(v)) for t, v in sorted(tags.items())}


def mirror(D):
    out = {}
    for t, v in D.items():
        w = v.copy()
        w[:, 0], w[:, 1], w[:, 4] = -v[:, 1], -v[:, 0], -v[:, 4]
        out[t] = w[np.argsort(w[:, 0], kind="stable")]
    return out


def decisions(D, quiet=QUIET, wait=WAIT, log=None):
    """one row a wearer coda that is followed by another whale's coda before the wearer calls again"""
    out, why = [], {}
    def skip(k):
        why[k] = why.get(k, 0) + 1
    for tag, v in D.items():
        own, hole = v[v[:, 2] == 1], np.flatnonzero(np.diff(v[:, 4]) > 1)
        for i, (a, b, _, k, _, twice) in enumerate(own):
            later = v[(v[:, 2] == 0) & (v[:, 0] > a) & (v[:, 0] <= b + wait)]
            follow = own[i + 1:][own[i + 1:, 0] > a]
            if not len(later):
                skip("no other coda within the wait")
                continue
            x = later[0]
            now = max(x[1], b)                          # both codas are over: the forecast is made
            if len(follow) and follow[0, 0] <= now:
                skip("the wearer called again first")
                continue
            if twice or len(follow) and follow[0, 5] and follow[0, 0] <= now + quiet:
                skip("credited to two wearers")
                continue
            past, after = np.flatnonzero(v[:, 0] <= a), np.flatnonzero(v[:, 0] > now + quiet)
            if not len(after):
                skip("no listed coda after the horizon")
                continue
            if ((hole >= past[-1]) & (hole < after[0])).any():
                skip("bout numbers missing")
                continue
            if v[after[0], 0] > now + NEXT:
                skip("nothing listed for ten minutes")
                continue
            before = own[:i]
            gap = min(a - before[-1, 0], PAST) if len(before) else PAST
            recent = v[(v[:, 0] > now - PAST) & (v[:, 0] <= now)]
            hist = [np.log(max(gap, .1)), np.log1p((recent[:, 2] == 1).sum()), np.log1p((recent[:, 2] == 0).sum()),
                    x[0] - b, k == 0, k == 1]
            stop = not (len(follow) and follow[0, 0] <= now + quiet)
            out.append((tag, a, int(x[3]), int(k), int(stop), hist, x[0]))
    if log:
        print("   " + "; ".join(f"{k} {n}" for k, n in sorted(why.items())))
    return out


def logit(X, y, ridge=1.0):
    m, s = X.mean(0), X.std(0) + 1e-9
    Z, w = np.c_[np.ones(len(X)), (X - m) / s], np.zeros(X.shape[1] + 1)
    R = ridge * np.eye(len(w))
    R[0, 0] = 0
    for _ in range(40):
        p = 1 / (1 + np.exp(-Z @ w))
        step = np.linalg.solve((Z * (p * (1 - p))[:, None]).T @ Z + R, Z.T @ (y - p) - R @ w)
        w += step
        if np.abs(step).max() < 1e-8:
            break
    return lambda Q: 1 / (1 + np.exp(-np.c_[np.ones(len(Q)), (Q - m) / s] @ w))


class Score:
    def __init__(self, rows, cue=2):
        self.rows = rows
        self.tag = np.array([r[0] for r in rows])
        self.date = np.array([t[2:5] for t in self.tag])
        self.k = np.array([r[cue] for r in rows])
        self.y = np.array([r[4] for r in rows], float)
        self.H = np.array([r[5] for r in rows], float)
        if cue == 3:
            self.H = self.H[:, :4]                      # its own type may not be in its own baseline
        self.groups = [np.flatnonzero(self.tag == t) for t in np.unique(self.tag)]
        self.days = [np.flatnonzero(self.date == d) for d in np.unique(self.date)]

    def held(self, X, y):
        p = np.zeros(len(y))
        for d in self.days:
            rest = np.setdiff1d(np.arange(len(y)), d)
            p[d] = logit(X[rest], y[rest])(X[d])
        return p

    def center(self, r):
        r = r.copy()
        for d in self.days:
            r[d] -= r[d].mean()
        return r

    def turned(self, rng, n):
        """heard types moved round inside each tag, their order kept"""
        out = np.empty((n, len(self.k)), int)
        for g in self.groups:
            s = rng.integers(0, len(g), n)
            out[:, g] = self.k[g][(np.arange(len(g)) + s[:, None]) % len(g)]
        return out

    def excess(self, r, K):
        """stops beyond the forecast after each kind, r centred by date"""
        return np.stack([(K == c) @ r for c in range(4)], -1)

    def test(self, rng, y=None, n=DRAWS, null=None):
        y = self.y if y is None else y
        r = self.center(y - self.held(self.H, y))
        U, N = self.excess(r, self.k), self.excess(r, self.turned(rng, n) if null is None else null)
        m, s = N.mean(0), N.std(0) + 1e-9
        z, Z = (U - m) / s, (N - m) / s
        return z, (1 + (np.abs(Z).max(1) >= np.abs(z).max() - 1e-9).sum()) / (len(N) + 1), r

    def points(self, r):
        """stops beyond the forecast, after this kind minus after the others, same date"""
        out = []
        for c in range(4):
            a = b = 0
            for d in self.days:
                x = self.k[d] == c
                if 0 < x.sum() < len(d):
                    w = x.sum() * (~x).sum() / len(d)
                    a, b = a + w * (r[d][x].mean() - r[d][~x].mean()), b + w
            out.append(a / b if b else np.nan)
        return np.array(out)

    def gain(self):
        """held-out gain in nats a decision when the heard type joins the history, by date"""
        X = np.c_[self.H, self.k == 0, self.k == 1, self.k == 3]
        loss = [-(self.y * np.log(p) + (1 - self.y) * np.log(1 - p)) for p in (self.held(self.H, self.y), self.held(X, self.y))]
        return {self.date[d[0]]: (loss[0][d] - loss[1][d]).mean() for d in self.days}, (loss[0] - loss[1]).mean()


def power(S, rng, c, add, worlds=200):
    """types turned round, then a share of the wearers that went on is silenced after kind c"""
    hit = 0
    for K in S.turned(rng, worlds):
        T = Score(S.rows)
        T.k = K
        y = np.where((K == c) & (S.y == 0) & (rng.random(len(K)) < add), 1.0, S.y)
        z, p, _ = T.test(rng, y, 299)
        hit += p <= .05 and np.abs(z).argmax() == c
    return hit / worlds


def main():
    D, rng = load(sys.argv[1]), np.random.default_rng(20261222)
    if "--plan" in sys.argv:
        for name, E in (("forward", D), ("backward", mirror(D))):
            print(name)
            S = Score(decisions(E, log=True))
            print(f"   {len(S.y)} decisions, {len(S.groups)} tags, {len(S.days)} dates, {int(S.y.sum())} silences")
            print("   heard:", "; ".join(f"{q} {(S.k == c).sum()}" for c, q in enumerate(KINDS)))
        S = Score(decisions(D))
        for d in S.days:
            print("  ", S.date[d[0]], len(d), "decisions", int(S.y[d].sum()), "silences; heard", np.bincount(S.k[d], minlength=4))
        for c, q in enumerate(KINDS):
            print(f"   planted after {q}:", ", ".join(f"+{a:.0%} found {power(S, rng, c, a):.0%}" for a in (0, .1, .2, .3)))
        return
    keep = {}
    for name, E, cue in (("1. heard type, forward (the test)", D, 2), ("2. heard type, backward (the mirror)", mirror(D), 2),
                         ("3. the wearer's own type, forward (no decision)", D, 3)):
        S = Score(decisions(E), cue)
        z, p, r = S.test(rng)
        pts = S.points(r)
        keep[name[0]] = pts
        print(f"{name}: {len(S.y)} decisions, {int(S.y.sum())} silences, p {p:.4f}")
        for c, q in enumerate(KINDS):
            x = S.k == c
            print(f"   {q:22s} silent {int(S.y[x].sum()):3d}/{x.sum():3d} ({S.y[x].mean():.1%}), against other types {pts[c]:+.3f}, z {z[c]:+.2f}")
        days, g = S.gain()
        print(f"   held-out gain {g:+.5f} nats a decision, mean of dates {np.mean(list(days.values())):+.5f}, better on {sum(v > 0 for v in days.values())}/{len(days)}")


if __name__ == "__main__":
    main()
