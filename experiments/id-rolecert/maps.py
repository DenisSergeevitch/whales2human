"""Return one raw sum for every coherent role map without exporting rows."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from pathlib import Path
import runpy


def load(table, last=False):
    root = Path(__file__).resolve().parents[2]
    engine = runpy.run_path(str(root/'experiments/role-envelope/check.py'))
    with redirect_stdout(None):
        events, ticks, panel, parent, k = engine['prepare'](
            table, root/'tools/coda-pairs.csv', root/'experiments/partner-history/check.py')
    scenes = defaultdict(list)
    for e in events:
        scenes[e.day, e.tag, e.scene].append(e)
    results = []
    for (day, tag, name), scene in scenes.items():
        cases = [a for a in panel if (a.row.tag, a.row.scene) == (tag, name)]
        if not cases:
            continue
        counts = Counter(a.row.label for a in panel if a.row.day != day)
        base = {a.row.line: parent['gains'](a, counts, k)[1] for a in cases}
        pairs, _ = engine['choose'](scene, ticks, .001)
        selected = pairs[-12:] if last else pairs[:12]
        n, values = engine['sweep'](scene, selected, base, counts, k, per_map=True)
        results.append((day, n, values))
    assert sum(len(v) for _, _, v in results) == 4804
    assert sum(len(v).bit_length()-1 for _, _, v in results) == 65
    if not last:
        assert sum(n for _, n, _ in results) == 1209
    return results
