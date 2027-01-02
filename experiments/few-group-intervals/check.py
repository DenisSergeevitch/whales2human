"""Second program, written from plan.md. Does not import score.py. Run: python3 -I check.py"""
import hashlib, json, math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent


def t975(df):
    """0.975 quantile of Student t: Simpson integration of the density, then bisection."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)

    def area(x, n=400):  # P(0 < T < x)
        h = x / n
        f = [c * (1 + (i * h) ** 2 / df) ** (-(df + 1) / 2) for i in range(n + 1)]
        return h / 3 * (f[0] + f[-1] + 4 * sum(f[1:-1:2]) + 2 * sum(f[2:-1:2]))

    lo, hi = 0.0, 20.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if area(mid) < 0.475 else (lo, mid)
    return lo


Q = {df: t975(df) for df in range(1, 12)}


def read(name, sha):
    raw = (EXP / name / "results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == sha, "checksum differs: " + name
    return json.loads(raw)


def mean_w(ys, ws):
    return math.fsum(w * y for w, y in zip(ws, ys)) / math.fsum(ws)


def weighted(pairs, tau2):
    ys = [p[0] for p in pairs]
    ws = [1 / (p[1] + tau2) for p in pairs]
    mu = mean_w(ys, ws)
    return mu, math.sqrt(1 / math.fsum(ws)), math.fsum(w * (y - mu) ** 2 for w, y in zip(ws, ys))


def tau_dl(pairs):
    ws = [1 / p[1] for p in pairs]
    sw = math.fsum(ws)
    _, _, q = weighted(pairs, 0.0)
    return max(0.0, (q - len(pairs) + 1) / (sw - math.fsum(w * w for w in ws) / sw))


def tau_pm(pairs):
    target = len(pairs) - 1
    if weighted(pairs, 0.0)[2] <= target:
        return 0.0
    lo, hi = 0.0, 100.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if weighted(pairs, mid)[2] > target else (lo, mid)
    return lo


def hk(pairs, tau2):
    mu, se, q = weighted(pairs, tau2)
    half = Q[len(pairs) - 1] * se * math.sqrt(max(1.0, q / (len(pairs) - 1)))
    return [mu - half, mu + half]


def regroup(groups, k):
    bins = {}
    for name, pair in groups.items():
        src = name.split("_")[0]
        key = name if k == 12 or (k == 6 and src != "S02") else src
        bins.setdefault(key, []).append(pair)
    out = {}
    for key, members in bins.items():
        if len(members) > 1:
            mu, se, _ = weighted(members, tau_dl(members))
            out[key] = (mu, se * se)
        else:
            out[key] = members[0]
    return out


def studies():
    a = read("coda-duration-allometry", "c2741772caffe0c9bbabc120a37697785e5183fb6527140e1b25d1b515eebbcf")
    b = read("terminal-gap-ratio-scaling", "fb048c7f7dbf5e804d0942c9fed818cc636ec09073c38f3bf3982038d47d9dbc")
    c = read("first-gap-duration-predictability", "dba4fae72061fe86d134c2f56e64eb99ab13c255f45d149c8455c51782d97012")
    sens = a["sensitivities"]["S782M_t3340_dedup"]
    ga = dict(a["primary_12_cohorts"])
    for g in ("S782M_BAL", "S782M_HEL"):
        ga[g] = sens[g]
    gb = b["corrected_t3340"]["primary"]["cohorts"]
    gc = c["corrected_t3340"]["cohorts_12"]
    yield "T-5002", -1, 1.96, {g: (x["delta"], x["se_boot"] ** 2) for g, x in ga.items()}
    yield "T-5003", 1, 1.959963984540054, {g: (x["equal_date_slope"], x["boot_se"] ** 2)
                                           for g, x in gb.items() if not g.startswith("S19A")}
    for key, field in (("T-5076", "primary"), ("T-5076 without count", "uncond")):
        yield key, 1, 1.96, {g: (x[field]["z"], x[field]["var_z_boot"]) for g, x in gc.items()}


def rates(pairs, z, seed):
    rng = np.random.default_rng(seed)
    v = np.array([p[1] for p in pairs])
    k, n, tau2 = len(v), 20000, tau_dl(pairs)
    y = rng.standard_normal((n, k)) * np.sqrt(v + tau2)
    new = rng.standard_normal(n) * math.sqrt(tau2)
    w0 = 1 / v
    fixed = y @ w0 / w0.sum()
    t = ((y - fixed[:, None]) ** 2 @ w0 - (k - 1)) / (w0.sum() - (w0 ** 2).sum() / w0.sum())
    t = np.clip(t, 0, None)
    w = 1 / (v[None, :] + t[:, None])
    total = w.sum(axis=1)
    mu = np.einsum("ij,ij->i", w, y) / total
    q = np.einsum("ij,ij->i", w, (y - mu[:, None]) ** 2) / (k - 1)
    return {"plain_rejects": np.mean(np.abs(mu) * np.sqrt(total) > z),
            "hk_rejects": np.mean(np.abs(mu) * np.sqrt(total / np.maximum(q, 1)) > Q[k - 1]),
            "pi_holds_new": np.mean(np.abs(new - mu) <= Q[k - 2] * np.sqrt(t + 1 / total))}


def main():
    res = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    seen = 0

    def same(a, b, what, tol=1e-7):
        nonlocal seen
        a, b = np.atleast_1d(a), np.atleast_1d(b)
        assert a.shape == b.shape and np.all(np.abs(a - b) <= tol), f"MISMATCH {what}: {a} != {b}"
        seen += a.size

    keys = []
    for key, sign, z, groups in studies():
        keys.append(key)

        def out(ci):
            return ci[0] > 0 if sign > 0 else ci[1] < 0

        for k in (12, 6, 4):
            r = res[key]["groupings"][f"{k} groups"]
            g = regroup(groups, k)
            pairs = list(g.values())
            at = f"{key} {k}"
            assert sorted(g) == sorted(r["groups"]) and r["k"] == k == len(g), "groups " + at
            for name, (y, v) in g.items():
                same([y, v], [r["groups"][name]["y"], r["groups"][name]["v"]], at + " " + name)
            t2 = tau_dl(pairs)
            mu, se, _ = weighted(pairs, t2)
            plain = [mu - z * se, mu + z * se]
            half = Q[k - 2] * math.sqrt(t2 + se * se)
            pi = [mu - half, mu + half]
            h = hk(pairs, t2)
            same(t2, r["tau2_dl"], at + " tau2")
            same(tau_pm(pairs), r["tau2_pm"], at + " tau2 PM")
            same(mu, r["mean"], at + " mean")
            same(plain, r["plain"], at + " plain")
            same(h, r["hk"], at + " HK")
            same(hk(pairs, tau_pm(pairs)), r["hk_pm"], at + " HK PM")
            same(pi, r["prediction"], at + " prediction")
            if k == 12:
                same(plain, res[key]["published"], at + " published", 1e-9)
            word = ("no longer shown" if not out(h) else "stands" if out(pi)
                    else "group mean stands but a new group could go the other way")
            assert word == r["word"], f"MISMATCH word {at}: {word} != {r['word']}"
            if k == 6:
                assert word == res[key]["word"], "MISMATCH study word " + key
            for name in g:
                rest = [p for n, p in g.items() if n != name]
                ci = hk(rest, tau_dl(rest))
                same(ci, r["leave_one_out"][name]["hk"], at + " without " + name)
                assert out(ci) == r["leave_one_out"][name]["excludes_null"], "MISMATCH leave-one-out " + at
            for name, rate in rates(pairs, z, 7).items():
                same(rate, r["simulation"][name], at + " " + name, 0.01)
    assert sorted(keys) == sorted(res), "studies differ"
    print(f"match: {seen} values; " + "; ".join(f"{k}: {res[k]['word']}" for k in keys))


if __name__ == "__main__":
    main()
