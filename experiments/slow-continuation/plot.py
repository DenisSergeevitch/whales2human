"""Print the interval figure from the four pre-specified lines in results.txt."""
from pathlib import Path

rows = {}
for line in Path(__file__).with_name("results.txt").read_text().splitlines():
    fields = line.split()
    if fields[0] in ("2022", "2024", "main", "2023"):
        rows[fields[0]] = (fields[1].split("/")[1],
                           *map(float, line.split("(pp)=")[1].split()[:3]))

print("""<svg xmlns="http://www.w3.org/2000/svg" width="920" height="366" viewBox="0 0 920 366"
 role="img" aria-labelledby="title desc">
<title id="title">Continuation after the first slow click</title>
<desc id="desc">Compared to earlier windows in the same direction, the two deployments
give opposite signs. The combined 95% interval contains both zero and minus five points.</desc>
<rect width="920" height="366" fill="white"/>
<g font-family="Arial, sans-serif" fill="#142e41" font-size="16">
<text x="24" y="34" font-size="23" font-weight="bold">Did clicks continue after the slow bout began?</text>
<text x="24" y="61" fill="#41596b">Observed minus matched earlier windows, in percentage points. The 95% intervals resample whole weeks.</text>
<rect x="12" y="191" width="896" height="44" rx="5" fill="#e8f5f4"/>
<path d="M12 246H908" stroke="#c5d2d8"/>
<text x="24" y="102" font-weight="bold">Deployment</text>
<text x="216" y="102" text-anchor="end" font-weight="bold">Cases</text>
<text x="896" y="102" text-anchor="end" font-weight="bold">Difference [95% interval]</text>""")
for tick in range(-20, 26, 5):
    x = 450 + tick*9
    color = {-5: "#ac511a", 0: "#546b79"}.get(tick, "#d6e0e4")
    dash = ' stroke-dasharray="5,4"' if tick == -5 else ""
    print(f'<path d="M{x} 112V295" stroke="{color}"{dash}/>')
    print(f'<text x="{x}" y="317" font-size="14" text-anchor="middle">{tick}</text>')

for label, name, y in (("2022", "AMAR511", 131), ("2024", "AMAR370", 171),
                       ("main", "Combined", 213), ("2023", "AMAR700 check", 272)):
    n, d, lo, hi = rows[label]
    color = "#006864" if label == "main" else "#366184"
    weight = "bold" if label == "main" else "normal"
    print(f'<g font-weight="{weight}"><text x="24" y="{y+5}">{name}</text>')
    print(f'<text x="216" y="{y+5}" text-anchor="end">{n}</text>')
    print(f'<path d="M{450+9*lo:.2f} {y}H{450+9*hi:.2f}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>')
    print(f'<circle cx="{450+9*d:.2f}" cy="{y}" r="7" fill="{color}" stroke="white" stroke-width="1.5"/>')
    print(f'<text x="896" y="{y+5}" text-anchor="end">{d:+.1f} [{lo:+.1f}, {hi:+.1f}]</text></g>')
print("""<text x="24" y="348" fill="#8e4419">The dashed line marks the predicted five-point drop.</text>
<text x="896" y="348" fill="#41596b" text-anchor="end">Zero means no difference.</text>
</g></svg>""")
