"""What does delay selection force? Can one input pass full re-detection?"""
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
audit = runpy.run_path(str(HERE / "audit.py"))
source = HERE.parent / "stereo-spacing/score.py"
audit["verify"](source, "0d0534bda55c9dc3752f15ff05733baaa625a683ee9e08671a96dbb5332198dd")
original = runpy.run_path(str(source))
data = original["read"](Path(sys.argv[1]) / "SpermSurvey.wav")
units = list(audit["histories"](150))
table = audit["TABLE"].read_text().splitlines()[85:96]
assigned = {}
expected = set()
crossing = forced = outside = 0

for times, line in zip(units, table, strict=True):
    label = line[0]
    expected.add((label, times[0], *map(int, line.split()[3:8])))
    crossing += times[2] < times[3] < times[0]
    boxes = []
    for i, t in enumerate(times):
        band = label if i < 3 else ("H" if label == "L" else "L")
        if t in assigned and assigned[t] != band:
            raise ValueError("inconsistent labels")
        assigned[t] = band
        low, high = original["BANDS"][band]
        boxes.append((t, low-2, high+2))
    forced += audit["fit"](boxes) == "reject"
    _, _, measured = audit["check"](data, times, "real")
    outside += any(l < a or h > b for (_, l, h), (_, a, b) in zip(measured, boxes))

print("histories", len(expected), "interleaved", crossing,
      "band-only rejects", forced, "with out-of-band alternatives", outside)
offset = 150*48000
raw = data[offset:358*48000]
copy = raw.copy()
copy[:, 1] = raw[:, 0]
for mode in ("original", "synchronous", "switched"):
    if mode == "switched":
        for t, label in assigned.items():
            delay = 64 if label == "L" else 24
            i = t-offset
            copy[i-180:i+180, 1] = raw[i-180+delay:i+180+delay, 0]
    print(mode)
    tracks = original["detect"](raw if mode == "original" else copy, .70)
    found = {(t+offset, k) for k, marks in tracks.items() for t, _ in marks}
    events = original["events"](tracks, 150, 358)
    issued = {(*row[:2], *row[3:8]) for row in events}
    print("centres matched", len(found & set(assigned.items())), "of", len(assigned),
          "histories matched", len(issued & expected), "missing", len(expected-issued),
          "extra", len(issued-expected))
