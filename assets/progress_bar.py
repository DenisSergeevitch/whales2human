#!/usr/bin/env python3
"""Draw the README translation progress bar from assets/progress.json.

Standard library only. From the repository root:

    python3 -I assets/progress_bar.py

It writes assets/translation-progress.png and rewrites the two generated
blocks in README.md (the cover and the stage table). Edit progress.json,
never the image or those blocks. AGENTS.md says when a level may change.

{retired} in a note or status becomes the number of rows in the failed
theories table, rounded down to the nearest ten.
"""
import json
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = HERE / "progress.json"
PNG = HERE / "translation-progress.png"
README = ROOT / "README.md"
FAILED = ROOT / "theories" / "failed" / "README.md"

SCALE = 4            # one drawn pixel becomes SCALE x SCALE image pixels
W, H = 438, 228      # drawn size; the image is 1752 x 912
CHECKS = 4           # checks per stage

PALETTE = [
    (10, 15, 44),     # 0 deep water
    (13, 21, 58),     # 1
    (16, 28, 74),     # 2
    (21, 37, 92),     # 3 water near the surface
    (38, 58, 122),    # 4 specks
    (52, 74, 146),    # 5 frames and rules
    (19, 28, 68),     # 6 empty cell
    (53, 212, 196),   # 7 passed check
    (180, 255, 241),  # 8 passed check, highlight
    (26, 140, 140),   # 9 passed check, shadow
    (226, 234, 255),  # 10 text
    (130, 150, 200),  # 11 quiet text
    (255, 210, 74),   # 12 where we are
    (112, 144, 180),  # 13 whale
    (172, 199, 226),  # 14 whale, lit from above
    (68, 94, 136),    # 15 whale, shadow
]
DEEP, WATER1, WATER2, WATER3, SPECK, FRAME, EMPTY, LIT, LIT_HI, LIT_LO, \
    TEXT, QUIET, HERE_COLOR, WHALE, WHALE_HI, WHALE_LO = range(len(PALETTE))

