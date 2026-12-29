"""One whale off Dominica as a hydrophone hears it: python3 picture.py clall.txt S06 OUT.png [TAG]. Needs matplotlib, numpy, pandas and scipy

Depth from the pressure of the tag (S06). Red: the whale is there and has not clicked for 30 minutes or more, by the click table (S429C)"""

import pathlib
import sys

import matplotlib
import numpy as np

import silence as S

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

clall, folder, out = sys.argv[1:4]
tag = sys.argv[4] if len(sys.argv) > 4 else "sw15_090a"
sys.path.insert(0, str(S.HERE.parents[1] / "tools"))
import s06  # noqa: E402

p = np.ravel(s06.loadmat(str(pathlib.Path(folder) / f"{tag}prh10.mat"))["p"]).astype(float)[::10]
c = S.clicks(clall)
t = np.sort(c.sss[c.tag == tag].to_numpy())
now = np.arange(len(p), dtype=float)
ago = np.where(now >= t[0], now - t[np.maximum(np.searchsorted(t, now, "right") - 1, 0)], np.nan) / 60
hour = now / 3600
fig, ax = plt.subplots(figsize=(9.6, 4.4))
ax.fill_between(hour, 0, 1, where=ago >= 30, color="#c8452b", alpha=0.25, lw=0, transform=ax.get_xaxis_transform())
ax.plot(hour, np.where(ago < 1, -p, np.nan), color="#0b5c8c", lw=2.2, label="clicking")
ax.plot(hour, np.where(ago >= 1, -p, np.nan), color="#555555", lw=1.4, label="silent")
ax.plot([], [], color="#c8452b", alpha=0.35, lw=9, label="30 minutes and more without a click:\na watch of half an hour hears nothing")
ax.set_xlim(t[0] / 3600, t[-1] / 3600)
ax.set_ylim(-1.05 * np.nanmax(p), 60)
ax.set_xlabel("hours since the tag was put on", fontsize=12)
ax.set_ylabel("depth, m", fontsize=12)
ax.tick_params(labelsize=11)
ax.set_yticks([0, -200, -400, -600, -800], ["0", "200", "400", "600", "800"])
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, fontsize=11, loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=3)
fig.tight_layout()
fig.savefig(out, dpi=100)
print(tag, f"{np.nanmean(ago[(now > t[0] + 3600) & (now < t[-1])] >= 30):.0%} of the moments from the second hour on")
