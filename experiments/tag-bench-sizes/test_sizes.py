"""Made-up checks for the encounter draw, the ladder and the seed table.

No extract. plant.txt is not read. The cases are the ones fixed in
experiments/tag-bench-sizes/plan.md.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import sizes  # noqa: E402
import numpy as np  # noqa: E402
import tag_onset_bench as tb  # noqa: E402


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def check_raises(name, fn):
    try:
        fn()
    except ValueError:
        print(f"ok {name}")
        return
    raise SystemExit(f"FAIL {name}: no ValueError")


def _overlap(a, b):
    return not (a[1] < b[0] or b[1] < a[0])


def _spec(seed, world, size, how=None, share=None, exposure=False):
    return {
        "seed": seed,
        "world": world,
        "size": size,
        "cue": "buzz",
        "how": how,
        "share": share,
        "exposure": exposure,
    }


def _same_rows(got, want):
    if len(got) != len(want):
        return f"length {len(got)} != {len(want)}"
    for i, (a, b) in enumerate(zip(got, want)):
        if a.name != b.name:
            return f"row {i} listener {a.name} != {b.name}"
        if a.stranger != b.stranger:
            return f"row {i} stranger {a.stranger} != {b.stranger}"
        if a.cue_kind != b.cue_kind:
            return f"row {i} cue kind {a.cue_kind} != {b.cue_kind}"
        if not np.array_equal(a.cues, b.cues):
            return f"row {i} cues differ"
        if not np.array_equal(a.buzz, b.buzz):
            return f"row {i} buzz differs"
        if not np.array_equal(a.click, b.click):
            return f"row {i} click differs"
        if len(a.alt_cues) != len(b.alt_cues):
            return f"row {i} alt length {len(a.alt_cues)} != {len(b.alt_cues)}"
        for j, (left, right) in enumerate(zip(a.alt_cues, b.alt_cues)):
            if left is not right:
                return f"row {i} alt {j} is not the same cue list"
        if a.alt_mean is not b.alt_mean:
            return f"row {i} alt_mean is not the same object"
        if a.alt_mean is None and a.buzz is b.buzz:
            return f"row {i} planted buzz is one object"
    return None


def _fake_data():
    """29 made-up tags. Cues sit inside the window, and a buzz start sits after each."""
    n = 29
    length = 1000
    buzz = np.zeros(length)
    buzz[181:901] = 1.0
    click = np.zeros(length)
    click[500] = 1.0
    hunts = [(0.0, 999.0)]
    names = [f"t{i:02d}" for i in range(n)]
    tags = {}
    for name in names:
        tags[name] = tb.Tag(name, 0, buzz.copy(), click.copy(), hunts, 0.0)
    prefix_buzz = np.zeros(length)
    prefix_buzz[181:901] = 2.0
    prefix = {names[0]: tb.Tag(names[0], 0, prefix_buzz, click.copy(), hunts, 0.0)}
    pool = {name: [other for other in names if other != name] for name in names}
    cache = {}
    means = {}
    for i, listener in enumerate(names):
        for j, stranger in enumerate(pool[listener]):
            for w_i, world in enumerate(("W0", "W1")):
                for exposure in (False, True):
                    start = 180 + ((i * 5 + j + w_i * 3 + int(exposure)) % 30)
                    cues = np.arange(start, start + 200, 40, dtype=np.int64)
                    cache[(listener, stranger, world, "buzz", exposure)] = cues
        for world in ("W0", "W1"):
            for exposure in (False, True):
                lists = [
                    cache[(listener, other, world, "buzz", exposure)] for other in pool[listener]
                ]
                means[(listener, world, "buzz", exposure)] = {
                    "buzz": np.array([float(len(cues)) for cues in lists]),
                    "click": np.zeros(len(lists)),
                }
    return {
        "encounters": [(float(i), name, [name]) for i, name in enumerate(names)],
        "pool": pool,
        "tags": tags,
        "prefix": prefix,
        "cache": cache,
        "means": means,
    }


def _ladder(nominals, nulls, extra=None):
    rows = []
    for size, nominal, null in zip(sizes.LADDER_SIZES, nominals, nulls):
        rows.append(
            {
                "size": size,
                "nominal_k": nominal,
                "nominal_n": 1000,
                "null_k": null,
                "null_n": 2000,
            }
        )
    if extra is not None:
        rows.append(extra)
    return rows


def _null_result(world, size, hits):
    cell = {
        "world": world,
        "size": size,
        "share": None,
        "how": None,
        "base": 0,
        "count": 2000,
        "n_sets": 200,
    }
    result = sizes.CellResult(cell)
    for comp in sizes.COMPS:
        k = hits if isinstance(hits, int) else hits[comp]
        result.p[comp] = [0.04] * k + [0.5] * (2000 - k)
    return result


def _plant_result(share, world, size, ps):
    cell = {
        "world": world,
        "size": size,
        "share": share,
        "how": "silence",
        "base": 0,
        "count": 1000,
        "n_sets": 200,
    }
    result = sizes.CellResult(cell)
    for comp in sizes.COMPS:
        result.p[comp] = list(ps)
    return result


# The plan's seed table, written out. Not computed from the formula.
EXPECTED_NULL = (
    ("W0", 7, 0, 1999),
    ("W0", 29, 2000, 3999),
    ("W1", 7, 4000, 5999),
    ("W1", 29, 6000, 7999),
    ("W0", 10, 200000, 201999),
    ("W0", 14, 202000, 203999),
    ("W0", 20, 204000, 205999),
    ("W0", "29r", 206000, 207999),
    ("W1", 10, 208000, 209999),
    ("W1", 14, 210000, 211999),
    ("W1", 20, 212000, 213999),
    ("W1", "29r", 214000, 215999),
)
EXPECTED_PLANT = (
    (0.1, "W0", 7, 220000),
    (0.1, "W0", 10, 221000),
    (0.1, "W0", 14, 222000),
    (0.1, "W0", 20, 223000),
    (0.1, "W0", 29, 224000),
    (0.1, "W0", "29r", 225000),
    (0.1, "W1", 7, 226000),
    (0.1, "W1", 10, 227000),
    (0.1, "W1", 14, 228000),
    (0.1, "W1", 20, 229000),
    (0.1, "W1", 29, 230000),
    (0.1, "W1", "29r", 231000),
    (0.2, "W0", 7, 100000),
    (0.2, "W0", 10, 233000),
    (0.2, "W0", 14, 234000),
    (0.2, "W0", 20, 235000),
    (0.2, "W0", 29, 102000),
    (0.2, "W0", "29r", 237000),
    (0.2, "W1", 7, 104000),
    (0.2, "W1", 10, 239000),
    (0.2, "W1", 14, 240000),
    (0.2, "W1", 20, 241000),
    (0.2, "W1", 29, 106000),
    (0.2, "W1", "29r", 243000),
    (0.5, "W0", 7, 108000),
    (0.5, "W0", 10, 245000),
    (0.5, "W0", 14, 246000),
    (0.5, "W0", 20, 247000),
    (0.5, "W0", 29, 110000),
    (0.5, "W0", "29r", 249000),
    (0.5, "W1", 7, 112000),
    (0.5, "W1", 10, 251000),
    (0.5, "W1", 14, 252000),
    (0.5, "W1", 20, 253000),
    (0.5, "W1", 29, 114000),
    (0.5, "W1", "29r", 255000),
)
UNUSED_BASES = (232000, 236000, 238000, 242000, 244000, 248000, 250000, 254000)

# T-5605 study seeds, from its plan. T-5632 and T-5645 use these and add no others,
# apart from four PCG64 seeds that are not study seeds. random.Random(0) builds the
# bootstrap lists. It is not a study seed, and it does not block study seed 0.
EARLIER = [(2000 * i, 2000 * i + 1999) for i in range(14)]
EARLIER += [(100000 + 2000 * c, 100000 + 2000 * c + 999) for c in range(16)]
PCG_SEEDS = (71007, 71029, 72007, 72029)

PUBLISHED_TEXT = """tag-bench-plants plants
CELL world=W0 size=7 gap=none how=silence share=0.2 studies=1000 sets=200 seeds=100000-100999 cues=1233.7
Tn null 10/2000   0.50% Wilson z=1.96  0.2712- 0.9200 holds nominal05 100/1000  10.00% nominal10 200/1000  20.00% honest 90/1000   9.00% cut=0.039801 Wilson z=1.96  7.0000-11.0000 Wilson z=3.29  6.0000-12.0000
In null 11/2000   0.55% Wilson z=1.96  0.3000- 1.0000 too-generous nominal05 101/1000  10.10% not-a-power nominal10 201/1000  20.10% honest=missing
CELL world=W0 size=7 gap=240 how=silence share=0.2 studies=1000 sets=200 seeds=100000-100999 cues=197.2
Tn null 99/2000   4.95% Wilson z=1.96  4.0000- 6.0000 holds nominal05 999/1000  99.90% nominal10 999/1000  99.90% honest 1/1000   0.10% cut=0.010000 Wilson z=1.96  0.0000-1.0000
CELL world=W0 size=7 gap=none how=silence share=0.5 studies=1000 sets=200 seeds=108000-108999 cues=1224.4
Tn null 10/2000   0.50% Wilson z=1.96  0.2712- 0.9200 holds nominal05 400/1000  40.00% nominal10 500/1000  50.00% honest 390/1000  39.00% cut=0.039801 Wilson z=1.96 30.0000-40.0000
"""


def _draw_matches_picks():
    for seed in (0, 1, 17, 100000):
        ours = tb.generator(seed, 0)
        bench = tb.generator(seed, 0)
        got = sizes.draw_encounters(ours, 29, 7)
        want = tb._picks(bench, 29, 7)
        if got != want:
            raise SystemExit(f"FAIL draw size 7 seed {seed}: got {got!r}, want {want!r}")
        nxt = int(ours.integers(0, 10**9))
        if nxt != int(bench.integers(0, 10**9)):
            raise SystemExit(f"FAIL draw size 7 next integer seed {seed}: {nxt}")
    print("ok draw size 7 equals _picks")


def _draw_size_29():
    for seed in (0, 1, 17, 100000):
        fresh = tb.generator(seed, 0)
        first = int(fresh.integers(0, 10**9))
        ours = tb.generator(seed, 0)
        bench = tb.generator(seed, 0)
        got = sizes.draw_encounters(ours, 29, 29)
        want = tb._picks(bench, 29, 29)
        if got != list(range(29)) or got != want:
            raise SystemExit(f"FAIL draw size 29 seed {seed}: got {got!r}")
        if int(ours.integers(0, 10**9)) != first:
            raise SystemExit(f"FAIL draw size 29 advanced the generator seed {seed}")
        if int(bench.integers(0, 10**9)) != first:
            raise SystemExit(f"FAIL _picks at size 29 advanced the generator seed {seed}")
    print("ok draw size 29 is every index once")


def _draw_with_replacement(size, n):
    saw = False
    for seed in range(201):
        got = sizes.draw_encounters(tb.generator(seed, 0), 29, size)
        if len(got) != n or any(i < 0 or i >= 29 for i in got):
            raise SystemExit(f"FAIL draw size {size} seed {seed}: {got!r}")
        if len(set(got)) < len(got):
            saw = True
    check(f"draw size {size} keeps a repeat", saw, True)


def _reference_draw(rng, n_enc, size):
    """The plan's draw, written again here: one call, `size` indices, 29 for 29r."""
    return [int(i) for i in rng.integers(0, n_enc, size=29 if size == "29r" else size)]


