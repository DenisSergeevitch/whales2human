"""Independent sums over NB / Poisson yields, K visits, G groups. No simulator imports."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom, nbinom, poisson


def load(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def direct(c, hours, length, cons, cv, model, delta=0):
    # Sum probabilities rather than sampling gamma intensities and cluster scores.
    attempts = hours//length
    repeat = 2 if cons else 1
    prob = .80 if cons else .95
    lam = (length-.25)*4*(.60 if cons else .85)
    rv = nbinom(cv**-2, 1/(1+lam*cv**2)) if cv > 1e-7 else poisson(lam)
    n = np.arange(1, 1+int(rv.ppf(1-1e-13)))
    pn = rv.pmf(n)/(1-rv.pmf(0))
    q = prob*(1-rv.pmf(0))
    k = np.arange(1, repeat+1)
    pg = 1-(1-q)**repeat
    kinv = sum(binom.pmf(k,repeat,q)/k)/pg
    g = np.arange(10, attempts//repeat+1)
    weights = binom.pmf(g,attempts//repeat,pg)
    ginv = sum(weights/g)/weights.sum()
    if model == "gaussian":
        tau2 = max(c["upper_Q"],2.5)**2 if cons else 0.
        rho = .2 if cons else 0.
        v = c["within_var"]*(n+rho*(12*(n//4)+(n%4)*((n%4)-1)))/n**2
        group_var = tau2/2 + (tau2/2 + pn @ v)*kinv
    else:
        within = c["second"]-delta**2
        shared = .49*(c["unit_ceiling"]**2-delta**2) if cons else 0.
        group_var = shared/2 + (shared/2 + (within-shared)*sum(pn/n))*kinv
    return dict(groups_mean=pg*attempts/repeat, encounters_mean=q*attempts,
                episodes_mean=attempts*prob*lam, abstain=1-weights.sum(),
                empirical_sd=np.sqrt(group_var*ginv))


def main(root):
    c = json.loads((root/"calibration.json").read_text())
    days = {r["tag"]:r for r in load(root/"dates.csv")}
    units = Counter(d["unit"] for d in days.values())
    c["second"] = sum(float(r["ceiling"])**2 / int(days[r["tag"]]["n"])
                      / units[days[r["tag"]]["unit"]] / len(units)
                      for r in load(root/"paired.csv"))
    cv = np.sqrt(c["rate_cv2"])
    rows = []
    for row in load(root/"scenarios.csv")+load(root/"sensitivity.csv"):
        if row["stage"] != "grid" or row["hours"] != "96" or row["check"] not in ("main","flat_rate"):
            continue
        if row["model"]=="gaussian" and float(row["delta"])!=0:
            continue
        values = direct(c,96,int(row["length"]),row["regime"]=="conservative",
                        cv if row["check"]=="main" else 0.,row["model"],float(row["delta"]))
        record = {k:row[k] for k in ("model","regime","length","check","delta")}
        for key, expected in values.items():
            got = float(row[key])
            record[key+"_analytic"] = expected
            record[key+"_simulation"] = got
            tol = .015 if key=="abstain" else .04*expected
            assert abs(got-expected) < tol, (record,key)
        rows.append(record)
    assert len(rows)==30
    with (root/"analytic.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    def diff(cv):
        return (direct(c,96,1,False,cv,"gaussian")["empirical_sd"] -
                direct(c,96,4,False,cv,"gaussian")["empirical_sd"])
    print("Checked",len(rows),"cells. Conditional SD crossover CV:",brentq(diff,.1,1.2))
    print("Max relative error in conditional SD",
          max(abs(r["empirical_sd_simulation"]/r["empirical_sd_analytic"]-1) for r in rows))
    assert all(float(r["passes"])==1 for r in load(root/"thresholds.csv"))
    assert len(load(root/"thresholds.csv")) == 12


if __name__ == "__main__":
    main(Path(sys.argv[1]))
