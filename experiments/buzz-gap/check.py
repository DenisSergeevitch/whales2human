"""Independent recount for #363. Same rdata decoder, no imports from score.py."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import permutations
from math import lcm
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

DATA = [
    ("Supplementary_data.Rdata", "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
     {"1": "19_241a 19_241b", "3": "19_244a 19_245a", "8": "19_255b 19_255c", "9": "19_259a 19_259b"}),
    ("Manuscript_mtab_etab.Rd", "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
     {"2005-07-18": "05_199a 05_199b 05_199c", "2017-07-01": "17_182a 17_182b",
      "2017-07-05": "17_186a 17_186b"}),
]


def rebuild(folder, index):
    name, digest, groups = DATA[index]
    file = folder / name
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check {name}")
    classes = dict(rdata.conversion.DEFAULT_CLASS_MAP, POSIXct=lambda x, attrs: x)
    obj = rdata.read_rda(file, constructor_dict=classes)
    m = obj["mtab"].reset_index(drop=True)
    tag, t, fl, n = (("ind", "datetime", "fluken", "BUZZ_pres"),
                     ("Tag_ID", "Start_UTC", "fl_rate", "nBUZZ"))[index]
    admitted = m.Session.eq("Baseline") if index else obj["fitBool_baseline"]
    table = pd.DataFrame(dict(row=m.index + 1, tag=m[tag], z=m.depth_first, fl=m[fl],
                              ms=(1000 * m[t]).round().astype("int64"),
                              ok=admitted & m[n].notna(), hit=m[n].gt(0).astype(int)))
    tracks = {}
    for key in " ".join(groups.values()).split():
        rows = table.loc[table.tag == "sw" + key].sort_values("ms")
        np.testing.assert_array_equal(np.diff(rows.ms), 60000)
        tracks[key] = rows.to_records(index=False)
    records, features = [], []
    for group, members in groups.items():
        for donor, recipient in permutations(members.split(), 2):
            a, b = tracks[donor], tracks[recipient]
            # Start from every B positive with enough surrounding rows.
            for j in np.flatnonzero(b.hit[2:-2]) + 3:
                i = np.searchsorted(a.ms + 60000, b.ms[j - 1] - 30000, side="right") - 1
                if i < 1 or not a.hit[i - 1] or b.ms[j] - a.ms[i] >= 210000:
                    continue
                if not (a.ok[i - 1:i + 1].all() and b.ok[j - 3:j + 2].all()):
                    continue
                zb, za = b.z[j - 3:j + 1], a.z[i - 1:i + 1]
                fb, fa = b.fl[j - 3:j], a.fl[i - 1:i + 1]
                if not np.isfinite(np.r_[zb, za, fb, fa]).all():
                    continue
                dz, prev = np.diff(zb)[::-1][:2]
                features.append([zb[-1], za[-1], dz, prev, za[1] - za[0], fb[2], fb[1], fa[1],
                                 b.hit[j - 3], b.hit[j - 2]])
                later = np.nan
                if i + 6 < len(a) and a.ok[i + 5:i + 7].all() and a.hit[i + 5]:
                    later = 1 - a.hit[i + 6]
                records.append(dict(group=group, A="sw" + donor, B="sw" + recipient,
                                    Arow=a.row[i], Brow=b.row[j], t=b.ms[j], s=a.ms[i],
                                    buffer_s=(b.ms[j - 1] - a.ms[i] - 60000) / 1000,
                                    cue=1 - a.hit[i], gap=1 - max(b.hit[j:j + 2]), later=later,
                                    guard=b.hit[j - 2], rise10=int(dz <= -10)))
    return pd.DataFrame(records), np.asarray(features)


def verify(rows, x, bank, train_x, csv):
    # Vectorized, scaled Manhattan distances and stable sorting after sorting on B row.
    diff = np.abs(x[:, None] - train_x) / [200, 200, 50, 50, 50, 5, 5, 5, 1, 1]
    order = np.argsort(bank.Brow.to_numpy())
    for key, exclude in [("", []), ("_B", [1, 4, 7])]:
        distance = np.delete(diff, exclude, axis=2).sum(axis=2)
        distance[rows.group.to_numpy()[:, None] == bank.group.to_numpy()] = np.inf
        near = order[np.argsort(distance[:, order], kind="stable")[:, :25]]
        rows["p" + key] = bank.gap.to_numpy()[near].mean(axis=1)
        rows["r" + key] = bank.cue.to_numpy()[near].mean(axis=1)
    lo = rows.p - rows.r / 10
    b_lo = rows.p_B - rows.r_B / 10
    rows["adjusted"] = (lo + rows.cue / 10).clip(0, 1)
    forecasts = dict(B_only=rows.p_B, base=rows.p, actual=rows.adjusted,
                     loss0=lo.clip(0, 1), loss1=(lo + .1).clip(0, 1),
                     future=(lo + rows.later / 10).clip(0, 1),
                     B_update=(b_lo + rows.cue / 10).clip(0, 1),
                     B0=b_lo.clip(0, 1), B1=(b_lo + .1).clip(0, 1))
    for label, p in forecasts.items():
        rows[label] = (p - rows.gap) ** 2

    rows["block"] = rows.t // 600000
    for label, keys in [("rate", ["A", "B"]), ("local", ["A", "B", "block"])]:
        for _, seq in rows.groupby(keys):
            flags = np.stack([np.roll(seq.cue, k) for k in range(len(seq))])
            prob = np.clip(lo.loc[seq.index].to_numpy() + flags / 10, 0, 1)
            b_prob = np.clip(b_lo.loc[seq.index].to_numpy() + flags / 10, 0, 1)
            y = seq.gap.to_numpy()
            rows.loc[seq.index, label] = (prob.mean(axis=0) - y) ** 2
            rows.loc[seq.index, "B_" + label] = (b_prob.mean(axis=0) - y) ** 2
            if label == "rate":
                for col, probs in [("rotated", prob), ("B_rotated", b_prob)]:
                    alternatives = probs[1:] if len(seq) > 1 else probs
                    rows.loc[seq.index, col] = ((alternatives - y) ** 2).mean(axis=0)

    ref = pd.read_csv(csv, dtype={"group": str})
    keys = ["group", "A", "B", "Brow", "Arow"]
    expected = keys + ["buffer_s", "cue", "gap", "guard", "rise10", "later", "p_B", "p", "r",
                       "adjusted", "B_only", "base", "actual", "loss0", "loss1", "future", "rotated"]
    if set(ref.columns) != set(expected) or ref.duplicated(keys).any():
        raise ValueError(f"Check score columns and keys in {csv.name}")
    pd.testing.assert_frame_equal(rows[ref.columns].set_index(keys).sort_index(),
                                  ref.set_index(keys).sort_index(), check_dtype=False,
                                  check_exact=False, atol=1e-12, rtol=0)
    print("verified", len(rows), "forecasts,", len(ref.columns), "fields")
    cols = ["gap", "p", "adjusted", "base", "actual", "rotated", "rate", "local",
            "B_only", "B_update", "B_rotated", "B_rate", "B_local"]
    summary = rows.groupby(["group", "Brow"])[cols].mean().groupby("group").mean()
    summary.loc["equal"] = summary.mean()
    print(summary.to_string(float_format=lambda value: f"{value:.8f}"))


def phases(rows, prefix="loss"):
    # All per-direction phases including the original. Integer arithmetic keeps ties.
    mult = rows.groupby("Brow").Brow.transform("size")
    count = rows.groupby("group").Brow.transform("nunique")
    scale = lcm(*(int(v) for v in set(mult * count)))
    sides = [np.zeros(1, dtype=np.int64), np.zeros(1, dtype=np.int64)]
    weight = scale // (mult * count)
    for _, seq in rows.groupby(["A", "B"]):
        w = weight.loc[seq.index].to_numpy()
        # p and r are multiples of 1/25. Each clipped error is an integer / 250^2.
        errors = np.rint(seq[[prefix + "0", prefix + "1"]].to_numpy() * 62500).astype("int64")
        losses = [errors[np.arange(len(seq)), np.roll(seq.cue, k)] @ w for k in range(len(seq))]
        short = int(len(sides[1]) < len(sides[0]))
        sides[short] = np.add.outer(sides[short], losses).ravel()
    left, right = sides
    observed = left[0] + right[0]
    count = np.searchsorted(np.sort(right), observed - left, side="right").sum()
    print(prefix, "phases no worse", count, "/", len(left) * len(right), "including ties")


def influence(rows):
    def gain(kept):
        diff = kept.base - kept.actual
        return diff.groupby([kept.group, kept.Brow]).mean().groupby(level=0).mean().mean()

    for date, part in rows.groupby("group"):
        one = {i: gain(rows[rows.Brow != i]) for i in part.Brow.unique()}
        blocks = {}
        # A and B input intervals always overlap, so the union is [s - 60, t + 120).
        for k in range((part.s.min() - 60000) // 600000, (part.t.max() + 119999) // 600000 + 1):
            drop = (rows.s - 60000 < 600000 * (k + 1)) & (rows.t + 120000 > 600000 * k)
            if 0 < drop.sum() < len(part):
                blocks[pd.Timestamp(k * 600, unit="s")] = gain(rows.loc[~drop])
        for kind, values in [("decision", one), ("block", blocks)]:
            if values:
                key = min(values, key=values.get)
                print(date, kind, len(values), f"{values[key]:+.8f} to {max(values.values()):+.8f}",
                      "lowest after dropping", key)


def measurements(folder, rows):
    import zipfile
    path = folder / "Data_Sheet_1.ZIP"
    if sha256(path.read_bytes()).hexdigest() != "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5":
        raise ValueError("Check S101B")
    with zipfile.ZipFile(path) as archive:
        btab = pd.read_csv(archive.open("IsojunnoMiller_2018_btab.csv"),
                           usecols=["ind", "sfromtot", "duration"], low_memory=False)
    m = rdata.read_rda(folder / DATA[1][0], constructor_dict=dict(
        rdata.conversion.DEFAULT_CLASS_MAP, POSIXct=lambda x, attrs: x))["mtab"].reset_index(drop=True)
    m.index += 1
    selected = m[m.Tag_ID.isin(rows.A)]
    base = selected[selected.Session == "Baseline"]
    print("baseline", len(base), "missing nBUZZ", base.nBUZZ.isna().sum(),
          "distinct A cues", rows.Arow.nunique())
    disputed, changes, active = set(), {}, set()
    for tag in rows.A.unique():
        sel = m[m.Tag_ID == tag]
        other = sel.loc[sel.Session != "Baseline", "Start_UTC"]
        np.testing.assert_array_equal(np.diff(sel.index), 1)
        np.testing.assert_array_equal(np.diff((1000 * sel.Start_UTC).round()), 60000)
        changes[tag] = round(1000 * other.min()) if len(other) else np.inf
        events = btab[btab.ind == tag]
        starts = np.sort(np.rint(1000 * events.sfromtot))
        ends = np.sort(np.rint(1000 * (events.sfromtot + events.duration)))
        t = np.rint(1000 * sel.sfromtot.to_numpy())
        prior = np.searchsorted(starts, t)
        n = np.searchsorted(starts, t + 60000) - prior
        disputed.update(sel.index[sel.nBUZZ.notna() & ((n > 0) != (sel.nBUZZ > 0))])
        active.update(sel.index[prior > np.searchsorted(ends, t, side="right")])

    # The seven minute rows in a case are contiguous within each tag in this release.
    keep, crossed, used = [], [], set()
    for r in rows.itertuples():
        ids = [r.Arow - 1, r.Arow, *range(r.Brow - 3, r.Brow + 2)]
        used.update(ids)
        keep.append(disputed.isdisjoint(ids))
        if r.t + 120000 > min(changes[r.A], changes[r.B]):
            crossed.append((r.Arow, r.Brow))
    print("beyond first baseline session", crossed)
    print("unique minutes", len(used), "marked starts", int(m.loc[sorted(used), "nBUZZ"].sum()))
    ok = rows[keep]
    for label, sample in [("all", rows), ("no disputed flags", ok)]:
        doubles = sample[sample.Brow.duplicated(keep=False)].groupby("Brow")
        disagree = doubles.cue.nunique()
        print(label, "two donors", len(doubles), "disagree on", disagree[disagree > 1].index.tolist())

    for col, flag, length in [("Arow", "cue", 1), ("Brow", "gap", 2)]:
        ids = set(rows.loc[rows[flag] == 1, col])
        busy = {i for i in ids if m.loc[i:i + length - 1, "BUZZ_prop"].gt(0).any()}
        spans = active & ids
        print(col, "positive", len(busy), "spanning", len(spans), "differ", sorted(busy ^ spans))
        if col == "Arow":
            if any(m.at[i, "Tag_ID"] != m.at[i + 1, "Tag_ID"] for i in ids):
                raise ValueError("Check coverage after A breaks")
            print("spanning break end", sum(i + 1 in active for i in ids))

    for label, sample in [("agreed flags", ok), ("ongoing B", rows[rows.Brow.isin(active)])]:
        agg = sample.groupby(["group", "Brow"])[["gap", "B_only", "base", "actual"]].mean()
        print(label, len(sample), len(agg), int(agg.gap.sum()))
        data = agg.groupby("group").mean()
        data["n"] = agg.groupby("group").size()
        print(data, data.mean(numeric_only=True).drop("n"), sep="\n")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("replay", type=Path)
    parser.add_argument("transfer", type=Path, nargs="?")
    args = parser.parse_args()
    bank, train_x = rebuild(args.folder, 0)
    verify(bank, train_x, bank, train_x, args.replay)
    if args.transfer:
        rows, x = rebuild(args.folder, 1)
        verify(rows, x, bank, train_x, args.transfer)
        phases(rows)
        phases(rows, "B")
        for group, part in rows.groupby("group"):
            print(group, end=" ")
            phases(part)
        influence(rows)
        measurements(args.folder, rows)


if __name__ == "__main__":
    main()
