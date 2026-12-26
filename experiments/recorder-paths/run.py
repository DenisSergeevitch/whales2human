"""Run from the project root. Optionally write local traces to a new private directory."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import families
import geometry
import trees
import refine
import reach
import numpy as np


def run(path, directory=None):
    v = families.readers(path)
    raw = v.load(path)
    D = raw["distmat"]
    sites = geometry.positions(raw["data"], D)
    panels = geometry.anchors(sites)
    limits = geometry.motion_table(sites)
    print("projection fits checked by linear programming")
    trees.controls(panels)
    geometry.motion_controls(sites, D, limits[0])
    if directory is not None:
        directory = Path(directory)
        directory.mkdir(exist_ok=False)
    for name,t,m,parents in families.panels(path, directory):
        scores = trees.summary(name,t,m,parents,panels,limits,directory)
        values = refine.refine(name,t,m,parents,limits[0],scores)
        if directory:
            np.savetxt(directory/(name+"-refined.csv"),values,fmt="%d")
        if name == "common-forward":
            reach.finite_reach(sites,panels[0],m,parents,scores)
            values = refine.refine("relaxed",t,m,parents,limits[2],scores,7)
            if directory:
                np.savetxt(directory/"relaxed-refined.csv",values,fmt="%d")


if __name__ == "__main__":
    if len(sys.argv) not in (2,3):
        sys.exit("run.py ccb.RData [NEW_PRIVATE_DIR]")
    run(*sys.argv[1:])
