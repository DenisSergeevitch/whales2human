"""Cross the source of a simulated change with the part of the track scored."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import after
import check_after
import numpy as np

a = after.a


def compare(label, rows, signs, delta):
    """Fit the two summaries on exactly the same path in every trial."""
    full, late = [], []
    for j, c in enumerate(rows):
        t = (c.x-c.t)/60
        h = np.maximum(t, 0)
        changed = c.y+delta[:, j, None]*h
        for use, output in ((np.ones(len(t), bool), full), (t > 0, late)):
            z = after.fit(c.x[use], changed[:, use])[2]
            basis = check_after.model(t[use], c.y[use]-c.y[0], h[use])
            assert np.max(abs(z-basis(delta[:, j])[2])) < 1e-8
            output.append(z)
        if t[0] > 0:
            assert np.array_equal(full[-1], late[-1])
    book = a.Weeks([c.week for c in rows])
    hits, invalid = [], []
    for panel in (full, late):
        _, lo, _, ok = after.d.intervals(book, signs, np.array(panel).T)
        hits.append((lo > 0)&ok)
        invalid.append(int((~ok).sum()))
    diff = hits[1].astype(float)-hits[0]
    half = 1.96*diff.std(ddof=1)/np.sqrt(len(diff))
    print(label, len(rows), *(int(flags.sum()) for flags in hits), *invalid,
          int((diff > 0).sum()), int((diff < 0).sum()),
          *(f"{v:+.4f}" for v in (diff.mean(), diff.mean()-half, diff.mean()+half)))
    return np.array(late).T, hits[1]


def main(data):
    a.validate(data)
    cases, _, _, _, _ = a.assemble(data)
    idx = [i for i, c in enumerate(cases) if (c.x > c.t).sum() >= 4]
    rows = [cases[i] for i in idx]
    assert len(rows) == 195
    rng = a.rng(3626)
    for share in (0, .1, .2):
        side, flag, noise = after.design(rng, share, len(cases))
    side, flag, noise = side[:, idx], flag[:, idx], noise[:, idx]
    all_later = np.array([c.x[0] > c.t for c in rows])
    print("All later, partly earlier:", int(all_later.sum()), int((~all_later).sum()))
    print("target pairs full later invalid-full invalid-later later-only full-only gain low high")
    changes = {}
    for tag in ("full", "later"):
        fits = []
        for c in rows:
            keep = c.x > c.t if tag == "later" else np.ones(len(c.x), bool)
            fits.append(after.fit(c.x[keep], c.y[keep]))
        m, e, z = np.array(fits).T
        delta = flag*(e*(side*abs(z)+noise)-m)
        changes[tag] = delta
        post, hits = compare(tag, rows, side, delta)
        print("Median absolute change (deg/min), all, all later and partly earlier:",
              *(f"{np.median(abs(delta[flag & use])):.6f}"
                for use in (True, all_later, ~all_later)))
        if tag == "later":
            target = after.imposed(z, side, flag, noise)
            assert np.max(abs(post-target)) < 1e-8 and hits.sum() == 631
    assert np.max(abs((changes["full"]-changes["later"])[:, all_later])) < 1e-8

    first = {}
    for c in sorted(rows, key=lambda item:(item.t, item.bout)):
        first.setdefault(c.key, c)
    panel = [c for c in rows if first[c.key] is c]
    assert len(panel) == 173
    names = sorted({c.name for c in panel})
    index = [names.index(c.name) for c in panel]
    rng = a.rng(13626)
    sign = np.empty((1000, len(panel)))
    assigned = np.zeros_like(sign, dtype=bool)
    for k in range(1000):
        sign[k] = rng.choice([-1, 1], len(names))[index]*[c.side for c in panel]
        assigned[k] = rng.random(len(panel)) < .20
    print("Common increment, one random side flip per file, files:", len(names))
    for step in (0, .25, .5):
        compare(str(step), panel, sign, step*assigned*sign)
    print("Both regression calculations agree at every imposed change.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main(Path(sys.argv[1]).resolve())
