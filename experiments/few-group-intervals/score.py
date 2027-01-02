"""Recount three pooled results with safer intervals. Method: plan.md. Run: python3 -I score.py"""
import hashlib, json, math
from pathlib import Path
import numpy as np

EXP = Path(__file__).resolve().parents[1]
INPUTS = {
    "coda-duration-allometry": "c2741772caffe0c9bbabc120a37697785e5183fb6527140e1b25d1b515eebbcf",
    "terminal-gap-ratio-scaling": "fb048c7f7dbf5e804d0942c9fed818cc636ec09073c38f3bf3982038d47d9dbc",
    "first-gap-duration-predictability": "dba4fae72061fe86d134c2f56e64eb99ab13c255f45d149c8455c51782d97012",
}
# t quantile at 0.975, by degrees of freedom
T = {1: 12.706204736, 2: 4.302652730, 3: 3.182446305, 4: 2.776445105, 5: 2.570581836, 6: 2.446911851,
     7: 2.364624252, 8: 2.306004135, 9: 2.262157163, 10: 2.228138852, 11: 2.200985160}
GROUPINGS = {  # name: group id -> combined id
    "12 groups": lambda g: g,
    "6 groups": lambda g: "S02" if g.startswith("S02_") else g,
    "4 groups": lambda g: g.split("_")[0],
}
WORLDS, SEED = 20000, 20270102


