"""Rebuild late replacements from the other held click of donor A."""
import csv
from hashlib import sha256
import os
from pathlib import Path
from runpy import run_path
import sys

for env in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[env] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent


def swap(parent, rng, panel, left, right, scene):
    # Mirror the original draw order even for unused early and direct noise.
    noise = rng.standard_normal((4,2,960,2))[:,1]
    if scene is None:
        return None
    direct,echo,original = scene
    a,x = left
    b,y = right
    taps = 0.4*np.array([[.55,0,-.8,.2,0],[-.45,.75,0,-.25,.1]])
    if (a+b)%2:
        taps = taps[::-1]
    replacement = original.copy()
    for i in (2,3):
        def path(source):
            z = parent.filter_window(source,taps)
            if panel=="drift":
                for channel,d in enumerate((12,6)):
                    z[:,channel] = parent.shift(z[:,channel],d*(i-1))
                if i==3:
                    z[:,0] *= -1
            return z

        norm = np.linalg.norm(path(x[i]))
        eps = parent.normalize(noise[i])*norm*10**(-15/20)

        def candidate(source):
            unit = parent.normalize(path(source))
            if unit is None:
                return None
            observed = parent.normalize(unit*norm+eps)
            return observed*norm if observed is not None else None

        assert np.array_equal(candidate(y[i]),original[i])
        late = candidate(x[5-i])
        if late is None:
            return None
        replacement[i] = late
        assert abs(np.linalg.norm(late)-np.linalg.norm(original[i]))<1e-12
    return direct,echo,replacement


def audit(folder,manifest,helper):
    m = run_path(str(helper))
    if sha256(manifest.read_bytes()).hexdigest()!=m["MANIFEST"]:
        raise ValueError("Unexpected stereo manifest")
    parent = m["parent"]
    donors,_,_ = parent.inventory(folder,manifest)
    rng = np.random.Generator(np.random.PCG64(812912))
    original = {"fixed":{},"drift":{}}
    swapped = {"fixed":{},"drift":{}}
    for panel,a,b,scene in parent.paired_scenes(donors):
        old = m["evaluate"](scene)
        new = m["evaluate"](swap(parent,rng,panel,donors[a],donors[b],scene))
        if new is not None:
            assert old is not None and np.array_equal(old[0],new[0])
        original[panel][a,b] = old
        swapped[panel][a,b] = new
    fixed = original["fixed"]
    # Post hoc concentration check on the repeated donor components.
    errors = {}
    for panel in swapped:
        errors[panel] = set()
        for pair,scores in swapped[panel].items():
            pool = sorted(v[0,0] for k,v in fixed.items()
                          if v is not None and set(k).isdisjoint(pair))
            if scores is not None and scores[1,0]>=pool[len(pool)//5]:
                errors[panel].add(pair)
        print(panel,"false calls, unique A",len(errors[panel]),len({a for a,_ in errors[panel]}))
    print("both panels, same ordered pair",len(errors["fixed"] & errors["drift"]))
    print("unique A across panels",len({a for panel in errors.values() for a,_ in panel}))
    for panel in original:
        for label,values in (("original",original),("swapped",swapped)):
            for row in m["summarize"](panel,values[panel],fixed):
                if row["method"] in ("aligned","relaxed"):
                    yield dict(source=label,**row)


if __name__=="__main__":
    helper = Path(sys.argv[3]) if len(sys.argv)>3 else HERE/"align.py"
    rows = list(audit(Path(sys.argv[1]),Path(sys.argv[2]),helper))
    with (HERE/"neg.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
