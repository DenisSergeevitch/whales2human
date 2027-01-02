"""Post hoc structural check and deterministic waveform example. No fitting."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from timing import GROUP, D, T


def signatures(t, d):
    # Equal signatures mean identical normalized projected correlations
    # for any input, before taking the maximum over the 41 centers.
    return {tuple(GROUP[n-7:n+8]) for n in range(t+d-20, t+d+21)}


if __name__ == "__main__":
    assert np.array_equal(GROUP[1181:1196], GROUP[1885:1900])
    print("centers 1188 and 1892 share", *np.flatnonzero(GROUP == GROUP[1188]))
    print("candidate starts with a shared signature: 1-2, 2-3, 1-3, any, total")
    for name, slots in zip(("W2", "P5"), D[::2]):
        matches = []
        for t in T:
            a, b, c = [signatures(t, d) for d in slots]
            matches.append([bool(a & b), bool(b & c), bool(a & c)])
        rows = np.array(matches)
        print(name, *rows.sum(axis=0), rows.any(axis=1).sum(), len(rows))

    # Deliberately constructed example outside the random generator.
    # A constant prefix fixes r at 1. Two endpoints, just ONE interior pulse.
    from timing import local, P
    x = np.zeros(4080)
    x[:512] = 1
    x[613:628] = x[3813:3828] = P
    x[1181:1196] = 8*P
    data = np.zeros((1, 4, 4096), np.float32)
    for k in range(4):
        data[0, k, k:k+4080] = x/2
    gate, label, low, high = local(data)[0]
    print("screen, tentative label, weakest, strongest",
          f"{gate:.8f}", int(label), f"{low:.8f}", f"{high:.8f}")
    # Well separated from both cutoffs. The weak raw slots are empty ties.
    assert gate > 9.54 and label == 0 and low == 0