def _draw_is_one_call():
    """At 10, 14, 20 and 29r: the plan's indices, and the stream left where one call leaves it."""
    for size in (10, 14, 20, "29r"):
        for seed in (0, 1, 17, 100000):
            ours = tb.generator(seed, 0)
            ref = tb.generator(seed, 0)
            got = sizes.draw_encounters(ours, 29, size)
            want = _reference_draw(ref, 29, size)
            if got != want:
                raise SystemExit(f"FAIL draw size {size} seed {seed}: {got!r} is not {want!r}")
            if int(ours.integers(0, 10**9)) != int(ref.integers(0, 10**9)):
                raise SystemExit(f"FAIL draw size {size} seed {seed} left the stream elsewhere")
    top = False
    for seed in range(201):
        if 28 in sizes.draw_encounters(tb.generator(seed, 0), 29, 10):
            top = True
    check("draw reaches the last encounter", top, True)
    print("ok draw at 10, 14, 20 and 29r is the plan's one call")


def _rows_equal_changed_bench(data):
    """The bench's own builder with only its draw replaced gives the same rows."""
    saved = tb._picks
    tb._picks = _reference_draw
    try:
        for world in ("W0", "W1"):
            for how, share in ((None, None), ("silence", 0.1), ("silence", 0.2)):
                for size in (10, 14, 20, "29r"):
                    for seed in (0, 1, 17):
                        spec = _spec(seed, world, size, how, share, False)
                        mismatch = _same_rows(sizes.build_study(data, spec), tb.build_study(data, spec))
                        if mismatch:
                            raise SystemExit(
                                f"FAIL rows {world} size {size} seed {seed} how {how}: {mismatch}"
                            )
    finally:
        tb._picks = saved
    print("ok rows at 10, 14, 20 and 29r equal build_study with the draw replaced")


