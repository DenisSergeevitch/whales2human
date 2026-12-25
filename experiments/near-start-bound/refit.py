"""Post hoc, reuse the original answer-only world, changing the input rows."""
import csv
import hashlib
import importlib.util
import multiprocessing as mp
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


src = HERE.parent / "answer-or-together" / "score.py"
assert hashlib.sha256(src.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == (
    "a79ed6b7695f9af1edd47a285ec242ba05463ebeac0ca2feb8c55105ae7f1831")
old = module("answer_only", src)
audit = module("near_bound", HERE / "run.py")


def rebuild(streams, voices, chosen, omit):
    replacements = {}
    skip = set()
    for r in chosen:
        w, = r.partners
        assert w not in replacements
        replacements[w] = sorted(w.clicks + r.other.clicks)
        skip.add(r.other)
    data = {}
    for tag in audit.TAGS:
        if omit and tag == "061b":
            continue
        rows = []
        for c in streams[tag]:
            if c in skip:
                continue
            marks = replacements.get(c, c.clicks)
            gaps = [y-x for x, y in zip(marks, marks[1:])]
            role = "w" if c.own else "o"+voices[c.line]
            n = len(marks) if c in replacements else c.n
            rows.append(old.Coda("sw"+tag, role, marks[0], marks[-1],
                                 gaps[0] if gaps else 0., n, gaps, marks, None))
        screened, _ = old.screen(rows)
        data["sw"+tag] = old.clusters(screened)
    return data


def main(root, processes, stereo_only):
    _, streams = audit.archive(root)
    with (root / audit.FILE).open(encoding="utf-8-sig") as h:
        voices = {i: r["Whale"] for i, r in enumerate(csv.DictReader(h), 2)}
    rows = audit.score(audit.select(streams))
    all_cuts = sorted(audit.minimum(rows)[0], key=lambda r: (round(r.e, 10), r.other.line))
    earlier = [r for r in all_cuts if r.partners[0].t <= r.other.t]
    cases = [("original", [], False), ("merge-all", all_cuts, False),
             ("merge-wearer-first", earlier, False), ("omit-original", [], True),
             ("omit-merge", all_cuts, True), ("merge-56", all_cuts[:56], False)]
    if stereo_only:
        # Additional protections found by run.py. Linked by physical S19A line.
        extra = {10, 20, 31, 33, 94, 117, 142, 172, 183}
        spare = [r for r in all_cuts if r.other.line not in extra]
        assert len(spare) == 61
        assert [r.other.line for r in spare[:5]] == [383, 1941, 2246, 2251, 3112]
        cases = [(f"keep-stereo-plus-{k}", spare[k:], False) for k in [0, 5, 7]]
    for name, cuts, omit in cases:
        data = rebuild(streams, voices, cuts, omit)
        old.CTX[name] = old.prepare(data)
        obs, expected, ratios = old.score(old.real_sets(data), old.L0)
        size = sum(len(seq) for sets in data.values() for seq, _, _ in sets)
        print(name, "codas", size, "pairs", obs, "expected",
              *(f"{x:.6f}" for x in expected), "ratios", *(f"{x:.6f}" for x in ratios), flush=True)
        with mp.get_context("fork").Pool(processes) as pool:
            _, ok, xs, p = old.compare(pool, "primary", name, ratios, size)
        print(name, "fit", ok, "at least observed", sum(x >= ratios[0] for x in xs),
              "of", len(xs), flush=True)
        if name == "original":
            assert ok and size == 2559 and obs == [116, 181, 192]
            assert round(old.pct(xs, .975), 2) == 1.33 and p == 1/1001


if __name__ == "__main__":
    main(Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 2, "--stereo" in sys.argv)
