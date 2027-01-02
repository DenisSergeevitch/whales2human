"""Cross-compare the eligibility keys, features and pressure targets for both primary scores."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify, gate, events, forecast


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    ev,dur,_=verify.reconstruct()
    tables=gate.tables()
    for name,second,first in (("marks",ev,events.construct(tables,"primary")[0]),
                              ("duration",dur,forecast.rows(tables,"primary")[0])):
        left={(r[0],r[2],r[3]):r[4]+[r[5]] for r in first}
        right={(r[0],r[1],r[2]):r[3]+[r[4]] for r in second}
        assert len(left)==len(first)==len(right)==len(second) and left.keys()==right.keys()
        mismatch=max(max(abs(np.array(left[k])-right[k])) for k in left)
        assert mismatch<1e-9
        print(name,len(left),"opportunity keys identical, maximum feature or target difference below 1e-9")


if __name__=="__main__":
    main()
