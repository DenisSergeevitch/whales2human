"""The months at each place, heard and on the map, each as a multiple of its yearly mean -> months.svg. After when.py months and maps

    python3 picture.py"""

import numpy as np

import when

W, H, X, Y, TOP = 192, 150, 26, 26, 3.5  # a panel, its left and upper margin, where the lines are cut
LETTERS = "JFMAMJJASOND"


def panel(name, years, chart, x0, y0):
    """Thin lines the years of the recorder, thick line their mean, broken line the map, grey band March to May"""
    at = lambda v: [(x0 + X + i * (W - X - 14) / 11, y0 + Y + (H - Y - 18) * (1 - min(u, TOP) / TOP)) for i, u in enumerate(v)]
    path = lambda v: "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in at(v))
    rel, step = [a / a.mean() for a in years.values()], (W - X - 14) / 11
    out = [f'<rect x="{x0 + X + 1.5 * step:.1f}" y="{y0 + Y}" width="{3 * step:.1f}" height="{H - Y - 18}" class="s"/><text x="{x0 + X}" y="{y0 + 16}" class="t">{name}</text>']
    for g in range(4):
        y = at([g])[0][1]
        out.append(f'<path d="M{x0 + X} {y:.1f}H{x0 + W - 14}" class="g"/><text x="{x0 + X - 6}" y="{y + 4:.1f}" class="n" text-anchor="end">{g}</text>')
    out += [f'<path d="{path(a)}" class="y"/>' for a in rel] if len(rel) > 1 else []
    out += [f'<path d="{path(np.mean(rel, 0))}" class="h"/>', f'<path d="{path(chart / chart.mean())}" class="m"/>']
    out += [f'<text x="{a:.1f}" y="{y0 + H - 4}" class="n" text-anchor="middle">{LETTERS[i]}</text>' for i, (a, _) in enumerate(at(np.zeros(12)))]
    return "".join(out)


def draw(heard, density, path, columns=5):
    w, h = columns * W, -(-len(heard) // columns) * (H + 12) + 32
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Helvetica, Arial, sans-serif" role="img"><title>Sperm whales by month at {len(heard)} recorders, heard and on the density map</title>',
           "<style>.t{font-size:12.5px;font-weight:600;fill:#1f2933}.n{font-size:10px;fill:#52606d}.g{stroke:#d9e2ec;stroke-width:1}.s{fill:#f0f4f8}.y{stroke:#7b9fc4;stroke-width:1;fill:none;opacity:.8}.h{stroke:#1f5fa8;stroke-width:2.6;fill:none}.m{stroke:#c2410c;stroke-width:2.2;fill:none;stroke-dasharray:6 4}</style>",
           f'<rect width="{w}" height="{h}" fill="#fff"/>']
    out += [panel(p.replace(" Canyon", "") + (", 1 year" if len(y) == 1 else ""), y, density[p], (i % columns) * W, 26 + (i // columns) * (H + 12)) for i, (p, y) in enumerate(heard.items())]
    out.append(f'<path d="M{X} 14h26" class="h"/><text x="{X + 32}" y="18" class="n">heard, mean of the years</text><path d="M{X + 176} 14h26" class="y"/><text x="{X + 208}" y="18" class="n">heard, each year</text><path d="M{X + 312} 14h26" class="m"/><text x="{X + 344}" y="18" class="n">on the density map</text>'
               f'<rect x="{X + 462}" y="8" width="26" height="12" class="s"/><text x="{X + 494}" y="18" class="n">March to May. 1 = mean of the year at that place. North to south</text></svg>')
    path.write_text("".join(out) + "\n")


if __name__ == "__main__":
    when.mended = "-mended"
    heard, density, _ = when.load(least=1)
    heard.pop("Jacksonville")  # far on the shelf side of the others, one year, 11 cells with almost no whales on the map
    draw(heard, density, when.HERE / "months.svg")
