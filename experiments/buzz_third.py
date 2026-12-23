"""T-300. Sensitivity to adding 255d, whose depth sensor failed during baseline."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

from . import buzz_level as level

B, C, D = "255b", "255c", "255d"
PAIRS = [(B, C), (B, D), (C, D)]


def turns(tracks, pairs):
    df = level.cases(tracks, pairs)
    df["y"] = (np.sign(df["last"])*df.delta <= -10).astype(int)
    return df


def flags_only(tracks, masks, flags):
    """Recipient histories on b and c, two measured cue bins. No caller depths."""
    rows = []
    for b, other in ((B, C), (C, B)):
        bt, bd, bf, bz, br, ready = tracks[b]
        counts = Counter()
        for i, t in enumerate(bt):
            if not ready[i] or bd[i] < 100:
                counts["history or depth"] += 1
                continue
            last, prev = bd[i]-bd[i-1], bd[i-1]-bd[i-2]
            if min(abs(last), abs(prev)) < 20 or last*prev <= 0:
                counts["travel"] += 1
                continue
            cue = []
            for a in (other, D):
                at, _, _, _, ar, _ = tracks[a]
                j = np.searchsorted(at, t-level.MINUTE, side="right")-1
                if j < 1 or t-at[j] >= 2*level.MINUTE:
                    break
                r = ar[j-1]
                if not (masks[r-1] and masks[r] and flags[r-1] in (0, 1)):
                    break
                cue.append(r)
            if len(cue) < 2:
                counts["cue coverage"] += 1
                continue
            if i+1 == len(bt) or not np.isfinite(bd[i+1]):
                counts["follow_up"] += 1
                continue
            own = level.motion(bd, bf, i) + [bz[i-1], bz[i-5:i].mean()]
            rows.append(dict(pair="255", B=b, b_row=br[i], cue_row=cue[0], d_row=cue[1],
                             y=int((bd[i+1]-bd[i])*np.sign(last) <= -10),
                             hour=t//3_600_000, slowing=abs(last) < abs(prev),
                             own=own, both=own, peer=flags[cue[0]-1], third=flags[cue[1]-1]))
            counts["scored"] += 1
        print(b, len(bt), dict(counts))
    return pd.DataFrame(rows)


def run(folder):
    early, late = folder/"Manuscript_mtab_etab.Rd", folder/"Supplementary_data.Rdata"
    train = turns(level.load(early, False), level.TRAIN)
    tracks = level.load(late, True, PAIRS)
    data = rdata.read_rda(late)
    masks = pd.Series(data["fitBool_baseline"]).fillna(False).to_numpy(dtype=bool).ravel()
    flags = data["mtab"].BUZZ_pres.to_numpy(dtype=float, na_value=np.nan)
    d_rows = tracks[D][4]
    baseline = d_rows[masks[d_rows-1]]
    assert np.all(np.diff(baseline) == 1)
    print("d baseline", len(baseline), baseline[0], baseline[-1])
    for pair in PAIRS:
        out = level.forecast(train, turns(tracks, [pair]))
        level.summary(str(pair), out)
        for b, g in out.groupby("B"):
            level.summary(b, g)
        level.summary("not slowing", out[out["last"].abs() >= out.prev.abs()])
        level.rotate(out)
        if D in pair:
            # For a recipient include t+60. For a caller include the cue end.
            last_d = np.where(out.B == D, out.b_row+1, out.cue_row+1)
            for cut in (30, 60):
                level.summary(f"trim {cut}", out[last_d <= baseline[-1]-cut])
        yield pair, out

    test = flags_only(tracks, masks, flags)
    train = train.assign(both=train.own)
    print(test.groupby(["B", "peer", "third"]).y.agg(["sum", "size"]))
    both = (test.peer+test.third)/2
    for name, z in (("peer", test.peer), ("third", test.third), ("mean", both)):
        out = level.forecast(train, test.assign(z=z))
        # Counts always refer to the two individual flags, even for their mean.
        for label, g in [("all", out), *out.groupby("B"),
                         ("disagree", out[out.peer != out.third]),
                         ("trim 60", out[out.d_row+1 <= baseline[-1]-60]),
                         ("not slowing", out[~out.slowing]),
                         ("first", out[out.groupby("B").b_row.diff() != 1])]:
            w = level.weights(g)
            print(name, label, "events/rows", g.y.sum(), len(g), "flags", g.peer.sum(),
                  g.third.sum(), "B/cue", round(w @ g.B_only_loss, 8), round(w @ g.cue_loss, 8),
                  "misses", *(((g[k] >= .5) != g.y).sum() for k in ("B_only", "cue")))
        if name == "third":
            level.rotate(out)
        yield name, out


if __name__ == "__main__":
    for key, scores in run(Path(sys.argv[1])):
        if "--cases" in sys.argv:
            print(scores.to_csv(index=False), end="")
