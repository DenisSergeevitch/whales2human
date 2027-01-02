"""Separate synthetic target replay from the private transfer estimates."""
import json
import sys
from pathlib import Path
from runpy import run_path

import numpy as np

checker = run_path(str(Path(__file__).with_name("check.py")))


def replay(theta, rival, truth, lengths, replicates=1000):
    rng = np.random.default_rng(352304)
    n = sum(lengths)
    weights = np.repeat(1/(np.array(lengths)*len(lengths)), lengths)
    step = list(checker["components"](3, theta))
    if rival == "matched":
        alternatives = [(np.mean(step, axis=0), 1.)]
    else:
        # Sort by powers of three, first coordinate changing most slowly.
        scaling = 1.5*np.exp(theta[3:])
        base = next(checker["components"](0, theta))

        def code(item):
            matrix, _ = item
            counts = np.rint(np.diag(matrix-base)/scaling).astype(int)
            return int(counts @ np.array([9,3,1]))
        alternatives = sorted(checker["independent"](theta), key=code)
        assert list(map(code, alternatives)) == list(range(27))
    covs = np.array([*step, *(s for s,w in alternatives)])
    alt_weights = np.array([w for s,w in alternatives], dtype=float)
    alt_weights /= alt_weights.sum()
    root = np.linalg.cholesky(covs)
    # Operate on signed triples directly. The same radial factor cancels in
    # the density ratio. Six distinct quadratic monomials suffice.
    inv = np.linalg.inv(covs)
    a, b, c, d, e, f = inv[:,0,0], inv[:,1,1], inv[:,2,2], inv[:,0,1], inv[:,1,2], inv[:,0,2]
    coeff = np.array([a, b, c, 2*d, 2*e, 2*f])
    normalizers = np.linalg.det(covs)**(-.5)
    deltas = []
    for k in range(replicates):
        if truth == "step":
            indices = rng.integers(0, 9, n)
        elif rival == "independent":
            indices = 9+rng.binomial(2, 1/3, size=(n, 3)) @ np.array([9,3,1])
        else:
            indices = 9
        latent = rng.standard_normal((n,3))
        x, y, z = (root[indices] @ latent[...,None])[...,0].T
        forms = np.array([x*x, y*y, z*z, x*y, y*z, x*z]).T @ coeff
        vals = normalizers*forms**(-1.5)
        ratio = vals[:,:9].mean(axis=1) / (vals[:,9:] @ alt_weights)
        if k == 0:
            samples = np.array([x,y,z]).T
            samples = samples / np.linalg.norm(samples,axis=1)[:,None]
            exact = np.array([checker["density"](m,samples) for m in covs])
            explicit = exact[:9].mean(axis=0)/(alt_weights @ exact[9:])
            np.testing.assert_allclose(ratio,explicit,rtol=1e-12)
        deltas.append(weights @ np.log(ratio))
    valid = np.asarray(deltas) * (1 if truth == "step" else -1)
    q = np.quantile(deltas, [.025, .975])
    return int(np.sum(valid > 0)), *[round(float(v), 9) for v in q]


if __name__ == "__main__":
    pacific, dominica, output = sys.argv[1:]
    _, vectors = checker["reconstruct"](pacific, dominica)
    for line in (Path(output)/"fits.jsonl").read_text().splitlines():
        f = json.loads(line)
        if f["held"] is not None or f["panel"] != "random":
            continue
        src, dst, panel = f["train"], f["test"], f["panel"]
        lengths = [len(v) for d, v in sorted(vectors[dst, panel].items())]
        for rival in ["matched","independent"]:
            for truth in ["step", rival]:
                stats = replay(f["theta"][3], rival, truth, lengths)
                print(panel, src, "to", dst, rival, truth, *stats, flush=True)
