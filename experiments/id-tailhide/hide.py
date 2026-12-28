"""Recompute the roster and clock grid after removing one proxy identity."""
from collections import Counter
import hashlib
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'tag-names'))
import second as model


def decision(tag, rows, photos, shifts):
    if not rows:
        return None, 0, 0
    best, _, other, _ = model.choose(tag, rows, photos, shifts)
    issued = best.score >= model.LIMIT and best.score > other
    return best.whale if issued else None, best.score, other


def run(photo, codas):
    for path, digest in [(photo,'10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f'),
                         (codas,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('Check original input version')
    photos, tags, roster = model.read(photo, root/'labels-use/dives.csv',
                                     root/'behaviour-labels/deployments.csv', codas)
    print('tag cameras full best next filtered removed best next')
    for split in (True, False):
        count = Counter()
        dates = set()
        for tag in sorted(tags, key=lambda x:x.name):
            day = photos[tag.day]
            proxy = roster.get(tag.name[5:])
            if not proxy or not model.tails(day).get(proxy):
                reason = 'no_proxy' if not proxy else 'no_tail'
                print(tag.name, int(split)+1, reason)
                count[reason] += 1
                continue
            dates.add(tag.day)
            lag = model.LAG.get(tag.day) if split else None
            shifts = (0,lag) if lag else (0,)
            grid = model.fits(tag, model.tails(day), shifts)
            full, score, rival = decision(tag, grid, day, shifts)
            reduced = {w:v for w,v in day.items() if w != proxy}
            filtered = decision(tag, [r for r in grid if r.whale != proxy], reduced, shifts)[0]
            removed, top, nxt = decision(tag, model.fits(tag, model.tails(reduced), shifts), reduced, shifts)
            status = 'open' if full is None else 'agrees' if full == proxy else 'other'
            count[status] += 1
            if removed is not None:
                count['issued_after_'+status] += 1
            count['decision_changed_by_refit'] += int(removed != filtered)
            print(tag.name, int(split)+1, status, score, rival, int(filtered is not None),
                  int(removed is not None), top, nxt)
        print('dates', len(dates), 'counts', sorted(count.items()))


if __name__ == '__main__':
    run(*map(Path,sys.argv[1:]))
