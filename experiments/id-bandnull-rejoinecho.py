"""Simultaneous late-fragment veto using receiver zero only."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys
import numpy as np


def screen(fragments):
    windows = [np.lib.stride_tricks.sliding_window_view(x[:, 0], 4) for x in fragments]
    veto = set()
    for i, first in enumerate(windows):
        for j, second in enumerate(windows):
            if i == j:
                continue
            lag = second[:, None, :] - first[None, :, :]
            low, high = lag.min(axis=2), lag.max(axis=2)
            if np.any((low > 0) & (high < .4) & (high-low <= .005)):
                veto.add(j)
    return veto


def decisions(turn, costs, ids, cut):
    if not len(ids):
        return np.full(len(costs), -1)
    chosen = turn["choose"](costs, cut)["both"]
    return np.where(chosen < 0, -1, ids[chosen])


def audit_variant(turn, left, right, cut, fragments, ids, departed, arm, omitted):
    veto = screen(fragments)
    keep = [i for i in range(len(ids)) if i not in veto]
    ids = np.asarray(ids)
    image = arm in ("bottom", "dropped")
    c = Counter(variants=1, omitted=omitted, images=int(image and not omitted),
                image_veto=int(image and not omitted and len(ids)-1 in veto),
                genuine=len(ids)-int(image and not omitted),
                entrant_veto=int(arm == "entrant" and len(ids)-1 in veto))
    c["genuine_veto"] = len(veto)-c["image_veto"]
    costs = np.sqrt(np.mean((left[:, None, :]-right[None, :, :])**2, axis=2))
    before = decisions(turn, costs, ids, cut)
    after = decisions(turn, costs[:, keep], ids[keep], cut)
    for name, result in (("before", before), ("after", after)):
        live = np.ones(5, dtype=bool)
        if departed is not None:
            live[departed] = False
        held = result < 0
        correct = result == np.arange(5)
        wrong = ~held & ~correct
        stats = dict(correct=int(correct.sum()), survivor_wrong=int((live & wrong).sum()),
                     survivor_held=int((live & held).sum()), errors=int(wrong.sum()), held=int(held.sum()),
                     departure_links=int((~live & wrong).sum()), departure_held=int((~live & held).sum()),
                     departure_to_insert=int((~live & (result == 5)).sum()),
                     survivor_to_insert=int((live & (result == 5)).sum()))
        assert stats["correct"]+stats["held"]+stats["errors"] == 5
        c.update({name+"_"+k: v for k, v in stats.items()})
    for i, (a, b) in enumerate(zip(before, after)):
        old = "held" if a < 0 else "correct" if a == i else "wrong"
        new = "held" if b < 0 else "correct" if b == i else "wrong"
        c[old+"_to_"+new] += 1
    return c


def run(folder, helper):
    if sha256(helper.read_bytes()).hexdigest() != "9ad5943352a4478f42073e9cd16c745acd63b9c10a12878ade513ce21207e70b":
        raise ValueError("Expected #3398 image helper")
    echo = runpy.run_path(str(helper))
    noise, turn, g, mid = echo["load"](folder)
    cut = noise["cutoffs"](turn, g, mid)["mid"]
    fit = mid["midpoint"]
    totals = defaultdict(Counter)
    for family, index, pre, post, images in echo["scenes"](g):
        left = np.stack([fit(pre[i]) for i in range(5)])
        direct = np.stack([fit(post[i]) for i in range(6)])
        for arm in ("intact", "entrant", "bottom", "dropped"):
            scene = Counter(scenes=1)
            for d in ([None] if arm == "intact" else range(5)):
                ids = [i for i in range(5) if i != d]
                fragments = [post[i] for i in ids]
                right = direct[ids]
                omitted = False
                if d is not None:
                    insert = post[5] if arm == "entrant" else images[(d+1) % 5]
                    if arm == "dropped":
                        insert = np.delete(insert, len(insert)//2, axis=0)
                    omitted = len(insert)<4
                    if not omitted:
                        ids.append(5)
                        fragments.append(insert)
                        right = np.vstack([right, fit(insert)])
                scene.update(audit_variant(turn, left, right, cut, fragments, ids, d, arm, int(omitted)))
            delta = scene["after_errors"]-scene["before_errors"]
            scene.update(fewer=int(delta < 0), equal=int(delta == 0), more=int(delta > 0))
            for panel in (family, "all"):
                totals[panel, arm].update(scene)
    for (panel, arm), c in totals.items():
        for old in ("correct", "wrong", "held"):
            for new in ("correct", "wrong", "held"):
                c[old+"_to_"+new] += 0
        assert c["scenes"] == (93 if panel == "all" else 31)
        assert c["variants"] == c["scenes"]*(1 if arm == "intact" else 5)
        assert c["before_errors"]-c["after_errors"] == (c["wrong_to_correct"]+c["wrong_to_held"]
                                                          -c["correct_to_wrong"]-c["held_to_wrong"])
        yield dict(run=panel, arm=arm, cutoff_s=format(cut, ".9g"), **c)


if __name__ == "__main__":
    sample = np.arange(4, dtype=float)[:, None]
    assert screen([sample, sample+.25, sample+.5]) == {1, 2}
    assert screen([sample, sample]) == set()
    here = Path(__file__)
    directory = Path(sys.argv[1]) if len(sys.argv)>1 else here.parent
    helper = Path(sys.argv[2]) if len(sys.argv)>2 else here.with_name("id-centre-rejoinecho.py")
    rows = list(run(directory, helper))
    with here.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
