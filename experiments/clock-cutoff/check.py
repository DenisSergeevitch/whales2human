"""Change only future marks. The original clock labels and a literal prefix replay."""
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import reader, prefix, fitted


def make(h, t):
    return h.Whale(np.array(t, float), np.zeros(len(t)), [])


def same(x,y):
    return x == y if x is None or y is None else abs(x-y) < 1e-10


def main():
    h = SimpleNamespace(**run_path(str(reader().checked_parent())))
    names = ('completed','beats','kept','marks')
    base = list(np.arange(0,4.25,.5))
    cases = [('run', [0,.5,1], 1.1, [1.5,1.8]),
             ('bridge', base, 4.52, [5.,5.1]),
             ('choice', base + [4.4], 4.45, [4.50,4.61]),
             ('length', base, 4.25, [5.,5.1]),
             ('control', base+[4.5], 4.25, [5.,5.1])]
    print('case  query  varied_mark  completed  beats  kept  marks  prefix  (phase divided by pi)')
    for name,past,u,future in cases:
        answers = []
        for t in future:
            a = make(h,past+[t])
            values = [fitted(a,c).phase(u) for c in names] + [prefix(h,a.raw).phase(u)]
            print(name,u,t,*('-' if v is None else f'{v/np.pi:.6f}' for v in values))
            answers.append(values)
        changes = [not same(x,y) for x,y in zip(*answers)]
        assert not any(changes[-2:])
        assert changes[2] == (name in ('run','choice'))
        if name == 'length':
            assert changes == [True,False,False,False,False]
        if name == 'control':
            assert not any(changes)
    # Cached state vs literal truncated fit with interpolated steps and resets.
    rng = np.random.default_rng(3817)
    tests = 0
    for _ in range(16):
        t = np.cumsum(rng.choice([.1,.4,.45,.5,.55,.6,1.,1.5,2.4], 54))
        cached = prefix(h,t)
        marks = fitted(make(h,t), 'marks')
        for u in np.sort(np.r_[t, t+.125, t+.50]):
            a = make(h,t[t <= u])
            for c in ('beats','kept'):
                assert same(fitted(a,c).phase(u), cached.phase(u))
            assert same(marks.phase(u), fitted(a,'marks').phase(u))
            tests += 1
    p = prefix(h,np.array(base))
    assert p.phase(4.) == 0 and same(p.phase(4.25),np.pi) and p.phase(4.5) is None
    print('truncation checks',tests,'passed, including both terminal-anchor rules')


if __name__ == '__main__':
    main()
