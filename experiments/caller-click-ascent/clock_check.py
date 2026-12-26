"""Predictor-only check before any scoring (caller-click-ascent).

For every Dominica tag that is in both S429C clall and S06: does the depth that
clall lists at each click equal the S06 depth at the same second (clock check),
how many clicks find no S06 partner, and how many deep dives each tag has, with
and without regular clicks. No outcome (time of ascent) is computed here.

python3 -I experiments/caller-click-ascent/clock_check.py --data ~/whales-data --out experiments/caller-click-ascent/clock_check.txt
"""
import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    data = Path(a.data).expanduser()
    clall = common.read_clall(data)
    lines = ["tag\tclall_name\tn_clicks\tn_in_record\tmedian_absdiff_m_at_offset0\tbest_offset_s\tmedian_absdiff_at_best\tn_nopartner_gt5m\tdeep_dives\tdeep_dives_with_click"]
    for tag, name in common.TAGS.items():
        rec = common.load_record(data, tag)
        t = clall.get(name)
        if t is None:
            lines.append(f"{tag}\t{name}\tmissing")
            continue
        sss, z = t
        n = len(sss)
        best = None
        for off in np.arange(-5, 5.01, 0.1):
            d = common.depth_at(rec, sss + off)
            ok = np.isfinite(d)
            m = np.median(np.abs(d[ok] - z[ok])) if ok.any() else np.inf
            if best is None or m < best[1]:
                best = (off, m)
        d0 = common.depth_at(rec, sss)
        ok = np.isfinite(d0)
        med0 = np.median(np.abs(d0[ok] - z[ok]))
        nop = int((~ok).sum() + (np.abs(d0[ok] - z[ok]) > 5).sum())
        dives = common.dives(rec)
        deep = [x for x in dives if x["dmax"] >= common.DMAX_MIN]
        wc = sum(1 for x in deep if ((sss >= x["start"]) & (sss < x["end"])).any())
        lines.append(f"{tag}\t{name}\t{n}\t{int(ok.sum())}\t{med0:.3f}\t{best[0]:+.1f}\t{best[1]:.3f}\t{nop}\t{len(deep)}\t{wc}")
        if med0 > common.CLOCK_MAX:
            wide = None
            for off in np.arange(-4000, 4001, 1.0):
                d = common.depth_at(rec, sss + off)
                ok2 = np.isfinite(d)
                if ok2.sum() < n / 2:
                    continue
                m2 = np.median(np.abs(d[ok2] - z[ok2]))
                if wide is None or m2 < wide[1]:
                    wide = (off, m2, int(ok2.sum()))
            lines.append(f"# {tag}: median |diff| {med0:.2f} m > {common.CLOCK_MAX} m at offset 0: EXCLUDED (plan rule). "
                         f"Widest search +-4000 s: best offset {wide[0]:+.0f} s, median |diff| {wide[1]:.2f} m over {wide[2]} clicks")
    Path(a.out).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
