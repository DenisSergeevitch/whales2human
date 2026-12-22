"""Print a GitHub-readable figure from the main Twain replay (no raw events)."""
from pathlib import Path
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from twain import compare, read

events, _ = read(Path(sys.argv[1]))
ink, muted, teal, amber = "#143249", "#486176", "#00776e", "#b34313"


def label(x, y, s, size=17, color=ink, bold=400, anchor="start"):
    print(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
          f'font-weight="{bold}" fill="{color}">{escape(str(s))}</text>')


def band(left, right, y):
    print(f'<rect x="{left}" y="{y-6}" width="{right-left}" height="12" rx="6" fill="#c6d5e0"/>')


def mark(x, y, color):
    print(f'<circle cx="{x}" cy="{y}" r="8" fill="{color}" stroke="white" stroke-width="2"/>')


def axis(n):
    return round(350 + 13.5*n, 2)


print('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="552" viewBox="0 0 1000 552">')
print('<title>Twain and the playback team, Alaska, 2021</title>')
print('<desc>Counts in both directions are near the shifted means at ten seconds. '
      'At fifteen seconds 27 of 35 whale calls precede a broadcast, against a mean of 17.28.</desc>')
print('<rect width="1000" height="552" fill="#f8fafc" rx="18"/>')
print('<g font-family="Arial, Helvetica, sans-serif">')
label(32, 38, "T-1527   /   ALASKA   /   ONE HUMPBACK ENCOUNTER", 15, teal, 700)
label(32, 82, "Who followed whom?", 34, ink, 700)
label(32, 115, "After the first three broadcasts, the team adjusted the timing to Twain’s calls.", 21)
mark(40, 154, ink)
label(58, 160, "Observed count")
band(222, 266, 154)
label(278, 160, "Middle 95% of shifted counts")
label(608, 160, "1,082 shifts per comparison", 17, muted)
print('<rect x="16" y="215" width="968" height="90" rx="10" fill="#e1f1ef"/>')
for x, heading in [(32, "Window"), (149, "Event order"), (800, "Observed"), (900, "Shift mean")]:
    label(x, 201, heading, 15, muted, 700)
for tick in range(0, 31, 5):
    x = axis(tick)
    label(x, 201, tick, 15, muted, 400, "middle")
    print(f'<path d="M{x} 210v287" stroke="#d4dfe8"/>')
for i, seconds in enumerate([10, 5, 15]):
    base = 240 + 97*i
    label(32, base+7, f"{seconds} s", 21, ink, 700)
    label(32, base+37, "Primary" if i == 0 else "Sensitivity", 15, muted)
    for j, (role, order, color) in enumerate([("E", "Boat → Twain", teal), ("T", "Twain → boat", amber)]):
        y = base + j*40
        hit, total, avg, low, high, *_ = compare(events, role, seconds)
        label(149, y+6, order, 18, color, 700)
        band(axis(low), axis(high), y)
        mark(axis(hit), y, color)
        label(835, y+6, f"{hit}/{total}", 19, ink, 700, "middle")
        label(940, y+6, f"{avg:.2f}", 19, ink, 400, "middle")
label(32, 532, "McCowan et al. (2023)  •  Hydrophone A log  •  Each window counts once. Windows can overlap.", 16, muted)
print('</g></svg>')