def _bench_rejects():
    data = {"encounters": [None] * 29}
    for size in (10, 14, 20, "29r"):
        try:
            tb.build_study(data, {"seed": 0, "size": size})
        except ValueError:
            continue
        raise SystemExit(f"FAIL bench rejects size {size}: no ValueError")
    print("ok bench rejects sizes 10, 14, 20 and 29r")


def _rows_equal_bench(data, repeat_seed):
    planted_changed = False
    repeated = False
    seeds = (0, 1, 17, repeat_seed)
    for world in ("W0", "W1"):
        for how, share in ((None, None), ("silence", 0.2)):
            for size in (7, 29):
                for seed in seeds:
                    spec = _spec(seed, world, size, how, share, False)
                    got = sizes.build_study(data, spec)
                    want = tb.build_study(data, spec)
                    mismatch = _same_rows(got, want)
                    if mismatch:
                        raise SystemExit(
                            f"FAIL rows {world} size {size} seed {seed} how {how}: {mismatch}"
                        )
                    if how is None:
                        for row in got:
                            if row.buzz is not row.tag.buzz or row.alt_mean is None:
                                raise SystemExit(
                                    f"FAIL null row does not share the tag arrays, seed {seed}"
                                )
                    else:
                        for row in got:
                            if not np.array_equal(row.buzz, row.tag.buzz):
                                planted_changed = True
                    if size == 7 and seed == repeat_seed and how is None and world == "W0":
                        names = [row.name for row in got]
                        repeated = len(names) == 7 and len(set(names)) < 7
    if not planted_changed:
        raise SystemExit("FAIL planted rows never changed a buzz array")
    if not repeated:
        raise SystemExit(f"FAIL seed {repeat_seed} did not repeat an encounter in the rows")
    print("ok rows at 7 and 29 equal build_study")
    print("ok size 7 rows repeat an encounter")


