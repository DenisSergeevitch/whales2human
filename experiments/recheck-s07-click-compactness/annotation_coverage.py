"""Post hoc S07 pairing feasibility using annotations and no waveform measurements."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import runpy
from statistics import median

scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def annotation_cases(codas):
    counts = Counter(nominal_marks=sum(c.count for c in codas))
    selected = scorer["select"](codas, scorer["annotated"](codas), counts, [])
    cases = []
    frame, rate, padding = (scorer[key] for key in ("frame", "FS", "PADDING"))
    for coda, k, clock, before, after in selected:
        start = .5 + coda.offsets[k]
        at, prior = frame(start), frame(.5 + coda.offsets[k-1])
        length = frame(1 + coda.duration)
        if min(at-3600, prior-600) < padding or at+3600 > length-padding:
            counts["edge"] += 1
            continue
        cases.append(dict(
            clip=coda.clip, rec=coda.rec, line=coda.line, ordinal=k+1,
            count=coda.count, orientation=int(before > after), gap_difference=abs(before-after),
            geometry=[clock, start, length/rate-start, math.log(before+after), math.log(abs(before-after))],
        ))
    return sorted(cases, key=lambda case: (case["line"], case["ordinal"])), counts


def maximum_pairs(cases, edges):
    clip_pairs = sorted({tuple(sorted((cases[i]["clip"], cases[j]["clip"]))) for _, i, j in edges})
    if not clip_pairs:
        return 0
    clips = {clip: i for i, clip in enumerate(sorted({clip for pair in clip_pairs for clip in pair}))}
    incidence = np.zeros((len(clips), len(clip_pairs)))
    for column, (a, b) in enumerate(clip_pairs):
        incidence[[clips[a], clips[b]], column] = 1
    n = len(clip_pairs)
    optimum = milp(-np.ones(n), integrality=np.ones(n), bounds=Bounds(0, 1),
                   constraints=LinearConstraint(incidence, 0, 1), options={"mip_rel_gap": 0})
    if not optimum.success:
        raise RuntimeError(optimum.message)
    return round(-optimum.fun)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag_csv", type=Path)
    args = parser.parse_args()
    expected = next(digest for name, digest in scorer["source_manifest"]().items()
                    if name.startswith("S19A/"))
    if hashlib.sha256(args.retag_csv.read_bytes()).hexdigest() != expected:
        raise ValueError("S19A checksum mismatch")
    cases, counts = annotation_cases(scorer["read_codas"](args.retag_csv))
    edges = scorer["match_edges"](cases, use_audio=False)
    pairs = scorer["choose"](cases, edges)
    print(json.dumps(dict(
        counts=dict(counts), candidates=len(cases), geometric_edges=len(edges),
        greedy_pairs=len(pairs), greedy_sections=len({cases[i]["rec"] for i, _ in pairs}),
        maximum_pairs=maximum_pairs(cases, edges),
        candidate_median_gap_difference_ms=1000 * median(case["gap_difference"] for case in cases),
        greedy_mark_median_gap_difference_ms=1000 * median(
            cases[index]["gap_difference"] for pair in pairs for index in pair),
    ), indent=2))


if __name__ == "__main__":
    main()
