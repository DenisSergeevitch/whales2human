"""Remove one photographed dive bout before regenerating clocks."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hide import decision, model, root


def run(photo, codas):
    photos, tags, roster = model.read(photo, root/'labels-use/dives.csv',
                                     root/'behaviour-labels/deployments.csv', codas)
    print('tag original omitted trials agree open other')
    for tag in sorted(tags, key=lambda x:x.name):
        day = photos[tag.day]
        proxy = roster.get(tag.name[5:])
        if not proxy or not model.tails(day).get(proxy):
            continue
        lag = model.LAG.get(tag.day)
        shifts = (0,lag) if lag else (0,)

        def classify(rows):
            grid = model.fits(tag, model.tails(rows), shifts)
            name = decision(tag, grid, rows, shifts)[0]
            return 'open' if name is None else 'agree' if name == proxy else 'other'

        full = classify(day)
        counts = {'proxy':Counter(), 'rival':Counter()}
        for w, events in day.items():
            kind = 'proxy' if w == proxy else 'rival'
            for bout in model.groups([t for t, dive in events if dive], model.SAME_DIVE):
                removed = set(bout)
                keep = [(t,d) for t,d in events if not d or t not in removed]
                counts[kind][classify({**day, w:keep})] += 1
        for kind, c in counts.items():
            print(tag.name, full, kind, sum(c.values()), c['agree'], c['open'], c['other'])


if __name__ == '__main__':
    run(*sys.argv[1:])
