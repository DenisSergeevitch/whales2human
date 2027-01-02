"""Post hoc Monte Carlo precision of the fixed 97.5th percentile, not a new gate."""
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import sys

import numpy as np
from scipy.stats import binom

sys.path.insert(0,str(Path(__file__).resolve().parent))
import analysis as a

with redirect_stdout(StringIO()):
    train, test = a.split()
x, z = map(a.center, (train,test))
y = np.array([r['net'] for r in test])
A,B = a.member(train), a.member(test)
rng = np.random.default_rng(438604)
n = 100000
samples = []
for i in range(n):
    w, h = a.draw(rng,A), a.draw(rng,B)
    b = a.model(x,w)
    if i%10000 == 0:
        assert np.allclose(b,a.model(x,w,check=True))
    row = h @ a.outcomes(a.predict(z,b),y) / h.sum()
    samples.append(row[9])
v = np.sort(samples)
lo, hi = binom.interval(.95,n,.975)
print('Extra draws', n, 'above or at zero', int((v>=0).sum()))
print('97.5th percentile and 95% Monte Carlo bracket for that percentile')
print(f'{np.quantile(v,.975):.7f} [{v[int(lo)-1]:.7f}, {v[int(hi)]:.7f}]')
