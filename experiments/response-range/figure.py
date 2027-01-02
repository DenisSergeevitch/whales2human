"""Draw the two computed bounds. Coordinates below are in percent g."""
from frontier import B, upper


def draw(points, lines, path):
    # Show deviations to 1.2%. The required noise is zero above this point.
    scale = float(B)*100

    def xy(x, y):
        return f"{92+645*x:.2f},{434-190*y:.2f}"

    top = " ".join(xy(float(x)*scale, float(y)*scale)
                   for x, y in sorted(points.items()) if x <= .5)
    top += " " + xy(1.2, float(upper(points, .5))*scale)
    bottom = " ".join(xy(x/500, max(0., *(float(a)*scale-float(b)*x/500
                                         for a, b in lines))) for x in range(601))
    cross = next(float(x)*scale for x, y in points.items() if x == y)
    grid = []
    for i in range(7):
        x, y = 92 + 129*i, 434 - 57*i
        grid += [f'<path d="M{x} 92V434M92 {y}H866" stroke="#d3dfe1"/>',
                 f'<text x="{x}" y="460" text-anchor="middle">{i*.2:.1f}</text>',
                 f'<text x="79" y="{y+5}" text-anchor="end">{i*.3:.1f}</text>']
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 510" width="920" height="510">
<title>Minimum trace error that permits both signs on the six schedules</title>
<desc>Each axis is in percent of gravity. Required noise drops to zero at 1.091 percent variation per call.</desc>
<rect width="920" height="510" fill="white"/>
<g font-family="Arial, sans-serif" fill="#163748" font-size="16">
<text x="42" y="35" font-size="23" font-weight="bold">When can +1.2% and −1.2% of gravity give identical readings?</text>
<text x="92" y="75">Error allowed in the summed trace (% g)</text>
<rect x="92" y="92" width="774" height="342" fill="#fff3e6"/>
<polygon points="92,434 {bottom} 866,434" fill="#ddf4f2"/>
{"".join(grid)}
<path d="M92 92V434H866" fill="none" stroke="#163748" stroke-width="1.5"/>
<path d="M92 320H866" stroke="#986122" stroke-width="2" stroke-dasharray="6 5"/>
<text x="850" y="310" text-anchor="end" fill="#7b4a13">Without overlaps</text>
<g fill="none" stroke="#14586b" stroke-linejoin="round">
<polyline points="{bottom}" stroke-width="1.5"/>
<polyline points="{top}" stroke-width="3"/>
</g>
<text x="527" y="196" font-weight="bold" font-size="21" fill="#894213">Both signs possible</text>
<text x="109" y="371" font-weight="bold" fill="#00665a">Pair excluded</text>
<circle cx="246.8" cy="388.4" r="6" fill="#00776a" stroke="white" stroke-width="2"/>
<text x="234" y="409" text-anchor="end" fill="#00665a">Primary test</text>
<circle cx="{92+645*cross:.2f}" cy="{434-190*cross:.2f}" r="5" fill="#163748"/>
<text x="408" y="342">Equal limits ≈ 0.461% each</text>
<text x="479" y="493" text-anchor="middle">Permitted deviation of one call from its class curve (% g)</text>
</g></svg>"""
    path.write_text(svg + "\n", encoding="utf-8", newline="\n")
