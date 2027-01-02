"""Draws microphone.png from result.txt and after.txt. Needs Pillow.
Usage: python3 figure.py"""
import re
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent.absolute()
UP, W, LEFT, RIGHT = 3, 1500, 520, 60                                   # finer drawing; pixels
INK, SOFT, GRID, HUNT, CALL, REAL = "#191919", "#5f5f5f", "#e2e2e2", "#1f6fd0", "#d9601a", "#7a7a7a"
RANGE = r"(\d+)% \((\d+)% to (\d+)%\)"

result = (HERE / "result.txt").read_text()
hunts, calls = result.split("Calls off Dominica:")[0], result.split("Calls off Dominica:")[1]
after = (HERE / "after.txt").read_text()


def number(text, what):
    return tuple(map(int, re.search(re.escape(what) + r"[^%]*?" + RANGE, text).groups()))


pair = lambda text, what: (number(text, what + ", as laid:"), number(text, what + ", as read:"))
changes = [("no change", "no change"), ("6 dB fainter", "6 dB fainter"), ("10 dB fainter", "10 dB fainter"), ("6 dB louder", "6 dB louder"), ("10 dB louder", "10 dB louder"), ("20 dB louder", "20 dB louder"),
           ("as whales off Norway do it, lined up at the gap", "loudness of real hunting rows that go on at the same pace, lined up at the gap (lined_up.py)")]
changes = [(name, number(after, f"\n   {line}: W01 is right in")) for name, line in changes]
lines = [("head", "W01 is right: at most two more clicks after the wide gap"),
         ("pair", "calls that we laid into the sound", *pair(calls, "W01 is right"), CALL), ("one", "real rows of the Gulf (T-3250, every encounter alike)", (92, 87, 97), REAL), ("pair", "hunting rows that we laid", *pair(hunts, "W01 is right"), HUNT), ("space",),
         ("head", "The gaps grow four times in a row, up to the wide gap"),
         ("pair", "calls that we laid into the sound", *pair(calls, "four steps up"), CALL), ("pair", "hunting rows that we laid", *pair(hunts, "four steps up"), HUNT), ("space",),
         ("head", "Practice: W01 if the loudness changes after the wide gap")]
lines += [("one", name, v, HUNT) for name, v in changes]

top, tall = 118, {"head": 38, "pair": 46, "one": 34, "space": 14}
H = top + sum(tall[x[0]] for x in lines) + 96
im = Image.new("RGB", (W * UP, H * UP), "white")
d = ImageDraw.Draw(im)
text = lambda x, y, s, size=17, fill=INK, anchor="lm": d.text((x * UP, y * UP), s, fill=fill, font_size=size * UP, anchor=anchor)
X = lambda v: LEFT + v / 100 * (W - LEFT - RIGHT)


def dot(x, y, fill, line=None):
    d.ellipse([(x - 7) * UP, (y - 7) * UP, (x + 7) * UP, (y + 7) * UP], fill=fill, outline=line, width=2 * UP if line else 0)


def mark(v, y, colour, full):
    d.line([(X(v[1]) * UP, y * UP), (X(v[2]) * UP, y * UP)], fill=colour, width=2 * UP)
    dot(X(v[0]), y, colour if full else "white", None if full else colour)


text(20, 30, "Does a far microphone make hunting rows end like calls?", 26)
y = 72
dot(28, y, "white", INK)
text(44, y, "before the microphone", 17, SOFT)
dot(268, y, INK)
text(284, y, "as the microphone hears them", 17, SOFT)
d.line([(560 * UP, y * UP), (600 * UP, y * UP)], fill=INK, width=2 * UP)
text(612, y, "95% range", 17, SOFT)
bottom = H - 76
for v in range(0, 101, 20):
    d.line([(X(v) * UP, top * UP), (X(v) * UP, bottom * UP)], fill=GRID, width=UP)
    text(X(v), bottom + 16, f"{v}%", 16, SOFT, "mm")
y = top
for x in lines:
    m = y + tall[x[0]] / 2
    if x[0] == "head":
        text(20, m + 2, x[1], 18)
    if x[0] == "pair":
        text(LEFT - 20, m, x[1], 16, SOFT, "rm")
        mark(x[2], m - 9, x[4], False)
        mark(x[3], m + 9, x[4], True)
    if x[0] == "one":
        text(LEFT - 20, m, x[1], 16, SOFT, "rm")
        mark(x[2], m, x[3], True)
    y += tall[x[0]]
text(20, H - 24, "The microphone changes little, as long as whales do not get much fainter or much louder just after the wide gap.", 16, SOFT)
im.resize((W, H), Image.LANCZOS).quantize(128).save(HERE / "microphone.png", optimize=True)
print("drawn", W, "x", H)
