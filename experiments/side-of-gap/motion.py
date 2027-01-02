"""Pre-cut tangent; inputs and reader versions are in plan.md."""
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
C3, C10 = np.cos(np.radians([3., 10.]))+1e-9


def readers(folder):
    for row in (HERE/'project-files.lock').read_text().splitlines():
        ref, name = row.split()
        with (folder/name).open('rb') as f:
            if file_digest(f,'sha256').hexdigest()!=ref:
                raise ValueError('Check '+name)
    sys.path.insert(0,str(folder.resolve()))
    import link
    import rebuild
    import replay
    replay.ROOT = rebuild.ROOT = ROOT
    replay.MINUTES = ROOT/'experiments/whale-minutes'
    return link,rebuild,replay


def heading(t,v,g):
    """The caller supplies marks strictly before the cut, from the last 15 s."""
    keep = np.flatnonzero(v @ g > C3)
    keep = keep[np.diff(t[keep],prepend=-10.)>.12]
    if len(keep)<9:
        raise ValueError('Original listening direction missing')
    seconds = t[keep]
    slope = (seconds-seconds.mean()) @ v[keep]
    tangent = slope - g*(slope@g)
    norm = np.linalg.norm(tangent)
    if norm<=1e-12:
        return np.zeros((3,2))
    forward = tangent/norm
    return np.stack([forward,np.cross(g,forward)],axis=-1)
