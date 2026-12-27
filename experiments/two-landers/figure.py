"""python3 figure.py table.csv.gz two-landers.png"""
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                                       # noqa: E402

import scale as A                                                                     # noqa: E402

INK, SOFT, GRID, BLUE = "#0b0b0b", "#52514e", "#e1e0d9", "#2a78d6"
plt.rcParams.update({"font.size": 9, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False})
T = A.Table(sys.argv[1])
p = A.fit(T, T.w, A.HOW).x
far, near = p.copy(), p.copy()
far[4], near[4] = 1e6, 1.0
zero = A.model(far, T)[0]
seen, told = A.turn(T.a2 - zero), A.turn(A.model(near, T)[0] - zero)
s = [np.array([np.median(v[T.whale == k]) for k in range(T.whale.max() + 1)]) for v in (told, seen)]
r = np.array([np.median(T.r1[T.whale == k]) for k in range(T.whale.max() + 1)])
top = 17
print("outside the frame", int((np.maximum(abs(s[0]), abs(s[1])) > top).sum()), "of", len(r))
fig, ax = plt.subplots(figsize=(5.6, 5.2))
ax.axline((0, 0), slope=1, color="#8b8a82", lw=1.2, zorder=1)
ax.scatter(*s, s=26, color=BLUE, edgecolor="white", linewidth=0.7, zorder=2)
ax.set(xlim=(-top, top), ylim=(-top, top), aspect="equal", xlabel="Foretold from the distance of the echoes, degrees", ylabel="Seen, degrees")
ax.set_title("How differently two landers 281 m apart see a whale", loc="left", fontsize=10.5, pad=20)
ax.text(0, 1.02, f"Each dot is one of {len(r)} matched tracks. On the line the echoes give the right distance", transform=ax.transAxes, fontsize=8.5, color=SOFT)
ax.tick_params(length=0)
fig.tight_layout()
fig.savefig(sys.argv[2], dpi=200)