def _row_counts(data):
    for size, n in ((10, 10), (14, 14), (20, 20), ("29r", 29)):
        rows = sizes.build_study(data, _spec(0, "W1", size, "silence", 0.1, False))
        if len(rows) != n:
            raise SystemExit(f"FAIL size {size} built {len(rows)} rows, want {n}")
        if any(row.cue_kind != "buzz" for row in rows):
            raise SystemExit(f"FAIL size {size} cue kind")
    print("ok rows at 10, 14, 20 and 29r have that many")


def _exposure(data):
    spec = _spec(0, "W1", 29, None, None, True)
    got = sizes.build_study(data, spec)
    want = tb.build_study(data, spec)
    mismatch = _same_rows(got, want)
    if mismatch:
        raise SystemExit(f"FAIL exposure rows: {mismatch}")
    if got[0].tag is not data["prefix"]["t00"] or want[0].tag is not data["prefix"]["t00"]:
        raise SystemExit("FAIL exposure did not use the prefix tag")
    if got[1].tag is not data["tags"]["t01"]:
        raise SystemExit("FAIL exposure replaced a listener that has no prefix")
    print("ok exposure uses the prefix tag")


def _repeat_seed():
    for seed in range(501):
        picks = sizes.draw_encounters(tb.generator(seed, 0), 29, 7)
        if len(set(picks)) < len(picks):
            return seed
    raise SystemExit("FAIL no size-7 repeat in seeds 0 through 500")