def load():
    d = {}
    for name, sha in INPUTS.items():
        raw = (EXP / name / "results.json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != sha:
            raise SystemExit(f"checksum differs: {name}")
        d[name] = json.loads(raw)
    a, b, c = d.values()
    sens = a["sensitivities"]["S782M_t3340_dedup"]
    ga = {**a["primary_12_cohorts"], "S782M_BAL": sens["S782M_BAL"], "S782M_HEL": sens["S782M_HEL"]}
    gb = b["corrected_t3340"]["primary"]["cohorts"]
    gc = c["corrected_t3340"]["cohorts_12"]
    mc = c["corrected_t3340"]["meta_12"]
    mb = b["corrected_t3340"]["primary"]["rollup_12"]["meta"]
    return {
        # key: (null side sign, z, published interval, {group: (y, v)})
        "T-5002": (-1, 1.96, sens["meta_12"]["ci95_delta"],
                   {g: (x["delta"], x["se_boot"] ** 2) for g, x in ga.items()}),
        "T-5003": (1, 1.959963984540054, [mb["re_ci_low"], mb["re_ci_high"]],
                   {g: (x["equal_date_slope"], x["boot_se"] ** 2) for g, x in gb.items() if g != "S19A_FOCAL"}),
        "T-5076": (1, 1.96, mc["primary_re"]["theta_ci95"],
                   {g: (x["primary"]["z"], x["primary"]["var_z_boot"]) for g, x in gc.items()}),
        "T-5076 without count": (1, 1.96, mc["uncond_re"]["theta_ci95"],
                   {g: (x["uncond"]["z"], x["uncond"]["var_z_boot"]) for g, x in gc.items()}),
    }


def dl_tau2(y, v):
    w = 1 / v
    m = (w * y).sum() / w.sum()
    return max(0.0, ((w * (y - m) ** 2).sum() - (len(y) - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))


def pm_tau2(y, v):
    def gap(t):
        w = 1 / (v + t)
        return (w * (y - (w * y).sum() / w.sum()) ** 2).sum() - (len(y) - 1)
    if gap(0.0) <= 0:
        return 0.0
    lo, hi = 0.0, 1.0
    while gap(hi) > 0:
        hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gap(mid) > 0 else (lo, mid)
    return lo


def pooled(y, v, tau2):
    w = 1 / (v + tau2)
    mu = (w * y).sum() / w.sum()
    se = math.sqrt(1 / w.sum())
    q = (w * (y - mu) ** 2).sum() / (len(y) - 1)
    return mu, se, q


def hk(y, v, tau2):
    mu, se, q = pooled(y, v, tau2)
    half = T[len(y) - 1] * se * math.sqrt(max(1.0, q))
    return [mu - half, mu + half]


def excludes(ci, sign):
    return bool(ci[0] > 0 if sign > 0 else ci[1] < 0)


def combine(groups, fn):
    parts = {}
    for g, yv in groups.items():
        parts.setdefault(fn(g), []).append(yv)
    out = {}
    for g, members in parts.items():
        if len(members) == 1:
            out[g] = members[0]
        else:
            y, v = map(np.array, zip(*members))
            mu, se, _ = pooled(y, v, dl_tau2(y, v))
            out[g] = (float(mu), se ** 2)
    return out


def simulate(v, tau2, z):
    rng = np.random.default_rng(SEED)
    k = len(v)
    y = rng.standard_normal((WORLDS, k)) * np.sqrt(v + tau2)
    new = rng.standard_normal(WORLDS) * math.sqrt(tau2)
    w = 1 / v
    m = (y * w).sum(1) / w.sum()
    t2 = np.maximum(0, ((w * (y - m[:, None]) ** 2).sum(1) - (k - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    ws = 1 / (v + t2[:, None])
    mu = (ws * y).sum(1) / ws.sum(1)
    se = np.sqrt(1 / ws.sum(1))
    q = (ws * (y - mu[:, None]) ** 2).sum(1) / (k - 1)
    return {
        "plain_rejects": float((np.abs(mu) > z * se).mean()),
        "hk_rejects": float((np.abs(mu) > T[k - 1] * se * np.sqrt(np.maximum(1, q))).mean()),
        "pi_holds_new": float((np.abs(new - mu) <= T[k - 2] * np.sqrt(t2 + se ** 2)).mean()),
    }


def analyse(groups, sign, z):
    names = list(groups)
    y, v = map(np.array, zip(*groups.values()))
    k = len(y)
    tau2 = dl_tau2(y, v)
    mu, se, q = pooled(y, v, tau2)
    ci_hk = hk(y, v, tau2)
    half = T[k - 2] * math.sqrt(tau2 + se ** 2)
    pi = [mu - half, mu + half]
    word = ("no longer shown" if not excludes(ci_hk, sign) else
            "stands" if excludes(pi, sign) else "group mean stands but a new group could go the other way")
    loo = {}
    for i, name in enumerate(names):
        ys, vs = np.delete(y, i), np.delete(v, i)
        ci = hk(ys, vs, dl_tau2(ys, vs))
        loo[name] = {"hk": ci, "excludes_null": excludes(ci, sign)}
    ci_pm = hk(y, v, pm_tau2(y, v))
    return {
        "k": k, "groups": {n: {"y": a, "v": b} for n, (a, b) in groups.items()},
        "tau2_dl": tau2, "tau2_pm": pm_tau2(y, v), "q_hk": q, "mean": mu, "se": se,
        "plain": [mu - z * se, mu + z * se], "hk": ci_hk, "hk_pm": ci_pm, "pm_excludes_null": excludes(ci_pm, sign),
        "prediction": pi, "word": word, "leave_one_out": loo, "simulation": simulate(v, tau2, z),
    }


def main():
    out = {}
    for key, (sign, z, published, groups) in load().items():
        res = {name: analyse(combine(groups, fn), sign, z) for name, fn in GROUPINGS.items()}
        if max(abs(a - b) for a, b in zip(res["12 groups"]["plain"], published)) > 1e-9:
            raise SystemExit(f"published interval not reproduced: {key}")
        out[key] = {"published": published, "word": res["6 groups"]["word"], "groupings": res}
        for name, r in res.items():
            print(f"{key} | {name} | mean {r['mean']:+.4f} | plain {r['plain'][0]:+.4f} {r['plain'][1]:+.4f} | "
                  f"HK {r['hk'][0]:+.4f} {r['hk'][1]:+.4f} | PM-HK {r['hk_pm'][0]:+.4f} {r['hk_pm'][1]:+.4f} | "
                  f"PI {r['prediction'][0]:+.4f} {r['prediction'][1]:+.4f} | "
                  f"LOO {sum(x['excludes_null'] for x in r['leave_one_out'].values())}/{r['k']} | "
                  f"sim {r['simulation']['plain_rejects']:.3f} {r['simulation']['hk_rejects']:.3f} "
                  f"{r['simulation']['pi_holds_new']:.3f} | {r['word']}")
    (Path(__file__).parent / "results.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
