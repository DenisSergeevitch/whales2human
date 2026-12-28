"""places.svg: a cut through the sea with the places of callers and hunting whales. python3 figure.py"""

import pathlib

import numpy as np
from callers import read

HERE = pathlib.Path(__file__).resolve().parent
W, H, LEFT, RIGHT, TOP, FLOOR = 760, 400, 66, 20, 60, 50  # px
FAR, BOTTOM = 8000, 868  # m
x = lambda m: LEFT + (W - LEFT - RIGHT) * m / FAR
y = lambda z: TOP + (H - TOP - FLOOR) * z / BOTTOM

callers, hunters = [], []
for name in ("open.csv", "early.csv"):
    for r in read(HERE / name):
        if r["depth"] and float(r["range"]) <= FAR:
            (callers if r["kind"] == "row" else hunters).append([float(r[k]) for k in ("range", "depth", "depth_from", "depth_to")])
rng = np.random.default_rng(0)
some = [hunters[i] for i in rng.choice(len(hunters), 400, replace=False)]
out = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="13" fill="#222">',
    f'<rect width="{W}" height="{H}" fill="#fff"/>',
    f'<path d="M{LEFT} {TOP}H{W - RIGHT}" stroke="#4a90b8" stroke-width="2"/><path d="M{LEFT} {y(BOTTOM):.1f}H{W - RIGHT}" stroke="#8a7350" stroke-width="3"/>',
]
for z in range(0, 801, 200):
    out.append(f'<text x="{LEFT - 8}" y="{y(z) + 4:.1f}" text-anchor="end" fill="#555">{z}{" m" if not z else ""}</text>')
for m in range(0, FAR + 1, 2000):
    out.append(
        f'<text x="{x(m):.1f}" y="{y(BOTTOM) + 20:.1f}" text-anchor="middle" fill="#555">{m // 1000}{" km from the recorder" if m == 4000 else ""}</text>'
    )
wide = lambda v, w: v + rng.uniform(-w, w)  # the places lie on a grid of 50 m and 10 to 40 m
out += [f'<circle cx="{x(wide(m, 25)):.1f}" cy="{y(min(wide(z, 10), BOTTOM - 8)):.1f}" r="2.4" fill="#0072b2" fill-opacity=".35"/>' for m, z, *_ in some]
for m, z, top, deep in callers:
    at = x(wide(m, 25))
    out.append(f'<path d="M{at:.1f} {y(top):.1f}V{y(deep):.1f}" stroke="#d55e00" stroke-opacity=".45" stroke-width="1.5"/>')
    out.append(f'<circle cx="{at:.1f}" cy="{y(max(z, 3)):.1f}" r="4.5" fill="#d55e00" stroke="#fff"/>')
out += [
    f'<path d="M{x(0) - 7:.1f} {y(BOTTOM):.1f}l7 -13l7 13z" fill="#222"/>',
    f'<circle cx="{LEFT + 6}" cy="20" r="5" fill="#d55e00"/><text x="{LEFT + 18}" y="24">{len(callers)} callers, line: depths that fit</text>',
    f'<circle cx="{LEFT + 246}" cy="20" r="3" fill="#0072b2"/><text x="{LEFT + 256}" y="24">hunting whales in the same recordings, 400 of {len(hunters):,}</text>',
    f'<text x="{LEFT}" y="{TOP - 12}" fill="#4a90b8">surface</text>',
    "</svg>",
]
(HERE / "places.svg").write_text("\n".join(out) + "\n")
print(f"{len(callers)} callers and {len(hunters)} places of hunting whales within {FAR // 1000} km")
