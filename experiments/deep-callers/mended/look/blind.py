"""Two sheets for a blind look: the calls that have no word yet, mixed by lot with calls that have one. In the folder of work.py. python3 mended.py mended/look/blind.py KEEP FOLDER call,call echo,echo"""
import csv, pathlib, sys
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import cards
import second as q
from score import key, encounters, load
keep, folder = sys.argv[1], pathlib.Path(sys.argv[2]); folder.mkdir(parents=True, exist_ok=True); new = [x for x in sys.argv[3].split(",") if x]; newe = [x for x in sys.argv[4].split(",") if x]
R = {key(r): r for r in encounters(load("whole.csv"))}; T = {r["call"]: r for r in csv.DictReader(open("whole-looks.csv"))}; g = np.random.default_rng(26121)
yes = sorted(c for c, r in T.items() if r["eye"] == "call" and c in R); no = sorted(c for c, r in T.items() if r["eye"] == "not" and c in R); pick = lambda L, n: [L[i] for i in g.permutation(len(L))[:n]]
A = pick(yes, 11) + pick(no, 11) + new; A = [A[i] for i in g.permutation(len(A))]; heard = {w: sorted(c for c, r in T.items() if r["echo"] == w and c in R) for w in ("echo", "none", "cannot tell")}
B = [c for w, n in (("echo", 9), ("none", 7), ("cannot tell", 3)) for c in pick(heard[w], n)] + newe; B = [B[i] for i in g.permutation(len(B))]
fig, ax = plt.subplots(8, 3, figsize=(21, 13), dpi=75); [x.set_visible(False) for x in ax.ravel()]
for k, c in enumerate(A): x = ax[k % 8, k // 8]; x.set_visible(True); cards.call(x, R[c], keep, k + 1)
fig.tight_layout(pad=.3); fig.savefig(folder / "calls.png"); plt.close(fig)
fig, ax = plt.subplots(10, 4, figsize=(21, 14), dpi=75, gridspec_kw=dict(height_ratios=[1, 1.3] * 5)); [x.set_visible(False) for x in ax.ravel()]
for k, c in enumerate(B): z = list(ax[2 * (k % 5):2 * (k % 5) + 2, k // 5]); [x.set_visible(True) for x in z]; cards.echo(z, R[c], keep, k + 1)
fig.tight_layout(pad=.3); fig.savefig(folder / "echoes.png"); plt.close(fig)
with open(folder / "key.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["card", "number", "call", "word_before"]); W.writerows([("call", i + 1, c, T[c]["eye"] if c in T else "") for i, c in enumerate(A)] + [("echo", i + 1, c, T[c]["echo"] if c in T else "") for i, c in enumerate(B)])
print(len(A), len(B), {w: len(v) for w, v in heard.items()}, len(yes), len(no))
