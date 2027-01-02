"""Cross-check three other joins in the published reports. Needs the pinned Git objects."""
import re
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parent
pins = dict(re.findall(r'\[#(\d+)\].*?/tree/([a-f0-9]{40})', (here/'views.md').read_text()))


def read(number, path):
    return subprocess.check_output(['git', 'show', pins[str(number)] + ':' + path],
                                   text=True, cwd=here)


a = read(3692, 'experiments/departure-order/output.txt')
b = read(3713, 'experiments/two-start-clocks/output.txt')
openings = re.findall(
        r'^(\d{3})(\w) to \d{3}(\w): .*?pair (\d+)/(\d+)\nclick 1 nominal ([\d.]+)', b, re.M)
assert len(openings) == 2
for tag, suffix, other, ordinal, count, gap in openings:
    pairs = re.findall(r'^(\d\d) (' + tag + r'[a-z]>[a-z]) ', a, re.M)
    row, pair = pairs[int(ordinal)-1]
    assert len(pairs) == int(count) and pair == tag + suffix + '>' + other
    assert re.search('^' + row + ' ' + re.escape(gap) + ' ', a, re.M)
    print('opening', row, pair, gap)


def anchors(path):
    return re.findall(r'^\| (\d+/\d+) \| (\d+) \| ([ab]) \|', path, re.M)


vertical = anchors(read(3693, 'theories/failed/which-side.md'))
horizontal = anchors(read(3715, 'theories/current/inward-heading.md'))
assert len(set(vertical)) == 9 and vertical == horizontal
print('091', *[a for a, block, caller in vertical])

parent = read(3700, 'experiments/track-at-issue/results.txt')
verified = set()
all_rows = 0
for row in parent.splitlines():
    if re.match(r'^(continuing|new) \d{8}T', row):
        all_rows += 1
        if 'unverified' not in row:
            kind, file, group, species, minute, tracks = row.split()[:6]
            verified.add((group, file, minute, tracks, kind))
scheduled = set()
for line in read(3719, 'experiments/early-neighbour/plan.md').splitlines():
    if line.startswith('| 20'):
        group, new, continuing = line.strip('| ').split(' | ')
        for kind, field in [('new', new), ('continuing', continuing)]:
            for file, minute, tracks in re.findall(r'(\d{8}T\d{6}Z) (\d+) (\d+/\d+)', field):
                scheduled.add((group, file, minute, tracks, kind))
assert scheduled == verified and len(verified) == 18, scheduled ^ verified
print('BLE total shared files blocks', all_rows, len(verified),
      len({r[1] for r in verified}), len({r[0] for r in verified}))
