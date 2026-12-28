"""Asked for in review by @DenisSergeevitch: the planned comparison with dives grouped by animal in place of tag. Chosen after the score.

python3 -I by_animal.py clall.txt DIVES.csv DEPLOYMENTS.csv      (start_clicking.py beside it)"""
import importlib.util, sys
from pathlib import Path
import numpy as np
spec = importlib.util.spec_from_file_location("start_clicking", Path(__file__).resolve().parent / "start_clicking.py")
m = importlib.util.module_from_spec(spec); sys.modules["start_clicking"] = m; spec.loader.exec_module(m)
SAME = {"sw15_090b": "sw15_078a", "sw15_091a": "sw14_119b", "sw15_100b": "sw14_114a"}      # one wearer by S19A: FORK, TBB, SOPH
LIKELY = {**SAME, "sw15_061a": "sw14_106b"}                                               # and the likely wearer of 061a (T-2858)

if __name__ == "__main__":
    rows = m.cases(*m.read(*sys.argv[1:4])); rng = np.random.default_rng(4)
    print("companion clicking and silent, change in the time to steady clicking by the list as it is | without clicks that both tags have")
    for name, one in (("by tag, as planned", {}), ("by animal, names of S19A", SAME), ("by animal, with the likely wearer of 061a", LIKELY)):
        new = [(one.get(r[0], r[0]), *r[1:]) for r in rows]; m.tell(f"{name}: {len({r[0] for r in new if r[3] >= 0})} groups", new, rng, m.DRAWS)
