"""Cross-check the continuation calculation against explicit global trees."""
from pathlib import Path
from random import Random
import runpy


def run():
    here=Path(__file__).parent
    s=runpy.run_path(str(here/'small_trees.py'))
    c=runpy.run_path(str(here/'carry.py'))
    rng=Random(34651)
    strict=0
    for i in range(120):
        pair=[s['draw'](rng),s['draw'](rng)]
        E=rng.randrange(4)
        actual=s['brute'](pair,E,E)
        sep=sum(s['s']['engine'](p)(E,E) for p in pair)
        for p in (pair,pair[::-1]):
            tail=[0]*(E+1)
            for q in p:
                tail=c['extend'](q,tail)
            assert actual<=tail[E]<=sep
            strict+=int(tail[E]<sep)
    print('120 products in both orders checked, strictly below separate bound',strict)


if __name__=='__main__':
    run()