def _check_lines(name, fn, n, bad_end):
    ok, lines = fn()
    if len(lines) != n:
        raise SystemExit(f"FAIL {name}: {len(lines)} lines, want {n}")
    if ok:
        raise SystemExit(f"FAIL {name}: reported ok")
    if not any(line.endswith("FAIL") for line in lines):
        raise SystemExit(f"FAIL {name}: no FAIL line")
    if bad_end not in "\n".join(lines):
        raise SystemExit(f"FAIL {name}: missing {bad_end!r}")
    print(f"ok {name}")


def main():
    check("comparisons are Tn In Zt Mp Rf", sizes.COMPS, ("Tn", "In", "Zt", "Mp", "Rf"))
    check("ladder sizes", sizes.LADDER_SIZES, (7, 10, 14, 20, 29))

    _draw_matches_picks()
    _draw_size_29()
    _draw_with_replacement(10, 10)
    _draw_with_replacement(14, 14)
    _draw_with_replacement(20, 20)
    _draw_with_replacement("29r", 29)
    _draw_is_one_call()
    _bench_rejects()

    data = _fake_data()
    repeat_seed = _repeat_seed()
    _rows_equal_bench(data, repeat_seed)
    _row_counts(data)
    _rows_equal_changed_bench(data)
    _exposure(data)

    check(
        "100 of 2000 holds",
        tb._rate_word(100, 2000, 0.05)[2],
        "holds",
    )
    check(
        "200 of 2000 is too-generous",
        tb._rate_word(200, 2000, 0.05)[2],
        "too-generous",
    )
    check(
        "40 of 2000 is too-strict",
        tb._rate_word(40, 2000, 0.05)[2],
        "too-strict",
    )

    monotone = (
        "LADDER world=W0 share=0.2 Rf "
        "7=300/1000 usable not-enough "
        "10=500/1000 usable not-enough "
        "14=700/1000 usable not-enough "
        "20=800/1000 usable enough "
        "29=900/1000 usable enough "
        "order=in smallest=20"
    )
    check(
        "ladder in order smallest 20",
        sizes.ladder_line("W0", 0.2, _ladder((300, 500, 700, 800, 900), (100, 100, 100, 100, 100))),
        monotone,
    )
    out_of_order = (
        "LADDER world=W0 share=0.2 Rf "
        "7=300/1000 usable not-enough "
        "10=850/1000 usable enough "
        "14=700/1000 usable not-enough "
        "20=860/1000 usable enough "
        "29=900/1000 usable enough "
        "order=out smallest=10"
    )
    check(
        "ladder out of order smallest 10",
        sizes.ladder_line("W0", 0.2, _ladder((300, 850, 700, 860, 900), (100, 100, 100, 100, 100))),
        out_of_order,
    )
    too_generous = (
        "LADDER world=W0 share=0.2 Rf "
        "7=900/1000 not-usable not-enough "
        "10=920/1000 not-usable not-enough "
        "14=930/1000 usable enough "
        "20=940/1000 usable enough "
        "29=950/1000 usable enough "
        "order=in smallest=14"
    )
    check(
        "ladder too-generous smallest 14",
        sizes.ladder_line("W0", 0.2, _ladder((900, 920, 930, 940, 950), (200, 200, 100, 100, 100))),
        too_generous,
    )
    short = (
        "LADDER world=W0 share=0.2 Rf "
        "7=799/1000 usable not-enough "
        "10=799/1000 usable not-enough "
        "14=799/1000 usable not-enough "
        "20=799/1000 usable not-enough "
        "29=799/1000 usable not-enough "
        "order=in smallest=not-by-29"
    )
    check(
        "ladder 799 is not-by-29",
        sizes.ladder_line("W0", 0.2, _ladder((799, 799, 799, 799, 799), (100, 100, 100, 100, 100))),
        short,
    )
    ignored = _ladder(
        (100, 100, 100, 100, 100),
        (100, 100, 100, 100, 100),
        extra={
            "size": "29r",
            "nominal_k": 1000,
            "nominal_n": 1000,
            "null_k": 100,
            "null_n": 2000,
        },
    )
    ignored_line = sizes.ladder_line("W0", 0.2, ignored)
    if "29r" in ignored_line or not ignored_line.endswith("smallest=not-by-29"):
        raise SystemExit(f"FAIL ladder ignores 29r: {ignored_line}")
    print("ok ladder ignores 29r")
    strict = (
        "LADDER world=W0 share=0.2 Rf "
        "7=850/1000 usable enough "
        "10=850/1000 usable enough "
        "14=850/1000 usable enough "
        "20=850/1000 usable enough "
        "29=850/1000 usable enough "
        "order=in smallest=7"
    )
    check(
        "ladder too-strict is usable",
        sizes.ladder_line("W0", 0.2, _ladder((850, 850, 850, 850, 850), (40, 40, 40, 40, 40))),
        strict,
    )
    enough = (
        "LADDER world=W0 share=0.2 Rf "
        "7=800/1000 usable enough "
        "10=800/1000 usable enough "
        "14=800/1000 usable enough "
        "20=800/1000 usable enough "
        "29=800/1000 usable enough "
        "order=in smallest=7"
    )
    check(
        "ladder 800 is enough",
        sizes.ladder_line("W0", 0.2, _ladder((800, 800, 800, 800, 800), (100, 100, 100, 100, 100))),
        enough,
    )
    check_raises(
        "ladder rejects a stray size",
        lambda: sizes.ladder_line("W0", 0.2, _ladder((1, 1, 1, 1, 1), (100,) * 5) + [
            {"size": 8, "nominal_k": 1, "nominal_n": 1000, "null_k": 100, "null_n": 2000}
        ]),
    )
    check_raises(
        "ladder rejects a missing size",
        lambda: sizes.ladder_line("W0", 0.2, _ladder((1, 1, 1, 1, 1), (100,) * 5)[:4]),
    )
    bad_n = _ladder((800,) * 5, (100,) * 5)
    bad_n[0]["nominal_n"] = 999
    check_raises("ladder rejects a planted n other than 1000", lambda: sizes.ladder_line("W0", 0.2, bad_n))

    parsed = sizes.parse_published(PUBLISHED_TEXT)
    tn = parsed[("W0", 7, "0.2", "Tn")]
    check(
        "parser reads an honest line",
        (tn["null_k"], tn["k05"], tn["k10"], tn["honest_k"], tn["cut"]),
        (10, 100, 200, 90, "0.039801"),
    )
    inn = parsed[("W0", 7, "0.2", "In")]
    check(
        "parser reads honest=missing",
        (inn["null_k"], inn["k05"], inn["k10"], inn["honest_k"], inn["cut"]),
        (11, 101, 201, None, None),
    )
    stored_nulls = {row["null_k"] for row in parsed.values()}
    check("parser ignores a thinned cell", 99 in stored_nulls, False)
    check("parser keeps the other share", parsed[("W0", 7, "0.5", "Tn")]["k05"], 400)

    matched = [_null_result(world, size, 100) for world in ("W0", "W1") for size in (7, 29)]
    published = {}
    for world in ("W0", "W1"):
        for size in (7, 29):
            for share in ("0.2", "0.5"):
                for comp in sizes.COMPS:
                    published[(world, size, share, comp)] = {
                        "null_k": 100,
                        "null_n": 2000,
                        "k05": 0,
                        "n05": 1000,
                        "k10": 0,
                        "n10": 1000,
                        "honest_k": None,
                        "honest_n": None,
                        "cut": None,
                    }
    ok, lines = sizes.check_a(matched, published)
    check("check A passes twenty lines", (ok, len(lines), lines[0].endswith("PASS")), (True, 20, True))

    flipped = dict(published)
    flipped[("W0", 7, "0.2", "Tn")] = dict(published[("W0", 7, "0.2", "Tn")])
    flipped[("W0", 7, "0.5", "Tn")] = dict(published[("W0", 7, "0.5", "Tn")])
    flipped[("W0", 7, "0.2", "Tn")]["null_k"] = 101
    flipped[("W0", 7, "0.5", "Tn")]["null_k"] = 101
    _check_lines(
        "check A fails a flipped null",
        lambda: sizes.check_a(matched, flipped),
        20,
        "CHECK A world=W0 size=7 Tn null 100/2000 published=101/2000 FAIL",
    )
    split = dict(published)
    split[("W0", 7, "0.5", "Tn")] = dict(published[("W0", 7, "0.5", "Tn")], null_k=101)
    _check_lines(
        "check A fails a split null",
        lambda: sizes.check_a(matched, split),
        20,
        "CHECK A world=W0 size=7 Tn null 100/2000 published=split FAIL",
    )
    missing = dict(published)
    del missing[("W1", 29, "0.5", "Rf")]
    _check_lines(
        "check A fails a missing line",
        lambda: sizes.check_a(matched, missing),
        20,
        "CHECK A world=W1 size=29 Rf null 100/2000 published=missing FAIL",
    )

    # 100 null p-values at 0.04 is 5% exactly, so the cut is 0.04. 300 planted
    # p-values at 0.04 are the honest hits. 50 more at 0.08 are found at .10 only.
    plant_ps = [0.04] * 300 + [0.08] * 50 + [0.5] * 650
    nulls = [_null_result(world, size, 100) for world in ("W0", "W1") for size in (7, 29)]
    nulls[-1] = _null_result("W1", 29, {"Tn": 100, "In": 120, "Zt": 100, "Mp": 100, "Rf": 100})
    plants = []
    plant_published = {}
    for share in (0.2, 0.5):
        for world in ("W0", "W1"):
            for size in (7, 29):
                plants.append(_plant_result(share, world, size, plant_ps))
                for comp in sizes.COMPS:
                    if (world, size, comp) == ("W1", 29, "In"):
                        record = {
                            "k05": 300,
                            "n05": 1000,
                            "k10": 350,
                            "n10": 1000,
                            "honest_k": None,
                            "honest_n": None,
                            "cut": None,
                        }
                    else:
                        record = {
                            "k05": 300,
                            "n05": 1000,
                            "k10": 350,
                            "n10": 1000,
                            "honest_k": 300,
                            "honest_n": 1000,
                            "cut": "0.040000",
                        }
                    plant_published[(world, size, f"{share:.1f}", comp)] = record
    ok, lines = sizes.check_b(nulls, plants, plant_published)
    missing_line = [
        line for line in lines if line.startswith("CHECK B world=W1 size=29 share=0.2 In ")
    ]
    check(
        "check B passes forty lines",
        (ok, len(lines), len(missing_line) == 1 and "honest=missing/missing" in missing_line[0] and missing_line[0].endswith("PASS")),
        (True, 40, True),
    )
    bad = dict(plant_published)
    bad[("W0", 7, "0.2", "Tn")] = dict(plant_published[("W0", 7, "0.2", "Tn")], k05=301)
    _check_lines(
        "check B fails a flipped nominal",
        lambda: sizes.check_b(nulls, plants, bad),
        40,
        "at05 300/301",
    )
    key = ("W0", 7, "0.2", "Tn")
    for name, change, needle in (
        ("check B fails a flipped .10 count", {"k10": 351}, "at10 350/351"),
        ("check B fails a flipped honest share", {"honest_k": 301}, "honest=300/301"),
        ("check B fails a flipped cut", {"cut": "0.050000"}, "cut=0.040000/0.050000"),
        (
            "check B fails an honest share published as missing",
            {"honest_k": None, "honest_n": None, "cut": None},
            "honest=300/missing",
        ),
    ):
        changed = dict(plant_published)
        changed[key] = dict(plant_published[key], **change)
        _check_lines(name, lambda changed=changed: sizes.check_b(nulls, plants, changed), 40, needle)

    null_ps = [0.01] * 100 + [0.5] * 1900
    planted_ps = [0.01] * 800 + [0.5] * 200
    line = sizes.comparison_line("Rf", null_ps, planted_ps)
    if "not-a-power" in line:
        raise SystemExit(f"FAIL comparison line marks not-a-power: {line}")
    want_bits = (
        "Rf null 100/2000",
        "holds",
        "nominal05 800/1000  80.00% Wilson z=1.96 77.4081-82.3623",
        "nominal10 800/1000  80.00%",
        "honest 800/1000  80.00% cut=0.010000",
    )
    for bit in want_bits:
        if bit not in line:
            raise SystemExit(f"FAIL comparison line missing {bit!r}: {line}")
    print("ok comparison line carries the nominal Wilson")
    generous = sizes.comparison_line("In", [0.01] * 120 + [0.5] * 1880, planted_ps)
    if not generous.endswith("honest=missing") or "too-generous" not in generous:
        raise SystemExit(f"FAIL comparison line honest missing: {generous}")
    print("ok comparison line prints honest=missing")

    got_null = [
        (cell["world"], cell["size"], cell["base"], cell["base"] + cell["count"] - 1)
        for cell in sizes.null_cells()
    ]
    check("null seed table", tuple(got_null), EXPECTED_NULL)
    got_plant = [
        (cell["share"], cell["world"], cell["size"], cell["base"])
        for cell in sizes.plant_cells()
    ]
    check("plant seed table", tuple(got_plant), EXPECTED_PLANT)
    ranges = [
        (cell["base"], cell["base"] + cell["count"] - 1)
        for cell in sizes.null_cells() + sizes.plant_cells()
    ]
    check("seed table has 48 cells", len(ranges), 48)
    disjoint = True
    for i, left in enumerate(ranges):
        for right in ranges[i + 1:]:
            if _overlap(left, right):
                disjoint = False
    check("seeds are pairwise disjoint", disjoint, True)
    check("earlier tasks end at 130999", (EARLIER[13], EARLIER[14], EARLIER[-1]), ((26000, 27999), (100000, 100999), (130000, 130999)))
    new = [span for span in ranges if span[0] >= 200000]
    check("new seed blocks", len(new), 36)
    clear = True
    for span in new:
        for old in EARLIER:
            if _overlap(span, old):
                clear = False
        for seed in PCG_SEEDS:
            if span[0] <= seed <= span[1]:
                clear = False
    check("new seeds miss earlier tasks", clear, True)
    unused_clear = True
    for base in UNUSED_BASES:
        block = (base, base + 999)
        for span in ranges:
            if _overlap(block, span):
                unused_clear = False
    check("unused formula slots are unused", unused_clear, True)
    check("null W0 size 10 starts at 200000", sizes.null_base("W0", 10), 200000)
    check("null W1 size 29r starts at 214000", sizes.null_base("W1", "29r"), 214000)
    check("plant 0.1 W0 size 7 starts at 220000", sizes.plant_base(0.1, "W0", 7), 220000)
    check("plant 0.2 W0 size 7 keeps 100000", sizes.plant_base(0.2, "W0", 7), 100000)
    check("plant 0.2 W0 size 10 starts at 233000", sizes.plant_base(0.2, "W0", 10), 233000)
    check("plant 0.5 W1 size 29r starts at 255000", sizes.plant_base(0.5, "W1", "29r"), 255000)
    check("study seed 0 is the kept null", sizes.null_base("W0", 7), 0)
    check("extract was not loaded", tb.DATA is None, True)


if __name__ == "__main__":
    main()