# 5 x 7 capitals. Narrow glyphs keep their own width.
GLYPHS = {
    "A": ".XXX.|X...X|X...X|XXXXX|X...X|X...X|X...X",
    "B": "XXXX.|X...X|X...X|XXXX.|X...X|X...X|XXXX.",
    "C": ".XXX.|X...X|X....|X....|X....|X...X|.XXX.",
    "D": "XXXX.|X...X|X...X|X...X|X...X|X...X|XXXX.",
    "E": "XXXXX|X....|X....|XXXX.|X....|X....|XXXXX",
    "F": "XXXXX|X....|X....|XXXX.|X....|X....|X....",
    "G": ".XXX.|X...X|X....|X.XXX|X...X|X...X|.XXX.",
    "H": "X...X|X...X|X...X|XXXXX|X...X|X...X|X...X",
    "I": "XXX|.X.|.X.|.X.|.X.|.X.|XXX",
    "J": "..XXX|...X.|...X.|...X.|...X.|X..X.|.XX..",
    "K": "X...X|X..X.|X.X..|XX...|X.X..|X..X.|X...X",
    "L": "X....|X....|X....|X....|X....|X....|XXXXX",
    "M": "X...X|XX.XX|X.X.X|X.X.X|X...X|X...X|X...X",
    "N": "X...X|XX..X|X.X.X|X..XX|X...X|X...X|X...X",
    "O": ".XXX.|X...X|X...X|X...X|X...X|X...X|.XXX.",
    "P": "XXXX.|X...X|X...X|XXXX.|X....|X....|X....",
    "Q": ".XXX.|X...X|X...X|X...X|X.X.X|X..X.|.XX.X",
    "R": "XXXX.|X...X|X...X|XXXX.|X.X..|X..X.|X...X",
    "S": ".XXXX|X....|X....|.XXX.|....X|....X|XXXX.",
    "T": "XXXXX|..X..|..X..|..X..|..X..|..X..|..X..",
    "U": "X...X|X...X|X...X|X...X|X...X|X...X|.XXX.",
    "V": "X...X|X...X|X...X|X...X|X...X|.X.X.|..X..",
    "W": "X...X|X...X|X...X|X.X.X|X.X.X|XX.XX|X...X",
    "X": "X...X|X...X|.X.X.|..X..|.X.X.|X...X|X...X",
    "Y": "X...X|X...X|.X.X.|..X..|..X..|..X..|..X..",
    "Z": "XXXXX|....X|...X.|..X..|.X...|X....|XXXXX",
    "0": ".XXX.|X...X|X..XX|X.X.X|XX..X|X...X|.XXX.",
    "1": ".X.|XX.|.X.|.X.|.X.|.X.|XXX",
    "2": ".XXX.|X...X|....X|...X.|..X..|.X...|XXXXX",
    "3": ".XXX.|X...X|....X|..XX.|....X|X...X|.XXX.",
    "4": "...X.|..XX.|.X.X.|X..X.|XXXXX|...X.|...X.",
    "5": "XXXXX|X....|XXXX.|....X|....X|X...X|.XXX.",
    "6": "..XX.|.X...|X....|XXXX.|X...X|X...X|.XXX.",
    "7": "XXXXX|....X|...X.|..X..|.X...|.X...|.X...",
    "8": ".XXX.|X...X|X...X|.XXX.|X...X|X...X|.XXX.",
    "9": ".XXX.|X...X|X...X|.XXXX|....X|...X.|.XX..",
    " ": "...|...|...|...|...|...|...",
    ".": "..|..|..|..|..|XX|XX",
    ",": "..|..|..|..|..|.X|X.",
    ":": "..|XX|XX|..|XX|XX|..",
    "'": "X|X|.|.|.|.|.",
    "!": "X|X|X|X|X|.|X",
    "?": ".XXX.|X...X|....X|...X.|..X..|.....|..X..",
    "/": "....X|....X|...X.|..X..|.X...|X....|X....",
    "-": "....|....|....|XXXX|....|....|....",
    "+": ".....|..X..|..X..|XXXXX|..X..|..X..|.....",
    "=": ".....|.....|XXXXX|.....|XXXXX|.....|.....",
    "%": "XX..X|XX.X.|...X.|..X..|.X...|.X.XX|X..XX",
    "(": "..X|.X.|X..|X..|X..|.X.|..X",
    ")": "X..|.X.|..X|..X|..X|.X.|X..",
}
GLYPHS = {char: rows.split("|") for char, rows in GLYPHS.items()}

# A sperm whale facing right: blunt head, thin lower jaw, low hump, flukes.
# . water  o body  h lit from above  s shadow  j jaw  e eye  w glint
WHALE_ART = """
.......................................................hhhhhhhhhhhhhhhhhhhhhhhhhss....
.hho..............................hhh............hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh..
.hhooo..........................hhhhhhh.hhhhhhhhhhhhhhhooooooooooooooooooooooooooohhh.
..hhoooo......................hhhhooohhhhhhhhhhhhoooooooooooooooooooooooooooooooooooh.
...hhooooo..................hhhhooooooohoooooooooooooooooooooooooooooooooooooooooooooh
.....hhooooo.............hhhhhoooooooooooooooooooooooooooooooooooooooooooooooooooooooh
......hhooooo........hhhhhhhoossssssssoooooooooooooooooooooooooooooooooooooooooooooooo
.......hhooooo.hhhhhhhhhhooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo
........oooooohhhhhhhooooooooooooooooooossssssssoooooooooooooooooooooooooooooooooooooo
........oooooohooooooooossssssssssoooooooooooooooooooooooooooooooooooooooooooooooooooo
........oooooosssssoooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooos
........oooooossssssssoooooooooooosssssssssoooooooooooooooewooooooooooooooooooooooooos
.......ssooooossssssssssssooooooooooooooooooooooooooooooooeeooooooooooooooooooooooooss
......ssooooo......sssssssssssssoooooooooooooooooooooooooooooooooooooooooooooooooosss.
.....ssooooo..........ssssssssssssoooooooooooooooooooooooosssssssssssssssssssssssssss.
...ssooooo................sssssssssssssssooooooossssssooosssssssssssssssssssssssssss..
..ssoooo.....................ssssssssssssssssssssssssossssssssssssssssssssssssssss....
.ssooo............................ssssssssssssssssssosssss..jjjjjjjjjjjjjjjjjjjj......
.sso.....................................sssssssssossssss.....jjjjjjjjjjjjjjjj........
............................................sssss.....................................
............................................sss.......................................
"""
WHALE_COLORS = {"o": WHALE, "h": WHALE_HI, "s": WHALE_LO, "j": TEXT, "e": DEEP, "w": TEXT}


