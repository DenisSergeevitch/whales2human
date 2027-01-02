"""Recompute the comparisons in the adjacent plan from the pinned release."""

from statistics import mean
from hashlib import sha256
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return data.decode("utf-8-sig").splitlines()


rows = read('autec-echo/result.txt',
            '93281004c68290ba429ce86e4eaf6b5d0a07bdacab241453ac0c192b18b8e0bd')


def examine(blocks):
    choices = [1] + [int(x >= y) for _, x, y in blocks[:-1]]
    n = sum(w for w, _, _ in blocks)
    used = sum(b[1+c]*b[0] for c, b in zip(choices, blocks))
    model, history = [sum(b[i]*b[0] for b in blocks) for i in [1, 2]]
    regret = sum(w*min(x, y) for w, x, y in blocks)
    assert used == history + sum(w*(x-y) for c, (w, x, y) in zip(choices, blocks) if not c)
    values = [used, model, history, regret]
    print(''.join('HM'[1-c] for c in choices), n,
          *[round(x/1000/n, 4) for x in values])
    return [x/1000/n for x in values]


panels = {}
for i, line in enumerate(rows):
    if ' minutes ' in line:
        day = line.split()[0]
    if line.startswith('block n '):
        kind, *_, scored, size = rows[i-3].split()
        blocks = [(int(n), *(round(float(a)*1000) for a in [x, y]))
                  for _, n, x, y, _ in (r.split() for r in rows[i+1:i+1+int(size)])]
        assert sum(b[0] for b in blocks) == int(scored)
        panels[day, kind] = blocks

print('set rule dropped choices scored policy model history oracle (ms)')
for kind in ('primary', 'loose'):
    full = {}
    for day in ['BCE', 'GHI']:
        print(day, kind, '-', end=' ')
        full[day] = examine(panels[day, kind])
    print('equal date means', *[round(mean(col), 4) for col in zip(*full.values())])
    if kind == 'primary':
        for day, other in [('BCE', 'GHI'), ('GHI', 'BCE')]:
            blocks = panels[day, kind]
            for i in range(len(blocks)):
                print(day, kind, i, end=' ')
                v = examine(blocks[:i]+blocks[i+1:])
                a, b, c, _ = [mean(z) for z in zip(v, full[other])]
                print('gain over best common', round(min(b, c)-a, 4))
