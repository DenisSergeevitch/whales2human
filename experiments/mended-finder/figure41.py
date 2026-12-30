"""python3 figure41.py VERSION4 MENDED OUT.png: how many minutes of known whales each version finds, and how many loud echoes it takes out, place by place"""
import sys
sys.path.insert(0, "../echo-version-4"); import count4 as c
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

A, B, OUT = sys.argv[1:4]; INK, SOFT = "#0b0b0b", "#52514e"; STYLE = (("version 3", "#52514e", "o"), ("version 4", "#2a78d6", "s"), ("version 4 mended", "#eb6834", "D")); short = dict(zip(("BLE2018-384", "BLE2019-705", "SAV2018-509", "WIL2018-504", "HAT2018-501", "HAT2019-378", "VAC2018-510", "VAC2019-510", "AE22023-705"), ("Blake 2018", "Blake 2019", "Savannah", "Wilmington", "Hatteras 2018", "Hatteras 2019", "Virginia 2018", "Virginia 2019", "Gulf of Maine")))
a, b = (c.group([r for r in c.table(F, "atlantic-minutes.csv.gz") if float(r["ms"]) >= c.EARLY], c.place) for F in (A, B)); s = lambda R, k: 100 * sum(bool(r[k]) for r in R) / len(R)
left = [(f"{n}  ({len(a[p])})", s(a[p], "old"), s(a[p], "new"), s(b[p], "new")) for p, n in short.items()]
x, y = (c.table(F, "atlantic-cleaned.csv.gz") for F in (A, B)); u, v = c.group(x, c.place), c.group(y, c.place); q = lambda R, k, d: 100 * sum(c.num(r, k) for r in R) / max(sum(c.num(r, d) for r in R), 1)
names = {r["recording"]: r["place"] for r in c.table(A, "islands-recordings.csv.gz")}; I, J = (c.group(c.table(F, "islands-cleaned.csv.gz"), lambda r: names[r["recording"]]) for F in (A, B))
right = [(f"{n}  ({sum(c.num(r, 'echo_18') for r in u[p]):,.0f})", q(u[p], "echo_18_old", "echo_18"), q(u[p], "echo_18_new", "echo_18"), q(v[p], "echo_18_new", "echo_18")) for p, n in short.items()] + [None] + [(f"{p}  ({sum(c.num(r, 'line_18') for r in I[p]):,.0f})", q(I[p], "line_18_old", "line_18"), q(I[p], "line_18_new", "line_18"), q(J[p], "line_18_new", "line_18")) for p in sorted(I) if sum(c.num(r, "line_18") for r in I[p]) >= 100]
fig, ax = plt.subplots(1, 2, figsize=(12, 7.4), gridspec_kw=dict(height_ratios=[1]), dpi=130, facecolor="#fcfcfb")
for t, rows, d in ((ax[0], left, "Found: of 100 minutes of a known whale, US Atlantic\n(in brackets: minutes)"), (ax[1], right, "Taken out: of 100 loud echoes (US Atlantic, above the gap)\nor loud clicks at a line of echoes (islands, below it)\n(in brackets: how many, reading of version 4)")):
    t.set_facecolor("#fcfcfb"); t.set_title(d, loc="left", fontsize=10.5, color=INK); t.set_xlim(0, 100); t.grid(axis="x", color="#e1e0d9", lw=.8); t.set_axisbelow(True); t.tick_params(length=0, colors=SOFT); [z.set_visible(False) for z in t.spines.values()]; K = [(i, r) for i, r in enumerate(rows) if r]; t.set_yticks([i for i, _ in K], [r[0] for _, r in K], color=INK); t.set_ylim(len(rows) - .5, -.5)
    for i, r in K:
        t.plot([min(r[1:]), max(r[1:])], [i, i], color="#c3c2b7", lw=2, zorder=1)
        for j, (k, col, m) in enumerate(STYLE): t.scatter(r[j + 1], i + (j - 1) * .16, s=62, color=col, marker=m, edgecolor="#fcfcfb", linewidth=1.2, zorder=3 + j, label=k if i == 0 else None, clip_on=False)
h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=10.5, labelcolor=INK); fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(OUT, metadata=dict(Software=None))
