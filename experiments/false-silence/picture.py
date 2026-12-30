"""What the slip does to two answers that one may want from the table -> before-after.svg

python3 picture.py"""

import pandas as pd
from hawaii import HERE, MENDED

W, H, LEFT, TOP, GAP = 420, 210, 44, 58, 50
STYLE = ".t{font-size:13px;font-weight:600;fill:#1f2933}.n{font-size:11px;fill:#52606d}.g{stroke:#d9e2ec}.s{fill:#e9eef5}.r{stroke:#c2410c;stroke-width:2.2;fill:none;stroke-dasharray:6 4}.m{stroke:#1f5fa8;stroke-width:2.6;fill:none}.b{stroke:#8a99a8;stroke-width:1.3;fill:none}"


def panel(x0, title, names, lines, top, night=None):
    """lines: {class of the style: shares in %}, one for each name on the axis"""
    x = lambda i: x0 + LEFT + i * (W - LEFT) / (len(names) - 1)
    y = lambda v: TOP + H * (1 - v / top)
    out = [f'<rect x="{x(night[0]):.1f}" y="{TOP}" width="{x(night[1]) - x(night[0]):.1f}" height="{H}" class="s"/>'] if night else []
    for g in range(5):
        v = top * g / 4
        out.append(f'<path d="M{x(0):.1f} {y(v):.1f}H{x(len(names) - 1):.1f}" class="g"/><text x="{x(0) - 6:.1f}" y="{y(v) + 4:.1f}" class="n" text-anchor="end">{v:g}%</text>')
    for c, line in lines.items():
        known = [i for i, v in enumerate(line) if v == v]
        out.append(f'<path d="{"".join(f"{"L" if i - 1 in known else "M"}{x(i):.1f} {y(line.iloc[i]):.1f}" for i in known)}" class="{c}"/>')
    out += [f'<text x="{x(i):.1f}" y="{TOP + H + 17}" class="n" text-anchor="middle">{n}</text>' for i, n in enumerate(names) if n != ""]
    return "".join(out) + f'<text x="{x(0):.1f}" y="{TOP - 12}" class="t">{title}</text>'


def main():
    d = pd.read_csv(MENDED, parse_dates=["utc"])
    d = d[d.site == "Hawaii"]
    local = d.utc - pd.Timedelta("10h")
    late, ok = d.utc >= "2017-07-01", d.effort == "ok"
    share = lambda x, by: 100 * (x > 0).astype(float).where(x.notna()).groupby(by).mean()  # empty where the release has no labels of the class
    hours = [*range(12, 24), *range(12)]
    by_hour = {c: share(d[k][q], local.dt.hour[q]).loc[hours] for c, k, q in (("b", "Tt_Pe", ok & ~late), ("r", "Tt_Pe_as_released", late), ("m", "Tt_Pe", ok & late))}
    by_year = {c: share(d[k][q], local.dt.year[q]) for c, k, q in (("r", "Pc_as_released", d.utc.notna()), ("m", "Pc", ok))}
    w, h = 2 * W + GAP + 24, TOP + H + 30
    key = [("r", "as released"), ("m", "counts at their right hours"), ("b", "right hours, 2008 to June 2017")]
    legend = "".join(f'<path d="M{LEFT + 230 * i} 18h28" class="{c}"/><text x="{LEFT + 230 * i + 36}" y="22" class="n">{n}</text>' for i, (c, n) in enumerate(key))
    (HERE / "before-after.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Helvetica, Arial, sans-serif" role="img"><title>Share of hours with a mark off Hawaii Island, as released and with the counts at their right hours</title><style>{STYLE}</style><rect width="{w}" height="{h}" fill="#fff"/>{legend}'
        + panel(0, "Bottlenose dolphin and melon-headed whale, July 2017 on", [f"{q}h" if q % 3 == 0 else "" for q in hours], by_hour, 4, (6, 18))
        + panel(W + GAP, "False killer whale, by year", list(by_year["m"].index), by_year, 1.6)
        + "</svg>\n"
    )
    for name, x in (("by hour", by_hour), ("by year", by_year)):
        print(name, *(f"{dict(key)[c]}: " + " ".join(f"{i} {v:.2f}" for i, v in s.items()) for c, s in x.items()), sep="\n   ")


if __name__ == "__main__":
    main()