class Canvas:
    def __init__(self, width, height):
        self.width, self.height = width, height
        self.rows = [[DEEP] * width for _ in range(height)]

    def dot(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.rows[y][x] = color

    def box(self, x, y, width, height, color):
        for row in range(y, y + height):
            for column in range(x, x + width):
                self.dot(column, row, color)

    def outline(self, x, y, width, height, color):
        self.box(x, y, width, 1, color)
        self.box(x, y + height - 1, width, 1, color)
        self.box(x, y, 1, height, color)
        self.box(x + width - 1, y, 1, height, color)

    def art(self, x, y, picture, colors):
        for dy, line in enumerate(picture.strip("\n").split("\n")):
            for dx, mark in enumerate(line):
                if mark in colors:
                    self.dot(x + dx, y + dy, colors[mark])

    def text(self, x, y, words, color, size=1):
        for char in words:
            rows = glyph(char)
            for dy, line in enumerate(rows):
                for dx, mark in enumerate(line):
                    if mark == "X":
                        self.box(x + dx * size, y + dy * size, size, size, color)
            x += (len(rows[0]) + 1) * size
        return x


def glyph(char):
    if char not in GLYPHS:
        sys.exit(f"progress_bar.py has no glyph for {char!r}. Use capitals, digits and . , : ' ! ? / - + = % ( )")
    return GLYPHS[char]


def text_width(words, size=1):
    return sum(len(glyph(char)[0]) + 1 for char in words) * size - size


def load():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    stages = data["stages"]
    if len(data["checks"]) != CHECKS:
        sys.exit(f"progress.json must define exactly {CHECKS} checks.")
    for stage in stages:
        if stage["level"] not in range(CHECKS + 1):
            sys.exit(f"{stage['name']}: level must be a whole number from 0 to {CHECKS}.")
    if data["frontier"] not in [stage["name"] for stage in stages]:
        sys.exit("frontier must name one of the stages.")
    rows = sum(line.startswith("| [") for line in FAILED.read_text(encoding="utf-8").splitlines())
    for stage in stages:
        for field in ("note", "status"):
            stage[field] = stage[field].replace("{retired}", str(rows // 10 * 10))
    passed = sum(stage["level"] for stage in stages)
    total = CHECKS * len(stages)
    data["passed"], data["total"] = passed, total
    data["percent"] = round(100 * passed / total)
    return data


def fits(words, room, what):
    if text_width(words) > room:
        sys.exit(f"{what} is {text_width(words)} pixels wide and only {room} fit: {words!r}")


def water(canvas):
    bands = [(0, WATER3), (34, WATER2), (96, WATER1), (170, DEEP)]
    for y in range(canvas.height):
        color = [shade for start, shade in bands if y >= start][-1]
        canvas.box(0, y, canvas.width, 1, color)
    for (start, shade), (_, above) in zip(bands[1:], bands):
        for x in range(canvas.width):       # two dithered rows soften each edge
            if x % 2 == 0:
                canvas.dot(x, start, above)
            if x % 4 == 1:
                canvas.dot(x, start + 1, above)
            if x % 4 == 3:
                canvas.dot(x, start - 1, shade)


def specks(canvas):
    """Scatter drifting particles where nothing else was drawn."""
    calm = {DEEP, WATER1, WATER2, WATER3}
    state = 20261221
    placed = 0
    while placed < 70:
        state = (state * 1103515245 + 12345) % 2 ** 31
        x = state % canvas.width
        state = (state * 1103515245 + 12345) % 2 ** 31
        y = state % canvas.height
        nearby = [canvas.rows[row][column]
                  for row in range(max(0, y - 4), min(canvas.height, y + 5))
                  for column in range(max(0, x - 4), min(canvas.width, x + 5))]
        if all(color in calm for color in nearby):
            canvas.dot(x, y, SPECK)
            placed += 1


def draw(data):
    canvas = Canvas(W, H)
    water(canvas)
    stages = data["stages"]
    left, right = 14, W - 14

    # The whale and one coda: five clicks in a 1 + 1 + 3 rhythm.
    canvas.art(left, 9, WHALE_ART, WHALE_COLORS)
    clicks_x = left + len(WHALE_ART.strip().split("\n")[0]) + 5
    for offset in (0, 8, 16, 19, 22):
        canvas.box(clicks_x + offset, 15, 1, 11, HERE_COLOR)

    title_x = clicks_x + 32
    canvas.text(title_x, 11, data["title"], TEXT, size=2)
    canvas.text(title_x, 31, data["subtitle"], LIT)

    percent = f"{data['percent']}%"
    canvas.text(right - text_width(percent, 4), 8, percent, HERE_COLOR, size=4)
    tally = f"{data['passed']} OF {data['total']} CHECKS"
    canvas.text(right - text_width(tally), 41, tally, QUIET)

    # The bar: one region per stage, one cell per check.
    region, gap, cell = 55, 4, 12
    bar_x = (W - (len(stages) * region + (len(stages) - 1) * gap)) // 2
    bar_y, bar_height = 63, 16
    for index, stage in enumerate(stages):
        x = bar_x + index * (region + gap)
        here = stage["name"] == data["frontier"]
        canvas.outline(x, bar_y, region, bar_height, HERE_COLOR if here else FRAME)
        for check in range(CHECKS):
            cell_x = x + 2 + check * (cell + 1)
            if check < stage["level"]:
                canvas.box(cell_x, bar_y + 2, cell, bar_height - 4, LIT)
                canvas.box(cell_x, bar_y + 2, cell, 1, LIT_HI)
                canvas.box(cell_x, bar_y + 3, 2, 1, LIT_HI)
                canvas.box(cell_x, bar_y + bar_height - 3, cell, 1, LIT_LO)
            else:
                canvas.box(cell_x, bar_y + 2, cell, bar_height - 4, EMPTY)
        if here:
            name_color = HERE_COLOR
        elif stage["level"] == CHECKS:
            name_color = LIT
        elif stage["level"]:
            name_color = TEXT
        else:
            name_color = QUIET
        stage["color"] = name_color
        number = str(index + 1)
        centre = x + region // 2
        fits(stage["name"], region, "A stage name")
        canvas.text(centre - text_width(number) // 2, bar_y - 10, number, HERE_COLOR if here else QUIET)
        canvas.text(centre - text_width(stage["name"]) // 2, bar_y + bar_height + 4, stage["name"], name_color)
        if here:
            for row in range(4):                        # an arrow pointing up at the stage
                canvas.box(centre - row, bar_y + bar_height + 13 + row, 2 * row + 1, 1, HERE_COLOR)
            note = data["frontier_note"]
            fits(note, right - left, "frontier_note")
            note_x = min(max(left, centre - text_width(note) // 2), right - text_width(note))
            canvas.text(note_x, bar_y + bar_height + 20, note, HERE_COLOR)

    # One line of evidence per stage.
    row_y, pitch = 117, 11
    note_x = left + 106
    for index, stage in enumerate(stages):
        y = row_y + index * pitch
        canvas.text(left, y, str(index + 1), QUIET)
        canvas.text(left + 10, y, stage["name"], stage["color"])
        for check in range(CHECKS):
            square_x = left + 72 + check * 7
            if check < stage["level"]:
                canvas.box(square_x, y + 1, 5, 5, LIT)
                canvas.box(square_x, y + 1, 5, 1, LIT_HI)
            else:
                canvas.box(square_x, y + 1, 5, 5, EMPTY)
                canvas.outline(square_x, y + 1, 5, 5, FRAME)
        fits(stage["note"], right - note_x, f"The note for {stage['name']}")
        canvas.text(note_x, y, stage["note"], TEXT if stage["level"] or stage["name"] == data["frontier"] else QUIET)

    rule_y = row_y + len(stages) * pitch + 1
    canvas.box(left, rule_y, right - left, 1, FRAME)
    key = "EACH STAGE NEEDS 4 CHECKS: " + ", ".join(check["name"].upper() for check in data["checks"])
    fits(key, right - left, "The key")
    canvas.text(left, rule_y + 6, key, QUIET)
    fits(data["goal"], right - left, "goal")
    canvas.text(left, rule_y + 17, data["goal"], HERE_COLOR)

    specks(canvas)
    return canvas


def write_png(canvas, path):
    raw = bytearray()
    for row in canvas.rows:
        line = bytes(color for color in row for _ in range(SCALE))
        for _ in range(SCALE):
            raw.append(0)
            raw += line

    def chunk(tag, body):
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))

    header = struct.pack(">IIBBBBB", canvas.width * SCALE, canvas.height * SCALE, 8, 3, 0, 0, 0)
    palette = b"".join(bytes(color) for color in PALETTE)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"PLTE", palette)
                     + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def cover_block(data):
    stages = data["stages"]
    names = ", ".join(f"{stage['name'].lower()} {stage['level']} of {CHECKS}" for stage in stages)
    alt = (f"Pixel-art progress bar with a sperm whale. Whale to human translation stands at "
           f"{data['percent']} percent: {data['passed']} of {data['total']} evidence checks passed. "
           f"Stages: {names}.")
    return "\n".join([
        '<p align="center">',
        f'  <img src="assets/{PNG.name}" width="876" alt="{alt}">',
        "</p>",
    ])


def table_block(data):
    stages = data["stages"]
    lines = [
        "<details>",
        f"<summary><strong>How far along is the translation?</strong> {data['passed']} of {data['total']} "
        f"checks passed, {data['percent']}%.</summary>",
        "",
        "| Stage | What it takes | Checks | Where it stands |",
        "| --- | --- | :---: | --- |",
    ]
    for index, stage in enumerate(stages):
        lines.append(f"| {index + 1} · {stage['name'].capitalize()} | {stage['goal']} | "
                     f"{stage['level']} / {CHECKS} | {stage['status']} |")
    checks = ", ".join(f"**{check['name']}** ({check['meaning']})" for check in data["checks"])
    lines += [
        "",
        f"Each stage needs four checks in order: {checks}. 100% means every stage is settled and we "
        "understand what the whales say. The bar is drawn from [assets/progress.json](assets/progress.json). "
        "[AGENTS.md](AGENTS.md#the-translation-progress-bar) says when it moves.",
        "",
        "</details>",
    ]
    return "\n".join(lines)


def refresh_readme(data):
    page = README.read_text(encoding="utf-8")
    for name, block in (("progress-cover", cover_block(data)), ("progress-table", table_block(data))):
        start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        if start not in page or end not in page:
            sys.exit(f"README.md is missing the {start} ... {end} markers.")
        before, rest = page.split(start, 1)
        _, after = rest.split(end, 1)
        page = f"{before}{start}\n{block}\n{end}{after}"
    README.write_text(page, encoding="utf-8")


def main():
    data = load()
    write_png(draw(data), PNG)
    refresh_readme(data)
    print(f"{data['passed']} of {data['total']} checks passed, {data['percent']}%. "
          f"Wrote assets/{PNG.name} and refreshed README.md.")


if __name__ == "__main__":
    main()
