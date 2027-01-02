"""Sensitivity of the two all-coda turn rows to unusable S06 posture."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from first import ACT, verified_source
from all_calls import flags

DIVES = {"sw14_106b": (16754, 19904), "sw16_115a": (3329, 7168)}


def main(codas, folder):
    files, parent = verified_source(codas, folder)
    import after_review as ar

    L = parent.L
    tags = L.load(codas, [folder])
    assert {t["tag"] for t in tags} == set(files)
    print("listed dives with a tag in the sample:", *sorted(set(files) & DIVES.keys()))
    masks = {t["tag"]: flags(t, 11) for t in tags}
    for level, label in enumerate(("whole", "omit 115b and jumps", "also omit dives")):
        kept = []
        dropped = marks = 0
        for t in tags:
            name = t["tag"]
            risk, event, kind = t["acts"][ACT]
            s = np.arange(t["n"])
            skip = np.zeros_like(risk)
            if level:
                # Direction bins [s,s+1) and [s+10,s+11) must be on the same stay.
                skip[:] = name == "sw16_115b"
                for j in L.s06.jumps(name):
                    skip |= (s < j) & (j < s+11)
            if level == 2 and name in DIVES:
                a, b = DIVES[name]
                skip |= (s < b) & (s+11 > a)
            dropped += (risk & skip).sum()
            marks += (event & risk & skip).sum()
            # Preserve whole-frame thresholds and the preceding quiet rule.
            kept.append(dict(t, acts={ACT: (risk & ~skip, event & ~skip, kind)}))
        print(label, "removed risk seconds and marks before matching", dropped, marks)
        for row in ("full", "only after"):
            cells = ar.cells(kept, ACT, lambda t: masks[t["tag"]][0][row],
                             lambda t: masks[t["tag"]][1])
            result = L.show(L.ratio(cells))
            if not level:
                assert result.strip().startswith({"full": "3.90 (1.56 to 9.71)",
                                                  "only after": "1.91 (0.99 to 3.68)"}[row])
            print(row, result)
            print("  matched risk seconds and marks, exposed and reference",
                  *np.sum([r[1:] for r in cells], axis=0))


if __name__ == "__main__":
    main(*sys.argv[1:])
