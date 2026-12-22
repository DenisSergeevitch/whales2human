"""POST HOC (written after the frozen verdict of s62r_seven_ceiling.py was seen).

Usage:
  python3 -I experiments/s62r_seven_ceiling_posthoc.py XLS_DIR WAV_DIR

Not in the plan. For each click count it compares the after window with the
before-start decoy on the same rows: paired counts (after only / decoy only) and
the excess r_n - d_n with a bootstrap over the same 17 encounter groups. Under
truncation of a large share of sevens, with recall 0.86, r7 - d7 should be clearly
positive. The verdict of the plan is not changed by this script.
"""
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import remote_shortage as rs  # noqa: E402
import s62r_seven_ceiling as sc  # noqa: E402
import s62r_seven_merge as sm  # noqa: E402
import w04_remote as w4  # noqa: E402


def main(xls_dir, wav_dir):
    rows, _, _ = w4.build(xls_dir)
    times = sm.times_of(xls_dir)
    raw = sm.raw_clicks_by_file(xls_dir)
    want = sm.wav_manifest()
    by_file = defaultdict(list)
    for r in rows:
        by_file[r["file"]].append(r)
    recs = []
    for f in sorted(by_file):
        y, rate = sm.load_wav(wav_dir, f, want)
        for r in by_file[f]:
            if len(times[f"{f}:{r['row']}"]) not in (5, 6, 7):
                continue
            rec = sc.row_record(y, rate, times[f"{f}:{r['row']}"], raw[f], f, r["row"])
            rec["enc"] = rs.encounter(f)
            recs.append(rec)
    groups = rs.merged({r["enc"] for r in recs} | {rs.encounter(f) for f in by_file})
    for r in recs:
        r["group"] = groups[r["enc"]]
    ok = [r for r in recs if r["status"] == "ok"]
    gl = sorted({r["group"] for r in ok})
    for n in (5, 6, 7):
        e = [r for r in ok if r["n"] == n]
        a = sum(r["after"] > 0 for r in e)
        b = sum(r["before"] > 0 for r in e)
        ao = sum(r["after"] > 0 and r["before"] == 0 for r in e)
        bo = sum(r["before"] > 0 and r["after"] == 0 for r in e)
        gr = defaultdict(list)
        for r in e:
            gr[r["group"]].append(r)
        rng = random.Random(sc.SEED)
        boots = []
        for _ in range(sc.DRAWS):
            pick = [x for _ in gl for x in gr.get(rng.choice(gl), [])]
            if pick:
                boots.append((sum(x["after"] > 0 for x in pick) - sum(x["before"] > 0 for x in pick)) / len(pick))
        boots.sort()
        lo, hi = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]
        print(f"n={n}: eligible {len(e)}, after {a}, decoy {b}, after only {ao}, decoy only {bo}, "
              f"r-d {(a - b) / len(e):+.4f}, group bootstrap 95% [{lo:+.4f}, {hi:+.4f}] ({len(boots)} draws)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
