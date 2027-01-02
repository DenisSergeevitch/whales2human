"""Retain #3598 flagged windows separately by calibration and test role."""
import csv
from contextlib import redirect_stdout
import io
from pathlib import Path
import runpy
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
P = runpy.run_path(str(ROOT/"tag-motion-clicks"/"check.py"))
VARIANTS = {"neither":(False,False), "train":(True,False),
            "test":(False,True), "both":(True,True)}


def collect(clicks, data):
    meta = ROOT/"behaviour-labels"
    pins = {s.split()[-1]:s.split()[0] for s in P["lines"](meta/"inputs.sha256", P["PINS"])}
    wear = {r["tag"]:(float(r["on_whale_s"]), float(r["off_whale_s"]))
            for r in csv.DictReader(P["lines"](meta/"deployments.csv", P["WEAR"]))}
    times = P["times"](clicks)
    results = {v:{} for v in VARIANTS}
    for idx, (_, a, b, shift) in enumerate(P["DATES"], 1):
        groups = P["blocks"](a,b,shift,wear,times)
        streams = [P["sensors"](data/name,pins[name]) for name in (a+"prh10.mat",b+"prh10.mat")]
        for variant, keep in VARIANTS.items():
            parts = [[(flag,x) for flag,x in rows if allow or not flag]
                     for rows,allow in zip(groups,keep)]
            z = P["score"](streams,parts,a,shift,True)
            flags = np.array([flag for flag,_ in parts[1]],dtype=bool)
            results[variant][idx] = (len(parts[0]),flags,z)
            if keep[1] and z is not None:
                old = results["train" if keep[0] else "neither"][idx][2]
                if old is not None:
                    np.testing.assert_allclose(z[:,:,~flags],old,atol=1e-10,rtol=0)
    return results


def rates(z):
    joint = z.sum(axis=0)
    acc = ((joint>0)+.5*(joint==0)).mean(axis=1)
    return np.array([acc[0],P["accuracy"](z)[0],acc[3],acc[1:3].mean()])


def fmt(seq):
    return [f"{v:.6f}" for v in seq]


def report(results):
    writer = csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow("variant date_ordinal subset training late wins ties joint separate slow shifted".split())
    common = set.intersection(*[{k for k,(_,_,z) in rows.items() if z is not None}
                                for rows in results.values()])
    for variant, rows in results.items():
        by_day = {}
        for idx,(n, flags, z) in rows.items():
            if z is None:
                writer.writerow([variant,idx,"abstain",n,len(flags),*([""]*6)])
                continue
            by_day[idx] = rates(z)
            for label,mask in [("all",np.ones_like(flags)),("clean",~flags),("flag",flags)]:
                if mask.any():
                    subset = z[:,:,mask]
                    joint = subset[:,0].sum(axis=0)
                    writer.writerow([variant,idx,label,n,len(joint),sum(joint>0),sum(joint==0),
                                     *fmt(rates(subset))])
        for label,keys in [("eligible",sorted(by_day)),("common",sorted(common))]:
            if keys:
                matrix = np.stack([by_day[k] for k in keys])
                avg = matrix.mean(axis=0)
                writer.writerow([variant,label,"equal_date","","","","",*fmt(avg)])
                if len(keys)>1:
                    omitted = (matrix.sum(axis=0)-matrix)/(len(keys)-1)
                    print(variant,label,"minimum omitted accuracy and gains",
                          *fmt([omitted[:,0].min(),*(omitted[:,:1]-omitted[:,1:]).min(axis=0)]),
                          file=sys.stderr)


if __name__ == "__main__":
    with redirect_stdout(io.StringIO()):
        results = collect(*map(Path,sys.argv[1:]))
    report(results)
